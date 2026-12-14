"""Render only the display model. The browser needs no script or API access."""

from datetime import datetime
from html import escape

from .contract import VERSION
from .evidence import (
    EASTERN,
    FOCUS_CATEGORIES,
    Category,
    Dashboard,
    LeagueBoard,
    Place,
    RosterPlayer,
    RotoDay,
    Waivers,
)


def _time(value: datetime) -> str:
    eastern = value.astimezone(EASTERN)
    text = eastern.strftime("%b %-d, %Y · %-I:%M %p %Z")
    return f'<time datetime="{eastern.isoformat()}">{text}</time>'


CATEGORY_LABELS = {
    "STL": ("Steals", "steal", "steals"),
    "BLK": ("Blocks", "block", "blocks"),
    "AST": ("Assists", "assist", "assists"),
    "FG%": ("FG%", "pp", "pp"),
    "FT%": ("FT%", "pp", "pp"),
    "PTS": ("Scoring points", "point", "points"),
    "REB": ("Rebounds", "rebound", "rebounds"),
    "3PM": ("Threes made", "three", "threes"),
}


def _amount(value: float) -> str:
    if 0 < value < 0.01:
        return "&lt;0.01"
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def _roto_points(value: float) -> str:
    return f"{_amount(value)} roto {'pt' if value == 1 else 'pts'}"


def _ordinal(value: int) -> str:
    suffix = {1: "st", 2: "nd", 3: "rd"}.get(value % 10, "th")
    return f"{value}{'th' if 11 <= value % 100 <= 13 else suffix}"


def _rank(place: Place) -> str:
    return ("Tied " if place.tied else "") + _ordinal(place.first)


def _section(anchor: str, title: str, content: str) -> str:
    return (
        f'<section class="showcase-card" aria-labelledby="{anchor}">'
        f'<h2 id="{anchor}">{title}</h2>{content}</section>'
    )


def _roster_row(player: RosterPlayer, has_games: bool) -> str:
    eligible = " / ".join(player.positions)
    status = f"{player.status} · Eligible {eligible}" if eligible else player.status
    sample = player.sample
    detail = ""
    if has_games:
        if sample is None:
            detail = '<small class="muted">Recent game sample unavailable</small>'
        elif sample.games == 0:
            detail = '<small class="muted">0 games in the saved window</small>'
        else:
            games = f"{sample.games} {'game' if sample.games == 1 else 'games'}"
            minutes = [f"{_amount(sample.minutes)} MIN"] if sample.minutes is not None else []
            rates = [f"{_amount(value)} {label}" for label, value in sample.rates]
            detail = f'<small class="sample">{" · ".join([games, *minutes, *rates])}</small>'
    return f"<li><strong>{escape(player.name)}</strong><span>{status}</span>{detail}</li>"


def _today(data: Dashboard) -> str:
    flags = [player for player in data.roster if player.flagged]
    if flags:
        heading = "Check flagged players" if data.roster_current else "Saved roster flags"
        bullets = "".join(
            f"<li><strong>{escape(p.name)}</strong><span>{p.status}</span></li>" for p in flags
        )
        callout = f'<h3>{heading}</h3><ul class="roster-list">{bullets}</ul>'
    elif data.roster and all(player.status == "Active" for player in data.roster):
        label = "No injury or availability flags in the saved statuses."
        callout = f"<p>{label}</p>"
    else:
        callout = "<p>Some roster statuses are missing from the saved check.</p>"

    updates = "".join(
        f'<p class="update"><strong>{escape(name)}</strong><br>{note}<br>{_time(at)}</p>'
        for name, note, at in data.news
    )
    roster_rows = "".join(
        _roster_row(p, data.games is not None)
        for p in sorted(data.roster, key=lambda item: item.name.casefold())
    )
    if data.games:
        start = data.games.start.strftime("%b %-d")
        end = data.games.end.strftime("%b %-d")
        sample_count = sum(p.sample is not None and p.sample.games > 0 for p in data.roster)
        rates_note = (
            f'<p class="muted sample-note">Completed NBA games · {start}–{end} · '
            f"{sample_count} of {data.roster_size} with recent rates<br>"
            f"Averages per game · Checked {_time(data.games.checked_at)}</p>"
        )
    else:
        rates_note = '<p class="muted">Saved recent game rates are unavailable.</p>'
    roster = (
        f"<details><summary>Saved roster · {len(data.roster)} of {data.roster_size} players"
        f'</summary>{rates_note}<ul class="roster-detail">{roster_rows}</ul></details>'
        if roster_rows
        else "<p>Saved roster details are unavailable.</p>"
    )
    return _section(
        "today",
        "Today",
        updates
        + callout
        + roster
        + '<p class="muted lineup-note">Check ESPN for dated start, bench and IR assignments, '
        "player locks and games remaining by slot.</p>",
    )


