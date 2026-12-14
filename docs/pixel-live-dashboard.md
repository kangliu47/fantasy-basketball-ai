# Pixel live dashboard

December 13, 2026. The existing Pixel-only Tailscale Serve page brings the
approved Today workflow to a phone. It shows the saved roster and dated
availability evidence, roto rank and five category gaps, and the existing
overall waiver decision. This is a companion to the Mac app's ongoing syncs.
At 390 pixels the Today, Standings, and Waivers links and the saved roster
disclosure work without script. The page uses the Today preview's shared theme.

## Mac and phone workspace release · December 13, 2026

On the Mac, open **More → Phone view** to launch the read-only workspace in a
new tab. The public entry contract in `frontend/src/app/core/phone-workspace.json`
supplies the Mac link and the phone service default port. The same version is
embedded in the Angular link and the phone document for release checks. The
private Serve hostname and selected league and team remain local launch
configuration.

The phone keeps its Today, Standings and Waivers views. Under Standings,
**Daily roto trend** shows up to seven calendar dates from the saved desktop
trend, with a daily change when consecutive dates both have scores.
**Other scoring categories** adds credited NBA scoring points, rebounds and
threes. These use the same saved category places and gaps as the five focus
categories. All of this comes from the existing production season read; no
provider call or second storage path is needed.

Build the Angular production assets and the audited phone archive from the
same clean checkout, using `pnpm --dir frontend build` and the archive command
below. Check Angular's `build-info.json` and the matching phone entry contract
on staging. A Mac static-only rollout stages new content-hashed files alongside
the existing build, saves the old index and build metadata, then replaces the
entry files atomically. The running backend, current ESPN session and existing
storage can continue serving. Leave the previous hashed assets available to open
tabs. Deploy the new phone archive on the existing dedicated launch job and
keep its previous archive. Verify the Mac link in an actual browser and test
the private phone entry at both 320 and 390 pixels before calling the release
complete. If the paired check fails, restore the saved Mac index and metadata
and the previous phone archive, then restart only the dedicated phone job.

## Standings and roster review · December 13, 2026

The phone view now gives league place and season roto score separate labels.
The single rank track covers first through last place. The chase and defense
numbers next to it are differences in saved roto scores. In the category
table, every row keeps its own units and compares the closest distinct results.
A tie represents a shared ordinal in the display, retains fractional roto
points and makes the existing zero gap visible. Missing comparisons stay
unavailable, including a leaderboard based on incomplete scores. The folded
leaderboard uses rank and points, with the selected team marked.

The folded roster shows ESPN eligibility, saved statuses and completed
NBA-game averages over the seven-day source window with its check time and
coverage. Player locks and dated lineup assignments remain unverified. The
desktop shows a single-category comparison and a separate daily roto score
trend. It had no crossed category rank bars. Neither desktop chart is in the
scope of the phone correction.

QA compares the visible HTML to the saved capture at 320, 390 and desktop
widths. It checks the score sum, ordinal placement, neighboring score
differences, credited stats, percentage-point gaps, anonymous leaderboard
and dated roster averages. Synthetic tests cover first and last place, tied
places with fractional category points, a tiny positive shooting gap,
incomplete standings, and stale or unmatched evidence.

## Evidence and access

The dashboard can request four fixed GET routes on the Mac app at
`127.0.0.1:8765`. Health verifies the app identity. Season verifies the
operator-configured league, live season and selected team before reading their
saved roto evidence. A recent roster check can request the saved Today decision
for that same scope and observation signature. Category research supplies
recent NBA-game averages only when its timestamp and seven-day window agree
with the latest saved recent-game observation. Only verified roster members
are included. A waiver candidate also needs
matching saved ownership and availability, a current pool timestamp, a reviewed
drop and a review verdict from the existing engine. Partial coverage remains
visible. Category gaps compare with the nearest distinct team above and below.
Shooting gaps are in percentage points. Saved capture and report times use
New York time. The current roster and ownership indicators follow the existing
Today 30-minute and New York calendar-day checks. The browser can reload the
saved page at any time.

