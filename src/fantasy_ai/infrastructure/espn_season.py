"""Explicit current-season reads, normalized before persistence or public responses."""

from dataclasses import replace
from datetime import UTC, datetime
from threading import Event
from typing import Literal, cast
from uuid import uuid4

import httpx

from fantasy_ai.application.models import (
    LeagueSelection,
    SessionCredentials,
    SessionExpired,
    WorkspaceError,
)
from fantasy_ai.application.season.ports import SeasonRecentReader
from fantasy_ai.domain.history.models import Category
from fantasy_ai.domain.season.models import SeasonCapture, SeasonPlayer, SeasonTeam, SeasonWaiver
from fantasy_ai.infrastructure.espn_gateway import ESPNLeagueGateway, _object, _objects, _text
from fantasy_ai.infrastructure.history_mapping import (
    POSITION_CODES,
    RATIOS,
    STAT_CODES,
    integer,
    number,
    player_id,
    stats,
    team_id,
    timestamp,
)
from fantasy_ai.providers.espn.client import ESPNClient
from fantasy_ai.providers.espn.errors import ESPNAuthenticationError, ESPNError
from fantasy_ai.providers.espn.response import ESPNView, JsonObject, JsonValue, redact_credentials


def nonnegative(value: JsonValue) -> float | None:
    result = number(value)
    return result if result is not None and result >= 0 else None


def map_pool_player(entry: JsonObject, league_id: int, season: int) -> SeasonPlayer:
    player = _object(entry.get("player"))
    pid = player_id(player.get("id"))
    slots = player.get("eligibleSlots")
    positions = (
        tuple(sorted({POSITION_CODES[v] for v in slots if type(v) is int and v in POSITION_CODES}))
        if isinstance(slots, list)
        else ()
    )
    owner = integer(entry.get("onTeamId"))
    status = entry.get("status")
    availability: Literal["rostered", "free_agent", "waiver", "unknown"] = "unknown"
    if owner is not None and owner > 0 and status == "ROSTERED":
        availability = "rostered"
    elif owner == 0 and status == "FREEAGENT":
        availability = "free_agent"
    elif owner == 0 and status == "WAIVERS":
        availability = "waiver"
    droppable = player.get("droppable")
    return SeasonPlayer(
        pid,
        _text(player.get("fullName"), "Unnamed player")[:150],
        positions,
        team_id(league_id, season, owner) if owner and owner > 0 else None,
        _text(player.get("injuryStatus"))[:60] or None,
        availability,
        timestamp(entry.get("waiverProcessDate")),
        espn_droppable=droppable if type(droppable) is bool else None,
    )


def _standing_capture(
    selection: LeagueSelection,
    settings: JsonObject,
    teams_payload: JsonObject,
    extra: tuple[JsonObject, ...] = (),
) -> SeasonCapture:
    cfg = _object(settings.get("settings"))
    scoring = _object(cfg.get("scoringSettings"))
    raw_teams = _objects(teams_payload.get("teams"))
    if not raw_teams:
        raise ValueError("The current league population is empty")
    messages: list[str] = []
    declared = integer(cfg.get("size"))
    full_league = declared is not None and declared >= 2 and declared == len(raw_teams)
    if not full_league:
        messages.append(
            "Current team-count coverage is unverified; derived standings are withheld."
        )
    periods = {integer(p.get("scoringPeriodId")) for p in (settings, teams_payload, *extra)} - {
        None
    }
    if len(periods) > 1:
        raise ValueError("Scoring periods changed during collection")
    categories: list[Category] = []
    for item in _objects(scoring.get("scoringItems")):
        sid = integer(item.get("statId"))
        code = STAT_CODES.get(sid, f"Unsupported {sid}") if sid is not None else "Unknown"
        numerator, denominator = RATIOS.get(code, (None, None))
        weight = number(item.get("points"))
        reverse = item.get("isReverseItem")
        categories.append(
            Category(
                code,
                reverse is not True,
                weight if weight is not None else 1,
                numerator,
                denominator,
                full_league
                and sid in STAT_CODES
                and type(reverse) is bool
                and weight is not None
                and weight > 0,
            )
        )
    if len({c.code for c in categories}) != len(categories):
        raise ValueError("Duplicate categories")
    teams = tuple(
        SeasonTeam(
            team_id(selection.league_id, selection.season, raw.get("id")),
            _text(raw.get("name"), "Team")[:150],
            stats(raw.get("valuesByStat")),
            stats(raw.get("pointsByStat")),
            (),
        )
        for raw in raw_teams
    )
    if len({team.id for team in teams}) != len(teams):
        raise ValueError("Duplicate teams")
    return SeasonCapture(
        str(uuid4()),
        selection.league_id,
        selection.season,
        _text(cfg.get("name"), "My league")[:150],
        datetime.now(UTC),
        next(iter(periods)) if periods else None,
        _text(scoring.get("scoringType")) or None,
        tuple(categories),
        teams,
        (),
        SeasonWaiver(),
        False,
        None,
        tuple(messages),
    )