def _rank_track(place: Place, teams: int) -> str:
    if teams > 24:
        return ""
    ticks = "".join(
        '<span class="here"></span>' if place.first <= i <= place.last else "<span></span>"
        for i in range(1, teams + 1)
    )
    return (
        f'<div class="rank-track" aria-hidden="true"><div class="rank-ticks">{ticks}</div>'
        f'<div class="rank-ends"><span>1st</span><span>{_ordinal(teams)}</span></div></div>'
    )


def _board(league: LeagueBoard) -> str:
    own = next((entry for entry in league.entries if entry.mine), None)
    rank = f"{_rank(own.place)} of {league.teams}" if own else "League place unavailable"
    score = _amount(league.score) if league.score is not None else "Unavailable"
    summary = (
        f'<div class="scoreboard"><div><span>League place</span><strong>{rank}</strong></div>'
        f"<div><span>Season roto score</span><strong>{score}</strong></div></div>"
        '<p class="muted score-note">Roto score adds the points earned from each category rank.</p>'
    )
    if own is None:
        return summary + '<p class="muted">A complete league leaderboard is unavailable.</p>'

    scores = {entry.points for entry in league.entries}
    above = min((pts - own.points for pts in scores if pts > own.points), default=None)
    below = min((own.points - pts for pts in scores if pts < own.points), default=None)
    chase = _roto_points(above) if above is not None else "No higher score"
    defend = _roto_points(below) if below is not None else "No lower score"
    tied = '<p class="tie-note">Tied at this score · 0 roto pts apart</p>' if own.place.tied else ""
    return (
        summary
        + _rank_track(own.place, league.teams)
        + tied
        + f'<dl class="score-gaps"><div><dt>To tie score above</dt><dd>{chase}</dd></div>'
        f"<div><dt>Lead over score below</dt><dd>{defend}</dd></div></dl>"
    )


def _leaderboard(league: LeagueBoard) -> str:
    if not league.entries:
        return ""
    rows = "".join(
        f'<tr{" class=mine" if row.mine else ""}><th scope="row">{_rank(row.place)}'
        f"{' · My team' if row.mine else ''}</th><td>{_amount(row.points)}</td></tr>"
        for row in league.entries
    )
    return (
        "<details><summary>League leaderboard</summary>"
        '<table class="league-table" aria-label="League leaderboard"><thead><tr>'
        '<th scope="col">Place</th><th scope="col">Season roto score</th></tr></thead>'
        f"<tbody>{rows}</tbody></table></details>"
    )


def _gap(row: Category, value: float | None, *, edge: bool, side: str) -> str:
    if row.place is None or (value is None and not edge):
        return "Unavailable"
    if value is None:
        return f"No team {side}"
    ratio = row.code.endswith("%")
    _, singular, plural = CATEGORY_LABELS[row.code]
    unit = singular if value == 1 else plural
    return f"{_amount(value * 100 if ratio else value)} {unit}"


def _category_row(row: Category, team_count: int) -> str:
    label = CATEGORY_LABELS[row.code][0]
    value = (
        (f"{_amount(row.value * 100)}%" if row.code.endswith("%") else _amount(row.value))
        if row.value is not None
        else None
    )
    notes = [f"{value} credited"] if value is not None else []
    if row.place is not None:
        notes.append(_rank(row.place))
        if row.points is not None:
            notes.append(_roto_points(row.points))
        if row.place.tied:
            notes.append("0 gap at tie")
    note = f"<small>{' · '.join(notes)}</small>" if notes else ""
    up = _gap(row, row.gap, edge=row.place is not None and row.place.first == 1, side="above")
    down = _gap(
        row, row.lead, edge=row.place is not None and row.place.last == team_count, side="below"
    )
    return f'<tr><th scope="row">{label}{note}</th><td>{up}</td><td>{down}</td></tr>'


def _category_table(categories: tuple[Category, ...], teams: int, label: str) -> str:
    rows = "".join(_category_row(row, teams) for row in categories)
    return (
        f'<table class="category-table" aria-label="{label}"><thead><tr>'
        '<th scope="col">Category</th><th scope="col">To tie above</th>'
        '<th scope="col">Lead below</th></tr></thead>'
        f"<tbody>{rows}</tbody></table>"
    )


