"""Synthetic responses for the Pixel's saved-read boundary and display."""

import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from http.client import HTTPConnection
from threading import Thread
from typing import Any
from urllib.parse import parse_qs, urlparse

import pytest

from tools.pixel_dashboard import evidence, server
from tools.pixel_dashboard.contract import LOCAL_PORT, VERSION
from tools.pixel_dashboard.page import render

SCOPE = evidence.Scope(900001, 2027, 21)
SIGNATURE = "a" * 64
HOST = "preview.synthetic.ts.net"


@pytest.fixture
def reports(monkeypatch: pytest.MonkeyPatch) -> tuple[dict[str, Any], dict[str, Any], list[str]]:
    now_at = datetime.now(UTC)
    at = now_at.isoformat()
    game_date = now_at.astimezone(evidence.EASTERN).date()
    team = SCOPE.team_id
    view = {
        "league_id": SCOPE.league,
        "season": SCOPE.season,
        "connection": "connected",
        "operation": {"status": "idle"},
        "preferences": {"team_id": team},
        "signature": SIGNATURE,
        "watches": [{"reason": "owner@example.test /private/file"}],
        "standings": [
            {"category": "STL", "rank": 2, "points": 1.0, "gap_up": 4, "buffer_down": None},
            {"category": "FG%", "rank": 2, "points": 1.0, "gap_up": 0.002, "buffer_down": None},
            {"category": "AST", "rank": 2, "gap_up": 2000, "reconciled": False},
        ],
        "league_values": {team: {"STL": 230, "FG%": 0.485}},
        "capture": {
            "league_id": SCOPE.league,
            "season": SCOPE.season,
            "scoring_format": "ROTO",
            "captured_at": at,
            "pool_captured_at": at,
            "recent_captured_at": at,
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
                    "positions": ["SG", "PG", "PRIVATE_ELIGIBILITY"],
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
    view["league_positions"] = [
        {"team_id": team, "rank": 2, "points": 32.5, "categories": view["standings"]},
        {
            "team_id": "other",
            "rank": 1,
            "points": 36,
            "categories": [
                {"category": "STL", "rank": 1},
                {"category": "FG%", "rank": 1},
                {"category": "AST", "rank": 1},
            ],
        },
    ]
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
        if route == "/api/season/research":
            assert query == {
                "season": ["2027"],
                "league_id": ["900001"],
                "category": ["STL"],
                "basis": ["recent"],
                "days": ["7"],
            }
            return {
                "category": "STL",
                "basis": "recent",
                "captured_at": at,
                "start": (game_date - timedelta(days=6)).isoformat(),
                "end": game_date.isoformat(),
                "players": [
                    {
                        "player_id": "drop",
                        "games": 2,
                        "minutes": 31.5,
                        "per_game": {"AST": 4.25, "STL": 0.0, "INVALID_STAT": 3333},
                    },
                    {"player_id": "injured", "games": 0},
                    {"player_id": "rival", "games": 7, "per_game": {"STL": 999}},
                ],
            }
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
        "2nd of 2",
        "Season roto score</span><strong>32.5",
        "To tie score above</dt><dd>3.5 roto pts",
        "4 steals",
        "0.2 pp",
        "230 credited · 2nd · 1 roto pt",
        "No team below",
        "League leaderboard",
        "Eligible PG / SG",
        "1 of 3 with recent rates",
        "31.5 MIN · 4.25 AST · 0 STL",
        "0 games in the saved window",
        "Check ESPN for dated start, bench and IR assignments",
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
        "PRIVATE_ELIGIBILITY",
        "INVALID_STAT",
        "999 STL",
        "<meter",
    ):
        assert private not in html
    assert len(reports[2]) == 4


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
    assert "Saved roster and standings" in render(data).decode()
    assert len(calls) == 3
    assert not any("decisions" in call for call in calls)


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


def test_ties_use_display_place_without_rounding_away_roto_points(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, _ = reports
    for team in view["league_positions"]:
        team.update(rank=1.5, points=31.5)
        for row in team["categories"]:
            if row["category"] == "STL":
                row.update(rank=1.5, points=1.5, gap_up=None, buffer_down=None)
    data = evidence.load(SCOPE)
    assert data is not None
    html = render(data).decode()
    assert "Tied 1st of 2" in html
    assert "Tied at this score · 0 roto pts apart" in html
    assert "Tied 1st · 1.5 roto pts · 0 gap at tie" in html
    assert "<td>No team above</td><td>No team below</td>" in html
    assert html.count('<span class="here"></span>') == 2


def test_first_place_and_tiny_positive_shooting_gap(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, _ = reports
    mine, other = view["league_positions"]
    mine.update(rank=1, points=40.5)
    other.update(rank=2, points=35.5)
    view["standings"][1].update(rank=1, points=2, gap_up=None, buffer_down=0.000001)
    other["categories"][1].update(rank=2)
    data = evidence.load(SCOPE)
    assert data is not None
    html = render(data).decode()
    assert "1st of 2" in html
    assert "No higher score" in html
    assert "<td>No team above</td><td>&lt;0.01 pp</td>" in html


def test_incomplete_league_keeps_known_score_and_withholds_ranks_and_gaps(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, _ = reports
    view["league_positions"].pop()
    data = evidence.load(SCOPE)
    assert data is not None
    html = render(data).decode()
    assert "League place unavailable" in html
    assert "Season roto score</span><strong>32.5" in html
    assert "230 credited" in html
    assert "4 steals" not in html and "0.2 pp" not in html
    assert 'aria-label="League leaderboard"' not in html


def test_missing_or_unmatched_game_window_does_not_become_zero(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, _ = reports
    view["capture"]["recent_captured_at"] = "2026-01-01T00:00:00Z"
    data = evidence.load(SCOPE)
    assert data is not None and data.games is None
    html = render(data).decode()
    assert "Saved recent game rates are unavailable" in html
    assert "0 games" not in html


def test_saved_daily_roto_trend_keeps_calendar_holes_and_uses_only_adjacent_scores(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, _ = reports
    today = datetime.now(UTC).astimezone(evidence.EASTERN).date()

    def day(lag: int) -> str:
        return (today - timedelta(days=lag)).isoformat()

    view["trend"] = [
        {"date": day(10), "points": 80},
        {"date": day(4), "points": 52.5},
        {"date": day(3), "points": 51},
        {"date": day(2), "points": None},
        {"date": day(1), "points": 53},
        {"date": day(0), "points": 53.5},
        {"date": day(-1), "points": 80},
    ]
    view["missed_dates"] = [day(2)]
    data = evidence.load(SCOPE)
    assert data is not None
    assert [(row.date.isoformat(), row.points, row.change) for row in data.trend] == [
        (day(6), None, None),
        (day(5), None, None),
        (day(4), 52.5, None),
        (day(3), 51, -1.5),
        (day(2), None, None),
        (day(1), 53, None),
        (day(0), 53.5, 0.5),
    ]
    html = render(data).decode()
    assert "<summary>Daily roto trend</summary>" in html
    assert "<td>No saved score</td><td>—</td>" in html
    assert "<td>51</td><td>−1.5</td>" in html
    assert "<td>53</td><td>—</td>" in html
    assert "<td>53.5</td><td>+0.5</td>" in html
    assert day(-1) not in html and day(10) not in html


def test_phone_contract_and_optional_standings_sections(
    reports: tuple[dict[str, Any], dict[str, Any], list[str]],
) -> None:
    view, _, _ = reports
    for i, row in enumerate(view["league_positions"]):
        row["categories"].append(
            {"category": "REB", "rank": 2 - i, "points": 1 + i, "gap_up": 5 if i == 0 else None}
        )
    view["league_values"][SCOPE.team_id]["REB"] = 315
    data = evidence.load(SCOPE)
    assert data is not None and LOCAL_PORT == 8798
    html = render(data).decode()
    assert f'<meta name="fantasy-phone-workspace" content="{VERSION}">' in html
    assert "<summary>Other scoring categories</summary>" in html
    assert "Rebounds<small>315 credited · 2nd · 1 roto pt</small>" in html
    assert "5 rebounds" in html
    assert "No saved daily roto scores in this window." in html
    data = replace(data, trend=(evidence.RotoDay(date(2026, 1, 1), None, None),))
    assert "No saved daily roto scores in this window." in render(data).decode()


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
