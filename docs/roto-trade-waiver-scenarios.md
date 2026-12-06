# Named roto trade and waiver scenarios

Decision contract · December 6, 2026

## Decision and interface

Compare keeping both rosters with a named 1-for-1 or 2-for-2 offer. My team can
also compare one named add/drop on its own or stack it with the trade. The
decision is which offer to investigate given current category gaps, under a
seven-day scenario with manually specified credited starts.

Get the configured live scope from `get_in_season_outlook`. Pass its `context`
to `compare_in_season_moves` in the existing season MCP. Identify players by
saved ESPN ID or unique exact display name, ignoring case. The counterparty
is the single observed owner of the players My team would receive. Each
traded player requires 0–7 integer `starts_if_kept` and `starts_if_traded`.
The add/drop requires distinct players and 0–7 `added_starts` and
`dropped_starts`. Both start counts describe the same seven-day scenario.
Select recent production over 7, 15 or 30 calendar days, or saved projections.
The recent window measures evidence and is independent of the starts horizon.

The response returns keep versus trade for both teams and keep versus add/drop
or combined trade plus add/drop for My team. In a stacked scenario, trade
alone keeps the proposed drop and the combined branch replaces those starts.
Each player occupies a single move role. League ownership must agree with the
saved rosters. A pickup must appear as a free agent or on waivers with no
roster owner. A waiver claim remains conditional on clearing before the assumed
starts and applicable lineup locks.

## Evidence and quantities

- Use the configured active-season observation, reviewed team selection, saved
  roster and player pool, player positions and current category gaps. Return the
  observation ID, authority timestamps, sample bounds and player game counts.
  If the signature changes or a refresh runs during the read, get a new outlook.
- Select one shared rate source for both teams. Multiply per-played-game rates
  by explicit starts. No recent/projection fallback. Missing data for a positive
  start count stays null by category. Zero starts contribute zero by assumption.
  A partial pool supports an explicitly observed available row for dated research.
- For PTS, REB, AST, STL, BLK and 3PM, report the scenario-minus-keep difference
  in native counts. Equal starts for each player across the two trade branches
  make those trade deltas equal and opposite between teams. Unequal starts can
  give both teams a gain or loss in the same category.
- For FG% and FT%, independently add each branch's makes and attempts to that
  team's already credited makes and attempts, then divide. Return the credited,
  keep and alternative contributions, branch rates and the difference in
  percentage points. Counts already credited stay in both branches. Each branch
  includes only affected future starts. Unlisted future contributions are held
  out of both branches, so the rates are conditional and do not forecast the
  endpoint. Current category gaps/buffers are labeled separately.
- Ownership uses a 30-minute freshness threshold for the saved roster and pool.
  The credited baseline and recent production use 48 hours and projections use
  seven days. These are report review thresholds. A failed current ownership
  check, missing/future timestamp or older input is flagged, and dated evidence
  can still support conditional arithmetic. Missing, incomplete or failed
  production collection has its own coverage flags.
- Saved ESPN player positions and lineup-lock rules are context. Verified
  available starting slots, remaining game caps and positional pace are absent
  from the current normalized evidence, so this version returns null and leaves
  start feasibility unverified. ESPN Player Rater is separate market context.
  Its source is ESPN Player Rater and its value, window and capture time are
  null until verified saved evidence exists. ADP and roster share are separate.

## Review prompts and boundaries

Use each team's saved gap/buffer to identify an exchange worth testing. Start
with one named offer and check the receiving positions and starts in ESPN.
For waiver candidates, use the existing category rankings and then compare a
named pickup. The comparison provides no inferred willingness, automatic
candidate search, availability prediction, lineup optimization or guaranteed
roto points. The read uses the running loopback app and the existing repository
lock. No provider collection, auth changes, transaction, outreach or write.

## Acceptance tests

- A synthetic equal-start trade shifts a 3PM lead into STL/BLK and loses AST.
  A separately rostered add/drop protects AST in the combined result. A user
  can reduce starts to reflect one SF slot and overpaced C/PG. The report keeps
  those slot and pace constraints unverified and shows the supplied starts.
- FG% and FT% differences use both teams' credited volume and both hypothetical
  volumes. Starts below a team's rate can reduce that rate even when they add
  positive counts. Vary starts and verify signed marginal production.
- Verify 1-for-1, 2-for-2, standalone and stacked add/drop, equal-start symmetry,
  and no duplicated player starts. Reject ambiguous names, wrong or conflicting
  owners, unobserved waiver rows and stale context. Flag dated ownership and
  unknown waiver timing. Keep absent or incomplete rates and market data null.
- Discover the tool via the registered STDIO module and exercise the MCP call
  through the real loopback route handler with synthetic saved observations.
