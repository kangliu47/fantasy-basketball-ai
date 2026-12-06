"""Named roto scenarios with synthetic saved evidence and the season MCP facade."""

import asyncio
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastmcp import Client
from fastmcp.exceptions import ToolError

from fantasy_ai.application.season.agent_reports import SeasonAgentReports
from fantasy_ai.application.season.move_models import (
    AddDrop,
    MoveData,
    TeamMove,
    TradeOffer,
    TradePlayer,
)
from fantasy_ai.application.season.ports import SeasonRates
from fantasy_ai.application.season.service import SeasonService
from fantasy_ai.domain.season.models import SeasonPlayer, SeasonPreferences
from fantasy_ai.domain.season.move_comparison import CategoryChange, ShootingLine
from fantasy_ai.domain.season.research import PlayerGame, PlayerGameHistory
from fantasy_ai.interfaces.http.api import create_api
from fantasy_ai.interfaces.mcp import season_server
from tests.season.test_service import SELECTION, TID, capture, services

RIVAL = "espn:12345:2027:team:2"
GUARD, WING, CENTER, PICKUP, FORWARD, RIVAL_GUARD = (
    f"espn:player:{number}" for number in range(801, 807)
)
ONE = TradeOffer((TradePlayer(GUARD, 2, 2),), (TradePlayer("synthetic wing", 2, 2),))
TWO = TradeOffer(
    (*ONE.send, TradePlayer(FORWARD, 1, 1)),
    (*ONE.receive, TradePlayer(RIVAL_GUARD, 1, 1)),
)
ADD_DROP = AddDrop(PICKUP, CENTER, 2, 2)


class FixtureRates:
    def __init__(self, at: datetime, rates: dict[str, dict[str, float | None]]):
        self.at, self.rates = at, rates

    def read(self, season: int) -> SeasonRates:
        assert season == SELECTION.season
        return SeasonRates("synthetic-moves-v1", self.at, self.rates)


def prepared(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    stale: bool = False,
    incomplete: bool = False,
    recent_failure: bool = False,
) -> SeasonService:
    service, repo, reader, _ = services(tmp_path)
    now = datetime.now(UTC)
    at = now - timedelta(days=9) if stale else now - timedelta(minutes=4)
    initial = capture()
    mine, rival, west = initial.teams
    names = (
        (GUARD, "Guard", ("PG",), TID),
        (WING, "Wing", ("SF",), RIVAL),
        (CENTER, "Center", ("C",), TID),
        (PICKUP, "Pickup", ("SF", "PG"), None),
        (FORWARD, "Forward", ("PF",), TID),
        (RIVAL_GUARD, "Rival guard", ("SG",), RIVAL),
    )
    keys = ("FGM", "FGA", "FTM", "FTA", "3PM", "PTS", "REB", "AST", "STL", "BLK")
    rates: dict[str, dict[str, float | None]] = {
        player_id: dict(zip(keys, line, strict=True))
        for (player_id, *_), line in zip(
            names,
            (
                (5, 11, 3, 4, 4, 17, 3, 6, 0.5, 0.25),
                (6, 11, 1, 1, 1, 14, 6, 2, 2, 2),
                (6, 9, 2, 5, 0, 14, 8, 1, 1, 1),
                (3, 8, 1, 2, 1, 8, 4, 5, 1.5, 1.25),
                (4, 9, 2, 3, 1, 11, 7, 2, 1, 1.5),
                (3, 8, 2, 2, 1, 9, 3, 3, 2, 0.5),
            ),
            strict=True,
        )
    }
    players = tuple(
        SeasonPlayer(
            player_id,
            f"Synthetic {name}",
            positions,
            owner,
            None,
            "rostered" if owner else "waiver",
        )
        for player_id, name, positions, owner in names
    )
    games = tuple(
        PlayerGameHistory(
            player_id,
            (
                PlayerGame(f"recent-{player_id}", at - timedelta(days=1), values),
                PlayerGame(f"prior-{player_id}", at - timedelta(days=10), values),
                PlayerGame(f"older-{player_id}", at - timedelta(days=20), values),
            ),
            complete=not (incomplete and player_id == WING),
        )
        for player_id, values in rates.items()
    )
    rival_values = {**rival.values, "3PM": 45.0, "FTM": 32.0, "FTA": 40.0}
    own_values = dict(mine.values, **{"3PM": 50.0})
    if incomplete:
        own_values.pop("FGA")
        own_values.pop("PTS")
        # Keep the actual-game evidence incomplete even though a projection exists.
        rates[CENTER] = {**rates[CENTER], "AST": None}
    repo.save_capture(
        replace(
            initial,
            captured_at=at,
            pool_captured_at=at,
            pool_complete=not stale,
            teams=(
                replace(mine, roster=(GUARD, CENTER, FORWARD), values=own_values),
                replace(rival, roster=(WING, RIVAL_GUARD), values=rival_values),
                replace(west, values={**west.values, "AST": 28}),
            ),
            players=players,
            recent_captured_at=at,
            recent_games=games,
            recent_error="Synthetic incomplete collection" if recent_failure else None,
        )
    )
    repo.save_preferences(SELECTION, SeasonPreferences(1, TID, False), 0)
    service.projections = FixtureRates(at, rates)
    service.workspace.connection = "disconnected"

    def forbidden(*args: object, **kwargs: object) -> Any:
        raise AssertionError("Saved scenarios must never read credentials or ESPN")

    monkeypatch.setattr(service.workspace.credentials, "load", forbidden)
    monkeypatch.setattr(reader, "read", forbidden)
    return service


