# Today UX audit · December 6, 2026

## December 6, 2026 · Angular verification

The production build and 194 Angular tests passed. The build reports an
initial bundle above its warning budget. Chrome 158 rendered the compiled app
with a loopback synthetic API at 1440px and 390px. The checks covered keyboard
search and focus, waiver detail and compare/back, collapsed evidence, standings,
Trending, and incomplete, stale, disconnected, quiet and setup states. Fixture
traffic was confined to loopback GET requests. A separate allowlisted GET-only
smoke against the existing local service returned saved season data and rendered
Today. Its private rows were excluded from screenshots and commit contents.
[Remaining parity work in priority order](implementation-plan.md#today-first-live-season--december-6-2026).

## December 6, 2026 · Implementation approval

Kang authorized Bob to approve the design on his behalf. Bob approved the action-first flow in preview commit `7ed388a` after reviewing its desktop and mobile captures, browser checks and ESPN evidence audit. The approved style baseline is `fantasy-analytics-v1`.

Implement Today, My roster, Waivers with Trending first, player search, the existing waiver comparison and a direct route to standings. Keep specialist workflows in More or disclosures. Compress the mobile header and place Data & connection in More. Use verified saved evidence, clearly label waiver processing separately from any claim cutoff, and link to ESPN for uncaptured lineup, IR and games-cap information. The synthetic examples of completed bids, Player Rater and a two-sided trade illustrate future parity. This approval covers the isolated Angular branch and verification with safe fixtures.

## Starting point at `199f5d5`

My season opens on available players ordered by ESPN roster-share movement. That works when the question is who is trending. When the question is what needs attention today, the screen starts with market ordering and a research list. Roster fit is below the list in a disclosure. Player search is inside a filter disclosure scoped to that list. The comparison flow is reached from selected players, and the app puts standings and injury opportunities beside category focus. The manager must work out which tool answers the question before they can make a decision. The November Trending-first workflow remains useful once the manager chooses to browse waivers. [Angular shell](../frontend/src/app/app.html) · [My season](../frontend/src/app/season/season-page.html) · [Player and roster research](../frontend/src/app/season/season-recommendations.html) · [November approval](ux-design-brief-2026-11-14.md)

The workspace hierarchy is driven by Angular component state. `app.routes.ts` declares an empty route array. With a league configured, the launcher opens **My season** on **Available players → Trending**. Team fit and All targets share that list. League standings opens Landscape. Injury opportunities opens a separate view within My season. Compare moves accepts waiver alternatives against a named replacement. Watchlist is a My season action. **Draft** opens **Auction companion** or **Prepare**. **History** opens **My profile**, **Competitor teams**, or **League comparison**. **Data & connection** lives in the shell with sync, sources, team selection and pickup rules. [Workspace state](../frontend/src/app/app.ts) · [Season state](../frontend/src/app/season/season-page.ts) · [Comparison template](../frontend/src/app/season/season-alternatives.html) · [Routes](../frontend/src/app/app.routes.ts)

## Which checks can stay in the app

| Recurring decision | Supported by the current checkout | What still needs ESPN or additional evidence |
| --- | --- | --- |
| What changed, and is there a deadline? | Saved credited standings and roster/availability snapshots, dated injury and news evidence, and an exact waiver processing timestamp for a captured player when ESPN supplies it. The existing Codex morning brief compares compatible dated standings, samples completed NBA game lines and surfaces dated pickup signals, subject to coverage. | Dated starting, bench and IR slots, verified lineup-lock timestamps and today’s set-lineup check. The adapter retains `lineupLocktimeType` as a rule and saves roster member IDs, so it cannot infer a lock timestamp or player’s assigned slot. A waiver event from the returned pool is a scoped next deadline. |
| An injured starter opens minutes. Can I claim the replacement, and what has the league paid? | Injury opportunities links dated changes to possible beneficiaries, shows observed games/minutes and separates market movement from category fit. The private pool supplies ownership and waiver status when captured. League rules include FAAB, minimum bid and remaining budget when returned. | A fresh observed status and processing time still fall short of verifying all acquisition constraints. The live reader has no completed claim ledger or losing-offer feed. The historical `mTransactions2` probe counts a period-one sample while leaving execution and completeness unverified. Budget spent is aggregate. A bid suggestion needs comparable, verified league offers plus current constraints and a reviewed method. ESPN is where the league move is submitted. |
| Keep Naz or make a move? | Saved roster/player research, category fit and named add/drop comparison on the same basis. The app can show rates per played game and scenario totals from explicitly supplied starts. Shot makes and attempts are available where captured. | No captured league-specific Player Rater or two-team trade workflow in this checkout. Candidate search across saved players is feasible from existing player identities with coverage labels. Showing what both managers gain needs current roster and category context for each team, same-window contributions and eligibility evidence. The preview demonstrates the presentation with a fixed illustrative pair. |
| Improve stocks, assists and percentages without wasting games? | Current category totals, ranks and adjacent gaps or leads. Ratio gaps use credited makes and attempts and can be shown in percentage points. Per-game swap contributions and existing standings can answer the first part. | Measured positional cap pace requires verified caps for each slot, dated credited games by slot and a known elapsed/remaining horizon. The code does not retain those inputs. Today’s lineup needs the dated slot evidence above. Keep both unknown and avoid a projected standings or usable-start claim. |

The evidence boundary follows the live adapter, normalized snapshot, HTTP views and archive probe. [live adapter](../src/fantasy_ai/infrastructure/espn_season.py) · [saved league fields and gap calculation](../src/fantasy_ai/domain/season/models.py) · [live HTTP interface](../src/fantasy_ai/interfaces/http/season_api.py) · [injury UI](../frontend/src/app/season/season-injuries.html) · [archive capability probe](../src/fantasy_ai/infrastructure/history_gateway.py) · [morning brief](in-season-mcp.md).

The audit covers checked-in product code, runbook and approved designs at `199f5d5`. It makes no claim about what the ESPN site or an uncollected ESPN endpoint could provide. The private league, local database, credentials and separate trade/waiver engine worktree were outside the audit.

## Proposed daily path

**Today → Review waiver → Compare with keeping Reed.** Start with the next saved waiver event and one reason to look. Show the observed role change, timing and one historical claim with the winning and losing offers. Keep the proposed pickup conditional on eligibility and let the manager compare it with keeping a named player. A dated role observation is useful even when the timeline or claim status is too incomplete for a recommendation. With no new action, identify the channels checked and keep lineup/cap gaps visible.

| Placement | Existing capability in the proposed navigation |
| --- | --- |
| **Today** | A direct link opens **League standings** and the current landscape. Current category gaps and vulnerable leads appear alongside the day’s decision. |
| **My roster** | Saved membership and a direct route to player evidence. **Review roster fit** remains an optional disclosure. |
| **Waivers** | The November-approved **Trending** entry, with **Team fit**, **All targets**, player filters and **Ranking options** still reachable in the same workflow. **Injury opportunities** is also linked from waiver research. |
| **Compare moves** | **Keep roster** and a named alternative. The source window, projections and manual start scenarios stay opt-in. Existing waiver alternatives remain accessible from the approved workflow. The illustrated trade is a fixed synthetic pair. |
| **More → Research** | **Injury opportunities**, **Watchlist** and dated player research, plus the category playbook and scenario research from the full landscape. |
| **More → Draft** and **More → History** | **Prepare**, **Auction companion**, **My profile**, **Competitor teams** and **League comparison**. |
| **Data & connection** | Existing shell utility for source dates, setup, recovery, team settings, sync controls and pickup rules. |

The page uses the shared `showcase-theme.css` and `fantasy-analytics-v1`. It adds a sticky daily navigation and persistent search to the existing light shell. The action spans the main column so the layout reads in the same order on desktop and mobile.

### Review the local preview

Open [Today preview](today-preview.html) in Chrome. The three preview assets and the shared stylesheet should remain together in `docs/`. No launcher, server, account, or network request is needed. Start on **Review waiver**, then compare with keeping Reed and go back. Search for **Naz**, select **Micah Bell**, and read each team’s gain and cost. Open **League standings** from Today. Use **Data & connection → Try a preview state** to review quiet, incomplete, stale, offline/failed and first-launch states.

Production wiring after approval can reuse the morning brief’s dated movement and pickup signals, the season view’s credited league/roster context, injury/trend reads and the existing one-for-one waiver comparison. The daily view would use per-source freshness with presence checks for observed fields. The standalone HTML has a fixed two-team trade example and no trade integration. Bid guidance, populated Player Rater, slot assignments, cap pace and projected outcomes remain withheld until their inputs are verified. ESPN remains the place to submit transactions under the read-only scope.

### Verification

Chrome 158 opened the local HTML directly at 1440px and 390px. The browser checks covered the priority waiver path and back navigation, keyboard search and focus, roster news, Trending access, one-click standings, both sides of the trade example, collapsed disclosures and stale, offline, incomplete, quiet and first-launch states. No HTTP requests or browser errors occurred in the new preview, and all preview links resolve to local files. The browser checks used a temporary profile. The production launcher, live ESPN and the separate trade environment were outside verification.
