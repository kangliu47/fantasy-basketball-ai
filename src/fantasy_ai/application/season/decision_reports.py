"""Conditional waiver shortlist using the named move's category arithmetic."""

from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta
from typing import Literal

from fantasy_ai.application.season.decision_news import DecisionNews
from fantasy_ai.application.season.move_models import MoveLens, PairAssessment
from fantasy_ai.application.season.move_reports import supports_move_categories
from fantasy_ai.application.season.waiver_protection import (
    WAIVER_POLICY_VERSION,
    DropReview,
    WaiverScreen,
    claim_blocker,
    observed_available,
    roster_owners,
)
from fantasy_ai.domain.season.fit_evidence import FitEvidence
from fantasy_ai.domain.season.models import SeasonCapture, SeasonPlayer, SeasonStanding, SeasonTeam
from fantasy_ai.domain.season.move_comparison import (
    CategoryChange,
    Start,
    category_changes,
    threatened_leads,
)

ASSUMED_STARTS = 3
LENSES: tuple[MoveLens, ...] = ("overall", "stocks", "protect", "injury")
WEIGHTS: dict[MoveLens, dict[str, tuple[float, float]]] = {
    "overall": {},
    "stocks": {"STL": (8, 8), "BLK": (8, 8), "AST": (1, 2)},
    "protect": {"AST": (5, 10), "FG%": (3, 6), "FT%": (3, 6)},
    "injury": {},
}


@dataclass(frozen=True)
class RankedSwap:
    add_id: str
    add_name: str
    drop_id: str
    drop_name: str
    positions: tuple[str, ...]
    availability: Literal["free_agent", "waiver"]
    waiver_clear_at: datetime | None
    sample_games: int
    drop_sample_games: int
    assessment: PairAssessment
    hold_at_starts: int | None
    opening: DecisionNews | None


@dataclass(frozen=True)
class DecisionResult:
    state: Literal["ready", "partial", "stale", "unavailable"]
    message: str
    signature: str | None = None
    shortlists: dict[MoveLens, tuple[RankedSwap, ...]] = field(default_factory=dict)
    news: tuple[DecisionNews, ...] = ()
    news_checked_at: datetime | None = None
    added_starts: int = ASSUMED_STARTS
    dropped_starts: int = ASSUMED_STARTS
    pool_at: datetime | None = None
    actual_start: str | None = None
    actual_end: str | None = None
    considered_pickups: int = 0
    observed_pickups: int = 0
    drop_reviews: dict[str, DropReview] = field(default_factory=dict)
    policy_version: str = WAIVER_POLICY_VERSION


def _weight(row: CategoryChange, lens: MoveLens) -> float:
    return WEIGHTS[lens].get(row.category, (1, 1))[int((row.delta or 0) < 0)]


def _impact(row: CategoryChange, lens: MoveLens) -> float:
    if not row.delta:
        return 0.0
    distance = row.gap_up if row.delta > 0 else row.buffer_down
    if distance is None:
        return 0.0
    scaled = min(1, abs(row.delta) / distance) if distance > 0 else 1.0
    return scaled * _weight(row, lens)


def pair_score(rows: tuple[CategoryChange, ...], lens: MoveLens) -> float | None:
    if not rows or any(
        row.delta is None
        or row.credited is None
        or (row.gap_up is None and row.buffer_down is None)
        for row in rows
    ):
        return None
    return sum(_impact(row, lens) if (row.delta or 0) > 0 else -_impact(row, lens) for row in rows)


def assess_pair(rows: tuple[CategoryChange, ...], lens: MoveLens) -> PairAssessment:
    score = pair_score(rows, lens)
    verdict: Literal["review", "hold", "unavailable"] = (
        "hold"
        if threatened_leads(rows)
        else "unavailable"
        if score is None
        else "review"
        if score > 1e-9
        else "hold"
    )

    def influential(sign: int) -> tuple[CategoryChange, ...]:
        return tuple(
            sorted(
                (row for row in rows if row.delta is not None and sign * row.delta > 1e-9),
                key=lambda row: (-_impact(row, lens), row.category),
            )[:2]
        )

    return PairAssessment(verdict, influential(1), influential(-1))


