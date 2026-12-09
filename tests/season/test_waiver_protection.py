"""Protect tenure value before maximizing a short-term category score."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from fantasy_ai.application.season.decision_reports import assess_pair, build_decisions
from fantasy_ai.application.season.waiver_protection import PAID_OR_UNKNOWN, screen_waivers
from fantasy_ai.domain.season.fit_evidence import select_fit_rates
from fantasy_ai.domain.season.models import STAT_KEYS, standings
from fantasy_ai.domain.season.move_comparison import Start, category_changes
from tests.season.decision_fixture import ELLIS, LANE, MOSS, NAZ, OWNER, STONE, fixture

LOW_PRODUCTION: dict[str, float | None] = {key: 0.0 for key in STAT_KEYS}
LOW_PRODUCTION["MIN"] = 9.0


@pytest.mark.parametrize("status", ["ACTIVE", "OUT"])
def test_core_player_is_protected_through_slump_or_severe_injury(status: str) -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    raw = saved.captures[0]
    capture = replace(
        raw,
        players=tuple(replace(p, status=status) if p.id == NAZ else p for p in raw.players),
        recent_games=tuple(
            replace(
                row,
                games=tuple(
                    replace(game, values=LOW_PRODUCTION.copy())
                    if now - game.played_at < timedelta(days=7)
                    else game
                    for game in row.games
                ),
            )
            if row.player_id == NAZ
            else row
            for row in raw.recent_games
        ),
    )
    team = next(t for t in capture.teams if t.id == OWNER)
    screen = screen_waivers(capture, team, history, capture, None, now)
    assert screen.drops[NAZ].state == "protected"
    assert screen.drops[NAZ].roster_percent == 97
    seven, evidence = select_fit_rates(capture, "recent", 7, None)
    add = next(p for p in seven.players if p.id == ELLIS)
    drop = next(p for p in seven.players if p.id == NAZ)
    rows = category_changes(seven, team, (Start(drop, 3),), (Start(add, 3),))
    assert assess_pair(rows, "overall").verdict == "review"
    result = build_decisions(
        seven,
        team,
        standings(seven, OWNER),
        evidence,
        "fixture",
        (),
        None,
        screen,
        now=now,
        ownership_usable=True,
    )
    assert any(result.shortlists.values())
    for swaps in result.shortlists.values():
        assert all(screen.drops[swap.drop_id].state == "fringe" for swap in swaps)


def test_missing_market_and_injury_uncertainty_withhold_drops() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    capture = saved.captures[0]
    snapshot = history.latest
    assert snapshot is not None
    history = replace(
        history,
        latest=replace(
            snapshot,
            players=tuple(
                replace(p, market_updated_at=now - timedelta(days=2)) if p.id == MOSS else p
                for p in snapshot.players
            ),
        ),
    )
    team = capture.teams[0]
    screen = screen_waivers(capture, team, history, capture, None, now)
    assert screen.drops[MOSS].state == "hold"
    assert screen.drops[MOSS].roster_percent is None
    assert screen.drops[LANE].state == "hold"
    assert "IR capacity" in screen.drops[LANE].reason
    seven, evidence = select_fit_rates(capture, "recent", 7, None)
    result = build_decisions(
        seven,
        team,
        standings(seven, OWNER),
        evidence,
        "fixture",
        (),
        None,
        screen,
        now=now,
        ownership_usable=True,
    )
    assert result.shortlists == {}
    assert result.message.startswith("Hold.")


def test_recent_fit_cannot_replace_longer_value_or_scarce_positions() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    raw = saved.captures[0]
    team = raw.teams[0]
    capture = replace(
        raw,
        recent_games=tuple(
            replace(
                row,
                games=tuple(
                    replace(game, values=LOW_PRODUCTION.copy())
                    if now - game.played_at >= timedelta(days=7)
                    else game
                    for game in row.games
                ),
            )
            if row.player_id == ELLIS
            else row
            for row in raw.recent_games
        ),
    )
    screen = screen_waivers(capture, team, history, capture, None, now)
    add = next(p for p in capture.players if p.id == ELLIS)
    assert screen.drops[MOSS].state == "fringe"
    assert "trails Keep" in (screen.pair_blocker(capture, add, MOSS) or "")
    capture = replace(
        capture,
        players=tuple(
            replace(p, positions=("PG",)) if p.id != MOSS and p.availability == "rostered" else p
            for p in capture.players
        ),
    )
    screen = screen_waivers(capture, team, history, capture, None, now)
    assert "position" in (screen.pair_blocker(capture, add, MOSS) or "")


@pytest.mark.parametrize(("faab", "minimum"), [(True, 1.0), (True, None), (None, 0.0)])
def test_paid_and_unknown_waivers_stay_hypothetical(
    faab: bool | None, minimum: float | None
) -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    raw = saved.captures[0]
    capture = replace(raw, waiver=replace(raw.waiver, faab=faab, minimum_bid=minimum))
    team = capture.teams[0]
    screen = screen_waivers(capture, team, history, capture, None, now)
    add = next(p for p in capture.players if p.id == ELLIS)
    assert screen.pair_blocker(capture, add, MOSS) == PAID_OR_UNKNOWN
    seven, evidence = select_fit_rates(capture, "recent", 7, None)
    result = build_decisions(
        seven,
        team,
        standings(seven, OWNER),
        evidence,
        "fixture",
        (),
        None,
        screen,
        now=now,
        ownership_usable=True,
    )
    assert all(pair.add_id != ELLIS for swaps in result.shortlists.values() for pair in swaps)


def test_conflicting_pickup_ownership_and_current_projection_are_vetoes() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    capture = saved.captures[0]
    team, other, *rest = capture.teams
    add = next(p for p in capture.players if p.id == ELLIS)
    disputed = replace(capture, teams=(team, replace(other, roster=(*other.roster, ELLIS)), *rest))
    screen = screen_waivers(disputed, team, history, disputed, None, now)
    assert ELLIS not in screen.candidates
    assert screen.pair_blocker(disputed, add, MOSS) is not None

    projected = replace(
        capture,
        players=tuple(
            replace(p, per_game={"MIN": 34.0}) if p.id == MOSS else p for p in capture.players
        ),
    )
    assert (
        screen_waivers(capture, team, history, projected, now, now).drops[MOSS].state == "protected"
    )
    assert (
        screen_waivers(capture, team, history, projected, now - timedelta(days=30), now)
        .drops[MOSS]
        .state
        == "fringe"
    )
    assert STONE not in screen.candidates
