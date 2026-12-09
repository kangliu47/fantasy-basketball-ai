"""Input and output for one named, conditional live-season decision."""

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

from fantasy_ai.domain.season.move_comparison import CategoryChange
from fantasy_ai.domain.season.research import ResearchBasis

Freshness = Literal["fresh", "stale", "unknown"]
MoveRole = Literal["send", "receive", "add", "drop"]
MoveLens = Literal["overall", "stocks", "protect", "injury"]
MoveKind = Literal["trade", "add_drop", "combined"]


@dataclass(frozen=True)
class TradePlayer:
    player: str
    starts_if_kept: int
    starts_if_traded: int


@dataclass(frozen=True)
class TradeOffer:
    send: tuple[TradePlayer, ...]
    receive: tuple[TradePlayer, ...]


@dataclass(frozen=True)
class AddDrop:
    add: str
    drop: str
    added_starts: int
    dropped_starts: int


@dataclass(frozen=True)
class PlayerRater:
    source: Literal["ESPN Player Rater"] = "ESPN Player Rater"
    value: float | None = None
    window: str | None = None
    captured_at: datetime | None = None
    freshness: Freshness = "unknown"
    status: Literal["unverified"] = "unverified"


@dataclass(frozen=True)
class MovePlayer:
    player_id: str
    name: str
    role: MoveRole
    observed_team_id: str | None
    alternative_team_id: str | None
    availability: Literal["rostered", "free_agent", "waiver", "unknown"]
    positions: tuple[str, ...]
    status: str | None
    waiver_clear_at: datetime | None
    starts_if_kept: int
    starts_in_alternative: int
    actual_games: int | None
    missing_rate_stats: tuple[str, ...]
    player_rater: PlayerRater = PlayerRater()


@dataclass(frozen=True)
class TeamMove:
    team_id: str
    team_name: str
    alternative: MoveKind
    keep_starts: int
    alternative_starts: int
    categories: tuple[CategoryChange, ...]


@dataclass(frozen=True)
class MoveCoverage:
    credited_baseline: Freshness
    roster_ownership: Freshness
    waiver_pool: Freshness
    pool_complete: bool
    last_ownership_check_usable: bool
    production: Freshness
    production_complete_for_assumed_starts: bool
    recent_collection_gap: bool
    lineup_lock: str | None
    starting_slots: None = None
    lineup_feasible: None = None
    game_caps: None = None
    positional_pace: None = None


@dataclass(frozen=True)
class PairAssessment:
    verdict: Literal["review", "hold", "unavailable", "hypothetical"]
    gains: tuple[CategoryChange, ...] = ()
    costs: tuple[CategoryChange, ...] = ()


@dataclass(frozen=True)
class MoveData:
    basis: ResearchBasis
    recent_window_days: Literal[7, 15, 30]
    starts_horizon_days: Literal[7]
    players: tuple[MovePlayer, ...]
    teams: tuple[TeamMove, ...]
    coverage: MoveCoverage
    forecast_roto_points: None = None
    assessment: PairAssessment | None = None
