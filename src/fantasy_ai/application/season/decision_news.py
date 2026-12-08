"""Decision signals from existing saved observations. This module does no collection."""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from typing import Literal

from fantasy_ai.application.season.injury_ports import InjuryHistory
from fantasy_ai.domain.season.injuries import discover
from fantasy_ai.domain.season.models import SeasonCapture, SeasonTeam

NewsKind = Literal["availability", "return", "role", "opening"]
UNAVAILABLE = {
    "out",
    "doubtful",
    "questionable",
    "day-to-day",
    "day_to_day",
    "suspended",
    "ir",
    "injury_reserve",
}
CURRENT = {"active", "available", "healthy", "normal"}


@dataclass(frozen=True)
class DecisionNews:
    player_id: str
    player_name: str
    kind: NewsKind
    reported: str
    implication: str
    attribution: str
    at: datetime
    source_url: str | None
    minutes_change: float | None = None


def decision_news(
    capture: SeasonCapture, team: SeasonTeam, history: InjuryHistory, now: datetime
) -> tuple[tuple[DecisionNews, ...], datetime | None]:
    snapshot = history.latest
    if not snapshot or not timedelta(0) <= now - snapshot.captured_at <= timedelta(hours=24):
        return (), None

    checked = {
        check.key
        for check in snapshot.checks
        if check.succeeded_at
        and not check.error
        and timedelta(0) <= now - check.succeeded_at <= timedelta(hours=24)
    }
    if "injuries" not in checked:
        return (), None
    players = {
        p.id: p
        for p in capture.players
        if (p.team_id == team.id and p.id in team.roster)
        or (p.team_id is None and p.availability in {"free_agent", "waiver"})
    }
    prior = {item.player_id: item for item in history.day.injuries} if history.day else {}
    lineup: dict[str, DecisionNews] = {}
    for item in sorted(
        snapshot.injuries, key=lambda item: item.published_at or snapshot.captured_at
    ):
        player = players.get(item.player_id)
        at = item.published_at
        if (
            player is None
            or player.team_id != team.id
            or item.player_name.casefold() != player.name.casefold()
            or at is None
            or not timedelta(0) <= now - at <= timedelta(hours=24)
        ):
            continue
        status = item.status.casefold()
        previous = prior.get(item.player_id)
        if status in UNAVAILABLE:
            kind: NewsKind = "availability"
            implication = "An active start may need attention. The saved data has no lineup slot."
        elif (
            status in CURRENT
            and previous
            and previous.status.casefold() in UNAVAILABLE
            and history.day
            and history.day.captured_at < snapshot.captured_at
        ):
            kind = "return"
            implication = "Review activation if he is benched or in IR. The saved data has no slot."
        else:
            continue
        lineup[player.id] = DecisionNews(
            player.id,
            player.name,
            kind,
            f"Reported {item.status}.",
            implication,
            item.attribution,
            at,
            item.source_url,
        )

    roles = []
    if "news" in checked:
        for lead in discover(
            snapshot, replace(capture, players=tuple(players.values())), history.day, history.week
        ):
            role = lead.role
            if (
                lead.player_id in lineup
                or role.before_minutes is None
                or role.after_minutes is None
                or min(role.before_games, role.after_games) < 2
                or role.after_minutes - role.before_minutes < 5
            ):
                continue
            injured = next(
                (
                    item
                    for item in lead.injuries
                    if item.status.casefold() in {"out", "doubtful"}
                    and item.published_at
                    and item.published_at == role.report_at
                    and timedelta(0) <= now - item.published_at <= timedelta(hours=48)
                ),
                None,
            )
            if (
                injured is None
                or injured.published_at is None
                or not any(
                    article.published_at is not None
                    and injured.published_at <= article.published_at <= now
                    and injured.player_name.casefold()
                    in f"{article.headline} {article.summary}".casefold()
                    for article in lead.news
                )
            ):
                continue
            player = players[lead.player_id]
            if player.status and player.status.casefold() in UNAVAILABLE:
                continue
            roles.append(
                DecisionNews(
                    player.id,
                    player.name,
                    "role" if player.team_id == team.id else "opening",
                    f"{injured.player_name} reported {injured.status}. "
                    f"{player.name} averaged {role.after_minutes:.1f} minutes in "
                    f"{role.after_games} games after the saved report, up from "
                    f"{role.before_minutes:.1f} in {role.before_games} before.",
                    "Review the rotation when the teammate returns. Future minutes are unverified.",
                    injured.attribution,
                    injured.published_at,
                    injured.source_url,
                    role.after_minutes - role.before_minutes,
                )
            )
    roster_news = sorted(lineup.values(), key=lambda row: row.at, reverse=True)
    roles.sort(key=lambda row: (-(row.minutes_change or 0), row.player_id))
    return (*roster_news, *roles), snapshot.captured_at
