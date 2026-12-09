"""Conditional production from explicit starts on two branches of a roster decision."""

from dataclasses import dataclass
from math import isfinite
from typing import Literal

from fantasy_ai.domain.season.models import (
    STAT_KEYS,
    SeasonCapture,
    SeasonPlayer,
    SeasonStanding,
    SeasonTeam,
    contribution,
    standings,
)

SHOOTING_KEYS = {"FG%": ("FGM", "FGA"), "FT%": ("FTM", "FTA")}
COUNT_CATEGORIES = frozenset({"PTS", "REB", "AST", "STL", "BLK", "3PM"})


@dataclass(frozen=True)
class ShootingLine:
    makes: float | None
    attempts: float | None

    def rate_with(self, starts: "ShootingLine") -> float | None:
        if (
            self.makes is None
            or self.attempts is None
            or starts.makes is None
            or starts.attempts is None
        ):
            return None
        makes = self.makes + starts.makes
        attempts = self.attempts + starts.attempts
        return makes / attempts if attempts > 0 and isfinite(attempts) and isfinite(makes) else None


@dataclass(frozen=True)
class ShootingVolume:
    credited: ShootingLine
    keep_addition: ShootingLine
    alternative_addition: ShootingLine


@dataclass(frozen=True)
class CategoryChange:
    category: str
    delta_unit: Literal["count", "percentage_points"]
    credited: float | None
    keep: float | None
    alternative: float | None
    delta: float | None
    gap_up: float | None
    buffer_down: float | None
    shooting: ShootingVolume | None = None


@dataclass(frozen=True)
class Start:
    player: SeasonPlayer
    count: int


def _sum_or_unknown(values: list[float | None]) -> float | None:
    if any(value is None for value in values):
        return None
    total = sum(value for value in values if value is not None)
    return total if isfinite(total) else None


def _valid_amount(value: float | None) -> float | None:
    return value if value is not None and isfinite(value) and value >= 0 else None


def _shooting_line(values: dict[str, float | None], keys: tuple[str, str]) -> ShootingLine:
    makes, attempts = (_valid_amount(values.get(key)) for key in keys)
    if makes is not None and attempts is not None and makes > attempts:
        return ShootingLine(None, None)
    return ShootingLine(makes, attempts)


def start_totals(starts: tuple[Start, ...]) -> dict[str, float | None]:
    rows = []
    for start in starts:
        if start.count == 0:
            continue
        row = contribution(start.player.per_game, start.count)
        for keys in SHOOTING_KEYS.values():
            line = _shooting_line(row, keys)
            row[keys[0]], row[keys[1]] = line.makes, line.attempts
        rows.append(row)
    return {key: _sum_or_unknown([row[key] for row in rows]) for key in STAT_KEYS}


def _difference(alternative: float | None, keep: float | None) -> float | None:
    return alternative - keep if alternative is not None and keep is not None else None


def threatened_leads(rows: tuple[CategoryChange, ...]) -> tuple[str, ...]:
    """Identify modeled losses that reach the next team's saved category value."""
    return tuple(
        row.category
        for row in rows
        if row.delta is not None
        and row.buffer_down is not None
        and row.delta < -1e-9
        and -row.delta + 1e-9 >= row.buffer_down
    )


def category_changes(
    capture: SeasonCapture,
    team: SeasonTeam,
    keep: tuple[Start, ...],
    alternative: tuple[Start, ...],
    unchanged: tuple[Start, ...] = (),
    *,
    saved_standings: tuple[SeasonStanding, ...] | None = None,
) -> tuple[CategoryChange, ...]:
    """Keep credited totals in both branches. Count deltas can survive missing baselines."""
    baseline: dict[str, float | None] = dict(team.values)
    keep_totals, alternative_totals = start_totals(keep), start_totals(alternative)
    unchanged_totals = start_totals(unchanged)
    result = []
    for standing in saved_standings if saved_standings is not None else standings(capture, team.id):
        code = standing.category
        keys = SHOOTING_KEYS.get(code)
        scale = 100 if keys else 1
        gap = standing.gap_up if standing.reconciled is not False else None
        buffer = standing.buffer_down if standing.reconciled is not False else None
        if keys:
            keep_line, alternative_line = (
                _shooting_line(
                    {key: _sum_or_unknown([totals[key], unchanged_totals[key]]) for key in keys},
                    keys,
                )
                for totals in (keep_totals, alternative_totals)
            )
            volume = ShootingVolume(_shooting_line(baseline, keys), keep_line, alternative_line)
            credited = volume.credited.rate_with(ShootingLine(0, 0))
            kept = volume.credited.rate_with(volume.keep_addition)
            changed = volume.credited.rate_with(volume.alternative_addition)
            delta = _difference(changed, kept)
        else:
            volume = None
            credited = _valid_amount(baseline.get(code))
            kept = _sum_or_unknown([credited, unchanged_totals[code], keep_totals[code]])
            changed = _sum_or_unknown([credited, unchanged_totals[code], alternative_totals[code]])
            delta = _difference(alternative_totals[code], keep_totals[code])
        result.append(
            CategoryChange(
                code,
                "percentage_points" if keys else "count",
                credited,
                kept,
                changed,
                delta * scale if delta is not None else None,
                gap * scale if gap is not None else None,
                buffer * scale if buffer is not None else None,
                volume,
            )
        )
    return tuple(result)