def _trend(trend: tuple[RotoDay, ...]) -> str:
    rows = []
    for day in trend:
        label = day.date.strftime("%b %-d")
        points = _amount(day.points) if day.points is not None else "No saved score"
        change = "—"
        if day.change is not None:
            sign = "+" if day.change > 0 else "−" if day.change < 0 else ""
            change = sign + _amount(abs(day.change))
        rows.append(
            f'<tr><th scope="row"><time datetime="{day.date.isoformat()}">{label}</time></th>'
            f"<td>{points}</td><td>{change}</td></tr>"
        )
    if not rows or all(day.points is None for day in trend):
        content = '<p class="muted">No saved daily roto scores in this window.</p>'
    else:
        content = (
            '<p class="muted">Up to seven calendar days of saved league scores. '
            "Changes require scores on consecutive days.</p>"
            '<table class="trend-table" aria-label="Saved daily roto scores"><thead><tr>'
            '<th scope="col">Date</th><th scope="col">Roto score</th>'
            '<th scope="col">Daily change</th></tr></thead>'
            f"<tbody>{''.join(rows)}</tbody></table>"
        )
    return f"<details><summary>Daily roto trend</summary>{content}</details>"


def _standings(data: Dashboard) -> str:
    focus = tuple(row for row in data.categories if row.code in FOCUS_CATEGORIES)
    rest = tuple(row for row in data.categories if row.code not in FOCUS_CATEGORIES)
    other_table = ""
    if rest:
        other_table = (
            "<details><summary>Other scoring categories</summary>"
            + _category_table(rest, data.league.teams, "Other category gaps")
            + "</details>"
        )
    return _section(
        "standings",
        "Roto standings",
        _board(data.league)
        + "<h3>Category gaps</h3>"
        + _category_table(focus, data.league.teams, "Category gaps")
        + '<p class="muted standings-note">Gaps compare the next distinct result. '
        "Ties split the category points for the places shared. "
        "Shooting gaps use unrounded rates, in percentage points (pp).</p>"
        + _leaderboard(data.league)
        + _trend(data.trend)
        + other_table,
    )


def _waivers(waivers: Waivers) -> str:
    swap = waivers.swap
    if swap is None:
        content = f"<h3>No verified move to make</h3><p>{waivers.reason}</p>"
    else:
        assert waivers.added_starts is not None and waivers.dropped_starts is not None
        availability = (
            f"Waiver processing {_time(swap.clearing_at)} · Claim cutoff unavailable"
            if swap.clearing_at
            else "Free agent in the saved check"
        )
        content = (
            f"<h3>Review {escape(swap.add)}</h3><p>Drop candidate · {escape(swap.drop)}</p>"
            f'<p class="muted">{availability}</p>'
            f"<p>Compared over seven days with {waivers.added_starts} pickup starts and "
            f"{waivers.dropped_starts} starts if you keep the drop candidate. {waivers.reason}</p>"
        )
    if waivers.partial:
        content += '<p class="muted">Waiver coverage is partial.</p>'
    return _section("waivers", "Waivers", content)


def render(data: Dashboard | None, *, error: bool = False) -> bytes:
    if data is None:
        title = "Saved league data is unavailable" if error else "Waiting for a saved league check"
        content = _section(
            "today",
            title,
            "<p>Reload once the Mac app is available and has saved a league check.</p>"
            '<a class="showcase-button retry" href="/">Reload page</a>',
        )
        source = "ESPN · Mac app"
        nav = ""
    else:
        freshness = "Recent roster check" if data.roster_current else "Saved roster and standings"
        source = f"ESPN · Saved {_time(data.saved_at)}"
        nav = (
            '<nav aria-label="League dashboard"><a href="#today">Today</a>'
            '<a href="#standings">Standings</a><a href="#waivers">Waivers</a></nav>'
        )
        content = f'<p class="freshness">{freshness}</p>'
        content += _today(data) + _standings(data) + _waivers(data.waivers)

    return f"""<!doctype html>
<html lang="en" data-ui-style="fantasy-analytics-v1">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow, noarchive">
  <meta name="fantasy-phone-workspace" content="{VERSION}">
  <title>Fantasy Basketball</title>
  <link rel="stylesheet" href="/showcase-theme.css">
  <link rel="stylesheet" href="/dashboard.css">
</head>
<body>
  <header class="showcase-header">
    <span class="showcase-brand">Fantasy Basketball</span>
    <span class="showcase-status"><i></i>Read-only</span>
  </header>
  <main class="showcase-page">
    <h1 class="showcase-title">My team</h1>
    <p class="source">{source}</p>
    {nav}
    {content}
  </main>
</body>
</html>
""".encode()
