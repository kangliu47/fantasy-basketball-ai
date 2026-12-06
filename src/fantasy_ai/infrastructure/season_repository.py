"""Append-only live documents serialized by the existing workspace connection lock."""

from datetime import date, datetime
from uuid import uuid4
from zoneinfo import ZoneInfo

from pydantic import TypeAdapter

from fantasy_ai.application.models import LeagueSelection, OperationBusy
from fantasy_ai.application.season.morning_brief_models import MorningBrief
from fantasy_ai.application.season.ports import CaptureHistory, SavedSeason
from fantasy_ai.domain.season.models import SeasonCapture, SeasonPreferences, SeasonWatch
from fantasy_ai.infrastructure.duckdb_repository import DuckDBWorkspaceRepository

CAPTURE = TypeAdapter(SeasonCapture)
PREFERENCES = TypeAdapter(SeasonPreferences)
WATCH = TypeAdapter(SeasonWatch)
BRIEF = TypeAdapter(MorningBrief)
HISTORY_BATCH_SIZE = 32
LEAGUE_ZONE = ZoneInfo("America/New_York")


class DuckDBSeasonRepository:
    def __init__(self, workspace: DuckDBWorkspaceRepository) -> None:
        self.workspace = workspace

    def load(self, selection: LeagueSelection, *, history: CaptureHistory = "all") -> SavedSeason:
        params = [selection.league_id, selection.season]
        with self.workspace.connection() as db:
            # Sort metadata before fetching JSON. A trend uses the latest capture on
            # each league date, while rankings and scenarios need just the latest.
            observations = db.execute(
                "SELECT observation_id, captured_at FROM season_observations "
                "WHERE league_id=? AND season=? "
                "ORDER BY captured_at DESC, observation_id DESC LIMIT ?",
                [*params, 1 if history == "latest" else 2000],
            ).fetchall()
            keys = []
            dates = set()
            for key, captured_at in observations:
                league_date = captured_at.astimezone(LEAGUE_ZONE).date()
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
