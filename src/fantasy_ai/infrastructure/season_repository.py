"""Append-only live documents serialized by the existing workspace connection lock."""

from datetime import date, datetime, timedelta
from uuid import uuid4

from duckdb import DuckDBPyConnection
from pydantic import TypeAdapter

from fantasy_ai.application.models import LeagueSelection, OperationBusy
from fantasy_ai.application.season.daily_standings import RETRY, ZONE, DailyStandings, window
from fantasy_ai.application.season.morning_brief_models import MorningBrief
from fantasy_ai.application.season.ports import CaptureHistory, SavedSeason
from fantasy_ai.domain.season.models import SeasonCapture, SeasonPreferences, SeasonWatch
from fantasy_ai.infrastructure.duckdb_repository import DuckDBWorkspaceRepository
from fantasy_ai.infrastructure.season_schema import DAILY_STANDINGS_SCHEMA

CAPTURE = TypeAdapter(SeasonCapture)
DAILY = TypeAdapter(DailyStandings)
PREFERENCES = TypeAdapter(SeasonPreferences)
WATCH = TypeAdapter(SeasonWatch)
BRIEF = TypeAdapter(MorningBrief)
HISTORY_BATCH_SIZE = 32


class DuckDBSeasonRepository:
    def __init__(self, workspace: DuckDBWorkspaceRepository) -> None:
        self.workspace = workspace

    def load(self, selection: LeagueSelection, *, history: CaptureHistory = "all") -> SavedSeason:
        params = [selection.league_id, selection.season]
        with self.workspace.connection() as db:
            first: date | None = None
            daily: tuple[DailyStandings, ...] = ()
            if history == "daily" and self._daily_installed(db):
                state = db.execute(
                    "SELECT first_date FROM season_daily_state WHERE league_id=? AND season=?",
                    params,
                ).fetchone()
                if state:
                    first = state[0]
                    daily = tuple(
                        DAILY.validate_json(row[0])
                        for row in db.execute(
                            "SELECT document FROM season_daily_standings "
                            "WHERE league_id=? AND season=? ORDER BY snapshot_date",
                            params,
                        ).fetchall()
                    )
            # Always load the latest rich capture for the current view, but after
            # cutover historical trend samples never require rich documents.
            observations = db.execute(
                "SELECT observation_id, captured_at FROM season_observations "
                "WHERE league_id=? AND season=? "
                "ORDER BY captured_at DESC, observation_id DESC LIMIT ?",
                [*params, 1 if history == "latest" or first else 2000],
            ).fetchall()
            if first:
                historical = db.execute(
                    "SELECT observation_id, captured_at FROM season_observations "
                    "WHERE league_id=? AND season=? "
                    "AND (captured_at AT TIME ZONE 'America/New_York')::DATE < ? "
                    "QUALIFY row_number() OVER (PARTITION BY "
                    "(captured_at AT TIME ZONE 'America/New_York')::DATE "
                    "ORDER BY captured_at DESC, observation_id DESC)=1 "
                    "ORDER BY captured_at DESC LIMIT 2000",
                    [*params, first],
                ).fetchall()
                if observations and historical and historical[0][0] == observations[0][0]:
                    historical = historical[1:]
                observations.extend(historical)
            keys = []
            dates = set()
            for key, captured_at in observations:
                league_date = captured_at.astimezone(ZONE).date()
                if history == "daily" and league_date in dates:
                    continue
                keys.append(key)
                dates.add(league_date)
            captures: list[SeasonCapture] = []
            for start in range(0, len(keys), HISTORY_BATCH_SIZE):
                batch = keys[start : start + HISTORY_BATCH_SIZE]
                placeholders = ", ".join("?" for _ in batch)
                documents = dict(
                    db.execute(
                        "SELECT observation_id, CASE WHEN observation_id=? THEN document "
                        "ELSE json_merge_patch(document, '{\"recent_games\":[]}') END "
                        f"FROM season_observations WHERE observation_id IN ({placeholders})",
                        [keys[0], *batch],
                    ).fetchall()
                )
                captures.extend(CAPTURE.validate_json(documents[key]) for key in batch)
            prefs = db.execute(
                "SELECT document FROM season_preferences WHERE league_id=? AND season=? "
                "ORDER BY revision DESC LIMIT 1",
                params,
            ).fetchone()
            watches = db.execute(
                "SELECT document, revision FROM season_watches WHERE league_id=? AND season=? "
                "ORDER BY revision DESC LIMIT 500",
                params,
            ).fetchall()
            attempt = db.execute(
                "SELECT max(attempted_at) FROM season_attempts WHERE league_id=? AND season=?",
                params,
            ).fetchone()
        return SavedSeason(
            tuple(captures),
            PREFERENCES.validate_json(prefs[0]) if prefs else SeasonPreferences(),
            tuple(WATCH.validate_json(row[0]) for row in watches),
            watches[0][1] if watches else 0,
            attempt[0] if attempt else None,
            first,
            daily,
        )

    @staticmethod
    def _daily_installed(db: DuckDBPyConnection) -> bool:
        return bool(
            db.execute(
                "SELECT 1 FROM information_schema.tables "
                "WHERE table_schema='main' AND table_name='season_daily_state'"
            ).fetchone()
        )

    def claim_daily(self, selection: LeagueSelection, now: datetime, *, connected: bool) -> bool:
        start, end = window(now)
        today = start.date()
        params = [selection.league_id, selection.season]
        with self.workspace.connection() as db:
            prefs = db.execute(
                "SELECT document FROM season_preferences WHERE league_id=? AND season=? "
                "ORDER BY revision DESC LIMIT 1",
                params,
            ).fetchone()
            if prefs and not PREFERENCES.validate_json(prefs[0]).automatic_daily:
                return False
            db.execute("BEGIN TRANSACTION")
            try:
                if not self._daily_installed(db):
                    db.execute(DAILY_STANDINGS_SCHEMA)
                state = db.execute(
                    "SELECT first_date, last_attempt_at FROM season_daily_state "
                    "WHERE league_id=? AND season=?",
                    params,
                ).fetchone()
                if state:
                    first, attempted = state
                else:
                    first = today if now < end else today + timedelta(days=1)
                    attempted = None
                    db.execute(
                        "INSERT INTO season_daily_state VALUES (?, ?, ?, NULL)", [*params, first]
                    )
                due = (
                    connected
                    and today >= first
                    and start <= now < end
                    and (attempted is None or now - attempted >= RETRY)
                    and not db.execute(
                        "SELECT 1 FROM season_daily_standings "
                        "WHERE league_id=? AND season=? AND snapshot_date=?",
                        [*params, today],
                    ).fetchone()
                )
                if due:
                    db.execute(
                        "UPDATE season_daily_state SET last_attempt_at=? "
                        "WHERE league_id=? AND season=?",
                        [now, *params],
                    )
                db.execute("COMMIT")
                return bool(due)
            except Exception:
                db.execute("ROLLBACK")
                raise

    def save_daily(self, selection: LeagueSelection, daily: DailyStandings) -> None:
        with self.workspace.connection() as db:
            db.execute(
                "INSERT INTO season_daily_standings VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [
                    selection.league_id,
                    selection.season,
                    daily.date,
                    DAILY.dump_json(daily).decode(),
                ],
            )

    def save_capture(self, capture: SeasonCapture) -> None:
        with self.workspace.connection() as db:
            db.execute("BEGIN TRANSACTION")
            try:
                db.execute(
                    "INSERT INTO season_observations VALUES (?, ?, ?, ?, ?)",
                    [
                        capture.id,
                        capture.league_id,
                        capture.season,
                        capture.captured_at,
                        CAPTURE.dump_json(capture).decode(),
                    ],
                )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise

    def save_preferences(
        self, selection: LeagueSelection, prefs: SeasonPreferences, expected_revision: int
    ) -> None:
        with self.workspace.connection() as db:
            db.execute("BEGIN TRANSACTION")
            try:
                revision = db.execute(
                    "SELECT coalesce(max(revision),0) FROM season_preferences "
                    "WHERE league_id=? AND season=?",
                    [selection.league_id, selection.season],
                ).fetchone()
                if revision != (expected_revision,) or prefs.revision != expected_revision + 1:
                    raise OperationBusy("Live-season setup changed. Reload before saving again.")
                db.execute(
                    "INSERT INTO season_preferences VALUES (?, ?, ?, ?)",
                    [
                        selection.league_id,
                        selection.season,
                        prefs.revision,
                        PREFERENCES.dump_json(prefs).decode(),
                    ],
                )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise

    def save_watch(
        self, selection: LeagueSelection, watch: SeasonWatch, expected_revision: int
    ) -> None:
        with self.workspace.connection() as db:
            db.execute("BEGIN TRANSACTION")
            try:
                revision = db.execute(
                    "SELECT coalesce(max(revision),0) FROM season_watches "
                    "WHERE league_id=? AND season=?",
                    [selection.league_id, selection.season],
                ).fetchone()
                if revision != (expected_revision,):
                    raise OperationBusy("Watchlist changed. Reload before saving your note again.")
                if watch.injury_context:
                    latest = db.execute(
                        "SELECT observation_id FROM injury_observations WHERE season=? "
                        "ORDER BY captured_at DESC, observation_id DESC LIMIT 1",
                        [selection.season],
                    ).fetchone()
                    if latest != (watch.injury_context.snapshot_id,):
                        raise OperationBusy(
                            "Injury evidence changed. Reload before saving your watch."
                        )
                db.execute(
                    "INSERT INTO season_watches VALUES (?, ?, ?, ?)",
                    [
                        selection.league_id,
                        selection.season,
                        expected_revision + 1,
                        WATCH.dump_json(watch).decode(),
                    ],
                )
                db.execute("COMMIT")
            except Exception:
                db.execute("ROLLBACK")
                raise

    def record_attempt(self, selection: LeagueSelection, at: datetime, status: str) -> None:
        with self.workspace.connection() as db:
            db.execute(
                "INSERT INTO season_attempts VALUES (?, ?, ?, ?, ?)",
                [str(uuid4()), selection.league_id, selection.season, at, status],
            )

    def load_morning_brief(
        self, selection: LeagueSelection, team_id: str, brief_date: date
    ) -> MorningBrief | None:
        with self.workspace.connection() as db:
            row = db.execute(
                "SELECT document FROM season_morning_briefs "
                "WHERE league_id=? AND season=? AND team_id=? AND brief_date=?",
                [selection.league_id, selection.season, team_id, brief_date],
            ).fetchone()
        return BRIEF.validate_json(row[0]) if row else None

    def save_morning_brief(self, brief: MorningBrief) -> None:
        with self.workspace.connection() as db:
            db.execute(
                "INSERT INTO season_morning_briefs VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [
                    brief.league_id,
                    brief.season,
                    brief.team_id,
                    brief.brief_date,
                    BRIEF.dump_json(brief).decode(),
                ],
            )
