"""Curated saved-read reports behind the existing local request protections."""

from fastapi import APIRouter, Query, Request
from pydantic import ValidationError

from fantasy_ai.application.season.agent_models import AgentResult, failure
from fantasy_ai.application.season.agent_reports import SeasonAgentReports
from fantasy_ai.application.season.decision_reports import DecisionResult
from fantasy_ai.application.season.morning_brief_models import MorningBriefResult
from fantasy_ai.application.season.service import SeasonService
from fantasy_ai.interfaces.season_agent_schemas import (
    ContextRequest,
    MoveRequest,
    OutlookRequest,
    RankRequest,
)


def create_season_agent_router(service: SeasonService) -> APIRouter:
    router = APIRouter(prefix="/api/season/agent", tags=["Saved season agent reports"])
    reports = SeasonAgentReports(service)

    def valid_query(request: Request) -> bool:
        return (
            all(key == "request" for key in request.query_params)
            and len(request.query_params.multi_items()) <= 1
        )

    @router.get("/morning-brief", response_model=MorningBriefResult)
    async def morning_brief(raw: Request) -> MorningBriefResult:
        if raw.query_params:
            return MorningBriefResult("unavailable", "The morning brief takes no arguments.")
        if service.morning_briefs is None:
            return MorningBriefResult("unavailable", "The morning brief service is unavailable.")
        return await service.morning_briefs.read()

    @router.get("/outlook", response_model=AgentResult)
    async def outlook(
        raw: Request, request: str = Query(default="{}", max_length=12000)
    ) -> AgentResult:
        try:
            data = OutlookRequest.model_validate_json(request)
            if not valid_query(raw):
                return failure("INVALID_ARGUMENT", "Unknown or repeated request arguments.")
        except ValidationError:
            return failure("INVALID_ARGUMENT", "Check the live scope and scenario arguments.")
        return await reports.outlook(data.scenario.domain(), data.league_id, data.season)

    @router.get("/rankings", response_model=AgentResult)
    async def rankings(raw: Request, request: str = Query(max_length=12000)) -> AgentResult:
        try:
            data = RankRequest.model_validate_json(request)
            if not valid_query(raw):
                return failure("INVALID_ARGUMENT", "Unknown or repeated request arguments.")
        except ValidationError:
            return failure("INVALID_ARGUMENT", "Check the context, scenario and ranking arguments.")
        return await reports.rank(
            data.context.domain(),
            data.scenario.domain(),
            data.ranking,
            data.category_code,
            data.population,
            data.query,
            data.positions,
            data.exclude_status_codes,
            data.include_unranked,
            data.limit,
            data.cursor,
        )

    @router.get("/decisions", response_model=DecisionResult)
    async def decisions(raw: Request, request: str = Query(max_length=12000)) -> DecisionResult:
        if not valid_query(raw):
            return DecisionResult("unavailable", "Unknown or repeated request arguments.")
        try:
            context = ContextRequest.model_validate_json(request).domain()
        except ValidationError:
            return DecisionResult("unavailable", "Choose a valid saved team and observation.")
        return await reports.decisions(context)

    @router.get("/moves", response_model=AgentResult)
    async def moves(raw: Request, request: str = Query(max_length=12000)) -> AgentResult:
        if not valid_query(raw):
            return failure("INVALID_ARGUMENT", "Unknown or repeated request arguments.")
        try:
            data = MoveRequest.model_validate_json(request)
        except ValidationError:
            return failure("INVALID_ARGUMENT", "Check the context, rate source and named starts.")
        return await reports.compare_moves(
            data.context.domain(),
            data.basis,
            data.days,
            data.trade.domain() if data.trade else None,
            data.add_drop.domain() if data.add_drop else None,
            data.lens,
        )

    return router
