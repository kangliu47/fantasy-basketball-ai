"""Broad per-played-game roto value within an explicitly covered player population."""

from bisect import bisect_left, bisect_right
from datetime import date
from math import isfinite
from statistics import mean

from fantasy_ai.domain.history.models import Category
from fantasy_ai.domain.season.models import STAT_KEYS, SeasonTeam
from fantasy_ai.domain.season.research import NEW_YORK, PlayerGame, PlayerGameHistory


def broad_values(
    rates: dict[str, dict[str, float | None]],
    categories: tuple[Category, ...],
    teams: tuple[SeasonTeam, ...],
) -> dict[str, float]:
    """Average category percentiles. Shooting uses excess makes at league credited rates."""
    required = {
        key
        for category in categories
        for key in (
            (category.numerator, category.denominator)
            if category.numerator and category.denominator
            else (category.code,)
        )
    }
    if not required <= set(STAT_KEYS):
        return {}
    baselines: dict[str, float] = {}
    for category in categories:
        if category.numerator and category.denominator:
            numerators = [team.values.get(category.numerator) for team in teams]
            denominators = [team.values.get(category.denominator) for team in teams]
            if any(value is None or not isfinite(value) for value in (*numerators, *denominators)):
                return {}
            made = sum(value for value in numerators if value is not None)
            tried = sum(value for value in denominators if value is not None)
            if not 0 <= made <= tried or tried <= 0:
                return {}
            baselines[category.code] = made / tried

    profiles: dict[str, list[float]] = {}
    for player_id, line in rates.items():
        complete = {
            key: value
            for key in STAT_KEYS
            if (value := line.get(key)) is not None and isfinite(value) and value >= 0
        }
        if len(complete) != len(STAT_KEYS):
            continue
        if complete["FGM"] > complete["FGA"] or complete["FTM"] > complete["FTA"]:
            continue
        row: list[float] = []
        for category in categories:
            if category.numerator and category.denominator:
                score = (
                    complete[category.numerator]
                    - baselines[category.code] * complete[category.denominator]
                )
            else:
                score = complete[category.code]
            row.append(score if category.higher_is_better else -score)
        profiles[player_id] = row

    if not profiles or not categories:
        return {}
    populations = [sorted(row[i] for row in profiles.values()) for i in range(len(categories))]
    return {
        player_id: sum(
            (bisect_left(values, score) + bisect_right(values, score)) / (2 * len(values))
            for score, values in zip(row, populations, strict=True)
        )
        / len(categories)
        for player_id, row in profiles.items()
    }


def role_recovery_uncertain(history: PlayerGameHistory, end: date) -> bool:
    """An observed appearance gap can make current minutes a poor tenure-value baseline."""
    if not history.complete:
        return False
    games = sorted(
        (game for game in history.games if game.played_at.astimezone(NEW_YORK).date() <= end),
        key=lambda game: game.played_at,
    )

    def average_minutes(sample: list[PlayerGame]) -> float | None:
        minutes = [game.values.get("MIN") for game in sample]
        if not minutes or any(value is None or not isfinite(value) for value in minutes):
            return None
        return mean(value for value in minutes if value is not None)

    for offset in range(len(games) - 1, 1, -1):
        before, after = games[offset - 1 : offset + 1]
        previous = before.played_at.astimezone(NEW_YORK).date()
        returned = after.played_at.astimezone(NEW_YORK).date()
        if (end - returned).days > 30:
            break
        if (returned - previous).days < 14:
            continue
        baseline = average_minutes(games[max(0, offset - 5) : offset])
        recent = average_minutes(games[max(offset, len(games) - 4) :])
        return (
            len(games) - offset < 4 or baseline is None or recent is None or recent < baseline - 4
        )
    return False
