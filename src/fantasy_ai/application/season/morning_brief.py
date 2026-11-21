"""Compare dated observations for the configured team's morning read."""

import asyncio
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Literal

from fantasy_ai.application.models import LeagueSelection, WorkspaceError
from fantasy_ai.application.season.injury_ports import InjuryHistory
from fantasy_ai.application.season.morning_brief_models import (
    BriefGame,
    BriefNews,
    CategoryMovement,
    MorningBrief,
    MorningBriefResult,
    PickupSignal,
)
from fantasy_ai.application.season.ports import SavedSeason
from fantasy_ai.application.season.service import ACTIVE_SEASON, morning_cutoff
from fantasy_ai.domain.season.fit_evidence import select_fit_rates
from fantasy_ai.domain.season.injuries import Opportunity, discover, market_change
from fantasy_ai.domain.season.landscape import landscape
from fantasy_ai.domain.season.models import SeasonCapture, SeasonTeam, standings
from fantasy_ai.domain.season.recommendations import player_fits
from fantasy_ai.domain.season.research import NEW_YORK, PlayerGame

if TYPE_CHECKING:
    from fantasy_ai.application.season.service import SeasonService

LIMIT = 3
UNAVAILABLE_STATUSES = {"OUT", "DOUBTFUL", "IR", "INJURY_RESERVE", "SUSPENDED"}


def local_date(at: datetime) -> date:
    return at.astimezone(NEW_YORK).date()


def difference(current: float | None, previous: float | None) -> float | None:
    return current - previous if current is not None and previous is not None else None


def comparable(current: SeasonCapture, previous: SeasonCapture) -> bool:
    return (
        current.scoring_format == previous.scoring_format == "ROTO"
        and {c.code: c for c in current.categories} == {c.code: c for c in previous.categories}
        and {t.id for t in current.teams} == {t.id for t in previous.teams}
        and (
            current.scoring_period is None
            or previous.scoring_period is None
            or previous.scoring_period <= current.scoring_period
        )
    )


def game_line(player_id: str, name: str, game: PlayerGame) -> BriefGame:
    return BriefGame(player_id, name[:150], game.event_id, game.played_at, game.values)


def relevant_news(lead: Opportunity, since: datetime, now: datetime) -> BriefNews | None:
    absent = tuple(
        item.player_name.casefold()
        for item in lead.injuries
        if item.status.casefold() in {"out", "doubtful"}
        and item.published_at is not None
        and now - timedelta(days=7) <= item.published_at <= now
    )
    items = [
        BriefNews(item.headline[:250], item.published_at, item.source_url, item.attribution[:80])
        for item in lead.news
        if item.published_at is not None
        and since < item.published_at <= now
        and any(name in f"{item.headline} {item.summary}".casefold() for name in absent)
    ]
    return max(items, key=lambda item: item.published_at, default=None)


