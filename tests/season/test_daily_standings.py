"""Synthetic daily sampling through the existing season read and workspace DB."""

import asyncio
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest

from fantasy_ai.application.models import LeagueSelection, SessionCredentials, WorkspaceError
from fantasy_ai.application.season.daily_standings import verified_standings, window
from fantasy_ai.application.season.service import SeasonService
from fantasy_ai.domain.season.models import SeasonCapture, SeasonPreferences, standings
from fantasy_ai.infrastructure.duckdb_repository import DuckDBWorkspaceRepository
from fantasy_ai.infrastructure.espn_season import ESPNSeasonReader
from fantasy_ai.infrastructure.season_repository import DAILY, DuckDBSeasonRepository
from tests.season.test_adapter_repository import _credentials, payloads
from tests.season.test_service import SELECTION, TID, capture, services

MONDAY = datetime(2026, 11, 2, 10, 45, tzinfo=UTC)


def reconciled(at: datetime) -> SeasonCapture:
    snap = replace(capture(), captured_at=at)
    return replace(
        snap,
        teams=tuple(
            replace(
                team,
                category_points={
                    row.category: row.points
                    for row in standings(snap, team.id)
                    if row.points is not None
                },
            )
            for team in snap.teams
        ),
    )


def test_lite_provider_read_does_not_fetch_rosters_player_pool_or_games() -> None:
    data = payloads()
    requested: list[str] = []

    def respond(request: httpx.Request) -> httpx.Response:
        view = request.url.params["view"]
        requested.append(view)
        assert request.method == "GET"
        return httpx.Response(200, json=data[view])

    reader = ESPNSeasonReader(transport=httpx.MockTransport(respond))
    snapshot = reader.read_standings(SELECTION, _credentials())
    assert requested == ["mSettings", "mTeam"]
    assert snapshot.scoring_period == 7
    assert not snapshot.players and not snapshot.recent_games
    assert all(not team.roster for team in snapshot.teams)
    assert [
        t.categories[0].points
        for t in (
            verified_standings(replace(snapshot, captured_at=MONDAY)).teams  # type: ignore[union-attr]
        )
    ] == [2, 1]
    data["mTeam"]["scoringPeriodId"] = 8
    with pytest.raises(WorkspaceError, match="could not be verified"):
        reader.read_standings(SELECTION, _credentials())


def test_sunday_and_dst_windows_and_verified_ratio_evidence() -> None:
    summer = datetime(2026, 10, 25, 9, 45, tzinfo=UTC)
    assert window(summer)[0] == summer
    assert window(MONDAY)[0] == MONDAY
    assert window(MONDAY)[1] == MONDAY + timedelta(hours=3, minutes=15)
    verified = verified_standings(reconciled(MONDAY))
    assert verified is not None
    assert verified.teams[0].shooting_volume["FGA"] == 100
    assert verified.teams[0].categories[0].value == 0.5
    assert verified_standings(capture()) is None
    bad_team = replace(capture().teams[0], values={"FGM": 0}, category_points={})
    assert (
        verified_standings(
            replace(reconciled(MONDAY), teams=(bad_team, *reconciled(MONDAY).teams[1:]))
        )
        is None
    )


def test_restart_preserves_first_point_and_missed_dates_never_filled_by_full_sync(
    tmp_path: Path,
) -> None:
    service, repo, full, rates = services(tmp_path)
    repo.save_preferences(SELECTION, SeasonPreferences(1, TID, True), 0)
    repo.save_capture(replace(capture(), captured_at=MONDAY - timedelta(days=1)))

    class Reader:
        now = MONDAY
        valid = False
        calls = 0

        def read_standings(
            self, selection: LeagueSelection, credentials: SessionCredentials
        ) -> SeasonCapture:
            self.calls += 1
            snap = reconciled(self.now)
            return snap if self.valid else replace(snap, scoring_period=None)

    lite = Reader()

    async def run() -> None:
        service.standings_reader = lite
        service.workspace.connection = "disconnected"
        await service._tick_standings(MONDAY)
        assert lite.calls == 0
        service.workspace.connection = "connected"
        await service._tick_standings(MONDAY)
        assert lite.calls == 1 and not repo.load(SELECTION, history="daily").daily_standings

        restarted_repo = DuckDBSeasonRepository(DuckDBWorkspaceRepository(tmp_path))
        restarted = SeasonService(
            restarted_repo, full, rates, service.workspace, standings_reader=lite
        )
        lite.valid = True
        await restarted._tick_standings(MONDAY + timedelta(minutes=14))
        assert lite.calls == 1
        lite.now = MONDAY + timedelta(minutes=15)
        await restarted._tick_standings(lite.now)
        assert lite.calls == 2
        snapshot = verified_standings(reconciled(lite.now))
        assert snapshot is not None
        # Duplicate protection also applies if a separate restart reaches the persistence step.
        restarted_repo.save_daily(
            SELECTION, replace(snapshot, captured_at=lite.now + timedelta(minutes=1))
        )
        another = SeasonService(
            restarted_repo, full, rates, service.workspace, standings_reader=lite
        )
        await another._tick_standings(MONDAY + timedelta(hours=1))
        assert lite.calls == 2

        late = MONDAY + timedelta(days=1, hours=4)
        late_capture = replace(capture(), id="late-full-sync", captured_at=late)
        repo.save_capture(late_capture)
        await another._tick_standings(late)
        view = await another.view(SELECTION)
        assert view.capture and view.capture.id == "late-full-sync"
        assert [row.date for row in view.trend] == [
            (MONDAY - timedelta(days=1)).date(),
            MONDAY.date(),
        ]
        assert view.trend[-1].captured_at == lite.now
        assert late.date() in view.missed_dates
        saved = repo.load(SELECTION, history="daily")
        assert saved.daily_standings == (snapshot,)
        assert b"recent_games" not in DAILY.dump_json(snapshot)

    asyncio.run(run())


def test_disabled_collection_does_not_activate_cutover(tmp_path: Path) -> None:
    _, repo, _, _ = services(tmp_path)
    repo.save_preferences(SELECTION, SeasonPreferences(1, TID, False), 0)
    assert not repo.claim_daily(SELECTION, MONDAY, connected=True)
    assert repo.load(SELECTION, history="daily").daily_first_date is None
