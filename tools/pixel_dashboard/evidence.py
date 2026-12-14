"""Read fixed Mac app routes and reduce the saved reports to display fields."""

import http.client
import json
import re
from collections import Counter
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from typing import Any
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

EASTERN = ZoneInfo("America/New_York")
FOCUS_CATEGORIES = ("STL", "BLK", "AST", "FG%", "FT%")
OTHER_CATEGORIES = ("PTS", "REB", "3PM")
POSITIONS = ("PG", "SG", "SF", "PF", "C")
RECENT_STATS = ("PTS", "AST", "STL", "BLK")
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
class GameSample:
    games: int
    minutes: float | None
    rates: tuple[tuple[str, float], ...]


@dataclass(frozen=True)
class GameWindow:
    start: date
    end: date
    checked_at: datetime


@dataclass(frozen=True)
class RosterPlayer:
    name: str
    status: str
    flagged: bool
    positions: tuple[str, ...]
    sample: GameSample | None = None


@dataclass(frozen=True)
class Place:
    first: int
    last: int

    @property
    def tied(self) -> bool:
        return self.first < self.last


@dataclass(frozen=True)
class LeagueEntry:
    place: Place
    points: float
    mine: bool


@dataclass(frozen=True)
class LeagueBoard:
    teams: int
    score: float | None
    entries: tuple[LeagueEntry, ...] = ()


@dataclass(frozen=True)
class Category:
    code: str
    value: float | None
    place: Place | None = None
    points: float | None = None
    gap: float | None = None
    lead: float | None = None