def pickup_signals(
    capture: SeasonCapture,
    previous: SeasonCapture,
    team: SeasonTeam,
    games: dict[str, BriefGame],
    history: InjuryHistory,
    now: datetime,
    games_checked: bool,
) -> tuple[tuple[PickupSignal, ...], int, int]:
    assert capture.pool_captured_at is not None and previous.pool_captured_at is not None
    old = {p.id: p for p in previous.players}
    fit, evidence = select_fit_rates(capture, "recent", 7, None)
    ranked = (
        {p.player_id: p for p in player_fits(fit, team, "balanced").available}
        if games_checked
        else {}
    )
    samples = {p.player_id: p.games for p in evidence.players} if games_checked else {}
    public = history.latest
    checks = (
        {
            check.key
            for check in public.checks
            if check.succeeded_at
            and not check.error
            and morning_cutoff(now) <= check.succeeded_at <= now
        }
        if public
        else set()
    )
    leads = (
        {lead.player_id: lead for lead in discover(public, capture, history.day, history.week)}
        if public and {"injuries", "news"} <= checks
        else {}
    )
    market_players = {p.id: p for p in public.players} if public and "market" in checks else {}
    result: list[PickupSignal] = []
    for p in capture.players:
        available = p.availability
        if p.team_id is not None or (available != "free_agent" and available != "waiver"):
            continue
        prior = old.get(p.id)
        if prior is None or prior.availability == "unknown":
            continue
        lead = leads.get(p.id)
        market_player = market_players.get(p.id)
        market = (
            market_change(market_player, public.captured_at, history.day, 1)
            if public and market_player and market_player.name.casefold() == p.name.casefold()
            else None
        )
        news = relevant_news(lead, previous.pool_captured_at, now) if lead else None
        signal: Literal["became_available", "cleared_waivers", "new_reason_to_look"]
        if prior.availability == "rostered":
            signal = "became_available"
        elif prior.availability == "waiver" and p.availability == "free_agent":
            signal = "cleared_waivers"
        elif news or (market and market.delta_pp is not None and market.delta_pp > 0):
            signal = "new_reason_to_look"
        else:
            continue
        fit_row = ranked.get(p.id)
        score = fit_row.score if fit_row else None
        coordinates = fit_row.coordinates if fit_row else ()
        helpful = max(
            (c for c in coordinates if (c.weighted or 0) > 0),
            key=lambda c: c.weighted or 0,
            default=None,
        )
        harmful = min(
            (c for c in coordinates if (c.weighted or 0) < 0),
            key=lambda c: c.weighted or 0,
            default=None,
        )
        step: Literal["review", "check_at_clearance", "watch"] = "watch"
        if score is not None and score > 0 and (p.status or "").upper() not in UNAVAILABLE_STATUSES:
            if p.availability == "free_agent":
                step = "review"
            elif p.waiver_clear_at is not None and p.waiver_clear_at > now:
                step = "check_at_clearance"
        result.append(
            PickupSignal(
                p.id,
                p.name[:150],
                signal,
                available,
                p.waiver_clear_at,
                p.status,
                capture.pool_captured_at,
                previous.pool_captured_at,
                step,
                samples.get(p.id),
                score,
                helpful,
                harmful,
                games.get(p.id),
                market.delta_pp if market else None,
                market.previous_at if market else None,
                market.current_at if market else None,
                news,
                lead.role if lead and news and games_checked else None,
            )
        )
    result.sort(
        key=lambda p: (
            p.next_step == "watch",
            p.fit_score is None,
            -(p.fit_score or 0),
            p.signal == "new_reason_to_look",
            p.name.casefold(),
            p.player_id,
        )
    )
    return (
        tuple(result[:LIMIT]),
        sum(p.signal == "became_available" for p in result),
        sum(p.signal == "cleared_waivers" for p in result),
    )


def build_brief(
    saved: SavedSeason,
    team: SeasonTeam,
    history: InjuryHistory,
    now: datetime,
    ownership_ready: bool,
) -> MorningBrief:
    capture, *older = saved.captures
    day = local_date(now)
    game_day = day - timedelta(days=1)
    cutoff = morning_cutoff(now)
    earlier = [c for c in older if local_date(c.captured_at) < local_date(capture.captured_at)]
    prior = next((c for c in earlier if comparable(capture, c)), None)
    position = next(p for p in landscape(capture) if p.team_id == team.id)
    previous_position = (
        next((p for p in landscape(prior) if p.team_id == team.id), None) if prior else None
    )
    prior_rows = {c.category: c for c in standings(prior, team.id)} if prior else {}
    movements = []
    for rule, row in zip(capture.categories, standings(capture, team.id), strict=True):
        old = prior_rows.get(rule.code)
        verified = (
            old is not None
            and row.rank is not None
            and old.rank is not None
            and (row.reconciled is not False and old.reconciled is not False)
        )
        delta = difference(row.value, old.value) if verified and old else None
        ratio = bool(rule.numerator and rule.denominator)
        movements.append(
            CategoryMovement(
                row,
                difference(row.points, old.points) if verified and old else None,
                delta * 100 if ratio and delta is not None else delta,
                "percentage_points" if ratio else "count",
            )
        )
    movements.sort(key=lambda row: -abs(row.points_change or 0))

    game_at = capture.recent_captured_at
    games_checked = game_at is not None and cutoff <= game_at <= now and not capture.recent_error
    own = set(team.roster)
    names = {p.id: p.name for p in capture.players}
    covered = sum(h.complete and h.player_id in own for h in capture.recent_games)
    slate = {
        h.player_id: game_line(h.player_id, names[h.player_id], game)
        for h in capture.recent_games
        if games_checked and h.complete and h.player_id in names
        for game in sorted(h.games, key=lambda g: g.played_at)
        if local_date(game.played_at) == game_day
    }
    own_lines = sorted(
        (line for pid, line in slate.items() if pid in own),
        key=lambda line: (-(line.stats.get("MIN") or 0), line.player_id),
    )[:LIMIT]
    pool_at = capture.pool_captured_at
    pool_prior = next((c for c in earlier if c.pool_captured_at), None)
    availability: Literal["checked", "partial", "baseline", "unavailable"]
    pickups: tuple[PickupSignal, ...] = ()
    newly_available = cleared = None
    if not ownership_ready or pool_at is None or not cutoff <= pool_at <= now:
        availability = "unavailable"
    elif pool_prior is None:
        availability = "baseline"
    else:
        availability = (
            "checked" if capture.pool_complete and pool_prior.pool_complete else "partial"
        )
        pickups, newly_available, cleared = pickup_signals(
            capture,
            pool_prior,
            team,
            slate,
            history,
            now,
            games_checked,
        )
    notes = [
        "Standings movements compare saved ESPN credited totals across the displayed checks.",
        "Game lines show completed NBA games for players on the roster at the saved check.",
        "Pickup fit uses balanced seven-day observed per-game rates. Review any swap in My season.",
    ]
    if availability == "partial":
        notes.append("Incomplete pool. Counts cover players verified in both checks only.")
    if availability == "unavailable":
        notes.append("This morning's ownership check could not be verified. Recheck in My season.")
    if availability == "baseline":
        notes.append("A prior dated player-pool check is needed to detect availability changes.")
    if not games_checked:
        notes.append("Completed-game data for this brief could not be verified.")
    return MorningBrief(
        day,
        game_day,
        now,
        capture.league_id,
        capture.league_name[:150],
        capture.season,
        team.id,
        team.name[:150],
        capture.id,
        capture.captured_at,
        prior.captured_at if prior else None,
        position.rank,
        difference(previous_position.rank, position.rank) if previous_position else None,
        position.points,
        difference(position.points, previous_position.points) if previous_position else None,
        tuple(movements),
        game_at,
        ("checked" if covered == len(own) else "partial") if games_checked else "unavailable",
        covered if games_checked else None,
        len(own),
        tuple(own_lines),
        pool_at,
        pool_prior.pool_captured_at if pool_prior else None,
        availability,
        newly_available,
        cleared,
        pickups,
        history.latest.captured_at if history.latest else None,
        local_date(game_at) - timedelta(days=6) if games_checked and game_at else None,
        local_date(game_at) if games_checked and game_at else None,
        tuple(notes),
    )


