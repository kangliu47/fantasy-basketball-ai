"""Closed agent request schemas; analytics remain in application/domain code."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from fantasy_ai.application.season.agent_models import ContextRef, Scenario
from fantasy_ai.application.season.move_models import AddDrop, MoveLens, TradeOffer, TradePlayer

Code = Annotated[str, Field(min_length=1, max_length=20)]
PlayerID = Annotated[str, Field(min_length=1, max_length=150)]
Signature = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class ClosedRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ScenarioRequest(ClosedRequest):
    basis: Literal["recent", "projection"] = "recent"
    days: Literal[7, 15, 30] = 7
    strategy: Literal["balanced", "chase", "protect"] = "balanced"
    focus_categories: tuple[Code, ...] = Field(default=(), max_length=50)

    @model_validator(mode="after")
    def unique_focus(self) -> "ScenarioRequest":
        if len(set(self.focus_categories)) != len(self.focus_categories):
            raise ValueError("Choose each category at most once.")
        return self

    def domain(self) -> Scenario:
        return Scenario(self.basis, self.days, self.strategy, self.focus_categories)


class ContextRequest(ClosedRequest):
    league_id: int = Field(gt=0, strict=True)
    season: int = Field(ge=2018, le=9999, strict=True)
    team_id: PlayerID
    signature: Signature

    def domain(self) -> ContextRef:
        return ContextRef(self.league_id, self.season, self.team_id, self.signature)


class OutlookRequest(ClosedRequest):
    league_id: int | None = Field(default=None, gt=0, strict=True)
    season: int | None = Field(default=None, ge=2018, le=9999, strict=True)
    scenario: ScenarioRequest = Field(default_factory=ScenarioRequest)


class RankRequest(ClosedRequest):
    context: ContextRequest
    scenario: ScenarioRequest
    ranking: Literal["overall_fit", "category"] = "overall_fit"
    category_code: Code | None = None
    population: Literal["both", "available", "roster"] = "both"
    query: str | None = Field(default=None, min_length=1, max_length=150)
    positions: tuple[Code, ...] = Field(default=(), max_length=20)
    exclude_status_codes: tuple[Code, ...] = Field(default=(), max_length=20)
    include_unranked: bool = Field(default=False, strict=True)
    limit: int = Field(default=10, ge=1, le=25, strict=True)
    cursor: str | None = Field(default=None, min_length=1, max_length=2048)

    @model_validator(mode="after")
    def category_mode(self) -> "RankRequest":
        if (self.ranking == "category") != (self.category_code is not None):
            raise ValueError("Supply a category code only in category mode.")
        return self


Starts = Annotated[int, Field(ge=0, le=7, strict=True)]


class TradePlayerRequest(ClosedRequest):
    player: PlayerID
    starts_if_kept: Starts
    starts_if_traded: Starts

    def domain(self) -> TradePlayer:
        return TradePlayer(self.player, self.starts_if_kept, self.starts_if_traded)


class TradeOfferRequest(ClosedRequest):
    send: tuple[TradePlayerRequest, ...] = Field(min_length=1, max_length=2)
    receive: tuple[TradePlayerRequest, ...] = Field(min_length=1, max_length=2)

    @model_validator(mode="after")
    def matching_package_size(self) -> "TradeOfferRequest":
        if len(self.send) != len(self.receive):
            raise ValueError("Send and receive the same number of players.")
        return self

    def domain(self) -> TradeOffer:
        return TradeOffer(
            tuple(leg.domain() for leg in self.send),
            tuple(leg.domain() for leg in self.receive),
        )


class AddDropRequest(ClosedRequest):
    add: PlayerID
    drop: PlayerID
    added_starts: Starts
    dropped_starts: Starts

    def domain(self) -> AddDrop:
        return AddDrop(self.add, self.drop, self.added_starts, self.dropped_starts)


class MoveRequest(ClosedRequest):
    context: ContextRequest
    basis: Literal["recent", "projection"]
    days: Literal[7, 15, 30]
    trade: TradeOfferRequest | None = None
    add_drop: AddDropRequest | None = None
    lens: MoveLens | None = None
