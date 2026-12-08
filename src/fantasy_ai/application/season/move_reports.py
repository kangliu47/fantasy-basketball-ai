"""Resolve named moves against one saved roster capture and compare its branches."""

from dataclasses import replace
from datetime import datetime, timedelta
from typing import Literal

from fantasy_ai.application.models import WorkspaceError
from fantasy_ai.application.season.move_models import (
    AddDrop,
    Freshness,
    MoveCoverage,
    MoveData,
    MoveKind,
    MovePlayer,
    MoveRole,
    TeamMove,
    TradeOffer,
)
from fantasy_ai.domain.season.fit_evidence import FitEvidence
from fantasy_ai.domain.season.models import STAT_KEYS, SeasonCapture, SeasonPlayer, SeasonTeam
from fantasy_ai.domain.season.move_comparison import (
    COUNT_CATEGORIES,
    SHOOTING_KEYS,
    Start,
    category_changes,
    start_totals,
)


def supports_move_categories(capture: SeasonCapture) -> bool:
    categories = {c.code: (c.numerator, c.denominator) for c in capture.categories}
    return capture.scoring_format == "ROTO" and categories == {
        **dict.fromkeys(COUNT_CATEGORIES, (None, None)),
        **SHOOTING_KEYS,
    }


class MoveError(WorkspaceError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _named_player(capture: SeasonCapture, reference: str) -> SeasonPlayer:
    key = reference.strip()
    by_id = next((p for p in capture.players if p.id == key), None)
    if by_id:
        return by_id
    matches = [p for p in capture.players if p.name.casefold() == key.casefold()]
    if len(matches) > 1:
        raise MoveError(
            "AMBIGUOUS_PLAYER", "Use the ESPN player ID for a name with multiple matches."
        )
    if not matches:
        raise MoveError(
            "PLAYER_NOT_OBSERVED", "Use a player name or ESPN ID from the saved league."
        )
    return matches[0]


def _owned_team(capture: SeasonCapture, player: SeasonPlayer) -> str:
    owners = [team.id for team in capture.teams if player.id in team.roster]
    if len(owners) != 1 or player.team_id != owners[0] or player.availability != "rostered":
        raise MoveError("OWNERSHIP_UNVERIFIED", "The saved roster and player ownership must agree.")
    return owners[0]


def _freshness(now: datetime, captured_at: datetime | None, maximum: timedelta) -> Freshness:
    if captured_at is None or captured_at > now:
        return "unknown"
    return "fresh" if now - captured_at <= maximum else "stale"


def _team_move(
    capture: SeasonCapture,
    team: SeasonTeam,
    kind: MoveKind,
    players: dict[str, SeasonPlayer],
    rows: list[MovePlayer],
) -> TeamMove:
    owned_rows = [row for row in rows if row.observed_team_id == team.id]
    unchanged = tuple(
        Start(players[row.player_id], row.starts_if_kept)
        for row in owned_rows
        if kind == "trade" and row.role == "drop"
    )
    keep = tuple(
        Start(players[row.player_id], row.starts_if_kept)
        for row in owned_rows
        if kind != "trade" or row.role != "drop"
    )
    alternative = tuple(
        Start(players[row.player_id], row.starts_in_alternative)
        for row in rows
        if row.alternative_team_id == team.id and (kind != "trade" or row.role != "add")
    )
    shared_starts = sum(start.count for start in unchanged)
    return TeamMove(
        team.id,
        team.name,
        kind,
        sum(start.count for start in keep) + shared_starts,
        sum(start.count for start in alternative) + shared_starts,
        category_changes(capture, team, keep, alternative, unchanged),
    )


def build_move_report(
    capture: SeasonCapture,
    my_team: SeasonTeam,
    fit: FitEvidence,
    days: Literal[7, 15, 30],
    trade: TradeOffer | None,
    add_drop: AddDrop | None,
    *,
    now: datetime,
    ownership_usable: bool,
) -> MoveData:
    if not supports_move_categories(capture):
        raise MoveError(
            "UNSUPPORTED_SCORING", "This comparison uses the standard eight roto categories."
        )
    if trade is None and add_drop is None:
        raise MoveError("INVALID_ARGUMENT", "Provide a trade, an add/drop or both.")

    ownership_window = timedelta(minutes=30)
    baseline_window = timedelta(hours=48)
    production_window = baseline_window if fit.basis == "recent" else timedelta(days=7)
    production_freshness = _freshness(now, fit.source_captured_at, production_window)
    players: dict[str, SeasonPlayer] = {}
    rows: list[MovePlayer] = []
    samples = {sample.player_id: sample.games for sample in fit.players}

    def include(
        player: SeasonPlayer, role: MoveRole, destination: str | None, keep: int, change: int
    ) -> None:
        if player.id in players:
            raise MoveError("DUPLICATE_PLAYER", "Each player can fill only one move role.")
        if not 0 <= keep <= 7 or not 0 <= change <= 7:
            raise MoveError("INVALID_ARGUMENT", "Choose zero to seven credited starts per player.")
        if production_freshness == "unknown":
            player = replace(player, per_game=None)
        players[player.id] = player
        rates = start_totals((Start(player, 1),))
        rows.append(
            MovePlayer(
                player.id,
                player.name,
                role,
                player.team_id,
                destination,
                player.availability,
                player.positions,
                player.status,
                player.waiver_clear_at,
                keep,
                change,
                samples.get(player.id),
                tuple(key for key in STAT_KEYS if rates[key] is None),
            )
        )

    counterparty = None
    if trade:
        if len(trade.send) not in {1, 2} or len(trade.receive) != len(trade.send):
            raise MoveError("INVALID_ARGUMENT", "Use a 1-for-1 or 2-for-2 trade.")
        for leg in trade.receive:
            player = _named_player(capture, leg.player)
            owner = _owned_team(capture, player)
            if owner == my_team.id or (counterparty is not None and counterparty.id != owner):
                raise MoveError("WRONG_TRADE_OWNER", "Receive players from one other league team.")
            counterparty = next(team for team in capture.teams if team.id == owner)
            include(player, "receive", my_team.id, leg.starts_if_kept, leg.starts_if_traded)
        assert counterparty is not None
        for leg in trade.send:
            player = _named_player(capture, leg.player)
            if _owned_team(capture, player) != my_team.id:
                raise MoveError("WRONG_TRADE_OWNER", "Send players owned by My team.")
            include(player, "send", counterparty.id, leg.starts_if_kept, leg.starts_if_traded)

    if add_drop:
        pickup = _named_player(capture, add_drop.add)
        drop = _named_player(capture, add_drop.drop)
        if (
            pickup.availability not in {"free_agent", "waiver"}
            or pickup.team_id is not None
            or any(pickup.id in team.roster for team in capture.teams)
        ):
            raise MoveError("PICKUP_UNAVAILABLE", "Use a saved free agent or waiver player.")
        if _owned_team(capture, drop) != my_team.id:
            raise MoveError("WRONG_DROP_OWNER", "Drop a player on My team's observed roster.")
        include(pickup, "add", my_team.id, 0, add_drop.added_starts)
        include(drop, "drop", None, add_drop.dropped_starts, 0)

    teams: list[TeamMove] = []
    if counterparty:
        teams.extend(
            _team_move(capture, team, "trade", players, rows) for team in (my_team, counterparty)
        )
    if add_drop:
        kind: MoveKind = "combined" if counterparty else "add_drop"
        teams.append(_team_move(capture, my_team, kind, players, rows))

    return MoveData(
        fit.basis,
        days,
        7,
        tuple(rows),
        tuple(teams),
        MoveCoverage(
            _freshness(now, capture.captured_at, baseline_window),
            _freshness(now, capture.captured_at, ownership_window),
            _freshness(now, capture.pool_captured_at, ownership_window),
            capture.pool_complete,
            ownership_usable,
            production_freshness,
            not any(
                row.missing_rate_stats and (row.starts_if_kept or row.starts_in_alternative)
                for row in rows
            ),
            bool(fit.basis == "recent" and capture.recent_error),
            capture.waiver.lineup_lock,
        ),
    )
