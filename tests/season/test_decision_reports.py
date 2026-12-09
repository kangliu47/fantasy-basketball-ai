"""Run the Today and named-comparison routes against the same saved observations."""

import asyncio
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import httpx
import pytest

from fantasy_ai.application.season.daily_standings import matched_point_changes
from fantasy_ai.application.season.decision_news import decision_news
from fantasy_ai.interfaces.http.api import create_api
from tests.season.decision_fixture import (
    ELLIS,
    LANE,
    MOSS,
    NAZ,
    OG,
    OWNER,
    STONE,
    WELLS,
    Mode,
    fixture,
)
from tests.season.decision_preview import preview_service


def test_daily_attribution_requires_matched_cohort_and_verified_rows() -> None:
    saved, _ = fixture(datetime.now(UTC))
    previous, current = saved.daily_standings
    assert (current.date - previous.date).days == 2
    changes = matched_point_changes(previous, current, OWNER)
    assert changes is not None
    assert {code: delta for code, delta in changes.items() if delta} == {
        "STL": 2,
        "BLK": 1,
        "AST": 1,
    }
    assert matched_point_changes(None, current, OWNER) is None
    assert (
        matched_point_changes(replace(previous, teams=previous.teams[:-1]), current, OWNER) is None
    )
    assert matched_point_changes(replace(previous, scoring_period=100), current, OWNER) is None
    other = replace(current.teams[0], categories=current.teams[0].categories[:-1])
    assert (
        matched_point_changes(previous, replace(current, teams=(other, *current.teams[1:])), OWNER)
        is None
    )


def test_news_checks_exact_ownership_source_and_publication_age() -> None:
    now = datetime.now(UTC)
    saved, history = fixture(now)
    capture = saved.captures[0]
    team = capture.teams[0]
    entries, checked = decision_news(capture, team, history, now)
    assert checked is not None
    assert [(entry.player_id, entry.kind) for entry in entries] == [
        (LANE, "availability"),
        (WELLS, "opening"),
    ]
    assert "no lineup slot" in entries[0].implication
    assert entries[1].minutes_change == 12
    assert decision_news(capture, team, history, now + timedelta(days=2)) == ((), None)
    absent = replace(team, roster=tuple(p for p in team.roster if p != LANE))
    assert all(entry.player_id != LANE for entry in decision_news(capture, absent, history, now)[0])


def test_ranked_pairs_reuse_named_deltas_and_show_a_real_hold_boundary() -> None:
    async def run() -> None:
        service = preview_service(datetime.now(UTC), "current")
        app = create_api(service.workspace, season_service=service)
        async with httpx.AsyncClient(
            transport=httpx.ASGITransport(app=app), base_url="http://testserver"
        ) as client:
            view = (await client.get("/api/season")).json()
            context = {
                "league_id": view["league_id"],
                "season": view["season"],
                "team_id": OWNER,
                "signature": view["signature"],
            }
            result = (
                await client.get(
                    "/api/season/agent/decisions", params={"request": json.dumps(context)}
                )
            ).json()
            rows = result["shortlists"]
            assert result["state"] in {"ready", "partial"}
            assert 0 < len(rows["overall"]) <= 10
            assert len({option["add_id"] for option in rows["overall"]}) == len(rows["overall"])
            assert all(pair["drop_id"] == MOSS for options in rows.values() for pair in options)
            assert result["drop_reviews"][NAZ]["state"] == "protected"
            assert result["drop_reviews"][LANE]["state"] == "hold"
            swap = rows["stocks"][0]
            assert (swap["add_id"], swap["drop_id"]) == (ELLIS, MOSS)
            assert rows["injury"][0]["add_id"] == WELLS

            async def compare(drop: str, starts: int) -> dict[str, Any]:
                request = {
                    "context": context,
                    "basis": "recent",
                    "days": 7,
                    "lens": "stocks",
                    "add_drop": {
                        "add": ELLIS,
                        "drop": drop,
                        "added_starts": starts,
                        "dropped_starts": 3,
                    },
                }
                response = (
                    await client.get(
                        "/api/season/agent/moves", params={"request": json.dumps(request)}
                    )
                ).json()["data"]
                return cast(dict[str, Any], response)

            first = await compare(MOSS, 3)
            assert first["assessment"] == swap["assessment"]
            initial = {row["category"]: row for row in first["teams"][0]["categories"]}
            assert initial["BLK"]["delta"] == pytest.approx(4.2)
            alternative = await compare(STONE, 3)
            assert alternative["assessment"]["verdict"] == "hypothetical"
            changes = {row["category"]: row for row in alternative["teams"][0]["categories"]}
            assert changes["BLK"]["delta"] == pytest.approx(-2.1)
            assert changes["FG%"]["delta"] == pytest.approx(
                ((810 + 12) / (1680 + 25.5) - (810 + 14.1) / (1680 + 24)) * 100
            )
            assert isinstance(swap["hold_at_starts"], int)
            assert (await compare(MOSS, swap["hold_at_starts"]))["assessment"]["verdict"] == "hold"
            assert (await compare(MOSS, 0))["assessment"]["verdict"] == "hold"

            request = {
                "context": context,
                "basis": "recent",
                "days": 7,
                "trade": {
                    "send": [{"player": NAZ, "starts_if_kept": 3, "starts_if_traded": 3}],
                    "receive": [{"player": OG, "starts_if_kept": 3, "starts_if_traded": 3}],
                },
            }
            trial = (
                await client.get("/api/season/agent/moves", params={"request": json.dumps(request)})
            ).json()["data"]
            assert trial["assessment"] is None
            hometown, opponent = trial["teams"]
            assert hometown["team_id"] == OWNER
            assert opponent["team_id"] != OWNER
            assert len(hometown["categories"]) == len(opponent["categories"]) == 8

    asyncio.run(run())


@pytest.mark.parametrize(("mode", "state"), [("partial", "partial"), ("stale", "stale")])
def test_ranking_scope_is_reduced_for_incomplete_evidence(mode: Mode, state: str) -> None:
    from fantasy_ai.application.season.agent_models import ContextRef
    from fantasy_ai.application.season.agent_reports import SeasonAgentReports
    from tests.season.decision_fixture import SELECTION

    async def run() -> None:
        service = preview_service(datetime.now(UTC), mode)
        view = await service.view(SELECTION)
        report = await SeasonAgentReports(service).decisions(
            ContextRef(SELECTION.league_id, SELECTION.season, OWNER, view.signature)
        )
        assert report.state == state
        if mode == "stale":
            assert report.shortlists == {}
        else:
            assert report.considered_pickups < report.observed_pickups
            assert all(
                pair.add_id != ELLIS for pairs in report.shortlists.values() for pair in pairs
            )

    asyncio.run(run())
