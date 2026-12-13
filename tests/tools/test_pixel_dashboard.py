"""Synthetic responses for the Pixel's saved-read boundary and display."""

import json
from datetime import UTC, datetime, timedelta
from http.client import HTTPConnection
from threading import Thread
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest

from tools.pixel_dashboard import evidence, server
from tools.pixel_dashboard.page import render

SCOPE = evidence.Scope(900001, 2027, 21)
SIGNATURE = "a" * 64
HOST = "preview.synthetic.ts.net"


@pytest.fixture
def reports(monkeypatch: pytest.MonkeyPatch) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    at = (datetime.now(UTC) - timedelta(seconds=1)).isoformat()
    team = SCOPE.team_id
    view = {
        "league_id": SCOPE.league,
        "season": SCOPE.season,
        "connection": "connected",
        "operation": {"status": "idle"},
        "preferences": {"team_id": team},
        "signature": SIGNATURE,
        "watches": [{"reason": "owner@example.test /private/file"}],
        "league_positions": [{"team_id": team, "rank": 2, "points": 32.5}],
        "standings": [
            {"category": "STL", "rank": 2, "gap_up": 4, "buffer_down": 2},
            {"category": "FG%", "rank": 2, "gap_up": 0.002, "buffer_down": None},
            {"category": "AST", "rank": 2, "gap_up": 2000, "reconciled": False},
        ],
        "capture": {
            "league_id": SCOPE.league,
            "season": SCOPE.season,
            "scoring_format": "ROTO",
            "captured_at": at,
            "pool_captured_at": at,
            "pool_complete": False,
            "pool_error": None,
            "league_name": "LEAGUE_PRIVATE_NAME",
            "teams": [
                {"id": team, "name": "OWNER_PRIVATE_NAME", "roster": ["drop", "injured", "unsafe"]},
                {"id": "other", "roster": ["rival"]},
            ],
            "players": [
                {
                    "id": "drop",
                    "name": "Avery Guard",
                    "status": "ACTIVE",
                    "team_id": team,
                    "availability": "rostered",
                    "espn_droppable": True,
                },
                {
                    "id": "injured",
                    "name": "River Center",
                    "status": "OUT",
                    "team_id": team,
                    "availability": "rostered",
                    "lineup_slot": "starter",
                },
                {
                    "id": "unsafe",
                    "name": "<script>owner@example.test</script>",
                    "team_id": team,
                    "availability": "rostered",
                },
                {
                    "id": "add",
                    "name": "Frankie Wing",
                    "availability": "free_agent",
                    "team_id": None,
                },
                {"id": "rival", "name": "RIVAL_PRIVATE_PLAYER", "team_id": "other"},
            ],
        },
    }
    decisions = {
        "signature": SIGNATURE,
        "state": "partial",
        "pool_at": at,
        "added_starts": 3,
        "dropped_starts": 3,
        "drop_reviews": {"drop": {"state": "fringe"}},
        "shortlists": {
            "overall": [
                {
                    "add_id": "add",
                    "drop_id": "drop",
                    "add_name": "UNVERIFIED_REPORT_NAME",
                    "availability": "free_agent",
                    "assessment": {"verdict": "review"},
                }
            ]
        },
        "news_checked_at": at,
        "news": [
            {
                "player_id": "injured",
                "kind": "availability",
                "at": at,
                "source_url": "https://example.test/saved-news",
            },
            {"player_id": "rival", "kind": "availability", "at": at},
        ],
    }
    calls: list[str] = []

    def read(path: str) -> dict[str, Any]:
        calls.append(path)
        route, query = urlparse(path).path, parse_qs(urlparse(path).query)
        if route == "/api/health":
            return {"app": "fantasy-basketball-ai", "status": "ok"}
        if route == "/api/season":
            assert query == {"season": ["2027"], "league_id": ["900001"]}
            return view
        assert route == "/api/season/agent/decisions"
        assert json.loads(query["request"][0]) == {
            "league_id": SCOPE.league,
            "season": SCOPE.season,
            "team_id": team,
            "signature": SIGNATURE,
        }
        return decisions

    monkeypatch.setattr(evidence, "_get", read)
    return view, decisions, calls


