from dataclasses import dataclass
from datetime import date, datetime
from threading import Event
from typing import Literal, Protocol

from fantasy_ai.application.models import LeagueSelection, SessionCredentials
from fantasy_ai.application.season.daily_standings import DailyStandings
from fantasy_ai.application.season.morning_brief_models import MorningBrief
from fantasy_ai.domain.season.models import (
    SeasonCapture,
    SeasonPlayer,
    SeasonPreferences,
    SeasonWatch,
)
from fantasy_ai.domain.season.research import PlayerGameHistory

CaptureHistory = Literal["all", "daily", "latest"]


@dataclass(frozen=True)
class SavedSeason:
    captures: tuple[SeasonCapture, ...] = ()
    preferences: SeasonPreferences = SeasonPreferences()
    watches: tuple[SeasonWatch, ...] = ()
    watch_revision: int = 0
    last_attempt_at: datetime | None = None
    daily_first_date: date | None = None
    daily_standings: tuple[DailyStandings, ...] = ()


@dataclass(frozen=True)
class SeasonRates:
    version: str
    captured_at: datetime
    players: dict[str, dict[str, float | None]]


class SeasonReader(Protocol):
    def read(
        self,
        selection: LeagueSelection,
        credentials: SessionCredentials,
        cancelled: Event | None = None,
    ) -> SeasonCapture: ...


class SeasonStandingsReader(Protocol):
    def read_standings(
        self, selection: LeagueSelection, credentials: SessionCredentials
    ) -> SeasonCapture: ...


class SeasonProjectionReader(Protocol):
    def read(self, season: int) -> SeasonRates | None: ...


class SeasonRecentReader(Protocol):
    def read(
        self, season: int, players: tuple[SeasonPlayer, ...], cancelled: Event | None = None
    ) -> tuple[tuple[PlayerGameHistory, ...], datetime]: ...


class SeasonRepository(Protocol):
    def load(
        self, selection: LeagueSelection, *, history: CaptureHistory = "all"
    ) -> SavedSeason: ...
    def save_capture(self, capture: SeasonCapture) -> None: ...
    def claim_daily(
        self, selection: LeagueSelection, now: datetime, *, connected: bool
    ) -> bool: ...
    def save_daily(self, selection: LeagueSelection, daily: DailyStandings) -> None: ...
    def save_preferences(
        self, selection: LeagueSelection, prefs: SeasonPreferences, expected_revision: int
    ) -> None: ...
    def save_watch(
        self, selection: LeagueSelection, watch: SeasonWatch, expected_revision: int
    ) -> None: ...
    def record_attempt(self, selection: LeagueSelection, at: datetime, status: str) -> None: ...
    def load_morning_brief(
        self, selection: LeagueSelection, team_id: str, brief_date: date
    ) -> MorningBrief | None: ...
    def save_morning_brief(self, brief: MorningBrief) -> None: ...
