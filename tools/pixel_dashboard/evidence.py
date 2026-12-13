"""Read fixed Mac app routes and reduce the saved reports to display fields."""

import http.client
import json
import re
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")
CATEGORIES = ("STL", "BLK", "AST", "FG%", "FT%")
FLAGS = {
    "out": "Out",
    "doubtful": "Doubtful",
    "questionable": "Questionable",
    "day-to-day": "Day-to-day",
    "day_to_day": "Day-to-day",
    "ir": "Injury reserve designation",
    "injury_reserve": "Injury reserve designation",
    "suspended": "Suspended",
}
ACTIVE = {"active", "available", "healthy", "normal"}
MAX_BYTES = 16 * 1024 * 1024
READ_ERRORS = (OSError, ValueError, http.client.HTTPException)


class EvidenceUnavailable(ValueError):
    pass


@dataclass(frozen=True)
class Scope:
    league: int
    season: int
    team: int

    @property
    def team_id(self) -> str:
        return f"espn:{self.league}:{self.season}:team:{self.team}"


@dataclass(frozen=True)
class RosterPlayer:
    name: str
    status: str
    flagged: bool


@dataclass(frozen=True)
class Category:
    code: str
    rank: float | None
    gap: float | None
    lead: float | None


@dataclass(frozen=True)
class Swap:
    add: str
    drop: str
    availability: str
    clearing_at: datetime | None


@dataclass(frozen=True)
class Waivers:
    reason: str
    swap: Swap | None = None
    partial: bool = False
    added_starts: int | None = None
    dropped_starts: int | None = None


@dataclass(frozen=True)
class Dashboard:
    saved_at: datetime
    roster_current: bool
    roster: tuple[RosterPlayer, ...]
    roster_size: int
    news: tuple[tuple[str, str, datetime], ...]
    rank: float | None
    points: float | None
    teams: int
    categories: tuple[Category, ...]
    waivers: Waivers


def _get(path: str) -> dict[str, Any]:
    # No redirect handling, environment proxies or client-supplied request headers.
    connection = http.client.HTTPConnection("127.0.0.1", 8765, timeout=4)
    try:
        connection.request("GET", path, headers={"Accept": "application/json"})
        with connection.getresponse() as response:
            media_type = response.getheader("Content-Type", "").partition(";")[0]
            if response.status != 200 or media_type != "application/json":
                raise EvidenceUnavailable()
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise EvidenceUnavailable()
            data = json.loads(body)
            if not isinstance(data, dict):
                raise EvidenceUnavailable()
            return data
    finally:
        connection.close()


def _object(value: object) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _rows(value: object) -> list[dict[str, Any]]:
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def _strings(value: object) -> list[str]:
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


def _time(value: object) -> datetime | None:
    if not isinstance(value, str):
        return None
    try:
        at = datetime.fromisoformat(value)
        return at if at.tzinfo else None
    except ValueError:
        return None


def _number(value: object, maximum: float = 1_000_000) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value <= maximum:
        return float(value)
    return None


def _name(value: object) -> str | None:
    if (
        isinstance(value, str)
        and 0 < len(value) <= 80
        and any(c.isalpha() for c in value)
        and all(c.isalpha() or c in " .'-’" for c in value)
    ):
        return value
    return None


def _roster(player: dict[str, Any]) -> RosterPlayer | None:
    name = _name(player.get("name"))
    if not name:
        return None
    status = player.get("status")
    key = status.casefold() if isinstance(status, str) else ""
    return RosterPlayer(
        name, FLAGS.get(key, "Active" if key in ACTIVE else "Status unavailable"), key in FLAGS
    )


def _recent(at: datetime | None, now: datetime) -> bool:
    return (
        at is not None
        and timedelta(0) <= now - at <= timedelta(minutes=30)
        and at.astimezone(EASTERN).date() == now.astimezone(EASTERN).date()
    )


def _scope(data: dict[str, Any], scope: Scope) -> bool:
    return data.get("league_id") == scope.league and data.get("season") == scope.season