@dataclass(frozen=True)
class RotoDay:
    date: date
    points: float | None
    change: float | None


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
    league: LeagueBoard
    categories: tuple[Category, ...]
    trend: tuple[RotoDay, ...]
    games: GameWindow | None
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
    eligible = _strings(player.get("positions"))
    return RosterPlayer(
        name,
        FLAGS.get(key, "Active" if key in ACTIVE else "Status unavailable"),
        key in FLAGS,
        tuple(position for position in POSITIONS if position in eligible),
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


def _recent_games(
    scope: Scope, capture: dict[str, Any], roster_ids: set[str], now: datetime
) -> tuple[GameWindow, dict[str, GameSample]] | None:
    checked = _time(capture.get("recent_captured_at"))
    if checked is None or checked > now or capture.get("recent_error") or not roster_ids:
        return None
    query = urlencode(
        dict(season=scope.season, league_id=scope.league, category="STL", days=7, basis="recent")
    )
    try:
        evidence = _get("/api/season/research?" + query)
        if (
            evidence.get("basis") != "recent"
            or evidence.get("category") != "STL"
            or _time(evidence.get("captured_at")) != checked
        ):
            return None
        start, end = (date.fromisoformat(evidence[key]) for key in ("start", "end"))
    except READ_ERRORS + (TypeError, KeyError):
        return None
    if end != checked.astimezone(EASTERN).date() or (end - start).days != 6:
        return None
    samples = {}
    for row in _rows(evidence.get("players")):
        pid, games = row.get("player_id"), row.get("games")
        if not isinstance(pid, str) or pid not in roster_ids or type(games) is not int:
            continue
        if games < 0:
            continue
        actual = _object(row.get("per_game")) if games else {}
        rates = tuple(
            (stat, value)
            for stat in RECENT_STATS
            if (value := _number(actual.get(stat))) is not None
        )
        minutes = _number(row.get("minutes")) if games else None
        if games == 0 or rates or minutes is not None:
            samples[pid] = GameSample(games, minutes, rates)
    return GameWindow(start, end, checked), samples


def _place(rank: float | None, tied_at_rank: int, teams: int) -> Place | None:
    # The Mac scores ties at the average occupied rank. Show their first
    # shared ordinal and keep the saved fractional points for scoring.
    if rank is None or tied_at_rank < 1:
        return None
    first = rank - (tied_at_rank - 1) / 2
    last = first + tied_at_rank - 1
    if first.is_integer() and 1 <= first <= last <= teams:
        return Place(int(first), int(last))
    return None


def _league(
    positions: dict[str, dict[str, Any]],
    team_ids: list[str],
    own_id: str,
) -> LeagueBoard:
    total = len(team_ids)
    score = _number(positions.get(own_id, {}).get("points"))
    if score is None or len(set(team_ids)) != total or set(team_ids) != positions.keys():
        return LeagueBoard(total, score)
    entries = []
    point_counts = Counter(_number(row.get("points")) for row in positions.values())
    for tid, row in positions.items():
        points = _number(row.get("points"))
        place = _place(_number(row.get("rank"), total), point_counts[points], total)
        if points is None or place is None:
            return LeagueBoard(total, score)
        entries.append(LeagueEntry(place, points, tid == own_id))
    ordered = sorted(entries, key=lambda row: (-row.points, not row.mine))
    for index, entry in enumerate(ordered, 1):
        if not entry.place.first <= index <= entry.place.last:
            return LeagueBoard(total, score)
    return LeagueBoard(total, score, tuple(ordered))


def _categories(
    view: dict[str, Any], league_rows: dict[str, dict[str, Any]], team_ids: list[str], own_id: str
) -> tuple[Category, ...]:
    values = _object(_object(view.get("league_values")).get(own_id))
    standings = {
        row["category"]: row
        for row in _rows(view.get("standings"))
        if isinstance(row.get("category"), str)
    }
    by_team = [
        {
            row["category"]: row
            for row in _rows(league_rows.get(tid, {}).get("categories"))
            if isinstance(row.get("category"), str)
        }
        for tid in team_ids
    ]
    total = len(team_ids)
    rows = []
    for code in (*FOCUS_CATEGORIES, *OTHER_CATEGORIES):
        if code in OTHER_CATEGORIES and code not in standings and code not in values:
            continue
        stat_ceiling = 1 if code.endswith("%") else 1_000_000
        value = _number(values.get(code), stat_ceiling)
        mine = standings.get(code, {})
        peer_ranks = [
            _number(peer[code].get("rank"), total)
            if code in peer and peer[code].get("reconciled") is not False
            else None
            for peer in by_team
        ]
        rank = _number(mine.get("rank"), total)
        place = (
            _place(rank, peer_ranks.count(rank), total)
            if set(team_ids) == league_rows.keys()
            and len(set(team_ids)) == total
            and all(peer is not None and peer >= 1 for peer in peer_ranks)
            and mine.get("reconciled") is not False
            else None
        )
        rows.append(
            Category(
                code,
                value,
                place,
                _number(mine.get("points")) if place else None,
                _number(mine.get("gap_up"), stat_ceiling) if place else None,
                _number(mine.get("buffer_down"), stat_ceiling) if place else None,
            )
        )
    return tuple(rows)


def _trend(view: dict[str, Any], today: date) -> tuple[RotoDay, ...]:
    """Keep the last seven observed calendar dates and their collection gaps."""
    points_by_day: dict[date, float | None] = {}
    for row in _rows(view.get("trend")):
        raw = row.get("date")
        if isinstance(raw, str):
            try:
                day = date.fromisoformat(raw)
            except ValueError:
                continue
            if day <= today:
                points_by_day[day] = _number(row.get("points"))
    for raw in _strings(view.get("missed_dates")):
        try:
            day = date.fromisoformat(raw)
        except ValueError:
            continue
        if day <= today:
            points_by_day.setdefault(day, None)

    if not points_by_day:
        return ()
    last_day = max(points_by_day)
    days = min(7, (last_day - min(points_by_day)).days + 1)
    recent = []
    prior: float | None = None
    for lag in reversed(range(days)):
        day = last_day - timedelta(days=lag)
        points = points_by_day.get(day)
        change = points - prior if points is not None and prior is not None else None
        recent.append(RotoDay(day, points, change))
        prior = points
    return tuple(recent)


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
    recent = _recent_games(scope, capture, set(roster), now)
    games = None
    if recent:
        games, samples = recent
        roster = {pid: replace(player, sample=samples.get(pid)) for pid, player in roster.items()}

    # A report can take time or cross the New York calendar boundary.
    now = datetime.now(UTC)
    current = current and _recent(saved_at, now)
    team_ids = [team["id"] for team in teams if isinstance(team.get("id"), str)]
    observed_positions = _rows(view.get("league_positions"))
    league_rows = {
        row["team_id"]: row for row in observed_positions if isinstance(row.get("team_id"), str)
    }
    # A row with no team key, or duplicate rows, is incomplete standings evidence.
    if len(team_ids) != len(teams) or len(league_rows) != len(observed_positions):
        league_rows = {}
    return Dashboard(
        saved_at,
        current,
        tuple(roster.values()),
        len(roster_ids),
        _news(result, roster, now) if current else (),
        _league(league_rows, team_ids, scope.team_id),
        _categories(view, league_rows, team_ids, scope.team_id),
        _trend(view, now.astimezone(EASTERN).date()),
        games,
        _waivers(result, capture, current, players, owners, roster, now),
    )
