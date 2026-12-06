# Today roster evidence and Mac review · December 6, 2026

The manager wants to tell whether their selected roto team needs a lineup change today and whether using a particular slot could help over the rest of the season. Fill the existing **Today → Roster check** and **My roster** surfaces in the approved Today layout. Preserve the waiver comparison, the ESPN fallback, and the current capture and authentication paths. The review stops at a tested, one-click, local demo using synthetic data.

## Evidence contract

| Question | Required grain and source | Current support |
| --- | --- | --- |
| Who is on my roster and which positions can they play? | League, season, team, player and saved capture time. | `mRoster` membership and `player.eligibleSlots` cross the existing normalized observation. The saved injury designation describes the player. |
| Where was a player assigned on a given league date? | Verified league, season, team, player, date in the league calendar, and assigned lineup slot, including bench and IR. The observation must preserve the actual date and source. | Unknown. `mRoster` collects the current roster and the reader reconciles provided scoring-period IDs. The checked-in `lineupSlotId` sample is synthetic with period 0. It cannot verify the date, assignment semantics or coverage in this league. |
| How many games have been credited against a season cap? | League, season, team, capped slot, as-of date, credited games and verified league maximum in the same units. A complete measured zero is valid. | Unknown. Saved `mTeam` category totals, `mSettings` rules, fixture roster slot counts and player NBA appearances do not establish either slot-level quantity. |
| How much capacity might the team use? | Remaining capacity needs both credited games and the cap. Projected pace additionally needs an explicit season horizon and defensible future usage by slot. | Unknown. Preserve actual usage, remaining capacity and projected pace as separate quantities. |

The supported season reader uses the allowlisted `mSettings`, `mTeam`, and `mRoster` views, the current player pool, and a separate recent-actuals read. The frozen `SeasonCapture` is the document persisted by `DuckDBSeasonRepository`. The existing archive period parameter alone does not verify dated assignments or credited usage. This slice adds no provider request, stored field, calculation or database migration. To populate these checks later, obtain sanitized evidence through the established read-only connection and verify the join to the selected league, team, roster date and slot before normalizing it into observations.

Roto capacity is season-long. A possible extra SF start helps if it uses SF capacity that would otherwise go unused or improves the alternative start it replaces. For example, with one SF game remaining and one comparable future start expected to fill it, adding a second opportunity does not add a credited game. If it replaces that start, compare the two contributions. A player qualified at SF and PF has options for assignment. That eligibility says nothing about their assignment, whether they played, or whether the league credited a game. Waiver comparison keeps its existing rate basis and explicit start assumptions.

## Review examples and acceptance

1. Open the installed Mac review app. It opens the compiled Angular app on a separate loopback port. The synthetic label stays visible. The demo serves local files and read-only fixture responses without reaching ESPN or the daily app.
2. Open **My roster** from Today. See an invented player with SF/PF eligibility and an injury designation. Starting, bench and IR assignments for Today remain unknown. Credited games, caps, remaining capacity and pace remain unknown. The live build retains the ESPN league link. The demo gives no path to a synthetic league on ESPN.
3. Return to Today, choose **Review waiver**, open the comparison, pick a possible replacement and go back through player evidence to Today. Comparison leaves future lineup usage unverified. The journey works at desktop and 390px, with keyboard activation and focus on the destination heading.
4. Open the demo with `?mode=stale` and `?mode=empty`. Stale observations keep dated membership and suppress a current waiver lead. Missing observations show the existing empty state and render no assignments, games or pace. Current, stale and missing evidence never relabel eligibility or player status as a slot, show numerical zero for missing usage, or imply additional usable starts.

## Mac review bundle

The installed **Fantasy Basketball Review.app** opens `http://127.0.0.1:8794/`. The review service stops after one hour without requests. Double-click the app again to reopen the review. The bundle shares neither storage nor credentials with the regular app. The demo covers the daily review path and the per-played-game comparison. Its browser policy restricts resources to loopback, and its fixture server accepts GET only.

To reproduce the bundle, build the frontend with `pnpm build` from `frontend/`, then run `node tools/today_review/package-mac.mjs` from the repository root. Use the same working Node 24 executable for the build and packaging. Packaging records the Node executable path on that Mac and puts the compiled files in the ignored `.app` bundle. Double-clicking needs neither a build step nor a league login.
