"""Fixed-time samples of ESPN's credited roto standings, not game results."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from math import isfinite
from zoneinfo import ZoneInfo

from fantasy_ai.domain.season.models import SeasonCapture, SeasonStanding, standings

ZONE = ZoneInfo("America/New_York")
START = time(5, 45)
END = time(9)
RETRY = timedelta(minutes=15)


def window(now: datetime) -> tuple[datetime, datetime]:
    local = now.astimezone(ZONE)
    return datetime.combine(local.date(), START, ZONE), datetime.combine(local.date(), END, ZONE)


@dataclass(frozen=True)
class DailyTeamStandings:
    team_id: str
    categories: tuple[SeasonStanding, ...]
    shooting_volume: dict[str, float]


@dataclass(frozen=True)
class DailyStandings:
    date: date
    captured_at: datetime
    scoring_period: int
    teams: tuple[DailyTeamStandings, ...]


def point_total(rows: tuple[SeasonStanding, ...]) -> float | None:
    if not rows or any(row.points is None or row.reconciled is False for row in rows):
        return None
    return sum(row.points for row in rows if row.points is not None)


def matched_point_changes(
    previous: DailyStandings | None, current: DailyStandings, team_id: str | None
) -> dict[str, float] | None:
    """Attribute points only across matched verified daily observations."""
    if (
        previous is None
        or previous.scoring_period > current.scoring_period
        or {team.team_id for team in previous.teams} != {team.team_id for team in current.teams}
    ):
        return None

    def points(snapshot: DailyStandings) -> dict[str, float]:
        rows = next((team.categories for team in snapshot.teams if team.team_id == team_id), ())
        return (
            {
                row.category: row.points
                for row in rows
                if row.points is not None and isfinite(row.points) and row.reconciled is True
            }
            if rows
            and all(
                row.reconciled is True and row.points is not None and isfinite(row.points)
                for row in rows
            )
            else {}
        )

    old, new = points(previous), points(current)
    if not old or old.keys() != new.keys():
        return None
    return {code: new[code] - value for code, value in old.items()}


def verified_standings(capture: SeasonCapture) -> DailyStandings | None:
    start, end = window(capture.captured_at)
    if not start <= capture.captured_at < end or capture.scoring_period is None:
        return None
    teams = tuple(
        DailyTeamStandings(
            team.id,
            standings(capture, team.id),
            {
                key: value
                for key, value in team.values.items()
                if key in {"FGM", "FGA", "FTM", "FTA"}
            },
        )
        for team in capture.teams
    )
    if not teams or any(
        not team.categories
        or any(
            row.reconciled is not True or row.value is None or not isfinite(row.value)
            for row in team.categories
        )
        for team in teams
    ):
        return None
    return DailyStandings(start.date(), capture.captured_at, capture.scoring_period, teams)