def map_capture(
    selection: LeagueSelection,
    settings: JsonObject,
    teams_payload: JsonObject,
    roster_payload: JsonObject,
    pool: tuple[SeasonPlayer, ...],
    complete: bool,
    pool_at: datetime | None,
    pool_error: str | None = None,
) -> SeasonCapture:
    base = _standing_capture(selection, settings, teams_payload, (roster_payload,))
    cfg = _object(settings.get("settings"))
    raw_teams = dict(
        zip((team.id for team in base.teams), _objects(teams_payload.get("teams")), strict=True)
    )
    raw_rosters = _objects(roster_payload.get("teams"))
    messages = list(base.messages)
    acquisition = _object(cfg.get("acquisitionSettings"))
    faab = acquisition.get("isUsingAcquisitionBudget")
    faab = faab if type(faab) is bool else None
    budget = nonnegative(acquisition.get("acquisitionBudget")) if faab is True else None
    roster_settings = _object(cfg.get("rosterSettings"))
    observes_list = roster_settings.get("isUsingUndroppableList")
    waiver = SeasonWaiver(
        faab,
        budget,
        nonnegative(acquisition.get("minimumBid")),
        integer(acquisition.get("acquisitionLimit")),
        integer(acquisition.get("waiverHours")),
        _text(roster_settings.get("lineupLocktimeType")) or None,
        observes_list if type(observes_list) is bool else None,
    )
    roster_by_team = {
        team_id(selection.league_id, selection.season, t.get("id")): t for t in raw_rosters
    }
    result_teams: list[SeasonTeam] = []
    roster_players: dict[str, SeasonPlayer] = {}
    for team in base.teams:
        tid = team.id
        raw = raw_teams[tid]
        if tid not in roster_by_team:
            raise ValueError("Missing team roster")
        roster = _object(roster_by_team[tid].get("roster"))
        if not isinstance(roster.get("entries"), list):
            raise ValueError("Missing roster entries")
        ids: list[str] = []
        for entry in _objects(roster.get("entries")):
            player = map_pool_player(
                _object(entry.get("playerPoolEntry")), selection.league_id, selection.season
            )
            if player.id in roster_players:
                raise ValueError("Duplicate roster ownership")
            roster_players[player.id] = replace(player, team_id=tid, availability="rostered")
            ids.append(player.id)
        spent = nonnegative(_object(raw.get("transactionCounter")).get("acquisitionBudgetSpent"))
        remaining = (
            budget - spent if budget is not None and spent is not None and spent <= budget else None
        )
        result_teams.append(replace(team, roster=tuple(ids), faab_remaining=remaining))
    if len({t.id for t in result_teams}) != len(result_teams) or set(roster_by_team) != {
        t.id for t in result_teams
    }:
        raise ValueError("Team populations do not match")
    players = {p.id: p for p in pool}
    if complete and not set(roster_players).issubset(players):
        complete = False
        pool_error = "ESPN's player list conflicted with the saved team rosters. Retry sync."
    for pid, player in roster_players.items():
        if pid in players and players[pid].availability in {"free_agent", "waiver"}:
            messages.append(
                "Ownership changed during collection; conflicting availability was withheld."
            )
        pool_player = players.get(pid)
        flags = (player.espn_droppable, pool_player.espn_droppable if pool_player else None)
        explicit = False if False in flags else True if True in flags else None
        players[pid] = replace(player, espn_droppable=explicit)
    if not complete:
        messages.append(
            "Available-player pool coverage is partial or unverified; "
            "this is not a best-available ranking."
        )
    return replace(
        base,
        teams=tuple(result_teams),
        players=tuple(players.values()),
        waiver=waiver,
        pool_complete=complete,
        pool_captured_at=pool_at,
        messages=tuple(dict.fromkeys(messages)),
        pool_error=pool_error,
    )


