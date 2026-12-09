"""Synthetic rated plays, daily standings and sourced news for the Today preview."""

from dataclasses import replace
from datetime import datetime, timedelta
from typing import Literal

from fantasy_ai.application.models import LeagueSelection
from fantasy_ai.application.season.daily_standings import DailyStandings, verified_standings, window
from fantasy_ai.application.season.injury_ports import InjuryHistory
from fantasy_ai.application.season.ports import SavedSeason
from fantasy_ai.domain.projections.player_information import (
    PlayerInformation,
    PlayerMetadata,
    PlayerNewsItem,
)
from fantasy_ai.domain.season.injuries import InjuryItem, InjurySnapshot, PublicPlayer, SourceCheck
from fantasy_ai.domain.season.models import (
    SeasonPlayer,
    SeasonPreferences,
    SeasonTeam,
    standings,
)
from fantasy_ai.domain.season.research import PlayerGame, PlayerGameHistory
from tests.season.test_service import capture

SELECTION = LeagueSelection(12345, 2027)
OWNER = "synthetic-team-0"
MOSS, STONE, LANE, NAZ, OG, ELLIS, WELLS, INJURED = (
    f"espn:player:{n}" for n in (601, 602, 603, 604, 605, 606, 607, 608)
)
KEYS = ("PTS", "REB", "AST", "STL", "BLK", "3PM", "FGM", "FGA", "FTM", "FTA")
Mode = Literal["current", "stale", "single", "empty", "partial", "close-lead"]


