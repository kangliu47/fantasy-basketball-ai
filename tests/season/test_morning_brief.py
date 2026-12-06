"""Synthetic checks for the morning brief's time, ownership and publication rules."""

import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from threading import Event
from uuid import uuid4

import duckdb
import pytest

from fantasy_ai.application.models import LeagueSelection, WorkspaceError
from fantasy_ai.application.season.injury_ports import InjuryHistory
from fantasy_ai.application.season.morning_brief import MorningBriefs, build_brief, local_date
from fantasy_ai.application.season.ports import SavedSeason
from fantasy_ai.domain.season.injuries import SourceCheck
from fantasy_ai.domain.season.models import SeasonCapture
from fantasy_ai.domain.season.research import PlayerGame, PlayerGameHistory
from fantasy_ai.infrastructure import season_repository
from fantasy_ai.infrastructure.duckdb_repository import DuckDBWorkspaceRepository
from fantasy_ai.infrastructure.season_repository import DuckDBSeasonRepository
from tests.season.test_data_sync import setup
from tests.season.test_injuries import snapshot
from tests.season.test_recommendations import evidence
from tests.season.test_service import DROP, NOW, PICKUP, SELECTION, TID

TREND = "espn:player:9"
UNKNOWN = "espn:player:10"
CLEARED = "espn:player:11"


def observations(now: datetime = NOW) -> tuple[SeasonCapture, SeasonCapture]:
    snap = evidence()
    mine, other, *rest = snap.teams
    drop, pickup = snap.players
    previous = now - timedelta(days=1)
    before = replace(
        snap,
        id="before",
        captured_at=previous,
        pool_captured_at=previous,
        pool_complete=True,
        players=(
            drop,
            replace(pickup, availability="rostered", team_id=other.id),
            replace(pickup, id=TREND, name="Synthetic Trend", availability="free_agent"),
            replace(pickup, id=CLEARED, name="Synthetic Cleared"),
        ),
        teams=(mine, replace(other, roster=(PICKUP,)), *rest),
    )
    # 01:30 UTC still belongs to the preceding New York game date.
    game = now.replace(hour=1, minute=30)
    players = (
        drop,
        replace(pickup, waiver_clear_at=now + timedelta(hours=4)),
        before.players[2],
        replace(pickup, id=UNKNOWN, availability="free_agent"),
        replace(before.players[-1], availability="free_agent"),
    )
    return before, replace(
        snap,
        id="after",
        captured_at=now,
        pool_captured_at=now,
        pool_complete=True,
        scoring_period=2,
        teams=(replace(mine, values={**mine.values, "AST": 42, "FGM": 55}), other, *rest),
        players=players,
        recent_captured_at=now,
        recent_games=tuple(
            PlayerGameHistory(
                p.id,
                (
                    PlayerGame(
                        "synthetic-game",
                        game,
                        {
                            **(p.per_game or {}),
                            "MIN": 31.0,
                        },
                    ),
                ),
                True,
            )
            for p in players
        ),
    )