def _decisions(scope: Scope, signature: str) -> dict[str, Any]:
    context = dict(
        league_id=scope.league,
        season=scope.season,
        team_id=scope.team_id,
        signature=signature,
    )
    try:
        result = _get("/api/season/agent/decisions?" + urlencode({"request": json.dumps(context)}))
    except READ_ERRORS:
        return {}
    return result if result.get("signature") == signature else {}


def _news(
    result: dict[str, Any],
    roster: dict[str, RosterPlayer],
    now: datetime,
) -> tuple[tuple[str, str, datetime], ...]:
    checked = _time(result.get("news_checked_at"))
    if checked is None or not timedelta(0) <= now - checked <= timedelta(hours=24):
        return ()
    updates = []
    for row in _rows(result.get("news")):
        player_id, kind = row.get("player_id"), row.get("kind")
        at = _time(row.get("at"))
        if (
            isinstance(player_id, str)
            and (player := roster.get(player_id))
            and at is not None
            and timedelta(0) <= now - at <= timedelta(hours=24)
        ):
            if kind == "return":
                updates.append(
                    (player.name, "Reported available. Check for possible activation.", at)
                )
            if kind == "availability":
                updates.append((player.name, "A new availability report may affect a start.", at))
    return tuple(sorted(updates, key=lambda entry: entry[2], reverse=True)[:2])


def _swap(
    result: dict[str, Any],
    players: dict[str, dict[str, Any]],
    owners: Counter[str],
    roster: dict[str, RosterPlayer],
    now: datetime,
) -> Swap | None:
    row = next(iter(_rows(_object(result.get("shortlists")).get("overall"))), {})
    add_id, drop_id = row.get("add_id"), row.get("drop_id")
    if not isinstance(add_id, str) or not isinstance(drop_id, str):
        return None
    add, drop = players.get(add_id, {}), roster.get(drop_id)
    review = _object(_object(result.get("drop_reviews")).get(drop_id))
    available = add.get("availability")
    if (
        drop is None
        or drop.flagged
        or players[drop_id].get("espn_droppable") is False
        or review.get("state") != "fringe"
        or _object(row.get("assessment")).get("verdict") != "review"
        or owners[add_id]
        or "team_id" not in add
        or add["team_id"] is not None
        or available not in ("free_agent", "waiver")
        or available != row.get("availability")
        or (name := _name(add.get("name"))) is None
    ):
        return None
    at = _time(row.get("waiver_clear_at"))
    if available == "waiver" and (
        at is None or at <= now or at != _time(add.get("waiver_clear_at"))
    ):
        return None
    return Swap(name, drop.name, available, at if available == "waiver" else None)


def _waivers(
    result: dict[str, Any],
    capture: dict[str, Any],
    roster_current: bool,
    players: dict[str, dict[str, Any]],
    owners: Counter[str],
    roster: dict[str, RosterPlayer],
    now: datetime,
) -> Waivers:
    pool_at = _time(capture.get("pool_captured_at"))
    partial = capture.get("pool_complete") is not True or result.get("state") == "partial"
    if not roster_current or not _recent(pool_at, now) or capture.get("pool_error"):
        return Waivers("Saved ownership needs a current check.", partial=partial)
    state = result.get("state")
    if state == "stale":
        return Waivers("Saved ownership needs a current check.", partial=partial)
    if pool_at != _time(result.get("pool_at")) or state not in ("ready", "partial"):
        detail = {
            (
                "Hold. No drop cleared the roster-value screen with enough recent games."
            ): "No drop cleared the roster-value screen with enough recent games.",
            (
                "Current recent-game rates are unavailable. Check data."
            ): "Current recent-game rates are unavailable.",
            (
                "The saved standings cannot support this roto ranking."
            ): "The saved standings cannot support a roto ranking.",
        }
        message = result.get("message")
        reason = (
            detail.get(message, "A saved waiver comparison is unavailable.")
            if isinstance(message, str) and pool_at == _time(result.get("pool_at"))
            else "A saved waiver comparison is unavailable."
        )
        return Waivers(reason, partial=partial)
    swap = _swap(result, players, owners, roster, now)
    if swap is None:
        reason = (
            "The top saved swap could not be confirmed against this observation."
            if _rows(_object(result.get("shortlists")).get("overall"))
            else "No screened overall swap beat holding under the saved assumptions."
        )
        return Waivers(reason, partial=partial)
    added, dropped = result.get("added_starts"), result.get("dropped_starts")
    if (
        type(added) is not int
        or type(dropped) is not int
        or not (0 <= added <= 7 and 0 <= dropped <= 7)
    ):
        return Waivers("The saved comparison has no verified start assumptions.", partial=partial)
    return Waivers("Confirm usable starts before acting.", swap, partial, added, dropped)