class ESPNSeasonReader:
    def __init__(
        self,
        transport: httpx.BaseTransport | None = None,
        recent: SeasonRecentReader | None = None,
    ) -> None:
        self.transport = transport
        self.recent = recent

    def read_standings(
        self, selection: LeagueSelection, credentials: SessionCredentials
    ) -> SeasonCapture:
        """Fetch just settings and credited team totals through the connected session."""
        config = ESPNLeagueGateway._config(selection, credentials)
        try:
            with ESPNClient(config, transport=self.transport) as client:
                settings, teams = (
                    cast(JsonObject, redact_credentials(client.get_view(view), config))
                    for view in (ESPNView.SETTINGS, ESPNView.TEAMS)
                )
                period = integer(teams.get("scoringPeriodId"))
                if period is None or period != integer(settings.get("scoringPeriodId")):
                    raise ValueError("Current standings scoring period could not be verified")
                return _standing_capture(selection, settings, teams)
        except ESPNAuthenticationError:
            raise SessionExpired("Connect ESPN again to read this season's league.") from None
        except (ESPNError, ValueError, TypeError, KeyError):
            raise WorkspaceError("The morning standings read could not be verified.") from None

    def read(
        self,
        selection: LeagueSelection,
        credentials: SessionCredentials,
        cancelled: Event | None = None,
    ) -> SeasonCapture:
        config = ESPNLeagueGateway._config(selection, credentials)
        try:
            with ESPNClient(config, transport=self.transport) as client:
                core = {}
                for view in ESPNView:
                    if cancelled and cancelled.is_set():
                        raise WorkspaceError("Refresh cancelled.")
                    core[view] = cast(JsonObject, redact_credentials(client.get_view(view), config))
                players: dict[str, SeasonPlayer] = {}
                complete, pool_at, offset, declared = False, None, 0, None
                pool_error = None
                try:
                    for _ in range(10):
                        if cancelled and cancelled.is_set():
                            raise WorkspaceError("Refresh cancelled.")
                        page = cast(
                            JsonObject,
                            redact_credentials(client.get_season_pool_page(offset), config),
                        )
                        rows = _objects(page.get("players"))
                        total = integer(page.get("totalPlayers"))
                        if total is not None and not 0 <= total <= 2000:
                            pool_error = (
                                "ESPN reported a player-list size outside the supported range."
                            )
                            break
                        if declared is not None and total != declared:
                            pool_error = "ESPN's player count changed between pages. Retry sync."
                            break
                        declared = total
                        mapped = tuple(
                            map_pool_player(row, selection.league_id, selection.season)
                            for row in rows
                        )
                        if len({p.id for p in mapped}) != len(mapped) or any(
                            p.id in players for p in mapped
                        ):
                            pool_error = "ESPN repeated players across pages. Retry sync."
                            break
                        if total is not None and offset + len(rows) > total:
                            pool_error = "ESPN returned more players than it reported. Retry sync."
                            break
                        players.update({p.id: p for p in mapped})
                        if rows:
                            pool_at = datetime.now(UTC)
                        offset += len(rows)
                        if total is not None and offset == total:
                            complete = True
                            break
                        if not rows:
                            if not players or total is not None:
                                pool_error = "ESPN stopped sending player pages. Retry sync."
                            break
                        if total is None and len(rows) < 200:
                            break
                    else:
                        pool_error = (
                            "The player list reached the page limit. Some players may be missing."
                        )
                except ESPNAuthenticationError:
                    raise
                except (ESPNError, ValueError, TypeError):
                    pool_error = "ESPN's player list could not be fully read. Retry sync."
                capture = map_capture(
                    selection,
                    core[ESPNView.SETTINGS],
                    core[ESPNView.TEAMS],
                    core[ESPNView.ROSTERS],
                    tuple(players.values()),
                    complete,
                    pool_at,
                    pool_error,
                )
            if self.recent:
                try:
                    games, at = self.recent.read(selection.season, capture.players, cancelled)
                    capture = replace(capture, recent_games=games, recent_captured_at=at)
                except WorkspaceError:
                    if cancelled and cancelled.is_set():
                        raise
                    capture = replace(
                        capture,
                        recent_error=(
                            "Recent ESPN stats could not be verified. "
                            "Previous recent stats are kept."
                        ),
                    )
            return capture
        except ESPNAuthenticationError:
            raise SessionExpired("Connect ESPN again to read this season's league.") from None
        except (ESPNError, ValueError, TypeError, KeyError):
            raise WorkspaceError(
                "The live-season read could not be verified. Previous observations are preserved."
            ) from None