def fixture(now: datetime, mode: Mode = "current") -> tuple[SavedSeason, InjuryHistory]:
    at = now - (timedelta(hours=2) if mode == "stale" else timedelta(seconds=5))
    specs: tuple[tuple[str, str, tuple[str, ...], str | None, tuple[float, ...]], ...] = (
        (MOSS, "Riley Moss", ("PG", "SG"), OWNER, (9, 3, 2.4, 0.6, 0.2, 1.2, 3.1, 7, 1.8, 2)),
        (STONE, "Devon Stone", ("PF", "C"), OWNER, (12, 8, 1.5, 0.5, 2.3, 0.3, 4.7, 8, 2.3, 3)),
        (LANE, "Avery Lane", ("SF", "PF"), OWNER, (12, 4, 1.4, 0.7, 0.85, 1.6, 4.1, 9, 2.2, 3.1)),
        (NAZ, "Naz Reid (synthetic)", ("PF", "C"), OWNER, (19, 8, 4, 1.2, 2, 2.1, 7, 13, 3, 3.5)),
        (
            "espn:player:618",
            "Synthetic guard",
            ("PG", "SG"),
            OWNER,
            (24, 6, 8, 2, 1, 3, 8, 15, 5, 5.7),
        ),
        (
            OG,
            "OG Anunoby (synthetic)",
            ("SF", "PF"),
            "synthetic-team-1",
            (18, 5, 3, 2, 1, 2, 6, 12, 4, 4.4),
        ),
        (ELLIS, "Morgan Ellis", ("SF", "PF"), None, (11, 5, 1.6, 1.7, 1.6, 1, 4, 8.5, 2, 2.6)),
        (WELLS, "Drew Wells", ("SF", "PF"), None, (12, 4, 2.6, 1, 0.8, 1.4, 4.3, 9.1, 2, 2.4)),
        (
            "espn:player:609",
            "Casey Reed",
            ("PG", "SG"),
            None,
            (12, 3, 4.7, 0.9, 0.2, 1.4, 4.2, 8.4, 2.2, 2.4),
        ),
        (
            "espn:player:610",
            "Micah Bell",
            ("SF", "PF"),
            None,
            (17, 6, 2.7, 1.1, 0.9, 2, 6.2, 12, 2.6, 3),
        ),
        (
            "espn:player:611",
            "Taylor Kim",
            ("SG", "SF"),
            None,
            (13, 4, 2.5, 1.5, 0.4, 1.9, 4.7, 10, 1.7, 2),
        ),
        (
            "espn:player:612",
            "Robin Clark",
            ("PF", "C"),
            None,
            (10, 7, 1.4, 0.8, 1.5, 0.6, 4, 7.3, 1.4, 2.2),
        ),
        (
            "espn:player:613",
            "Cameron Shah",
            ("PG",),
            None,
            (14, 2, 3.9, 0.7, 0.1, 2.2, 5.1, 11, 1.6, 1.8),
        ),
        (
            "espn:player:614",
            "Jamie Park",
            ("SF", "PF"),
            None,
            (10, 5, 1.8, 1.4, 1.1, 0.9, 3.7, 8, 1.7, 2.1),
        ),
        (
            "espn:player:615",
            "Parker Fox",
            ("SG", "SF"),
            None,
            (11, 4, 1.7, 0.8, 0.5, 1.5, 4, 9, 1.5, 2),
        ),
        (
            "espn:player:616",
            "Reese Rivera",
            ("PG", "SG"),
            None,
            (10, 3, 3.2, 0.8, 0.2, 1.1, 3.7, 8, 1.5, 1.8),
        ),
        (
            "espn:player:617",
            "Lee Taylor",
            ("SF", "PF"),
            None,
            (12, 5, 3.3, 1.2, 0.8, 1.4, 4.8, 9.6, 1, 1.1),
        ),
    )
    if mode == "close-lead":
        # Every available player would give up the two-assist cushion in a Moss swap.
        specs = tuple(
            (pid, name, positions, owner, (*rates[:2], min(rates[2], 1.6), *rates[3:]))
            if owner is None
            else (pid, name, positions, owner, rates)
            for pid, name, positions, owner, rates in specs
        )
    players = tuple(
        SeasonPlayer(
            player_id,
            name,
            positions,
            owner,
            "OUT" if player_id == LANE else "ACTIVE",
            "rostered" if owner else "waiver" if player_id == ELLIS else "free_agent",
            at + timedelta(hours=18) if player_id == ELLIS else None,
        )
        for player_id, name, positions, owner, _ in specs
    )
    games = tuple(
        PlayerGameHistory(
            player_id,
            tuple(
                PlayerGame(
                    f"synthetic-{player_id}-{index}",
                    at - timedelta(hours=hours),
                    {**dict(zip(KEYS, rates, strict=True)), "MIN": 26 if index < 2 else 14},
                )
                for index, hours in enumerate((6, 28, 62, 87, 216, 288, 408, 480, 552, 624))
            ),
            complete=not (mode == "partial" and player_id == ELLIS),
            season_totals={key: value * 16 for key, value in zip(KEYS, rates, strict=True)}
            | {"GP": 16.0},
        )
        for player_id, _, _, _, rates in specs
    )

    base = {
        "PTS": 1330.0,
        "REB": 450.0,
        "AST": 300.0,
        "STL": 90.0,
        "BLK": 70.0,
        "3PM": 155.0,
        "FGM": 810.0,
        "FGA": 1680.0,
        "FTM": 327.0,
        "FTA": 410.0,
    }

    def team(number: int) -> SeasonTeam:
        team_id = f"synthetic-team-{number}"
        values = dict(base)
        if number:
            direction = number if number <= 6 else 6 - number
            positive = direction > 0
            for stat, higher, lower in (
                ("PTS", 38, 24),
                ("REB", 17, 15),
                ("AST", 15, 2 if mode == "close-lead" else 5),
                ("STL", 2, 10),
                ("BLK", 3, 7),
                ("3PM", 12, 8),
            ):
                values[stat] += direction * (higher if positive else lower)
            for makes, attempts, higher_rate, lower_rate in (
                ("FGM", "FGA", 0.004, 0.003),
                ("FTM", "FTA", 0.0055, 0.0025),
            ):
                rate = base[makes] / base[attempts] + direction * (
                    higher_rate if positive else lower_rate
                )
                values.update({makes: rate * 10000, attempts: 10000.0})
        return SeasonTeam(
            team_id,
            "Synthetic River City" if not number else f"Synthetic Club {number}",
            values,
            {},
            tuple(p.id for p in players if p.team_id == team_id),
        )

    observation = replace(
        capture(),
        id=f"synthetic-{mode}-{now.isoformat()}",
        league_name="Synthetic 2027 League",
        captured_at=at,
        scoring_period=60,
        teams=tuple(team(n) for n in range(12)),
        players=players,
        pool_captured_at=at,
        recent_captured_at=at,
        pool_complete=mode != "partial",
        waiver=replace(capture().waiver, faab=True, minimum_bid=0.0),
        recent_games=games,
    )
    this_morning = window(now)[0]
    if this_morning > now:
        this_morning = window(now - timedelta(days=1))[0]
    if mode == "stale":
        this_morning = window(this_morning - timedelta(days=1))[0]

    def daily(days_ago: int) -> DailyStandings:
        morning = window(this_morning - timedelta(days=days_ago))[0]
        daily_observation = replace(observation, captured_at=morning, scoring_period=60 - days_ago)
        own = daily_observation.teams[0]
        if days_ago:
            assists = 292.0 if mode == "close-lead" and days_ago == 3 else 294.0
            own = replace(own, values={**own.values, "STL": 69.0, "BLK": 62.0, "AST": assists})
            daily_observation = replace(
                daily_observation, teams=(own, *daily_observation.teams[1:])
            )
        verified = replace(
            daily_observation,
            teams=tuple(
                replace(
                    t,
                    category_points={
                        row.category: row.points
                        for row in standings(daily_observation, t.id)
                        if row.points is not None
                    },
                )
                for t in daily_observation.teams
            ),
        )
        result = verified_standings(verified)
        assert result is not None
        return result

    days: tuple[DailyStandings, ...]
    if mode == "close-lead":
        days = (daily(3), daily(1), daily(0))
    else:
        days = (daily(0),) if mode == "single" else (daily(2), daily(0))
    saved = SavedSeason(
        (observation,) if mode != "empty" else (),
        SeasonPreferences(1, OWNER, False),
        daily_first_date=days[0].date if mode != "empty" else None,
        daily_standings=days if mode != "empty" else (),
    )
    report_at = at - timedelta(hours=40)
    article_at = at - timedelta(hours=9)
    article = PlayerNewsItem(
        "synthetic-wells-story",
        "Drew Wells sees more minutes after Quinn Vale injury",
        "This report is a synthetic fixture.",
        article_at,
        None,
        "",
        "Synthetic player report",
    )
    wells_info = PlayerInformation(
        "607",
        PlayerMetadata("607", "Drew Wells", None, None, "SF", "Active", "", at),
        article,
        (),
        at,
        None,
        at,
    )
    injuries = InjurySnapshot(
        "synthetic-injury-snapshot",
        2027,
        at,
        (
            *(
                PublicPlayer(
                    p.id,
                    p.name,
                    "7" if p.id == WELLS else None,
                    p.positions,
                    15.0 if p.id in {MOSS, LANE} else 97.0 if p.team_id else 12.0,
                    at,
                )
                for p in players
            ),
            PublicPlayer(INJURED, "Quinn Vale", "7", ("SF",), None, None),
        ),
        (
            InjuryItem(
                "synthetic-out",
                LANE,
                "Avery Lane",
                "8",
                "Synthetic Club",
                "Out",
                "Synthetic injury status.",
                article_at,
                "",
                "Synthetic injury report",
            ),
            InjuryItem(
                "synthetic-opening",
                INJURED,
                "Quinn Vale",
                "7",
                "Synthetic Club",
                "Out",
                "Synthetic teammate injury.",
                report_at,
                "",
                "Synthetic injury report",
            ),
        ),
        (wells_info,),
        None,
        tuple(
            SourceCheck(key, "Synthetic " + key, at, at, None, "fixture", "")
            for key in ("news", "injuries", "market")
        ),
    )
    return saved, InjuryHistory(latest=injuries)
