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
        screen_waivers(capture, team, history, projected, now - timedelta(days=91), now)
        .drops[MOSS]
        .state
        == "fringe"
    )
    assert STONE not in screen.candidates


def test_season_value_and_explicit_espn_restriction_veto_a_fringe_drop() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    capture = saved.captures[0]
    team = capture.teams[0]
    positive = screen_waivers(capture, team, history, capture, None, now)
    assert positive.drops[MOSS].state == "fringe"
    assert positive.pair_blocker(capture, positive.candidates[ELLIS], MOSS) is None

    stronger_season = replace(
        capture,
        recent_games=tuple(
            replace(
                profile,
                season_totals={
                    key: amount * 4
                    for key, amount in (profile.season_totals or {}).items()
                    if key != "GP"
                }
                | {"GP": 16.0},
            )
            if profile.player_id == MOSS
            else profile
            for profile in capture.recent_games
        ),
    )
    assert (
        screen_waivers(stronger_season, team, history, capture, None, now).drops[MOSS].state
        == "protected"
    )

    missing_season = replace(
        capture,
        recent_games=tuple(
            replace(profile, season_totals=None) if profile.player_id == MOSS else profile
            for profile in capture.recent_games
        ),
    )
    assert (
        screen_waivers(missing_season, team, history, capture, None, now).drops[MOSS].state
        == "hold"
    )

    provider_restricted = replace(
        capture,
        players=tuple(
            replace(p, espn_droppable=False) if p.id == MOSS else p for p in capture.players
        ),
        waiver=replace(capture.waiver, uses_undroppable_list=True),
    )
    result = screen_waivers(provider_restricted, team, history, capture, None, now)
    assert result.drops[MOSS].state == "protected"
    assert "ESPN lists" in result.drops[MOSS].reason


def test_active_player_after_appearance_gap_stays_off_drop_list_until_role_recovers() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    capture = saved.captures[0]
    team = capture.teams[0]
    profile = next(p for p in capture.recent_games if p.player_id == MOSS)
    past = tuple(
        replace(g, played_at=now - timedelta(days=28 + i), values={**g.values, "MIN": 31.0})
        for i, g in enumerate(profile.games[8:])
    )
    resumed = tuple(
        replace(g, played_at=now - timedelta(days=2 * i, hours=3), values={**g.values, "MIN": 24.0})
        for i, g in enumerate(profile.games[:8])
    )
    changed = replace(
        capture,
        recent_games=tuple(
            replace(p, games=(*resumed, *past)) if p.player_id == MOSS else p
            for p in capture.recent_games
        ),
    )
    report = screen_waivers(changed, team, history, capture, None, now)
    assert report.drops[MOSS].state == "hold"
    assert "return to role" in report.drops[MOSS].reason
    recovered = replace(
        changed,
        recent_games=tuple(
            replace(
                p, games=(*(replace(g, values={**g.values, "MIN": 28.0}) for g in resumed), *past)
            )
            if p.player_id == MOSS
            else p
            for p in changed.recent_games
        ),
    )
    assert (
        screen_waivers(recovered, team, history, capture, None, now).drops[MOSS].state == "fringe"
    )


def test_close_assist_lead_vetoes_every_lens_even_for_an_expendable_drop() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    capture = saved.captures[0]
    team = capture.teams[0]
    screen = screen_waivers(capture, team, history, capture, None, now)
    seven, evidence = select_fit_rates(capture, "recent", 7, None)
    players = tuple(p for p in seven.players if p.team_id or p.id == ELLIS)
    add = next(p for p in players if p.id == ELLIS)
    assert add.per_game is not None
    add = replace(add, per_game={**add.per_game, "AST": 0.3})
    drop = next(p for p in players if p.id == MOSS)
    assert screen.pair_blocker(capture, add, drop.id) is None
    seven = replace(seven, players=tuple(add if p.id == ELLIS else p for p in players))
    normal = standings(seven, OWNER)
    for buffer in (1.0, 8.0):
        rows = tuple(replace(r, buffer_down=buffer) if r.category == "AST" else r for r in normal)
        result = build_decisions(
            seven,
            team,
            rows,
            evidence,
            "fixture",
            (),
            None,
            screen,
            now=now,
            ownership_usable=True,
        )
        if buffer == 1:
            assert not any(result.shortlists.values())
        else:
            assert result.shortlists["stocks"][0].drop_id == MOSS


def test_dated_assist_tradeoff_is_hold_under_every_lens() -> None:
    from fantasy_ai.application.season.decision_reports import LENSES, pair_score
    from fantasy_ai.domain.season.move_comparison import CategoryChange, threatened_leads

    changes = tuple(
        CategoryChange(code, "count", 100, 110, 110 + delta, delta, gap, cushion)
        for code, delta, gap, cushion in (
            ("STL", 1.2, 1.0, 10.0),
            ("BLK", 0.2, 0.2, 14.0),
            ("AST", -6.3, 20.0, 1.0),
        )
    )
    assert pair_score(changes, "stocks") == pytest.approx(14)
    assert threatened_leads(changes) == ("AST",)
    assert all(assess_pair(changes, lens).verdict == "hold" for lens in LENSES)
