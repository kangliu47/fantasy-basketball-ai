"""Screen waiver research before the seven-day category-fit score can choose a drop."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from math import isfinite
from statistics import median
from typing import Literal

from fantasy_ai.application.season.decision_news import CURRENT
from fantasy_ai.application.season.injury_ports import InjuryHistory
from fantasy_ai.domain.season.fit_evidence import select_fit_rates
from fantasy_ai.domain.season.injuries import InjurySnapshot
from fantasy_ai.domain.season.models import STAT_KEYS, SeasonCapture, SeasonPlayer, SeasonTeam
from fantasy_ai.domain.season.research import NEW_YORK
from fantasy_ai.domain.season.roster_value import broad_values, role_recovery_uncertain

WAIVER_POLICY_VERSION = "waiver-drop-2026-12-08-v2"
CORE_DEMAND = 70.0
FRINGE_DEMAND = 35.0
CORE_MINUTES = 30.0
REPLACEMENT_DEPTH = 2
# Difference in the average category-percentile index. Used only to measure depth.
SIMILAR_VALUE = 0.05
PAID_OR_UNKNOWN = "Paid or unverified claims require a separate FAAB decision."
MISSING_RATES = "Verified season, 15-day or 30-day production and role evidence is incomplete."


@dataclass(frozen=True)
class DropReview:
    state: Literal["protected", "hold", "fringe"]
    reason: str
    roster_percent: float | None = None


@dataclass(frozen=True)
class WaiverScreen:
    drops: dict[str, DropReview]
    candidates: dict[str, SeasonPlayer]
    value_windows: tuple[dict[str, float], ...]
    projections: dict[str, float]
    positions_to_keep: dict[str, set[str]]
    now: datetime

    def pair_blocker(self, capture: SeasonCapture, add: SeasonPlayer, drop_id: str) -> str | None:
        drop = self.drops.get(drop_id)
        if not drop or drop.state != "fringe":
            return drop.reason if drop else "The chosen drop has no verified roster-value review."
        cost = claim_blocker(capture, add, self.now)
        if cost:
            return cost
        if add.id not in self.candidates:
            return "The pickup's ownership, status, or longer-window evidence is incomplete."
        if not self.positions_to_keep[drop_id].issubset(add.positions):
            return "The swap would remove the last confirmed active coverage of a position."
        if any(window[add.id] + 1e-9 < window[drop_id] for window in self.value_windows):
            return "The pickup trails Keep in one of the covered production windows."
        projected_drop = self.projections.get(drop_id)
        projected_add = self.projections.get(add.id)
        if projected_drop is not None and (projected_add is None or projected_add < projected_drop):
            return "Current reviewed projections do not support the pickup over Keep."
        return None


def _fresh(at: datetime | None, now: datetime, maximum: timedelta) -> bool:
    return at is not None and timedelta(0) <= now - at <= maximum


def _checked(snapshot: InjurySnapshot | None, key: str, now: datetime) -> bool:
    return bool(
        snapshot
        and _fresh(snapshot.captured_at, now, timedelta(hours=24))
        and any(
            item.key == key
            and not item.error
            and _fresh(item.succeeded_at, now, timedelta(hours=24))
            for item in snapshot.checks
        )
    )


def roster_owners(capture: SeasonCapture) -> dict[str, list[str]]:
    owners: dict[str, list[str]] = {}
    for team in capture.teams:
        for player_id in team.roster:
            owners.setdefault(player_id, []).append(team.id)
    return owners


def observed_available(player: SeasonPlayer, owners: dict[str, list[str]]) -> bool:
    return (
        player.team_id is None
        and player.id not in owners
        and player.availability in {"free_agent", "waiver"}
    )


def claim_blocker(capture: SeasonCapture, player: SeasonPlayer, now: datetime) -> str | None:
    if player.availability != "waiver":
        return None
    rules = capture.waiver
    if rules.faab is not False and not (rules.faab is True and rules.minimum_bid == 0):
        return PAID_OR_UNKNOWN
    clear = player.waiver_clear_at
    if clear is None or not now <= clear <= now + timedelta(days=7):
        return "Waiver processing is unverified within the screening window."
    return None


def screen_waivers(
    capture: SeasonCapture,
    team: SeasonTeam,
    history: InjuryHistory,
    projected_capture: SeasonCapture,
    projection_at: datetime | None,
    now: datetime,
) -> WaiverScreen:
    owners = roster_owners(capture)
    players = {
        p.id: p
        for p in capture.players
        if observed_available(p, owners)
        or (p.team_id and owners.get(p.id) == [p.team_id] and p.availability == "rostered")
    }
    owned = {pid for pid, player in players.items() if player.team_id}
    roster = {pid: player for pid, player in players.items() if player.team_id == team.id}
    snapshot = history.latest
    market = (
        {p.id: p for p in snapshot.players}
        if snapshot and _checked(snapshot, "market", now)
        else {}
    )
    injury_checked = _checked(snapshot, "injuries", now)
    current_injuries = (
        {
            i.player_id
            for i in snapshot.injuries
            if i.player_id in players
            and i.player_name.casefold() == players[i.player_id].name.casefold()
            and i.status.casefold() not in CURRENT
            and (i.published_at is None or i.published_at <= now)
        }
        if snapshot and injury_checked
        else set()
    )
    active = {
        p.id
        for p in players.values()
        if injury_checked
        and (p.status or "").casefold() in CURRENT
        and p.id not in current_injuries
    }
    recent_sources = [select_fit_rates(capture, "recent", days, None)[1] for days in (15, 30)]
    long_rates = []
    for source, at_least in zip(recent_sources, (4, 8), strict=True):
        qualified = {
            p.player_id: (p.actual_per_game, p.minutes)
            for p in source.players
            if p.player_id in players
            and (p.games or 0) >= at_least
            and p.actual_per_game is not None
            and p.minutes is not None
            and isfinite(p.minutes)
            and not capture.recent_error
            and _fresh(source.source_captured_at, now, timedelta(hours=48))
        }
        value = broad_values(
            {pid: stats for pid, (stats, _) in qualified.items()}, capture.categories, capture.teams
        )
        long_rates.append((value, {pid: minutes for pid, (_, minutes) in qualified.items()}))
    short, long = long_rates
    actuals_at = capture.recent_captured_at
    season_rates: dict[str, dict[str, float | None]] = {}
    if actuals_at and not capture.recent_error and _fresh(actuals_at, now, timedelta(hours=48)):
        for player in capture.recent_games:
            totals = player.season_totals or {}
            games = totals.get("GP", 0)
            if (
                player.player_id in players
                and isfinite(games)
                and games >= 8
                and games == int(games)
            ):
                season_rates[player.player_id] = {
                    k: totals[k] / games for k in STAT_KEYS if k in totals
                }
    season_value = broad_values(season_rates, capture.categories, capture.teams)
    scores = (short[0], long[0], season_value)
    actual_end = actuals_at.astimezone(NEW_YORK).date() if actuals_at else None
    recovery = {
        player.player_id
        for player in capture.recent_games
        if player.player_id in owned and actual_end and role_recovery_uncertain(player, actual_end)
    }

    projection = {}
    projected_minutes = {}
    # Reviewed preseason evidence can still preserve value. Only fresh projections
    # participate in the pickup-vs-Keep comparison.
    if _fresh(projection_at, now, timedelta(days=90)):
        projected = {
            p.id: p.per_game
            for p in projected_capture.players
            if p.id in players and p.per_game is not None
        }
        projection = broad_values(projected, capture.categories, capture.teams)
        projected_minutes = {pid: stats.get("MIN") for pid, stats in projected.items()}

    def core_value(value: dict[str, float]) -> float | None:
        occupied = [score for pid, score in value.items() if pid in owned]
        return median(occupied) if len(occupied) >= max(2, (len(owned) + 1) // 2) else None

    short_median, long_median, season_median = (core_value(value) for value in scores)
    projection_median = core_value(projection)
    candidates = {
        pid: p
        for pid, p in players.items()
        if observed_available(p, owners)
        and pid in active
        and p.positions
        and all(pid in values for values in scores)
    }
    comparable_pool = tuple(
        p for p in candidates.values() if claim_blocker(capture, p, now) is None
    )
    drops = {}
    positions_to_keep = {}
    for pid in team.roster:
        p = roster.get(pid)
        if p is None:
            drops[pid] = DropReview("hold", "Saved roster ownership is inconsistent.")
            continue
        row = market.get(pid)
        share = (
            row.roster_percent
            if (
                row
                and row.name.casefold() == p.name.casefold()
                and _fresh(row.market_updated_at, now, timedelta(hours=12))
                and row.roster_percent is not None
                and 0 <= row.roster_percent <= 100
            )
            else None
        )
        minutes15 = short[1].get(pid)
        minutes30 = long[1].get(pid)
        forecast_minutes = projected_minutes.get(pid)
        forecast_value = projection.get(pid)
        if p.espn_droppable is False and capture.waiver.uses_undroppable_list is not False:
            review = DropReview("protected", "ESPN lists this player as undroppable.", share)
        elif share is not None and share >= CORE_DEMAND:
            review = DropReview(
                "protected", "High ESPN-wide roster demand. Preserve trade value.", share
            )
        elif pid in recovery:
            review = DropReview(
                "hold",
                "Recent minutes after an appearance gap leave the return to role uncertain.",
                share,
            )
        elif (
            forecast_value is not None
            and projection_median is not None
            and forecast_value > projection_median
        ) or (
            forecast_minutes is not None
            and isfinite(forecast_minutes)
            and forecast_minutes >= CORE_MINUTES
        ):
            review = DropReview("protected", "Saved season projection supports holding.", share)
        elif (
            (
                minutes15 is not None
                and minutes30 is not None
                and min(minutes15, minutes30) >= CORE_MINUTES
            )
            or (season_median is not None and season_value.get(pid, -1) > season_median)
            or (
                short_median is not None
                and long_median is not None
                and scores[0].get(pid, -1) > short_median
                and scores[1].get(pid, -1) > long_median
            )
        ):
            review = DropReview(
                "protected", "Sustained production or role favors keeping this player.", share
            )
        elif pid not in active:
            review = DropReview(
                "hold", "Review availability, return outlook and IR capacity manually.", share
            )
        elif share is None or share > FRINGE_DEMAND:
            review = DropReview("hold", "ESPN roster demand does not support a fringe drop.", share)
        elif (
            short_median is None
            or long_median is None
            or season_median is None
            or any(pid not in values for values in scores)
        ):
            review = DropReview("hold", MISSING_RATES, share)
        else:
            comparable = [
                other
                for other in comparable_pool
                if all(values[other.id] + SIMILAR_VALUE >= values[pid] for values in scores)
            ]
            depth = p.positions and all(
                sum(position in other.positions for other in comparable) >= REPLACEMENT_DEPTH
                for position in p.positions
            )
            if depth:
                review = DropReview(
                    "fringe", "Low ESPN demand and comparable observed replacements.", share
                )
            else:
                review = DropReview(
                    "hold",
                    "Comparable replacement depth is unverified at eligible positions.",
                    share,
                )
        drops[pid] = review
        if review.state == "fringe":
            other_positions = {
                position
                for other in roster.values()
                if other.id != pid and other.id in active
                for position in other.positions
            }
            positions_to_keep[pid] = set(p.positions) - other_positions

    fresh_projection = projection if _fresh(projection_at, now, timedelta(days=7)) else {}
    return WaiverScreen(drops, candidates, scores, fresh_projection, positions_to_keep, now)