def test_only_own_roster_and_saved_evidence_are_rendered(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    data = evidence.load(SCOPE)
    assert data is not None
    assert data.roster_current
    html = render(data).decode()
    for expected in (
        "River Center",
        "Out",
        "A new availability report",
        "Avery Guard",
        "Frankie Wing",
        "Free agent in the saved check",
        "Waiver coverage is partial",
        "#2 of 2",
        "0.2 pp to tie above",
        "Starts, bench, IR slots and lineup locks are unverified",
    ):
        assert expected in html
    for private in (
        "owner@",
        "RIVAL_",
        "OWNER_",
        "LEAGUE_",
        "/private/",
        "example.test",
        SCOPE.team_id,
        SIGNATURE,
        "<script>",
        "2000",
        "UNVERIFIED_REPORT_NAME",
    ):
        assert private not in html
    assert len(reports[2]) == 3


@pytest.mark.parametrize("field", ["league_id", "season", "team", "capture", "format"])
def test_wrong_scope_fails_closed(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]], field: str
) -> None:
    view, _, calls = reports
    if field == "team":
        view["preferences"]["team_id"] = "another"
    elif field == "capture":
        view["capture"]["league_id"] = 9
    elif field == "format":
        view["capture"]["scoring_format"] = "H2H"
    else:
        view[field] = 9
    with pytest.raises(evidence.EvidenceUnavailable):
        evidence.load(SCOPE)
    assert len(calls) == 2


def test_stale_roster_still_usable_without_waiver_read(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, calls = reports
    view["capture"]["captured_at"] = (datetime.now(UTC) - timedelta(hours=1)).isoformat()
    data = evidence.load(SCOPE)
    assert data is not None
    assert not data.roster_current and not data.news and data.waivers.swap is None
    assert "Saved roster flags" in render(data).decode()
    assert len(calls) == 2


@pytest.mark.parametrize("condition", ["protected", "owned", "signature", "pool", "hold", "waiver"])
def test_suppresses_unverified_swaps(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]], condition: str
) -> None:
    view, decisions, _ = reports
    candidate = decisions["shortlists"]["overall"][0]
    if condition == "protected":
        decisions["drop_reviews"]["drop"]["state"] = "protected"
    elif condition == "owned":
        view["capture"]["teams"][1]["roster"].append("add")
    elif condition == "signature":
        decisions["signature"] = "b" * 64
    elif condition == "pool":
        decisions["pool_at"] = "2026-01-01T00:00:00Z"
    elif condition == "hold":
        candidate["assessment"]["verdict"] = "hold"
    elif condition == "waiver":
        view["capture"]["players"][3]["availability"] = candidate["availability"] = "waiver"
    data = evidence.load(SCOPE)
    assert data is not None and data.waivers.swap is None
    assert "Frankie Wing" not in render(data).decode()


def test_http_boundary(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(server, "load", lambda scope: None)
    with server.DashboardServer(0, HOST, SCOPE) as app:
        thread = Thread(target=app.serve_forever, daemon=True)
        thread.start()
        conn = HTTPConnection("127.0.0.1", app.server_port, timeout=3)
        try:
            probes = (
                ("GET", "/", {}, 200),
                ("GET", "/health", {"Host": HOST + ":8443"}, 200),
                ("HEAD", "/", {}, 200),
                ("GET", "/dashboard.css", {}, 200),
                ("GET", "/showcase-theme.css", {}, 200),
                ("GET", "//", {}, 404),
                ("GET", "/%2e%2e/.env", {}, 404),
                ("GET", "/api/season", {}, 404),
                ("GET", "/?team=2", {}, 404),
                ("GET", "http://example.test/", {"Host": HOST}, 404),
                ("GET", "/", {"Host": "example.test"}, 400),
                ("GET", "/", {"Content-Length": "1"}, 400),
                ("GET", "/", {"Sec-Fetch-Site": "cross-site"}, 403),
                ("GET", "/", {"Sec-Fetch-Site": "cross-site", "Sec-Fetch-Mode": "navigate"}, 200),
                *[
                    (verb, "/", {}, 405)
                    for verb in (
                        "POST",
                        "PUT",
                        "PATCH",
                        "DELETE",
                        "OPTIONS",
                        "TRACE",
                        "CONNECT",
                        "BREW",
                    )
                ],
            )
            for method, path, headers, expected in probes:
                conn.request(method, path, headers=headers)
                with conn.getresponse() as response:
                    assert response.status == expected, (method, path)
                    assert response.getheader("Cache-Control") == "private, no-store"
                    assert response.getheader("Content-Security-Policy") == server.CSP
                    body = response.read()
                    if method == "HEAD":
                        assert not body
                    if expected == 405:
                        assert response.getheader("Allow") == "GET, HEAD"
            conn.request("GET", "/")
            with conn.getresponse() as response:
                assert b"Waiting for a saved league check" in response.read()

            def failed_read(scope: evidence.Scope) -> None:
                raise OSError("synthetic private failure at /private/file")

            monkeypatch.setattr(server, "load", failed_read)
            conn.request("GET", "/")
            with conn.getresponse() as response:
                assert response.status == 503
                body = response.read()
                assert b"Saved league data is unavailable" in body
                assert b"/private/" not in body
        finally:
            conn.close()
            app.shutdown()
            thread.join(timeout=3)
