"""Render only the display model. The browser needs no script or API access."""

from datetime import datetime
from html import escape

from .evidence import EASTERN, Category, Dashboard, Waivers


def _time(value: datetime) -> str:
    eastern = value.astimezone(EASTERN)
    text = eastern.strftime("%b %-d, %Y · %-I:%M %p %Z")
    return f'<time datetime="{eastern.isoformat()}">{text}</time>'


def _amount(value: float) -> str:
    return f"{value:,.2f}".rstrip("0").rstrip(".")


def _section(anchor: str, title: str, content: str) -> str:
    return (
        f'<section class="showcase-card" aria-labelledby="{anchor}">'
        f'<h2 id="{anchor}">{title}</h2>{content}</section>'
    )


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
        f"<li><strong>{escape(p.name)}</strong><span>{p.status}</span></li>"
        for p in sorted(data.roster, key=lambda item: item.name.casefold())
    )
    roster = (
        f"<details><summary>Saved roster · {len(data.roster)} of {data.roster_size} players"
        f'</summary><ul class="roster-list">{roster_rows}</ul></details>'
        if roster_rows
        else "<p>Saved roster details are unavailable.</p>"
    )
    return _section(
        "today",
        "Today",
        '<p class="muted">Starts, bench, IR slots and lineup locks are unverified. '
        "Check ESPN for lineup assignments.</p>" + updates + callout + roster,
    )


def _gap(row: Category, value: float | None, label: str) -> str:
    if value is None:
        return ""
    quantity = f"{_amount(value * 100)} pp" if row.code.endswith("%") else _amount(value)
    return f"<span>{quantity} {label}</span>"


def _standings(data: Dashboard) -> str:
    rank = f"#{_amount(data.rank)} of {data.teams}" if data.rank is not None else "Rank unavailable"
    points = f"{_amount(data.points)} roto pts" if data.points is not None else "Points unavailable"
    rows = []
    for row in data.categories:
        if row.rank is None:
            result = '<span class="muted">Rank and gaps unavailable</span>'
        else:
            bar = data.teams + 1 - row.rank
            gaps = _gap(row, row.gap, "to tie above") + _gap(row, row.lead, "lead below")
            result = (
                f"<span>#{_amount(row.rank)}</span>"
                f'<meter aria-hidden="true" min="0" max="{data.teams}" value="{bar}"></meter>'
                f'<div class="gaps">{gaps}</div>'
            )
        rows.append(f'<div class="category"><dt>{row.code}</dt><dd>{result}</dd></div>')
    return _section(
        "standings",
        "Roto standings",
        f'<p class="position"><strong>{rank}</strong><span>{points}</span></p>'
        '<p class="muted">Saved category ranks and gaps · pp = percentage points</p>'
        f'<dl class="categories">{"".join(rows)}</dl>',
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
        freshness = (
            "Recent roster check" if data.roster_current else "Live roster status unverified"
        )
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