Today lists saved roster statuses. Dated starter, bench and IR slots and player
lock times are unavailable from the current saved read. Waiver processing and
claim cutoff are separate. A processing time is shown only when verified by
the saved decision and player observation. The dashboard never turns a shortlist
into a required move.

The dashboard runs separately on loopback. Serve supplies tailnet access using
the existing Pixel-only policy. Keep its same host and `:8443` mapping to
`127.0.0.1:8798`. The family shelf uses `:8444` and loopback `:8799`.
The phone receives rendered HTML and local CSS, and no provider session,
private owner data, league/team identifiers, scripts or external assets. All
routes reject methods other than GET and HEAD. The only paths are `/`,
`/health`, the two fixed CSS assets, and an empty favicon response. Responses
carry a private no-store cache policy and a restrictive content security policy.

## Build and stage

Use the Mac app's Python 3.12 executable or another local Python 3.12 executable.
Set `PIXEL_PY`, `PIXEL_HOST`, `PIXEL_LEAGUE`, `PIXEL_SEASON` and
`PIXEL_TEAM` to the local installation's values. The host is the existing
private Serve hostname without scheme or port. Scope values are numeric.
From the checkout:

```sh
mkdir -p work/pixel
"$PIXEL_PY" -B -m tools.build_pixel_dashboard work/pixel/dashboard.pyz
"$PIXEL_PY" -I -B work/pixel/dashboard.pyz --port 8808 --host "$PIXEL_HOST" \
  --league "$PIXEL_LEAGUE" --season "$PIXEL_SEASON" --team "$PIXEL_TEAM"
```

Choose an unused loopback staging port. On the Mac, open
[the staging dashboard](http://127.0.0.1:8808/) at a 390-pixel width. Verify the
real saved timestamp, current roster coverage, scored standings and the waiver
state. The stage health URL is [this loopback check](http://127.0.0.1:8808/health).
The page itself verifies the saved read. A health check only verifies the
dashboard listener. Stop staging with Ctrl+C.

## Mac service

Install the audited archive into
`~/Library/Application Support/Fantasy Basketball Pixel Live/dashboard.pyz`
with owner-only permissions. The dedicated per-user launch agent
`local.fantasy-basketball-pixel-live` runs the archive with the staging
arguments and `--port 8798`. Use absolute interpreter and archive paths and
separate arguments in the launch agent. Set RunAtLoad. Keep the synthetic pilot
directory and its original script as the same-port fallback.

For initial cutover, verify port 8798 is served by the original Pixel Pilot
`serve.py`. Stop solely that listener and bootstrap the dashboard agent.
Verify [the local dashboard](http://127.0.0.1:8798/) and
[its health route](http://127.0.0.1:8798/health), then check the
`https://<private-serve-host>:8443/` entry point. Check the Mac app's health
and the `:8444` shelf separately. Tailscale Serve mappings and policy need no
changes. On the Pixel, open the same saved URL over Tailscale and tap Today,
Standings, Waivers and Saved roster. If the Mac cannot reach the Pixel-restricted
route on its own, verify the remote entry point from the Pixel.

To replace the bundle, stage and verify the replacement first. Keep the previous
archive in the same private directory, replace the active archive atomically,
and restart only this dashboard:

```sh
launchctl kickstart -k "gui/$(id -u)/local.fantasy-basketball-pixel-live"
```

Verify the local dashboard again. If it fails and a previous bundle worked,
restore that archive atomically and repeat the kickstart. To return to the
original pilot, unload only this job, confirm 8798 is free, and run the preserved
pilot with its documented foreground start:

```sh
launchctl bootout "gui/$(id -u)/local.fantasy-basketball-pixel-live"
lsof -nP -a -iTCP:8798 -sTCP:LISTEN
cd "$HOME/Library/Application Support/Fantasy Basketball Pixel Pilot"
"$PIXEL_PY" -I -B "$PWD/serve.py"
```

Confirm the synthetic pilot at 8798 before ending rollback. If rollback should
survive sign-in, move the live agent's plist out of LaunchAgents after unloading.
