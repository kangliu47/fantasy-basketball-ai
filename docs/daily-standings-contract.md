# Daily standings snapshots · 2026-12-07

**Decision.** Use the existing league trend to answer “How is our roto position
changing over time?” with comparable morning samples of posted ESPN standings.
This is descriptive, not a score forecast, a player attribution, or an official
finalization timestamp. Preserve the independent live roster, move research, and
injury checks.

- One immutable first successful read per league, provider season, and New York
  calendar date. Aim for 5:45 a.m. every day (including weekends), retry no more
  often than every 15 minutes until 9 a.m. exclusive. No retroactive fetches. App
  service, awake Mac, and an active ESPN session are required. Retry is persisted;
  restart cannot reset the backoff or rewrite a point. If automatic refresh is
  disabled, don't attempt; the gap stays visible. No new background daemon.
- Two existing ESPN views only, settings and team standings. Require matching
  scoring periods, the declared full team count, supported roto categories, and
  agreement with reported points for every category and team. Keep the actual
  capture time and provider scoring period as evidence. ESPN does not attest via
  these views that all previous games were processed; don't label samples as final.
- Save category totals in original units (percentages as fractions), ranks,
  points, neighboring gaps, and shooting makes/attempts for the full league.
  Use existing category calculation and average-tie rules. Do not store rosters,
  player pool, game logs, settings envelopes, or credentials.
- Keep earlier observed history as the existing latest saved capture per date
  before activation. Afterwards, no manual or research capture fills a missing
  morning point. Do not interpolate or seed from the current standings.
- Two additive local tables, with no changes to historical rows or schema-version
  bump. The existing connection lock serializes writes. The previous app remains
  able to read its original tables with the new tables present; rollback needs no
  database restore and must not remove pilot observations.

**Verification.** Test DST and cutoff boundaries, same-day idempotence and restart
backoff, soft failure and disconnected states, weighted ratio evidence, older
captures, and live-refresh independence. Verify the local launch on the existing
loopback entry point. After one week check the dates, failures, data footprint and
credential availability before relying on the chart every morning.