class MorningBriefs:
    def __init__(self, season: "SeasonService") -> None:
        self.season = season

    def _history(self, selection: LeagueSelection) -> InjuryHistory:
        return (
            self.season.injuries.repository.history(selection.season)
            if self.season.injuries
            else InjuryHistory()
        )

    def publish(self, selection: LeagueSelection, saved: SavedSeason, now: datetime) -> None:
        capture = saved.captures[0]
        team = next((t for t in capture.teams if t.id == saved.preferences.team_id), None)
        if team is None or not morning_cutoff(now) <= capture.captured_at <= now:
            return
        repo = self.season.repository
        if repo.load_morning_brief(selection, team.id, local_date(now)) is not None:
            return
        brief = build_brief(saved, team, self._history(selection), now, True)
        if brief.availability_status != "unavailable" and brief.game_status != "unavailable":
            repo.save_morning_brief(brief)

    def _read(
        self,
        selection: LeagueSelection,
        now: datetime,
        ownership_ready: bool,
    ) -> MorningBriefResult:
        repo = self.season.repository
        saved = repo.load(selection)
        if not saved.captures:
            return MorningBriefResult(
                "unavailable", "Connect ESPN and sync to get league evidence."
            )
        capture = saved.captures[0]
        team = next((t for t in capture.teams if t.id == saved.preferences.team_id), None)
        if team is None:
            return MorningBriefResult("unavailable", "Choose My team in the local app.")
        sealed = repo.load_morning_brief(selection, team.id, local_date(now))
        brief = sealed or build_brief(saved, team, self._history(selection), now, ownership_ready)
        at = brief.availability_at
        current = bool(
            ownership_ready
            and at
            and brief.availability_status in {"checked", "partial"}
            and brief.observation_id == capture.id
            and timedelta(0) <= now - at <= timedelta(minutes=30)
        )
        return MorningBriefResult(
            "saved" if sealed else "preview",
            "Saved morning brief."
            if sealed
            else "Saved evidence available for today's brief so far.",
            brief,
            current,
        )

    async def read(self) -> MorningBriefResult:
        workspace = self.season.workspace
        selected = workspace.selection
        if selected is None:
            return MorningBriefResult("unavailable", "Save your league details in the local app.")
        sync = self.season.sync
        operation = self.season.operation
        ready = sync is None or sync.ownership_ready()
        try:
            result = await asyncio.to_thread(
                self._read,
                LeagueSelection(selected.league_id, ACTIVE_SEASON),
                datetime.now(UTC),
                ready,
            )
        except WorkspaceError:
            return MorningBriefResult("unavailable", "Saved season evidence could not be read.")
        if workspace.selection != selected:
            return MorningBriefResult(
                "unavailable", "The selected league changed. Try the brief again."
            )
        if result.availability_current and (
            workspace.connection != "connected"
            or operation is not self.season.operation
            or (sync is not None and not sync.ownership_ready())
        ):
            return MorningBriefResult(result.status, result.message, result.brief, False)
        return result