def test_saved_history_keeps_latest_game_logs_across_batches_and_scopes_league(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(season_repository, "HISTORY_BATCH_SIZE", 2)
    before, after = observations()
    repository = DuckDBSeasonRepository(DuckDBWorkspaceRepository(tmp_path))
    same_time = replace(after, id="after-a")
    newer_tie = replace(after, id="after-z")
    older = replace(after, id="older", captured_at=before.captured_at - timedelta(days=1))
    other = replace(after, id="other", league_id=after.league_id + 1)
    for capture in (before, newer_tie, other, older, same_time):
        repository.save_capture(capture)

    selection = LeagueSelection(after.league_id, after.season)
    saved = repository.load(selection).captures
    assert [item.id for item in saved] == [newer_tie.id, same_time.id, before.id, older.id]
    assert saved[0] == newer_tie
    assert saved[1] == replace(same_time, recent_games=())
    assert saved[2] == before
    assert saved[3] == replace(older, recent_games=())
    daily = repository.load(selection, history="daily").captures
    assert daily == (saved[0], saved[2], saved[3])
    assert repository.load(selection, history="latest").captures == (saved[0],)


def test_brief_distinguishes_credited_movement_game_lines_and_ownership() -> None:
    before, after = observations()
    public_prior = snapshot(NOW - timedelta(days=1), "public-before", 18)
    public_now = snapshot(NOW, "public-after", 21)
    trend = replace(public_now.players[0], id=TREND, name="Synthetic Trend")
    public_now = replace(
        public_now,
        players=(trend,),
        checks=(SourceCheck("market", "Synthetic market", NOW, NOW, None, "", ""),),
    )
    public_prior = replace(
        public_prior,
        players=(
            replace(
                trend,
                market_updated_at=NOW - timedelta(days=1),
                roster_percent=18,
            ),
        ),
    )
    brief = build_brief(
        SavedSeason((after, before)),
        after.teams[0],
        InjuryHistory(public_now, public_prior),
        NOW,
        True,
    )
    assert brief.points_change == pytest.approx(1)
    assert brief.categories[0].current.category == "AST"
    assert brief.categories[0].points_change == 1
    fg = next(c for c in brief.categories if c.current.category == "FG%")
    assert fg.unit == "percentage_points" and fg.value_change == pytest.approx(5)
    assert brief.availability_status == "checked"
    assert brief.newly_available_count == brief.cleared_waivers_count == 1
    by_id = {p.player_id: p for p in brief.pickups}
    assert by_id.keys() == {PICKUP, TREND, CLEARED}
    assert by_id[PICKUP].signal == "became_available"
    assert by_id[PICKUP].waiver_clear_at == NOW + timedelta(hours=4)
    assert by_id[PICKUP].next_step == "check_at_clearance"
    assert by_id[PICKUP].games_in_fit_sample == 1
    assert by_id[CLEARED].signal == "cleared_waivers"
    assert by_id[TREND].signal == "new_reason_to_look"
    assert by_id[TREND].roster_share_change_pp == 3
    assert [line.player_id for line in brief.roster_game_lines] == [DROP]
    assert brief.roster_game_lines[0].stats["MIN"] == 31
    assert brief.game_date == local_date(brief.roster_game_lines[0].played_at)


def test_brief_keeps_gaps_and_source_failures_independent() -> None:
    before, after = observations()
    old = NOW - timedelta(days=3)
    before = replace(before, captured_at=old, pool_captured_at=old, pool_complete=False)
    saved = SavedSeason((after, before))
    failed = build_brief(saved, after.teams[0], InjuryHistory(), NOW, False)
    assert failed.standings_previous_at == old and failed.points_change == 1
    assert failed.game_status == "checked" and failed.roster_game_lines
    assert failed.availability_status == "unavailable"
    assert failed.newly_available_count is None and not failed.pickups
    no_games = build_brief(
        replace(saved, captures=(replace(after, recent_error="Synthetic failure"), before)),
        after.teams[0],
        InjuryHistory(),
        NOW,
        True,
    )
    assert no_games.availability_status == "partial"
    assert no_games.newly_available_count == 1
    assert no_games.game_status == "unavailable" and not no_games.roster_game_lines
    assert all(p.next_step == "watch" and p.fit_score is None for p in no_games.pickups)
    baseline = build_brief(SavedSeason((after,)), after.teams[0], InjuryHistory(), NOW, True)
    assert baseline.availability_status == "baseline"
    assert baseline.points_change is None and baseline.newly_available_count is None


def test_sync_saves_one_brief_and_later_failure_marks_availability_dated(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sync, season, repo, reader, _, _ = setup(tmp_path)
    briefs = MorningBriefs(season)
    season.morning_briefs = briefs
    now = datetime.now(UTC)
    before, _ = observations(now)
    repo.save_capture(before)

    def read(
        selection: LeagueSelection, credentials: object, cancelled: Event | None
    ) -> SeasonCapture:
        _, after = observations(datetime.now(UTC))
        return replace(after, id=str(uuid4()))

    monkeypatch.setattr(reader, "read", read)
    # Keep the production cutoff in the pure cases while exercising sync at any wall-clock hour.
    monkeypatch.setattr(
        "fantasy_ai.application.season.morning_brief.morning_cutoff",
        lambda at: at.replace(hour=0, minute=0, second=0, microsecond=0),
    )

    async def run() -> None:
        await sync.start(SELECTION)
        await sync.wait()
        first = await briefs.read()
        assert first.status == "saved" and first.brief and first.availability_current
        assert first.brief.newly_available_count == 1
        await sync.start(SELECTION)
        await sync.wait()
        second = await briefs.read()
        assert second.brief == first.brief and not second.availability_current

        def fail(*args: object) -> SeasonCapture:
            raise WorkspaceError("Synthetic league failure")

        monkeypatch.setattr(reader, "read", fail)
        await sync.start(SELECTION)
        await sync.wait()
        season.workspace.connection = "disconnected"
        last = await briefs.read()
        assert last.brief == first.brief and not last.availability_current
        assert repo.load_morning_brief(SELECTION, TID, local_date(now)) == first.brief
        assert repo.load_morning_brief(SELECTION, "different-team", local_date(now)) is None

    asyncio.run(run())


def test_v10_migration_preserves_observations_and_backs_up(tmp_path: Path) -> None:
    _, _, repo, _, _, _ = setup(tmp_path)
    before, _ = observations()
    repo.save_capture(before)
    with repo.workspace.connection() as db:
        db.execute("DROP TABLE season_morning_briefs")
        db.execute("UPDATE schema_version SET version=10")
    assert repo.load_morning_brief(SELECTION, TID, local_date(NOW)) is None
    assert repo.load(SELECTION).captures == (before,)
    (backup,) = (tmp_path / "backups").glob("league-v10-*.duckdb")
    with duckdb.connect(str(backup), read_only=True) as db:
        assert db.execute("SELECT version FROM schema_version").fetchone() == (10,)
        assert db.execute("SELECT count(*) FROM season_observations").fetchone() == (1,)