def category(team: TeamMove, code: str) -> CategoryChange:
    return next(row for row in team.categories if row.category == code)


async def compare(
    service: SeasonService,
    trade: TradeOffer | None,
    add_drop: AddDrop | None = None,
) -> MoveData:
    reports = SeasonAgentReports(service)
    outlook = await reports.outlook()
    assert outlook.context
    result = await reports.compare_moves(outlook.context, "projection", 7, trade, add_drop)
    assert isinstance(result.data, MoveData), result.limitations
    return result.data


def test_equal_trade_returns_symmetric_counts_and_team_specific_shooting(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data = asyncio.run(compare(prepared(tmp_path, monkeypatch), ONE))
    own, other = data.teams
    assert [own.team_id, other.team_id] == [TID, RIVAL]
    assert all(len(team.categories) == 8 for team in data.teams)
    for code in ("3PM", "PTS", "REB", "AST", "STL", "BLK"):
        other_delta = category(other, code).delta
        assert other_delta is not None
        assert category(own, code).delta == -other_delta
    assert category(own, "3PM").buffer_down == 5
    assert category(own, "AST").delta == -8
    assert category(own, "STL").delta == 3
    assert category(own, "BLK").delta == 3.5
    own_fg = category(own, "FG%")
    assert own_fg.keep == pytest.approx(60 / 122)
    assert own_fg.alternative == pytest.approx(62 / 122)
    assert own_fg.delta == pytest.approx((62 / 122 - 60 / 122) * 100)
    assert own_fg.shooting and own_fg.shooting.credited == ShootingLine(50, 100)
    assert category(other, "FG%").keep == pytest.approx(52 / 122)
    assert category(other, "FG%").alternative == pytest.approx(50 / 122)
    assert category(own, "FT%").delta == pytest.approx((22 / 32 - 26 / 38) * 100)
    assert category(other, "FT%").delta == pytest.approx((38 / 48 - 34 / 42) * 100)


def test_unequal_starts_change_marginal_production_and_ratio_volume(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = prepared(tmp_path, monkeypatch)
    trade = TradeOffer((TradePlayer(GUARD, 4, 1),), (TradePlayer(WING, 3, 1),))
    own, other = asyncio.run(compare(service, trade)).teams
    assert [category(team, "PTS").delta for team in (own, other)] == [-54, -25]
    assert category(own, "FG%").alternative == pytest.approx(56 / 111)
    assert category(own, "FT%").keep == pytest.approx(32 / 46)
    assert category(own, "FT%").alternative == pytest.approx(21 / 31)
    assert category(own, "FT%").delta == pytest.approx((21 / 31 - 32 / 46) * 100)
    assert category(own, "STL").delta == 0
    assert category(own, "BLK").delta == 1


def test_two_for_two_stacked_and_standalone_waiver_use_each_start_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = prepared(tmp_path, monkeypatch)
    data = asyncio.run(compare(service, TWO, ADD_DROP))
    own, rival, combined = data.teams
    assert (own.alternative, rival.alternative, combined.alternative) == (
        "trade",
        "trade",
        "combined",
    )
    assert category(own, "AST").delta == -7
    assert category(combined, "AST").delta == 1
    assert category(combined, "3PM").delta == -4
    assert category(combined, "STL").delta == 5
    assert category(combined, "BLK").delta == 3
    assert own.keep_starts == own.alternative_starts == combined.keep_starts == 5
    assert combined.alternative_starts == 5
    assert len({player.player_id for player in data.players}) == len(data.players) == 6
    assert data.coverage.game_caps is data.coverage.positional_pace is None
    assert data.coverage.starting_slots is data.coverage.lineup_feasible is None
    assert data.forecast_roto_points is None
    waiver = asyncio.run(compare(service, None, ADD_DROP)).teams[0]
    assert waiver.alternative == "add_drop"
    assert category(waiver, "AST").delta == 8
    assert category(waiver, "FT%").delta == pytest.approx((22 / 34 - 24 / 40) * 100)


@pytest.mark.parametrize("days, games", [(7, 1), (15, 2), (30, 3)])
def test_saved_windows_leave_incomplete_actuals_and_market_unknown(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, days: Any, games: int
) -> None:
    reports = SeasonAgentReports(
        prepared(tmp_path, monkeypatch, incomplete=True, recent_failure=True)
    )

    async def run() -> None:
        outlook = await reports.outlook()
        assert outlook.context
        result = await reports.compare_moves(outlook.context, "recent", days, ONE, None)
        assert isinstance(result.data, MoveData) and result.evidence
        data = result.data
        assert result.evidence.actual_end and result.evidence.actual_start
        assert (result.evidence.actual_end - result.evidence.actual_start).days + 1 == days
        by_id = {player.player_id: player for player in data.players}
        assert by_id[GUARD].actual_games == games
        assert by_id[WING].actual_games is None
        assert "AST" in by_id[WING].missing_rate_stats
        assert category(data.teams[0], "AST").delta is None
        assert category(data.teams[0], "FG%").delta is None
        assert data.coverage.recent_collection_gap
        assert not data.coverage.production_complete_for_assumed_starts
        assert asdict(by_id[WING].player_rater) == {
            "source": "ESPN Player Rater",
            "value": None,
            "window": None,
            "captured_at": None,
            "freshness": "unknown",
            "status": "unverified",
        }

        zero_wing = replace(ONE, receive=(TradePlayer(WING, 0, 0),))
        zero = await reports.compare_moves(outlook.context, "recent", days, zero_wing, None)
        assert isinstance(zero.data, MoveData)
        assert zero.data.coverage.production_complete_for_assumed_starts
        assert category(zero.data.teams[0], "PTS").delta == -34
        assert category(zero.data.teams[0], "PTS").credited is None

        projected = await reports.compare_moves(outlook.context, "projection", days, ONE, ADD_DROP)
        assert isinstance(projected.data, MoveData)
        mine, _, combined = projected.data.teams
        assert category(mine, "AST").delta == -8
        assert category(mine, "AST").keep is None  # The unchanged drop has missing AST.
        assert category(combined, "AST").delta is None
        assert category(mine, "FG%").delta is None  # The credited FGA is missing.

    asyncio.run(run())


def test_dated_ownership_and_waiver_timing_are_flagged_and_context_is_rechecked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = prepared(tmp_path, monkeypatch, stale=True)
    reports = SeasonAgentReports(service)

    async def run() -> None:
        outlook = await reports.outlook()
        assert outlook.context
        result = await reports.compare_moves(outlook.context, "projection", 7, ONE, ADD_DROP)
        assert result.state == "partial" and isinstance(result.data, MoveData)
        assert result.data.coverage.waiver_pool == result.data.coverage.roster_ownership == "stale"
        assert result.data.coverage.production == result.data.coverage.credited_baseline == "stale"
        flags = {flag.code: flag.message for flag in result.limitations}
        assert {"DATED_OWNERSHIP", "DATED_RATES_OR_BASELINE", "PARTIAL_POOL"} <= flags.keys()
        assert "unknown" in flags["WAIVER_CONDITIONAL"]
        assert category(result.data.teams[0], "AST").delta == -8
        fit_rates = service.fit_rates

        async def changed(*args: Any) -> Any:
            capture_and_rates = await fit_rates(*args)
            service.repository.save_preferences(SELECTION, SeasonPreferences(2, RIVAL, False), 1)
            return capture_and_rates

        monkeypatch.setattr(service, "fit_rates", changed)
        invalidated = await reports.compare_moves(outlook.context, "projection", 7, ONE, None)
        assert invalidated.state == "context_changed" and invalidated.data is None

    asyncio.run(run())


def test_move_rejects_wrong_unobserved_and_overlapping_rosters(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = prepared(tmp_path, monkeypatch)
    reports = SeasonAgentReports(service)

    async def run() -> None:
        outlook = await reports.outlook()
        assert outlook.context
        for trade, add_drop, code in (
            (TradeOffer(ONE.receive, ONE.send), None, "WRONG_TRADE_OWNER"),
            (replace(ONE, receive=(TradePlayer("missing", 1, 1),)), None, "PLAYER_NOT_OBSERVED"),
            (None, replace(ADD_DROP, add=WING), "PICKUP_UNAVAILABLE"),
            (None, replace(ADD_DROP, drop=WING), "WRONG_DROP_OWNER"),
            (TWO, replace(ADD_DROP, drop=FORWARD), "DUPLICATE_PLAYER"),
            (None, None, "INVALID_ARGUMENT"),
        ):
            result = await reports.compare_moves(outlook.context, "projection", 7, trade, add_drop)
            assert result.data is None and result.limitations[0].code == code
        snap = service.repository.load(SELECTION).captures[0]
        service.repository.save_capture(
            replace(
                snap,
                id="synthetic-conflict",
                captured_at=datetime.now(UTC),
                players=tuple(
                    replace(player, team_id=TID)
                    if player.id == WING
                    else replace(player, name="Synthetic Wing")
                    if player.id == PICKUP
                    else player
                    for player in snap.players
                ),
            )
        )
        changed = await reports.outlook()
        assert changed.context
        rejected = await reports.compare_moves(changed.context, "projection", 7, ONE, None)
        assert rejected.data is None and rejected.limitations[0].code == "AMBIGUOUS_PLAYER"
        by_id = replace(ONE, receive=(TradePlayer(WING, 2, 2),))
        rejected = await reports.compare_moves(changed.context, "projection", 7, by_id, None)
        assert rejected.data is None and rejected.limitations[0].code == "OWNERSHIP_UNVERIFIED"

    asyncio.run(run())


def test_mcp_moves_go_through_the_saved_http_facade(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = prepared(tmp_path, monkeypatch)
    http_app = create_api(service.workspace, season_service=service)
    real_client = httpx.AsyncClient

    def transport(**kwargs: Any) -> httpx.AsyncClient:
        assert kwargs["base_url"] == "http://127.0.0.1:8765"
        assert kwargs["follow_redirects"] is False and kwargs["trust_env"] is False
        return real_client(**kwargs, transport=httpx.ASGITransport(app=http_app))

    monkeypatch.setattr(httpx, "AsyncClient", transport)

    async def run() -> None:
        async with Client(season_server.create_season_mcp()) as client:
            tools = {tool.name: tool for tool in await client.list_tools()}
            tool = tools["compare_in_season_moves"]
            assert tool.annotations and tool.annotations.readOnlyHint
            outlook = await client.call_tool("get_in_season_outlook")
            assert outlook.structured_content
            args = {
                "context": outlook.structured_content["context"],
                "basis": "recent",
                "days": 15,
                "trade": {
                    "send": [asdict(leg) for leg in TWO.send],
                    "receive": [asdict(leg) for leg in TWO.receive],
                },
                "add_drop": asdict(ADD_DROP),
            }
            result = await client.call_tool(tool.name, args)
            assert result.structured_content
            parsed = season_server.RESULT.validate_python(result.structured_content)
            assert isinstance(parsed.data, MoveData)
            assert category(parsed.data.teams[-1], "AST").delta == 1
            assert len(season_server.RESULT.dump_json(parsed)) < 12000
            invalid = {**args, "add_drop": {**asdict(ADD_DROP), "added_starts": True}}
            with pytest.raises(ToolError):
                await client.call_tool(tool.name, invalid)

    asyncio.run(run())