def load(scope: Scope) -> Dashboard | None:
    health = _get("/api/health")
    if health.get("app") != "fantasy-basketball-ai" or health.get("status") != "ok":
        raise EvidenceUnavailable()
    query = urlencode({"season": scope.season, "league_id": scope.league})
    view = _get("/api/season?" + query)
    if not _scope(view, scope) or "capture" not in view:
        raise EvidenceUnavailable()
    if view["capture"] is None:
        return None
    capture = _object(view["capture"])
    if (
        not _scope(capture, scope)
        or _object(view.get("preferences")).get("team_id") != scope.team_id
        or capture.get("scoring_format") != "ROTO"
        or (saved_at := _time(capture.get("captured_at"))) is None
    ):
        raise EvidenceUnavailable()

    teams = _rows(capture.get("teams"))
    matches = [row for row in teams if row.get("id") == scope.team_id]
    if len(matches) != 1 or not isinstance(matches[0].get("roster"), list):
        raise EvidenceUnavailable()
    roster_ids = list(dict.fromkeys(_strings(matches[0]["roster"])))
    owners = Counter(pid for team in teams for pid in _strings(team.get("roster")))
    players = {
        row["id"]: row for row in _rows(capture.get("players")) if isinstance(row.get("id"), str)
    }
    roster = {}
    for pid in roster_ids:
        player = players.get(pid, {})
        if (
            owners[pid] == 1
            and player.get("team_id") == scope.team_id
            and player.get("availability") == "rostered"
            and (row := _roster(player))
        ):
            roster[pid] = row

    now = datetime.now(UTC)
    current = (
        view.get("connection") == "connected"
        and _object(view.get("operation")).get("status") in ("idle", "success")
        and _recent(saved_at, now)
    )
    signature = view.get("signature")
    result = (
        _decisions(scope, signature)
        if current and isinstance(signature, str) and re.fullmatch(r"[a-f0-9]{64}", signature)
        else {}
    )
    # A report can take time or cross the New York calendar boundary.
    now = datetime.now(UTC)
    current = current and _recent(saved_at, now)
    position = next(
        (row for row in _rows(view.get("league_positions")) if row.get("team_id") == scope.team_id),
        {},
    )
    standings = {
        row["category"]: row
        for row in _rows(view.get("standings"))
        if isinstance(row.get("category"), str)
    }
    categories = []
    for code in CATEGORIES:
        standing = standings.get(code, {})
        rank = _number(standing.get("rank"), len(teams))
        if rank is not None and rank >= 1 and standing.get("reconciled") is not False:
            gap = _number(standing.get("gap_up"), 1 if code.endswith("%") else 1_000_000)
            lead = _number(standing.get("buffer_down"), 1 if code.endswith("%") else 1_000_000)
            categories.append(Category(code, rank, gap, lead))
        else:
            categories.append(Category(code, None, None, None))
    rank = _number(position.get("rank"), len(teams))
    return Dashboard(
        saved_at,
        current,
        tuple(roster.values()),
        len(roster_ids),
        _news(result, roster, now) if current else (),
        rank if rank and rank >= 1 else None,
        _number(position.get("points")),
        len(teams),
        tuple(categories),
        _waivers(result, capture, current, players, owners, roster, now),
    )