def build_decisions(
    capture: SeasonCapture,
    team: SeasonTeam,
    standings: tuple[SeasonStanding, ...],
    source: FitEvidence,
    signature: str,
    news: tuple[DecisionNews, ...],
    news_checked_at: datetime | None,
    screen: WaiverScreen,
    *,
    now: datetime,
    ownership_usable: bool,
) -> DecisionResult:
    def result(
        state: Literal["ready", "partial", "stale", "unavailable"],
        message: str,
        shortlists: dict[MoveLens, tuple[RankedSwap, ...]] | None = None,
        considered_pickups: int = 0,
        observed_pickups: int = 0,
    ) -> DecisionResult:
        return DecisionResult(
            state,
            message,
            signature,
            news=news,
            news_checked_at=news_checked_at,
            pool_at=capture.pool_captured_at,
            actual_start=source.actual_start.isoformat() if source.actual_start else None,
            actual_end=source.actual_end.isoformat() if source.actual_end else None,
            shortlists=shortlists or {},
            considered_pickups=considered_pickups,
            observed_pickups=observed_pickups,
            drop_reviews=screen.drops,
        )

    if (
        not ownership_usable
        or capture.pool_error
        or any(
            at is None or not timedelta(0) <= now - at <= timedelta(minutes=30)
            for at in (capture.captured_at, capture.pool_captured_at)
        )
    ):
        return result("stale", "Recheck roster and waiver ownership before ranking swaps.")
    if (
        not supports_move_categories(capture)
        or not standings
        or any(row.reconciled is False or row.rank is None for row in standings)
    ):
        return result("unavailable", "The saved standings cannot support this roto ranking.")
    if (
        capture.recent_error
        or source.source_captured_at is None
        or not (timedelta(0) <= now - source.source_captured_at <= timedelta(hours=48))
    ):
        return result("unavailable", "Current recent-game rates are unavailable. Check data.")

    games = {sample.player_id: sample.games or 0 for sample in source.players}
    roster = tuple(
        p
        for p in capture.players
        if (review := screen.drops.get(p.id)) is not None
        and review.state == "fringe"
        and games.get(p.id, 0) >= 2
    )
    owners = roster_owners(capture)
    available = tuple(p for p in capture.players if observed_available(p, owners))
    if not roster:
        return result(
            "unavailable",
            "Hold. No drop cleared the roster-value screen with enough recent games.",
            observed_pickups=len(available),
        )
    openings = {entry.player_id: entry for entry in news if entry.kind == "opening"}
    best: dict[MoveLens, list[tuple[float, RankedSwap]]] = {lens: [] for lens in LENSES}
    considered = 0
    for add in available:
        if (
            games.get(add.id, 0) < 2
            or add.id not in screen.candidates
            or claim_blocker(capture, add, now)
            or add.availability not in {"free_agent", "waiver"}
        ):
            continue
        chosen: dict[MoveLens, tuple[float, str, tuple[CategoryChange, ...]]] = {}
        complete = False
        for drop in roster:
            if screen.pair_blocker(capture, add, drop.id):
                continue
            rows = category_changes(
                capture,
                team,
                (Start(drop, ASSUMED_STARTS),),
                (Start(add, ASSUMED_STARTS),),
                saved_standings=standings,
            )
            if threatened_leads(rows):
                continue
            for lens in LENSES:
                if lens == "stocks" and not {"SF", "PF"}.intersection(add.positions):
                    continue
                if lens == "injury" and add.id not in openings:
                    continue
                value = pair_score(rows, lens)
                if value is None:
                    continue
                complete = True
                old = chosen.get(lens)
                if value > 1e-9 and (old is None or (-value, drop.id) < (-old[0], old[1])):
                    chosen[lens] = value, drop.id, rows
        considered += complete
        for lens, (value, drop_id, rows) in chosen.items():
            best[lens].append(
                (
                    value,
                    RankedSwap(
                        add.id,
                        add.name,
                        drop_id,
                        next(p.name for p in roster if p.id == drop_id),
                        add.positions,
                        "waiver" if add.availability == "waiver" else "free_agent",
                        add.waiver_clear_at,
                        games[add.id],
                        games[drop_id],
                        assess_pair(rows, lens),
                        None,
                        openings.get(add.id),
                    ),
                )
            )

    by_id = {player.id: player for player in capture.players}
    shortlists = {}
    for lens, options in best.items():
        shortlists[lens] = tuple(
            _with_hold_threshold(option, lens, capture, team, standings, by_id)
            for _, option in sorted(
                options,
                key=lambda item: (
                    -(item[1].opening.minutes_change or 0)
                    if lens == "injury" and item[1].opening
                    else 0,
                    -item[0],
                    item[1].add_name.casefold(),
                    item[1].add_id,
                ),
            )[:10]
        )
    partial = not capture.pool_complete or considered < len(available)
    if not any(shortlists.values()):
        message = "Hold. No screened pair improved fit while preserving current category leads."
    else:
        message = (
            "Fringe swaps ranked within the covered pool. Waiver claims assume zero FAAB."
            if partial
            else "Fringe swaps ranked against Keep. Waiver claims assume zero FAAB."
        )
    return result(
        "partial" if partial else "ready",
        message,
        shortlists=shortlists,
        considered_pickups=considered,
        observed_pickups=len(available),
    )


def _with_hold_threshold(
    option: RankedSwap,
    lens: MoveLens,
    capture: SeasonCapture,
    team: SeasonTeam,
    standings: tuple[SeasonStanding, ...],
    by_id: dict[str, SeasonPlayer],
) -> RankedSwap:
    for starts in range(ASSUMED_STARTS - 1, -1, -1):
        rows = category_changes(
            capture,
            team,
            (Start(by_id[option.drop_id], ASSUMED_STARTS),),
            (Start(by_id[option.add_id], starts),),
            saved_standings=standings,
        )
        if starts == 0 or assess_pair(rows, lens).verdict == "hold":
            return replace(option, hold_at_starts=starts)
    return option
