"""The dated evidence shared by the morning brief and its delivery channels."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Literal

from fantasy_ai.domain.season.injuries import RoleSample
from fantasy_ai.domain.season.models import SeasonStanding
from fantasy_ai.domain.season.recommendations import FitCoordinate


@dataclass(frozen=True)
class CategoryMovement:
    current: SeasonStanding
    points_change: float | None
    value_change: float | None
    unit: Literal["count", "percentage_points"]


@dataclass(frozen=True)
class BriefGame:
    player_id: str
    name: str
    event_id: str
    played_at: datetime
    stats: dict[str, float | None]


@dataclass(frozen=True)
class BriefNews:
    headline: str
    published_at: datetime
    source_url: str
    attribution: str


@dataclass(frozen=True)
class PickupSignal:
    player_id: str
    name: str
    signal: Literal["became_available", "cleared_waivers", "new_reason_to_look"]
    availability: Literal["free_agent", "waiver"]
    waiver_clear_at: datetime | None
    espn_injury_status: str | None
    current_at: datetime
    previous_at: datetime | None
    next_step: Literal["review", "check_at_clearance", "watch"]
    games_in_fit_sample: int | None
    fit_score: float | None
    helpful: FitCoordinate | None
    harmful: FitCoordinate | None
    latest_slate_game: BriefGame | None
    roster_share_change_pp: float | None
    roster_share_previous_at: datetime | None
    roster_share_current_at: datetime | None
    news: BriefNews | None
    role: RoleSample | None


@dataclass(frozen=True)
class MorningBrief:
    brief_date: date
    game_date: date
    generated_at: datetime
    league_id: int
    league_name: str
    season: int
    team_id: str
    team_name: str
    observation_id: str
    standings_at: datetime
    standings_previous_at: datetime | None
    rank: float | None
    rank_change: float | None
    points: float | None
    points_change: float | None
    categories: tuple[CategoryMovement, ...]
    game_stats_at: datetime | None
    game_status: Literal["checked", "partial", "unavailable"]
    roster_players_with_game_coverage: int | None
    roster_players: int
    roster_game_lines: tuple[BriefGame, ...]
    availability_at: datetime | None
    availability_previous_at: datetime | None
    availability_status: Literal["checked", "partial", "baseline", "unavailable"]
    newly_available_count: int | None
    cleared_waivers_count: int | None
    pickups: tuple[PickupSignal, ...]
    public_research_at: datetime | None
    fit_start: date | None
    fit_end: date | None
    notes: tuple[str, ...]


@dataclass(frozen=True)
class MorningBriefResult:
    status: Literal["saved", "preview", "unavailable"]
    message: str
    brief: MorningBrief | None = None
    availability_current: bool = False
