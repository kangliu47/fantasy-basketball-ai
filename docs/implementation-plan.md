# Implementation plan

## December 13, 2026 · Mac and phone workspace integration

Release More → Phone view with the phone's dated roto scores and other
scoring categories. Build from the same reviewed checkout, verify the
paired contract at staging, and promote the Mac static files and separate
phone archive with rollback. Test both live entry points.
[Release contract](pixel-live-dashboard.md).

## December 13, 2026 · Pixel standings and roster review

Compare the rendered Pixel page with its saved values at 320, 390 and desktop
widths. Show league place, season roto score and the gaps in their own units.
Fold the unnamed leaderboard and dated roster rate details into the existing
dashboard. Stage on loopback before an atomic bundle replace and restart of
the Pixel dashboard job. Keep its previous bundle for rollback.
[Dashboard runbook](pixel-live-dashboard.md).

## December 13, 2026 · Private Pixel dashboard

Verify Today, standings and the covered waiver decision at 390 px using the
Mac app's saved live evidence. Stage on its own loopback port and replace only
the Pixel pilot listener after checks, with the synthetic pilot kept for
rollback. The phone follows the existing Tailscale Serve URL.
[Dashboard runbook](pixel-live-dashboard.md).

## December 8, 2026 · Waiver drop protection

The saved Today report applies the [roster-value and waiver-cost screen](waiver-drop-protection.md)
before seven-day category fit ranks each swap. It uses the same saved ownership,
longer-window played games, public roster-share observations and reviewed
projections as the existing season reads. Manual comparisons retain conditional
results with safeguards and leave two-sided trades independent. No schema or
provider write changes are required.

## Today decisions and waiver pairs · December 8, 2026 preview

Approved for isolated preview. Today leads with scored movement, chase and
defend gaps, a conditional waiver decision and sourced lineup news when
available. The four waiver lenses lead to an exact named comparison and
support a two-sided one-for-one example. Review the shared starts and ranking
assumptions, evidence gaps and desktop/phone checks before any release.
[Preview contract](qa/2026-12-07-today-decision-first.md)

## Morning standings snapshots — December 7, 2026

Verify the 5:45–9 a.m. Eastern chart-only collection window, no duplicates on
restart, original history preserved, and no fabricated data on missed mornings.
Pilot on the local Mac and check coverage after one week.
[Decision contract](daily-standings-contract.md).

## Named roto scenarios through MCP — December 6, 2026

Compare 1-for-1 and 2-for-2 offers, standalone add/drop and a stacked move
using saved season evidence and user-supplied starts. Verify both teams' eight
categories, volume-weighted shooting, ownership, dated coverage and nulls
through synthetic saved reads and the season MCP. Use the existing category
rankings for finding waiver names. [Scope and tests](roto-trade-waiver-scenarios.md).

## Today roster evidence and Mac review — December 6, 2026

The existing roster views distinguish eligible positions and injury status from
dated assignments. They report unknown season-long credited games, maximums,
remaining games and projected pace. The next evidence milestone needs a
sanitized read through the established ESPN path with verified league, team,
date and credited slot coverage. In the meantime, the compiled Mac demo supports
the Today, roster and waiver comparison journey with invented data.
[Evidence contract and demo](today-roster-evidence-contract.md).

## Today-first live season — December 6, 2026

The approved daily flow leads from a saved morning signal or roster exception to
player evidence and the existing waiver comparison. A direct standings link
opens detailed credited totals. More keeps injury opportunities, Watchlist,
Draft, History and Data & connection reachable. See the [approved UX audit](today-ux-audit-2026-12-06.md).

Remaining ESPN parity, in priority order:

1. Capture dated lineup and IR assignments, actual lock times and the credited
   games and verified caps by slot. Those would let Today distinguish a lineup
   task from a status warning and show measured cap pace.
2. Verify the actual claim submission cutoff and an auditable completed FAAB
   report with winning and losing offers. Review comparable bids and acquisition
   rules before adding bid guidance.
3. Verify league-specific Player Rater and its category and time basis so it can
   appear alongside team fit with its own source label.
4. Wire a named two-sided trade comparison after both rosters, eligible slots,
   same-window contributions and each team’s category context can be verified.
   Keep waived-player add/drop comparisons usable on their existing evidence.

## Codex morning brief — November 21, 2026

Publish one local brief from the first qualifying morning sync. Verify credited
standings deltas, New York game dates, explicit availability transitions, public
trend leads, partial sources, retry behavior and a saved-only MCP round trip.
Use the existing collection schedule and decision flow in My season. Evaluate
daily email after checking that the morning evidence is consistently useful.
[Morning brief contract](in-season-mcp.md#morning-brief).

## Current-season waiver candidates — November 14, 2026, latest

Replace the eager alphabetical waiver list with a loading status and saved
season evidence. Exercise the pending, ready and failed reads and retain a
player-specific injury lead before its first recorded game.

## Actionable sync warnings — November 14, 2026, latest

Remove NBA Official from the live interface and sync coordinator. Keep ordinary
unverified player-list coverage in help and surface concrete interruptions and
inconsistencies with a recovery entry to Data & connection. Verify both a normal
ESPN response without a total and a partial read with repeated pages.

## Trending-first My season — November 14, 2026, latest

Implement the [approved My season design](ux-design-brief-2026-11-14.md) on a
branch from the verified remote main baseline. Reuse saved public evidence,
per-game fit, move calculations and the shared sync coordinator. Keep Draft and
History directly reachable. Verify routine pickup decisions, market and fit
ordering, source and focus retention, incomplete evidence, and stale ownership
and watch recovery with synthetic fixtures.

Verification passed 551 Python tests, 193 Angular tests and the production build.
Browser testing used the production bundle, an isolated synthetic DuckDB database
and fake readers. It covered signed trends and missing data, injury and role
evidence, category focus, comparing with keeping the roster, watch saves, stale
ownership and the shared team settings. The existing local ESPN session stayed
open during verification.

## Unified current-season sync — November 8, 2026, latest

Implement the approved global Sync data flow with the user's correction:
minimal visible copy, icon-assisted status, accessible tooltip help and collapsed
source details. Keep current ownership before dependent injury/market/news
research, preserve complete saved observations on failure/cancel, reject stale
selections, and coordinate existing background checks. Preserve source bounds,
fit formulas, manual projection/archive scope and all private-session boundaries.

Use the existing repositories and shared connection lock without migration.
Propagate new evidence to open lists, roster/comparison choices and player-news
cache; retain notes and saved watches. Saved GETs remain provider-free. See the
[decision contract](data-sync-design.md) and
[delivery record](qa/2026-11-08-data-sync-delivery.md).


## Injury opportunities — November 7, 2026, latest

Implemented the approved compact desktop mode inside Waiver targets, source
attribution / collection details, Python-only candidate rules, source-isolated
refresh/cancel, saved market baselines, reviewed-change filtering and existing
comparison/watch handoffs. Added explicit source/version watch context, a backed-up
schema-v10 migration and bounded while-running public checks following the first
explicit collection. No model/API-token dependency, paid data subscription,
external notification, mobile flow or ESPN write is introduced.

Real public-source validation returned 1,100 identities across 30 NBA teams,
1,100 dated percentage levels and 91 injury entries; 89 matched ID/name/team and
the remaining two stayed unlinked. The official NBA directory returned 403 to
local HTTP. Its adapter retains an honest unavailable/last-good state; report
PDFs remain review evidence rather than automatically linked absence records.
History starts at collection; ownership changes need comparable saved endpoints.
Claim cutoffs, verified absence splits and recovery predictions remain unavailable.

Validation and local activation are recorded in
[delivery evidence](qa/2026-11-07-injury-opportunities-delivery.md). Existing user
edits and prior observations are preserved. No commit, PR or publication is part
of this local feature delivery.

## Recent-game collector repair — October 28, 2026, latest

The user reported unknown GP/minutes and unranked players, then selected
“Diagnose and fix the collector (Recommended).” Bounded saved-state and public
source diagnostics separated a working connection from incomplete samples.
Fixed literal empty daily stat objects invalidating otherwise GP-reconciled
histories. Preserve unknown data, event/date guards, actuals-only rates and all
ranking formulas; no frontend changes or new collection policy are introduced.

Added 15 synthetic regression cases; 111 relevant season/MCP/HTTP/probe checks
passed, with lint and strict type checks. Public-source spot verification through
the corrected reader and existing fit calculations recovered usable samples for
both reported players. Reloaded the verified local backend after graceful shutdown;
the saved observation remains intact. Its memory-only session is cleared, so the
user must Connect ESPN and choose Live season → Data & settings → Refresh data
to persist new corrected evidence. No private league refresh or observation rewrite
was performed by the repair. See [verification](qa/2026-10-28-recent-game-empty-records.md).

## In-season MCP outlook and ranking implementation — October 25, 2026, latest follow-up

The user requested implementation of the in-season guide and selected
“Outlook + rankings first (Recommended)” in the scope popup. Delivered the separate
saved-read MCP proxy, typed local facade, application composition/currency guards,
source references, overall/category rankings, inverse category roster ordering,
explicit filters and bounded cursor pages. Reuse the existing actuals/projection,
priority and fit formulas. No new UI flow or mock is needed for this slice.

Stop at these two tools plus synthetic parity/security/regression checks and
[setup documentation](in-season-mcp.md). No collection, note writes, client
configuration changes, commit, PR or merge is included. The rest of the
[design catalog](in-season-mcp-design.md) remains future work. See
[delivery evidence](qa/2026-10-25-in-season-mcp.md). This supersedes the prior
release's design-only status for these two tools.

## Reviewed release delivery — October 25, 2026, latest follow-up

The user resumed delivery and authorized security review, commit, PR and merge
into remote main. The [release review](qa/2026-10-25-release-security-review.md)
records dependency remediation, boundary checks and validation. The
[in-season MCP design](in-season-mcp-design.md) is included as a future implementation
handoff only; no proposed tools are registered by this release. Earlier paused
handoff records below describe the state before this authorization.

## Streamlined live-season workflow implementation — October 25, 2026, latest follow-up

The user approved the [reviewed mock](season-workflow-preview.html) with “This
is good, go ahead and implement.” Production now opens on League landscape,
with current league heatmap, category actions and a visible scenario. Targets
inherit source/window, approach and extra category focus; both lists use common
signed bars and keep missing samples unranked. Independent alternatives compare
against one explicit replacement, per game by default or under explicit manual
seven-day starts. Watch notes retain focus and comparison units. Data & settings
owns refresh, connection, team and rules. See [delivery evidence](qa/2026-10-25-season-workflow-delivery.md).
No ESPN transaction or PR publication is authorized by this follow-up.

## Streamlined live-season workflow review — October 25, 2026, latest

The user paused PR preparation to annotate the live interface, then requested
the heatmap/category plan as the first tab, scenario-driven target ranking and
alternative comparisons. Confirmed one named replacement shared by separate
candidate alternatives. The [new synthetic preview](season-workflow-preview.html)
and [decision contract](season-workflow-design.md) show the proposed navigation,
fit bars, explanations and settings separation. Mock approval and implementation are recorded above; publication remains paused.

## ESPN-first fit implementation — October 24, 2026, latest follow-up

The user approved the reviewed preview with “Go ahead and implement.” Both
lists and optional move research now share selected ESPN actuals (default) or a
separate projection baseline. Source metadata and GP/minutes accompany typed
results; Angular cancels stale source/window reads and retains investigation
drafts. Watch notes preserve exact actual bounds and evidence-policy version;
legacy projection context remains readable. Current priorities and fit arithmetic
are preserved. See the [approved contract](outlook-live-fit-design.md) and
[delivery evidence](qa/2026-10-24-espn-first-fit-delivery.md).

## ESPN-first fit proposal — October 24, 2026, latest

User confirmation: rank on current ESPN actuals first over the selected 7/15/30
days, with GP/minutes visible and projections separate. The
[method contract](outlook-live-fit-design.md) extends the existing saved-game
window path to holistic per-game fit, retaining current league priorities and
explicit same-basis comparison assumptions. The
[synthetic preview](outlook-live-fit-preview.html) shows the basis/window controls,
rate comparison and missing-sample behavior within the approved navigation.
Production was unchanged during method/flow review. Approval and implementation
are recorded above. See
[review evidence](qa/2026-10-24-espn-first-fit-mock.md).

## Shortlist-first Outlook implementation — October 24, 2026, latest follow-up

The user approved the revised mock with “Approve this flow and implement it.”
Outlook now defaults to immediate waiver and roster rankings. Domain coordinates
are shared by gross player discovery and the preserved net-move calculation;
a saved-only typed player-fit API supports both populations. The focused detail
supports Previous/Next, eight-category explanations, dated recent evidence/news,
retained drafts and optional comparison. Watch context distinguishes player
research from complete moves, including selected-roster research notes.

[Amendment 84](PRD.md) and the [contract](outlook-shortlist-design.md) authorize
only this reviewed flow. The [delivery record](qa/2026-10-24-shortlist-first-delivery.md)
records tests, rollout and limitations. No roster transaction, background monitor
or new forecast model is introduced.

## Shortlist-first Outlook review — October 24, 2026, latest

User feedback: the implemented math works, but the initial screen does not lead
with an immediately useful waiver ranking or an ordered roster review. Confirmed
per-game team fit first, with optional replacement/starts later. A new
[shared-theme mock](outlook-shortlist-preview.html) and
[decision contract](outlook-shortlist-design.md) propose two immediate lists and a
focused sequential investigation view. This is a material flow revision, so the
existing application remains unchanged pending explicit mock approval. Review
[evidence](qa/2026-10-24-shortlist-first-mock.md) records the bounded checks.

## Overall waiver fit delivery — October 24, 2026, latest follow-up

The user approved the reviewed direction and requested implementation.
`domain/season/recommendations.py` computes complete signed net-rate fit against
current league geometry. A saved-only application/HTTP use case validates source
currency, own-roster replacement and manual assumptions. Outlook adds Overall fit
beside By category, with strategy/starts, priorities, filtered shortlist, all-category
effects, keep baseline and sensitivity. The existing player research inspector
and watch repository retain their roles. Optional watch context fields preserve
old JSON while storing strategy, source signature, method version and priorities.
The [decision contract](waiver-recommendation-design.md) bounds the research claim;
[delivery evidence](qa/2026-10-24-waiver-fit-delivery.md) records validation.

## Overall waiver recommendation design — October 24, 2026, latest

Confirmed season priorities / next-seven-day decisions. Delivered a
[method proposal](waiver-recommendation-design.md) and shared-theme
[interactive mock](waiver-recommendations-preview.html) linking category priorities
to signed net move vectors and a shortlist. Current-evidence fit and a complete
synthetic conditional forecast have separate labels. Exact point recalculation,
replacement/participation sensitivity and keep-roster examples expose the limits
of linear alignment. See [review evidence](qa/2026-10-24-waiver-recommendation-mock.md).
This initial design-only stopping point was superseded by the explicit implementation
approval recorded above. New forecast claims still require a separate decision.

## Approved Outlook and waiver implementation — October 23, 2026, latest follow-up

The user approved the reviewed mock and requested implementation. The bounded
[contract](live-season-waiver-research-contract.md) now covers category colors,
source-separated 7/15/30-day research, verified official-game collection, native
ESPN player news and revision-checked player-only watch reasons. Manual comparison
requires explicit starts and displayed selections match submitted identities.
Delivery validation and local rollout are recorded in
[the delivery evidence](qa/2026-10-23-outlook-waiver-delivery.md).

## Category-focused waiver research mock — October 23, 2026, latest

Confirmed recent ESPN actuals first over 7/15/30 days, with saved projections
separate. Delivered the shared-theme [interactive mock](live-season-waiver-preview.html)
for category colors → ranked targets → player trends/news → watch notes, keeping
manual comparison secondary and requiring explicit starts. Source review and a
read-only running-app check distinguish league-refresh success from projection
coverage. See [proposal](live-season-waiver-research-contract.md) and
[mock checks](qa/2026-10-23-outlook-waiver-mock.md). Production flow changes and
provider implementation await explicit mock approval; no production code changed.

## Live-season release security review — October 22, 2026, latest

The user requested security review and merge of the delivered live-season,
refresh-recovery and research updates. Reviewed local API/session boundaries,
bounded provider reads, normalized output, transactional storage, text rendering
and the public/private publication boundary. No security blockers found; removed
private rule values from a delivery note and fixed provider type narrowing.
Full Python and Angular suites, strict types, focused lint, production build,
publication/privacy checks and source secret scan passed. See the
[release security evidence](qa/2026-10-22-live-season-release-security.md).

## Retire project agent orchestration — October 22, 2026, latest

Removed the repo-level Sol High model pin and active specialist agent catalog.
New chats inherit personal Codex defaults or the user's start-of-chat selection.
Reduced `AGENTS.md` to model-independent engineering and analytical guidance,
archived the V5 role files, and adjusted publication checks to treat every
`.codex/` file as private. See the [V5 retirement record](CODEX_AGENT_ORCHESTRATION_V5.md).
This is a development-workflow change; no application behavior changes.

## Early-season percentage research — October 22, 2026, latest

Restored the existing dedicated ESPN session and saved a fresh current-season
observation through the normal app. Analyzed normalized earned shooting counts,
current league positions/exposure and dated roster-rate coverage. Private source
exports, diagnostic and figures remain in ignored `.local/research/`.

Added an offline research script and a
[feature/method proposal](early-season-percentage-research.md). Separate sample
size and banked outcomes from latent shooting ability and predictive outcomes.
Player actuals/credited attribution and prior calibration are explicit next
inputs; no production Bayesian score, interface or remote network change shipped.

## Live-season refresh recovery — October 21, 2026, latest follow-up

Reproduced and fixed indefinite pending refresh acknowledgements and a busy flag
retained across navigation. Added a 30-second acknowledgement timeout, scoped
cancellation/finalization, duplicate-submit guard and saved-status polling while
waiting. Pending requests and server-confirmed collection now have distinct
labels. No automatic refresh POST retry or remote exposure was introduced.
The phone attachment is an image preview; the actual mobile route remains
unverified. See [repair evidence](qa/2026-10-21-season-refresh-recovery.md).

## First production live-season slice — October 21, 2026, latest

The user approved the mock with cleaner help icons and waiver context. Integrated
the Angular view and made Live season the entry. Added explicit current league
reads, append-only daily observations, My team selection, current category gaps,
available-player research, manual seven-day add/drop contributions and
revision-checked watch reasons. Collection runs only while the local process is
connected; source dates, missing inputs and gaps stay visible.

Implemented [LIVE-SEASON-2026-10-21-v1](live-season-implementation-contract.md).
The full PRD's future standings/usable-start model remains gated on verified
inputs. Current real rules and available players require a connected 2027 read.
See [delivery evidence](qa/2026-10-21-live-season-delivery.md). No ESPN
transactions, Codex heartbeat or external hosting were added.

## Live-season mock ready for review — October 20, 2026, latest follow-up

The user requested a mock based on the confirmed PRD. Delivered
[Live season preview](live-season-preview.html) with synthetic current league,
projection and availability fixtures. The flow covers category-linked outlook,
waiver research, seven-day add/drop comparison, base/lower participation,
scheduled-versus-usable starts, watch notes and missing/stale/offline/refresh
states. Uses the shared theme and existing three-workspace shell language.

Verified the browser journey and responsive desktop/mobile layouts, input gates,
filters, saved note behavior and refresh/cancellation. Fixed retained historical
collection gaps and mobile chart readability during review. See the
[bounded QA record](qa/2026-10-20-live-season-mock.md). Await UI/UX feedback and
explicit flow approval before production frontend implementation; no production
code or provider collection is delivered by this mock.

## Live-season decision support PRD — October 20, 2026, latest

Delivered a [codebase-backed product PRD](live-season-decision-support-prd.md)
after the user confirmed season outlook plus seven-day roster/waiver comparison,
daily refresh while open/connected, and dated Hashtag baseline/scenario use.
Production code, private league selection and automation settings are unchanged.

Proposed order: verify current rules/team and provider capabilities; establish
daily scored observations and recovery; add a league-wide conditional outlook;
then compare a feasible add/drop against keeping the roster. Daily tracking alone
is an intermediate release, not completion of the decision-support objective.
The PRD includes source reuse/gaps, visual requirements, analytical boundaries
and synthetic semantic acceptance examples. Exact forecast/lineup policies and
live data coverage remain implementation gates.

Next review: product direction and a bounded repository-styled interactive mock
using synthetic data. No UI flow approval or implementation stories are inferred
from context confirmation. Verification for this documentation delivery covers
source references, local links and patch integrity; it does not certify live
provider feasibility or execute a current-season refresh.

## Real live capture refresh repair — October 19, 2026, latest

Delivered adapter support for unique ESPN current-room short manager labels,
team abbreviations and explicit team references. Retain strict identity/budget
reconciliation and ambiguous-bidder suppression; no historical mapping or UI
expansion. Resumed the same real ledger and verified automatic collection of
new purchases, fresh source timestamps and current nominee/budget facts.
See [repair checks](qa/2026-10-19-live-auction-mcp.md).

## Same-pane rival bidding guideline — October 19, 2026, latest

User approved `rival-bid-guideline-preview.html`: compact rival rows directly
below the selected candidate/nominee's personal range. Implement the fixed
half-budget/ESPN-anchor rule in the domain and add its result to the existing
quote. Preserve own values, archived sessions and the current capture owner.
Verify exact reserves/rounding/caps, pass candidates, fallback/missing anchors,
source changes and same-pane freshness protection, then deploy and verify the
current app with saved practice evidence preserved. See
[method and acceptance](rival-bid-guideline-design.md).

## Room-adjusted card value — October 19, 2026, latest

Delivered the approved `room-adjusted-value-preview.html` extension: show the
existing quote reference beside the fixed baseline, preserving ESPN anchors and
balanced range. No formula or population changes. Reuse quote invalidation and
stale gates; verify typed UI checks, existing allocation tests, production build
and the running card without restarting active capture. See the
[delivery evidence](qa/2026-10-19-auction-opportunities.md).

## Auction opportunities — October 19, 2026, latest

User approves `auction-opportunities-preview.html`: linked scatter/table,
selected-player fit and range, buy/nomination filters, reviewed real-draft
connection and stale-advice protection. Make it the default entry and retain
Prepare/history navigation. Use the saved ESPN price research and unchanged
baseline, with existing reviewed IDs. Ignore old targets/caps and practice
results without deleting them. Calculate only inspected candidates and show
the central stop separately from +15% sensitivity. Verify finalized own/rival
updates, missing data, old-response invalidation, navigation and local launch.
See [contract and acceptance](auction-opportunities-design.md).

## Live auction context MCP — October 19, 2026, latest

Approved full slice and `live-auction-mcp-preview.html`: dedicated window → review
room/team/rules → Start → current/reconnecting → Stop, inside Auction companion.
User directs finalized state from Draft Summary, with Budgets reconciliation;
no bidding-history reconstruction. Implement isolated session ledgers, source
corrections, reconnect snapshot recovery, normalized local capture, one read-only
MCP context proxy and stale-advice gates. Preserve the existing balanced method,
manual corrections, original companion board and archived observations. The app
is the single database/browser owner; routine collection uses no model calls.
See [user/developer guide](live-auction-mcp.md) and
[acceptance evidence](qa/2026-10-19-live-auction-mcp.md).

## Desktop auction-night polish — October 19, 2026, latest

Delivered, built and relaunched; see [delivery QA](qa/2026-10-19-auction-night-delivery.md).

Approved `auction-night-preview.html`; user specifies regular desktop monitors.
Implement search/prices together, compact money/slots/legal maximum, manual
Target/Stretch/Pass cue with $40 exceptions, compact dated news, recent picks/Undo,
expandable full board, and shorter explicit population review. Preserve the
pricing method and editable rounded baseline default. Verify with Angular tests,
production build and disposable synthetic record/undo/reset QA; relaunch the real
loopback app only after checking it is idle, preserving its complete saved draft.
Phone-specific navigation is outside this delivery. See
[review and scope](auction-night-ux-review.md).

## Dynamic balanced prices and faster recording — October 19, 2026, latest

The user approves the prices-first mock and requests an editable baseline default
in Record pick. Implemented the report method as a bounded domain/application/solver
slice, preserve original baselines and saved ceilings, and put Baseline/Bargain/Stop
above supporting team/news evidence. Background shortlist pricing is revision
pinned. Persist only explicit compatible population review for reload/phone reuse;
new imports/rules require fresh review. Opening a pick prefills its rounded
original baseline, with ±$1 controls and explicit save. See the
[approved contract](auction-prices-first-design.md) and
[delivery QA](qa/2026-10-19-balanced-prices-delivery.md).

## Auction prices first — October 19, 2026, earlier proposal, now approved

The user selects integrating the balanced-roster report method. Show baseline,
bargain target and conditional stop before team charts and source context, with
current price cues in player cards and automatic modeled roster reserve. Preserve
manual tracking and existing evidence. The shared-theme interactive mock is
[ready for flow review](auction-prices-preview.html); that pending status is superseded by explicit layout approval and the delivery above. See the
[decision and semantic acceptance](auction-prices-first-design.md).

## Clear board delivery — October 19, 2026, latest

The relaunch/UX follow-up confirms the existing Clear board preview scope. The
production Auction companion now connects its heading action to a Cancel-first
Material confirmation and the reviewed-revision reset endpoint. Saving blocks
dismissal and duplicate submissions; ambiguous failures require a reload and
fresh confirmation. Reset clears temporary bidding inputs and restores all-team
budgets/availability while retaining projections, setup and saved/unfinished
research. The action is disabled on a truly empty board. Earlier pending-flow
notes below are superseded. See the [delivery QA](qa/2026-10-19-clear-board-delivery.md).

## Baseline pending QA — October 19, 2026, latest

The reported remote-phone delay prompted local timing and a phone-sized synthetic
fault test. Local 430-player requests take roughly 21 ms; a missing client timeout
can independently leave a stalled request loading forever. The existing baseline
flow now times out after 30 seconds with a useful Retry message. Negotiated gzip
reduces the measured baseline transfer by 75% with identical decoded results.
All 132 Angular and 72 draft/integration backend tests pass; production build and
local launch succeed. The actual phone path remains unverified pending its URL
and observed message. Browser-session-only baseline state is an explicit finding,
not silently changed to cross-device persistence. See the
[QA record](qa/2026-10-19-baseline-pending.md).


## Player outlook before technical details — October 19, 2026, delivered

The user approves the [synthetic preview](player-news-preview.html), recommended
inspection refresh and full-pool identity batch. Prepare and Auction companion
now show ESPN season outlook and the latest dated update after prices/actions.
Additional articles and projection details are collapsed. The existing reader
retains the previously ignored outlook field; stale checks refresh on inspection
with duplicate suppression, attempt cooldown and manual retry. Publication/check
dates, missing coverage and retained prior text on failures remain explicit.

All 430 distinct player links are active after current metadata verification:
414 new and 16 existing, no failures. No bulk news download or draft-decision
change. All 130 Angular tests and 61 draft/player-context backend tests pass;
production compilation passes at 490.19 kB initial. The local app is restarted
and browser checks verify both inspectors and real automatic loading for an
inspected player. See the [delivery record](qa/2026-10-19-player-outlook-delivery.md).

## Clear practice tracking and correct current guidance — October 19, 2026, latest

User correction: all saved board purchases were disposable tests. Clear active
picks through the running application, preserve prior snapshots privately, and
refresh current private reports from the empty board. Baselines, projections,
saved targets and real historical winning bids remain intact. Exact equality
with the already certified opening-state inputs permits certificate reuse;
independently revalidate every completion and regenerate all player tables and
nomination notes. Old test-state recommendations are superseded.

The backend reset operation and protected endpoint are implemented; all 51 draft
tests pass. A shared-theme [synthetic popup preview](clear-board-preview.html)
was presented for flow review. Its pending implementation status is superseded
by the confirmed Clear board delivery recorded above. The popup defaults to
Cancel and must submit its reviewed revision, prevent duplicate writes, show
busy/error/reload states and preserve preparation research.

## Established-star nomination follow-up — October 19, 2026, latest

Deliver a private, script-free watchlist connecting unchanged report values to
actual saved earlier draft prices and separately dated public player updates.
An exact canonical baseline reconstruction supports a one-player games
sensitivity. Qualitative nomination guidance distinguishes a contribution-model
gap from a market discount and retains the opening-offer/remaining-budget rules.
Partial history, provisional returning participation and unobserved bidder
willingness remain explicit. No app, saved ceiling, player link or ledger changes.
See the [methodological lesson](learnings/balanced-auction-ceilings.md).

## Report visibility repair — October 19, 2026, latest

The private report now embeds every player row and native detail disclosure
before script execution. The optional search/scenario controls activate only
after successful initialization. A script-free readable edition retains both
scenarios and full player projections. Twenty-eight generated-file/DOM/data
checks include all rows without scripts and the packaged runtime/data together.
The stored numerical calculations remain unchanged. See the
[delivery lesson](learnings/balanced-auction-ceilings.md).

## Balanced foundation ceilings — October 18, 2026, latest

The user confirms a report-first private analysis of all imported players,
including baseline, buying target, conditional stop, projections and reasons.
A preferred maximum spend is a guideline with flagged exceptions; severe
shooting drags are excluded from new foundation recommendations. Preserve
original valuation and saved decisions. Compare opening and saved-board states,
declare hypothetical acquisition costs and retain complete roster witnesses,
source hashes and one-at-a-time sensitivity results. Integration into the
nominated-player card remains outside this report's approved stopping point;
a materially changed production flow needs its own synthetic mock approval.
See the [learning record](learnings/balanced-auction-ceilings.md).

Delivery: the private searchable HTML, complete Markdown and player-state CSV
cover the full saved import. Main central/stressed prices are certified under
the declared model. Independent checks verify 7,506 roster witnesses and 6,316
monotonic price comparisons; 18 report DOM/data checks pass without screenshots.
Bounded optional sensitivity runs retain explicit unproved statuses. These
checks establish implementation semantics, not empirical price accuracy.

## Streamlined UI and QA recovery — October 18, 2026

The user approved the shared-theme synthetic preview, and its presentation scope
is implemented: compact shell/build details, source/team toolbar, decision
controls before supporting context, accessible info icons, collapsible successful
baseline review, and normal scrolling for tall panels. Existing navigation,
calculations, charts and saved actions remain intact. The final suite passes
120 Angular tests; production compilation is within the configured bundle
budgets. Desktop/mobile browser checks use only disposable synthetic data. The
[remediation record](qa/2026-10-18-ui-remediation.md) gives exact checks and limits.

### Earlier QA repair delivery

All five findings from the latest UI QA report are repaired: team-dialog Undo
feedback/reload, retryable saved ESPN reads, identifiable correction history,
single empty-note messages, and historical load errors separated from missing
manager setup with local Retry controls. The Angular suite passes 119 tests and
production compilation succeeds. See the [remediation record](qa/2026-10-18-ui-remediation.md).

The requested interface simplification initially had a shared-theme
[synthetic preview](ui-streamline-preview.html) for Prepare and Auction companion.
Its initial pending status is superseded by the approval and implementation
record above, including the short-viewport scrolling repair.

## Auction bid guide — October 18, 2026, approved and implemented

The user approves the mock and requests production implementation with a simpler
UI. The existing selected-player panel now has aim-to-pay, stop-at and one reason;
planning inputs and the explanation expand only when needed. The other-slot
reserve is explicit. Discount/next-bid inputs are temporary, and the saved personal
ceiling is a read-only constraint. The existing Prepare calculation supplies the
reviewed baseline; no additional navigation or preference editor is added.

The domain implements the separately versioned remaining-auction calculation,
exact-cent reconciliation, unmatched/cap/full-team handling and minimum-bid
context when no rivals remain. A saved-only HTTP operation pins source/board/plan
identity and revisions. The Angular store updates after picks/undo/ceiling changes,
cancels stale requests and retains unapplied plan text. No projection, target,
ceiling, pick, credential or database schema is written by the guide.

Verification and live activation evidence are recorded in the
[design review](auction-bid-guide-design-review.md). The proposal history below
is retained; the user's explicit approval supersedes its pending state.

## Auction bid guide — October 18, 2026, proposal and mock pending review

The user requests a baseline-based bidding range, transparent calculations and
updates as the auction progresses. The lead inspects the fixed baseline and manual
ledger, then delivers [the proposed framework](auction-bid-guide-framework.md),
a private saved-board walkthrough and a [synthetic preview](auction-bid-guide-preview.html).
No production domain, HTTP, Angular or saved decision changes are made.

The proposed method preserves original scoring and baseline values, recalculates
a separate remaining-auction allocation, protects other-slot reserves and keeps
personal/legal ceilings distinct. The initial 20% discount target is an adjustable
policy example, not a confidence interval or fitted price prediction. Full-team
money cannot bid; unmatched picks suspend the reference; no active rivals calls
for minimum-bid guidance rather than bidding up one's own remaining cash.

Source review and arithmetic checks verify the starting baseline cent-for-cent,
cash reconciliation, price-direction examples, cutoff handling and restoration.
Desktop/mobile interaction checks cover player/scenario selection, reserve and
ceiling constraints, unpriced/missing/failed states and the calculation explanation.
UI flow and method acceptance are pending review before production work.

## Independent ESPN context — October 18, 2026, delivered with batch review pending

Implement the approved public ESPN feed in the existing player panel, independent
of Hashtag comments and sign-in. The user approved the first sixteen target links
and requested full-pool identity discovery. All imported players now have proposed
links in an ignored private review table; additional link persistence awaits the
batch review. Setup verifies metadata without downloading every news feed.

The [contract](espn-player-context-contract.md) fixes identity checks, source/date
semantics, safe cache retention and the narrow public-read authentication exception.
Schema v7 adds append-only context/link documents through the existing connection
lock and backup workflow. Typed Angular states reuse the approved flow. Preserve
all saved draft decisions. Delivery checks and live coverage are recorded above
prior verification entries in the [design review](player-context-design-review.md).

Live delivery: the new build renders ESPN team and dated news in both existing
player panels. Sixteen approved identities and news feeds succeeded; all saved
draft decisions remained unchanged. Full-pool discovery found a distinct ESPN NBA
identity for every imported player; persisting the remaining proposals awaits
review. Tests, types, production build, responsive checks, source fingerprint and
publication audit pass; see the design review for evidence and coverage limits.

## Player context — October 18, 2026, approved and implemented

The user approved the port-8774 synthetic mock. The same context panel now serves
Prepare and Auction companion: NBA team/full name, GP/MPG, table/capture/save dates,
and stable-ID projection comparisons with before/after bars and plain units.
Search includes NBA team. First import, missing identity, missing prior player and
unchanged projections remain distinct. Saved targets and price ceilings are not
modified by context reads.

Explicit Hashtag checks use the existing dedicated browser and a protected local
endpoint. The live check reached Notebook Drop; its current format is unsupported
for verified linked-player extraction. The UI provides the exact discovered source
link and keeps notes unavailable rather than inferring identity from a name.
ESPN current news/identity remains unavailable. Synthetic tests cover successful
reads and failed/empty/unsupported reads retaining prior saved evidence. Supported
captures persist transactionally in append-only DuckDB v6 documents; migration
backs up and preserves prior evidence under the existing connection lock.

Delivery verification is recorded in [the design review](player-context-design-review.md).

## Build identity and baseline readiness — October 18, 2026, approved

Implement the approved build strip from the synthetic port-8773 preview, with
compiled UI version/build ID, a read-only check against the local served build,
and current/update/unavailable states. Keep old tabs and unsaved text intact.
Production builds generate matching public/compiled metadata; development mode
is explicit. The app entry/manifest revalidate after builds.

Fix the screenshot-reproduced baseline blocker by prefilling the user's approved
full-import planning assumption and displaying missing requirements. Both boxes
remain explicit, missing scope stays blocked with a clear message, and signal-based
form change detection keeps the action synchronized. Existing formulas, candidate
eligibility caveats and saved decisions remain unchanged. See
[UI-BUILD-IDENTITY-2026-10-18-v1](ui-build-identity.md).

**Delivered and verified:** 100 Angular tests, three Node build-identity checks,
362 Python tests, production build, focused strict types/lint/format, architecture
freshness and public-file privacy checks pass. The running local app serves the
matching compiled/static identity and no-store entry/manifest headers. Live UI
verification confirms the two checkboxes enable calculation with the suggested
scope, the 430-player calculation reconciles the $2,400 room, and Check version
reports the loaded build current. No pick/target writes or provider refresh were
used. A new verification tab preserved any unfinished work in existing tabs.



## Three-workspace navigation — October 18, 2026, approved and delivered

The user approves the interactive navigation mock and the three-workspace scope.
This supersedes the earlier pending review. Auction prep is the default, with
Prepare / Auction companion below it. Historical patterns keeps the existing
three analysis views; Live season is an explicit not-ready entry. Connection is
global with a return action. Auction preparation remains the implementation focus.

The Angular shell keeps deferred draft/history components mounted and hides them
when switching workspaces, preserving unfinished draft notes, the last auction
subtab and the current historical view/filter state. No new backend/schema change,
provider read, season feature or auction-method change is introduced.

Production build and 95 Angular tests pass. Isolated browser checks use synthetic
HTTP data to verify workspace/subnav selection, connection return, note retention,
no redundant draft/history loads, no navigation writes, and narrow layouts. The
required architecture source fingerprint and publication privacy checks are updated.


## Auction Team board — October 18, 2026

**Approved:** the revised Team board's recording flow, budget/purchase visuals,
and adjacent category insight. [Contract](auction-team-board-contract.md):
`AUCTION-TEAM-BOARD-2026-10-18-v1`. Current product focus is auction preparation
and the manual live auction companion. Three-workspace navigation has a separate
synthetic review and is pending approval; do not implement new live-season tools.

**Implemented:** Python descriptive overview from existing saved evidence and the
active ledger; Angular CDK player-to-team drops; explicit final-price dialog;
click/keyboard alternative; every-team budget cards; shared-scale purchase bars;
per-game contribution chart; team budget/roster details; pick/undo and conflict
recovery using existing application operations. No migration or live provider read.

**Evidence:** backend draft tests cover weighted shooting, changing availability,
missing evidence, minimum reserves and denominator handling. Frontend tests cover
confirmation, invalid prices, full teams, retained fields and pending-submit guards.
A separate synthetic HTTP app verifies real production Angular mouse dragging,
emulated touch dragging and keyboard record/cancel,
correct buyer, no write on drop/cancel, backend save/undo, 409 reload/retry with the
same event identity, unmatched players, and responsive layouts. Test storage is
separate from the personal workspace. The user's own browser/touch gesture remains
a manual acceptance check; the earlier mock's drag result is not production proof.

**Delivery checks:** production build; 361 Python tests; 93 Angular tests; strict
Python types, focused lint/format, source-inventory freshness and public-file
privacy checks pass. The updated local server is active; activation verified the
new read model without changing any personal auction picks.


## League-specific private prototype — October 17, 2026, delivered

The user authorizes the framework's implementation and confirms ten active slots:
PG, SG, SF, PF, C, G, F, UTIL, UTIL, UTIL; add three bench purchases.
The saved draft board supplies the reviewed returning cohort and focal team.
The complete [research contract](league-draft-research-contract.md) pins evidence
gates, scenario mappings, discovery/evaluation seeds, buying policies and cost
quantiles. The [framework](league-adjusted-draft-value-framework.md) remains the
explanation and future promotion boundary.

**Delivered:** saved-only sanitized evidence export; manager spending/outcome
cards; time-ordered checks of returned spending shares; historical-price-model
unavailability with an explicit exploratory fallback; complete room scenarios;
strict-outbid purchase probes with censored failures; confirmed-slot matching;
frozen discovery before independent evaluation; private plain Markdown/HTML and
complete candidate/scenario CSVs. All price differences remain study quantities.

The study completes 48 discovery plus 432 evaluation rooms. Baseline v1 remains
frozen, including null values outside its purchase set. Personal ceilings cap
simulated focal bids without being changed. The original projection study,
workshop, application navigation, ledger and target notes remain intact.
No provider refresh, database writer or historical projection acquisition occurs.
Missing historical preseason pools prevent individual price validation; simulated
opponent categories are hypotheses rather than learned bidding preferences.

**Evidence:** 17 new synthetic research checks bring the Python suite to 357
passing tests. Strict types, lint/format, architecture freshness and privacy guards
pass. Independent result checks verify all 480 room budgets, unique ownership,
confirmed slot assignments and ROTO conservation; candidate denominators and
CSV columns reconcile. Private report browser checks remain screenshot-free.

**Boundary:** this is an exploratory preparation report, not a calibrated auction
forecast or saved target-list editor. Do not tune the frozen policies to make
held-out findings more attractive. Later improvements require a new version and
fresh evaluation where analytical meaning changes.

## League-specific bargain analysis — October 17, 2026, framework first

The user leans toward a balanced draft to preserve in-season options and requests
a Markdown analytical framework before large implementation work. They select
**private analysis prototype first** for the next five-hour window.

The [framework](league-adjusted-draft-value-framework.md) separates the unchanged
balanced baseline, estimated league acquisition costs and personal bid limits.
Audit historical auction coverage, manager attribution and dated preseason inputs;
describe spending and category outcomes; add price/manager modeling only where
evidence and time-ordered validation support it. Missing draft-time inputs trigger
an explicitly exploratory scenario fallback, rather than retrospective-stat fitting.
Observed sales cannot identify all losing bids or each manager's bidding limits.

**Next implementation slice:** private evidence inventory, manager cards, simplest
supported price layer, bounded complete-room simulations and an explained
candidate/package report. Pin a new research calculation contract before changing
the simulator. Preserve baseline v1, targets, ceilings and ledger. No frontend
integration, provider acquisition or publication is part of the first prototype.

**This turn's stopping point:** the framework and evidence review only. No new
price model, auction run, candidate recommendation or production code change.

## Plain-language draft workshop — October 17, 2026, approved rewrite

The user finds the report's language hard to follow and requests clear strategy
definitions, real examples, manager actions and interactive exploration. They
confirm an understanding-focused workshop that collects input for a later target
list. The [synthetic mock](draft-strategy-workshop-preview.html) separates category
tradeoffs from spending choices, compares examples and exports a discussion brief.
Its [review record](draft-workshop-design-review.md) documents scope and checks.
Forty-eight interaction combinations, budget illustrations, retained notes,
clipboard fallback, export, missing examples and responsive layout pass.

**Approval and delivery:** the user explicitly approves the reviewed flow for the
real-player rewrite. The private HTML and plain Markdown now use the saved source
players and outcomes, with the original report retained as a technical appendix.
Python prepares 144 selectable examples across four category approaches, three
spending preferences, two opponent bidding levels, three availability conditions
and two example difficulties. Each comparison uses the same spending rule,
opponent conditions and seed. Changing availability preserves purchases and prices.
Examples are selected from their original projected outcome before inspecting names.

Player drilldowns explain ordinary per-game contributions and shooting volume;
visible position warnings prevent treating budget feasibility as lineup legality.
The discussion brief retains notes and investigation choices during navigation,
then supports copying or downloading. It does not save final targets or change
the app. Five synthetic tests cover source matching, frozen purchases, missing
comparisons, stat fields, provenance, escaping and private output boundaries.

**Verification:** all 340 Python tests, strict types, lint and formatting pass.
Screenshot-free private browser checks cover all 144 selections, drilldowns,
retained notes, copy/export, missing data and desktop/mobile layout. No script
errors or remote requests occur. Report links/images work; the loopback preview
refuses raw input/result URLs. Publication/notebook audits have zero findings.

**Stopping point:** an understandable guide and exportable preferences for the
next target-list discussion. No simulation rerun, app plan writes or final $200
allocation is part of this revision.

## Draft pool and strategy analysis — October 17, 2026

**User outcome:** understand category depth and concentration, compare punt and
spending policies across auction conditions, and receive Markdown/HTML reasoning
and results. The user permits assumptions; the lead uses the recommended
projection-focused scope after offering an optional historical extension.
No production frontend flow or saved draft decision changes.

**Method:** persist the complete specialist contract
`DRAFT-ROBUSTNESS-STUDY-2026-10-17-v1`. The lead implements complete budget-feasible
auctions, exact full-roster ROTO scores, common stresses, training/held-out
selection and adaptive sensitivity. Keep private inputs/results ignored.
Expose realized category sacrifice, spending concentration, unsold supply and
position-label gaps. Do not replace inconvenient median examples with prettier ones.

**Stopping point:** reproducible private HTML/Markdown with plots, category
contributors, investigation alternatives, median/downside rosters and bounded
advice. Preserve the app baseline, ceilings, plan and ledger. No publication or
additional merge is requested for this research slice.

**Delivery evidence:** the predeclared grid completed 9,360 budget-feasible
auctions, including training, held-out and adaptive stages. Fifteen synthetic
research checks bring the full Python suite to 335 passing tests. Strict types,
Ruff lint/format, architecture freshness and notebook/publication guards pass.
The private report retains provenance hashes, all core-policy results and
representative coverage failures. Desktop/mobile DOM checks find no page overflow,
broken chart images or JavaScript errors; section links work. Automatic approval
review rejected saving screenshots of paid-data-derived reports; verification
uses the permitted screenshot-free alternative. No credentials or paid rows enter
public source. The normal app and its stored decisions remain unchanged.

## Publication review — October 17, 2026

The user confirms the premium import works and authorizes an audit, commit and
merge to main before the next baseline step. The related draft workspace,
auction baseline and premium connection form one dependency-complete delivery.
Pre-commit review covers eligible working files and all fetched/ref-log history;
see [the redacted audit record](publication.md#october-17-2026--draft-preparation-and-premium-acquisition-audit).
No credentials, paid rows, private league captures or browser artifacts are part
of this delivery. Python tests (320), Angular tests (88), strict types, lint,
formatting, notebook/publication guards and architecture inventory pass.
Use a feature branch and audited pull request, merge only after its checks pass,
then continue with the existing reviewed baseline flow. Full provider coverage
does not establish ESPN draft eligibility.

## Premium Hashtag projections — October 17, 2026, approved implementation

**Scope:** user-approved [connected acquisition flow](hashtag-premium-preview.html),
pressure-tested under `HASHTAG-PREMIUM-2026-10-17-v1`. Extend Data & coverage with
dedicated-browser sign-in, fetch, staged source/coverage review and explicit
activation into the existing draft workspace. Keep credentials browser-owned or
in memory, outside source, logs, saved projection documents and Git.

**Implemented:** application source port and bounded job/candidate lifecycle;
Hashtag infrastructure adapter and structural full-list checks; typed local HTTP
commands; Angular connection/review panel; stale-import protection and idempotent
activation; preserved targets, unfinished text and previous snapshots; shutdown,
cancel, expiry and safe failure handling. The source parser now distinguishes
displayed rank from a nested movement indicator observed on the public page.
No valuation method, league context or identity mapping changed.

**Live compatibility fix — October 17:** authenticated sign-in can land on the
Manage Leagues dashboard; fetching follows its category-projection link and checks
visible login forms rather than an exact URL or hidden form. Hashtag updates
filters with partial postbacks, so selection now waits for the actual request and
ASP.NET completion. Missing options report a context error. The normal app
successfully fetched and validated the All list for the approved season, per-game
basis and unfiltered pool. The candidate is staged; the active import is unchanged.
Typed diagnostics expose safe page/selector facts only. No provider values or
credentials were saved as debug artifacts. New regressions cover both behaviors.

**Repair verification:** all 320 Python tests, strict mypy (141 files), Ruff
lint/format, source-ledger freshness and the 354-file publication audit pass.
Intercepted Chromium pages exercise dashboard navigation, hidden login forms and
actual AJAX completion. No frontend code or valuation formula changed.

**Earlier local verification:** the 310-test Python suite passed, followed by
19 focused acquisition tests including a new uncertain-save case; all 88 Angular
tests, strict mypy, Ruff, production build, source-ledger freshness and publication
checks pass. The compiled app against an isolated synthetic database verifies
source/access separation, staging, navigation, failed activation/retry, retained
unfinished text and offline reload at desktop/mobile sizes. The public 30-row page
also parses with the rank-movement fix. The subsequent live check now passes
without inspecting credentials or saving provider debug artifacts.
Explicit All selection with no pagination is currently required;
unexpected provider page controls fail with a useful error and preserve saved data.

**Current stopping point:** the fixed implementation is running in the normal app,
with a live validated candidate awaiting the user's Use these projections action.
No commit or publication is included in this request.

## Auction valuation Angular integration — October 17, 2026, mock approval

**Delivered:** the approved panel, scenario selector and separate coverage/eligibility
review call the saved-only Python endpoint. The existing candidate table can sort
by server rank and show baseline cents; the inspector displays category z-scores
and explicitly copies a rounded allocation to an unsaved personal ceiling. Targets
and unfinished text follow the existing Prepare/Auction navigation. Known partial
imports remain unpriced. Changed inputs, failed requests and cancellation hide
old prices. A new import clears its review declarations; sale revisions preserve
the static baseline. Unpriced outside-set candidates retain manual target entry.

**Verification:** 81 Angular tests pass, including 10 additional valuation-flow
checks. Production build passes at 468.35 kB initially, without a budget warning.
All 291 Python tests, strict mypy (133 files), source/test/tool Ruff checks,
Prettier for touched frontend files, source-ledger freshness, diff whitespace and
publication structure checks pass. Existing broad notebook Ruff issues remain
outside scope. No valuation formula changed and no additional specialist review
was needed for this settled integration.

**Observed runtime:** a compiled app against an isolated 240-player synthetic
database calculates $2,400 across 156 purchases. A $49.86 baseline explicitly
copies to a $50 personal ceiling; the saved ceiling/reason survive reload.
The $50 sale leaves $150/12 slots/$139 legal maximum and keeps the $49.86
baseline fixed; undo restores $200/13 slots/$188. Extra IR changes no purchases
or prices, and the 14-team scenario allocates $2,800 across 182 purchases.
Changed settings hide old values before calculation. No browser warnings/errors
were observed. The normal local workspace starts with the rebuilt frontend.
Synthetic decisions/sales were entered only in the separate temporary database.

**Stopping point:** local implementation and checks complete. Hashtag acquisition,
real full-pool validation, live repricing, live ESPN observation, commit and
publication remain outside this delivery. Population declarations and calculated
baselines are session-local; saved targets and sales persist through existing ports.

The user explicitly approved the [auction value → personal ceiling flow](auction-values-preview.html)
for Angular integration. The approved source uses `fantasy-analytics-v1` and
extends the existing Prepare → Auction companion journey. Implement scenario
calculation, visible population/budget evidence, baseline columns, category
contributions and an explicit rounded-baseline action beside the saved personal
ceiling. Preserve targets, unfinished text, revision checks and sales. Cover
empty, partial, unavailable, busy, cancelled, failed and stale-input states.

Reuse `AUCTION-VALUES-2026-10-17-v1` unchanged. Read the complete persisted
contract before implementation. Coverage/eligibility review applies to the
referenced import and must not upgrade known partial evidence. Scenario changes
are previews, not saved league-rule changes; auction sales change legal budgets,
not baseline values. Hashtag access and acquisition remain deferred.

## Auction valuation baseline — October 17, 2026, confirmed scope

**Delivered for review:** [interactive synthetic Prepare mock](auction-values-preview.html)
and the complete [AUCTION-VALUES-2026-10-17-v1 contract](auction-valuation-contract.md).
The lead implemented the pure calculation, explicit evidence model and saved-only
`POST /api/draft/valuation` preview. Scenario changes do not alter saved draft rules;
sales do not reprice this static baseline. Known partial imports cannot be upgraded
by acknowledgement. Cents allocations are withheld for insufficient, incomplete,
unreviewed or unsupported evidence, zero discretionary weights and initial-cap failure.

**Evidence:** all 291 Python tests pass, including 25 additional valuation cases.
Ruff lint/format checks pass for `src`, `tests` and `tools`; strict mypy passes
133 files. The refreshed architecture source ledger and working-tree publication
audit pass. Broad `ruff check .` / `ruff format --check .` still report existing
issues in two unchanged analysis notebooks; no unrelated notebook edits were made.
Browser checks at the in-app browser's narrow viewport verify the initial 156-sale,
$2,400 room, target save/handoff, preserved personal ceiling, unchanged IR-only
values, stale-setting handling and unavailable partial/missing-stat states. No
browser warnings/errors were observed. Five precomputed synthetic scenarios
reconcile their full room budgets; UI JavaScript does not implement the valuation.

**Stopping point:** the value-to-ceiling UI proposal awaits user approval before
Angular integration, as required by AGENTS.md. No production frontend changes,
real projection valuation, provider acquisition, ESPN session, rehearsal launcher,
live observer, commit or publication was performed in this slice. No new Angular
test run/build is necessary for this backend and standalone mock change; the
earlier 71-test result remains prior evidence.

**Personal question:** Given our scoring categories, league depth and total
auction dollars, what baseline allocation should help me choose a target price?

**User decision:** Prioritize a transparent league-adjusted baseline. The user
handles Hashtag access. Rehearsal isolation and live sale discovery move behind
this slice. Keep projections, calculated allocation, personal ceilings and legal
maximums separate. The confirmed example has 156 purchases and $2,400 across
the room; IR contributes no extra auction purchase without an explicit rule.

**Delivery boundary:** Establish the versioned calculation contract; implement
the pure Python method and a saved-projection HTTP preview without saving targets,
changing boards or accessing a provider; verify synthetic population, ratio,
replacement, budget and evidence invariants. Show an interactive synthetic mock
of the proposed Prepare flow. Angular changes await approval of that flow.
Real-data readiness remains pending the user's full-pool input and coverage review.

## Five-day auction readiness research — October 14, 2026

The user confirms they will purchase Hashtag access themselves shortly.
The agreed stopping point is research and recommendations.
The user reports the auction is about five days away and requests product-direction
review, Hashtag access guidance and research into mock-testing a live connection.
The [readiness review](auction-readiness-2026-10-14.md) prioritizes current full-pool
data, isolated practice and a complete manual rehearsal, followed by time-boxed
read-only completed-sale discovery. Public NBA salary-cap mocks are listed;
ordinary API live claims conflict and no authenticated room was observed.

The current app supports manual entries, not automated source ingestion or separate
practice sessions. A future adapter needs draft identity, reviewed player/team
mapping, explicit source lineage and reconciliation. This entry authorizes no
new frontend or observer implementation. Keep the existing mock approval for its
implemented flow; review materially new source/recovery controls before building.


## Draft preparation local delivery — October 11, 2026, approval follow-up

**Approval:** the user explicitly approved the reviewed interface and recommendations.
Implemented the bounded Prepare → manual Auction companion journey; live ESPN
observation and automated valuation remain separate evidence-dependent work.

**Delivered:** saved sample/file imports with basis and coverage, category sorting,
two-player comparison, revision-safe targets/reasons/ceilings, trial roster profiles,
all-team budget and slot accounting, outside-sample purchases, durable sales and undo.
Prepare opens first; League evidence preserves the historical reports. Deferred
feature loading reduces the initial production bundle from about 807 kB to 468 kB.

**Storage:** schema v5 migrates with backup using the existing database lock.
Projection imports and board revisions append; targets reuse the existing plan.
No provider identity joins, credential reads, historical formula changes, ESPN
writes, commit or publication are included.

**Verification:** 71 Angular tests pass. Browser checks on isolated synthetic data
cover target saves, comparison, weighted trial totals, unfinished text across
history, sales, legal-budget rejection, outside-sample entries, reload and undo.
All 266 Python tests pass, alongside Ruff, strict mypy (126 files), formatting,
source-ledger freshness and publication audit (319 files, zero findings). The
production build is 468 kB initially with no budget warning. Mobile containment
and candidate/detail navigation pass at 390 px; no browser console errors appear.

**Local readiness:** the real loopback app starts offline, applies the backed-up
migration and retains the confirmed 12-team context plus the saved 30-player
sample after reload. The user must select My draft team; no test targets or sales
were entered into the real league. Sample source date is September 5, not current
October projections. The input basis is recorded as an explicit declaration;
source season and ESPN eligibility remain unverified. Exact position slots and
premium-file compatibility remain unconfirmed. No ESPN session was opened.


## Draft preparation design review — October 11, 2026

**Confirmed context:** the user selected preparation followed by a manual auction
companion, using the Hashtag sample first and premium projections after access is
available. Stable backend domain/calculation services remain the foundation.

**Delivered for review:** [interactive synthetic mock](draft-companion-preview.html)
using the shared style; candidate filtering, two-player comparison, personal
ceilings/reasons, trial roster profile, manual sales, budget validation, missing
projections, undo, and empty/error/interrupted-sync examples. The
[design and feasibility contract](draft-preparation-design-review.md) distinguishes
projection contributions from scored production and describes the separate live
ESPN experiment. The private confirmed cohort/rules record stays ignored locally.

**Gate:** interface approval is pending. No production frontend implementation or
Markdown user stories are included. After approval, deliver only the projection
board, safe existing-plan integration and durable manual ledger needed for this
journey. Fix plan revision/edit-base behavior before adding new research writes.
Do not start full-pool valuation or live observation without their evidence checks.

**Verification:** browser checks cover weighted ratios, per-game/season totals,
target handoff, legal maximum, overspend rejection, missing-projection sales and
undo. Desktop/mobile layout and empty/error states are checked on the synthetic
mock. All 10 projection model/parser tests pass; diff whitespace is clean.
Edits remain in page memory; no production storage or provider operation
was performed. This entry does not claim the new journey works in Angular.

## Category strategy remote-main delivery — October 10, 2026

**User verification / authorization:** The user confirmed the real application
works and explicitly requested commit and integration into remote main, including
public documentation and learning about category strategy. The earlier local-only
stopping point is superseded for this release. Local main matched origin/main
before delivery; no separate feature branch needs merging.

**Public update:** Link the approved synthetic strategy walkthrough from the
homepage and the canonical demo; label it as an implemented local flow. Update
README, product changelog, Learning Lab, the sourced learning journal, PRD,
architecture evidence and publication whitelist. Describe cheap points as small
historical stat gaps, preserve missing evidence and keep auction cost, manager
intent and future-production claims outside what the data establishes. The
related user-approved removal of Python Keychain access is included.

**Verification:** All 259 Python tests and 64 Angular tests pass. Ruff, strict
mypy, formatting, source freshness, publication and notebook audits pass. The
production bundle remains approximately 807 kB, with its existing soft warning.
Public-page browser checks confirm the homepage entry, synthetic walkthrough
and updated Learning Lab; the app has already been user-verified.

**Release gates:** Review intended files; run source freshness, publication,
notebook and redacted secret checks, relevant regression tests and static-page
browser verification. Commit audited source and synthetic artifacts, push main
without force, and verify the remote revision and Pages deployment.

## Category strategy frontend — October 10, 2026

**Approval:** The user explicitly requested implementation of the reviewed
Category strategy mock in the real application. Entry is League comparison;
Historical overview remains available. The accepted flow is recorded in
[the mock review](category-strategy-study-mock.md) and PRD amendment 55.

**Delivered:** Typed saved-history API integration, session-local returning-cohort
review, recent three/five-season controls, category gap bars and personal ranks,
responsive native tied-tier curves, observed thresholds, exact counting-stat
point steps, equal-game comparison, independent extra-game replay and evidence
ledgers. The specified departure is seeded through reviewed reference IDs and
unambiguous last-place ranks; private names and league data are not embedded in
source. Analytical formulas and the saved-only backend contract are unchanged.

**Verification:** All 64 Angular tests pass across 14 files, including new cohort,
navigation, ties, weighted lower-is-better, fractional counting units, ratios,
missing games, exclusion, cancellation and retry cases. Production build passes
with the 500 kB soft initial-bundle warning (approximately 807 kB, below the 1 MB
hard limit). Local browser checks use saved history while ESPN is disconnected.
All 257 Python tests pass, along with Ruff, strict mypy (70 application source
files), formatting, diff whitespace checks, source-ledger freshness and the
publication audit (299 files, zero findings). Browser verification covered the
12-manager cohort dialog, three/five-season results, equal-game mode, extra-game
replay and mobile table containment. The loopback server remains running on
port 8765, without ESPN sign-in or Keychain access.
No commit, merge, publication, ESPN authentication or provider refresh is included.

## Remove Python Keychain access — October 10, 2026

**Runtime verification follow-up (latest):** At the user's request, started the
updated Uvicorn app on loopback port 8765. Startup completed without a Keychain
prompt. Health, state, saved-history, archive catalog and Angular shell returned
HTTP 200. State was disconnected/idle with a saved snapshot; the browser loaded
the saved manager profile and category history, then showed Not connected with
the existing Connect ESPN action. No ESPN connection, refresh or credential
read was performed. Re-ran 14 focused session, workspace, HTTP and MCP tests:
all passed. Left the server running and its browser tab open for user review.

**User decision:** Python must not access Keychain. ESPN sign-in supplies a local
session, and saved historical analysis must remain usable without authentication.
This supersedes the original Keychain storage requirement. The existing dedicated
browser profile remains the default; only its normal browser login is persistent.

**Delivered:** Replaced the Keychain adapter with a process-local memory session
store shared by workspace and history imports; removed the direct keyring
dependency and all startup credential reads. The existing explicit Connect ESPN
flow supplies a verified session. Disconnect/shutdown drop the reference; backend
restart requires Connect ESPN again. Offline HTTP/MCP startup restores saved data
without credentials. No UI navigation, provider refresh, Keychain migration,
commit or merge is included. Existing OS permissions and obsolete Keychain items
require manual cleanup; the backend never touches them.

**Verification:** Regression tests first reproduced startup credential access and
retained shutdown sessions, then passed after implementation. Synthetic fixtures
cover memory-store isolation, shared composition, credential-free HTTP/MCP startup,
disconnect/shutdown cleanup, sign-in-required refresh and retained saved history.
The full Python suite passes (257 tests), as do Ruff, strict mypy (114 source
files), source-ledger freshness, formatting and the publication audit. An AST
scan confirms no keyring imports across all 70 application source files. The
lockfile update removes only the two direct-dependency entries; unused keyring
remains transitive through FastMCP. No real ESPN session or Keychain was accessed
during verification. Existing running processes still need to reload the code.

## Category strategy frontend mock — October 10, 2026

The user requested a mock before deciding to integrate the historical study
backend and selected League comparison as the entry point. The
[interactive synthetic mock](category-strategy-study-preview.html) proposes a
category overview, exact point-gain drill-down and games-volume checks inside
the existing shell. It includes cohort/history controls and unavailable states.
See [the integration proposal](category-strategy-study-mock.md) for backend field
mapping and the stopping point. The initial mock delivery awaited review. The later approval and local
implementation are recorded above; merge remains a separate decision.

## Reusable historical cohort study — October 10, 2026

**Personal question:** Which calculations from a completed-season strategy study
should future analysis call directly instead of recreating them in scratch code?

**Approved scope:** Promote cohort rescoring, observed thresholds and rank-zone
gaps, exact integer gain ladders, and games-volume diagnostics. Reuse existing
auction and manager-pattern reports; retain exploratory correlations and
permutation experiments in analysis-only code. The accepted implementation adds
pure domain calculations, one saved-only application method, HTTP and local MCP
access, synthetic tests and documentation. See [the decision contract](cohort-study-contract.md).

**Delivered:** `HistoryService.cohort_study` accepts selected saved seasons,
explicit reviewed cohort manager IDs, a target inside that cohort and an
extra-game count. Both adapters call it directly and share one safe response
schema. The output preserves exact ties, weights, original versus hypothetical
standings, evidence revisions, missing-data exclusions, units and equal-season
weighting. Existing analytical contracts remain unchanged.

**Validation:** Tests were run failing before domain implementation and before
application/adapter implementation, then made green. Synthetic checks cover
score conservation, weighted ties, lower direction, exhaustive small-population
integer minimality, missing data, attribution conflicts, ratio components,
period compatibility and equal-season aggregation. Adapter tests compare HTTP
and MCP results and prohibit gateway, credential and analysis save calls.
An offline comparison against the previous private study export passed 816
checks across five seasons; no private fixture entered the repository.
The full Python suite passes (256 tests); Ruff, strict mypy (114 source files),
source-ledger freshness and the working-tree publication audit also pass.

**Stopping point:** Backend reuse only. No UI, new prediction, auction pricing,
optimization, provider refresh, persisted scenario, commit or publication.

## Stats by rank in My Profile — September 27, 2026

**Personal question:** Across completed-season categories, where did my observed
finish sit among all league tiers, and how large were the adjacent stat gaps in
native and distribution-relative units?

**Delivered:** The user approved Option F from the synthetic rank-curve review
for the existing My Profile journey. The read-only allocation DTO now includes
every provider-exact standings tier with average-tie rank, tier size, native
value and an oriented P90–P10-relative offset from the personal tier. Angular
renders all-category small multiples with rank horizontal, season total vertical,
and a native/normalized scale switch. Selecting a card opens the same season's
existing evidence detail and retains missing-season states. The synthetic public
walkthrough shows the same approved shape and controls.

**Validation:** Focused domain, API/privacy and Angular tests cover tier payloads,
orientation, ties, zero range, season selection and local presentation. Build,
local startup, full tests and publication checks are recorded with delivery.

**Stopping point:** This is descriptive final-standing geometry. No category
exchange rate, feasible roster move, player production model or ROTO optimization
is inferred. The allocation formula and calculation version stay unchanged.

## Historical Category Allocation implementation — September 27, 2026

**Personal question:** In completed seasons with a reviewed whole-season manager
link, where did my category tier have a large open buffer to the next distinct
worse tier, and where was the next better tier comparatively close?

**Delivered:** Implemented `HCARE-2026-09-13-v1` from pure exact standings
geometry through a saved-archive application read, public DTO/API and My Profile
component. The all-category table leads with equal-weight median normalized
redundancy/opportunity, then exposes season evidence, strict signal support,
lineage and exclusions. Reallocation questions only list distinct high-buffer
source and reachable destination categories; they produce no score, exchange
rate or recommended move. The user approved the synthetic My Profile walkthrough
on September 27. The production panel follows the existing profile results;
category and season controls reveal evidence, with explicit loading, empty and
recoverable error states. The same synthetic walkthrough is an explicit Pages
artifact linked from the showcase home.

**Validation:** Synthetic tests cover orientation, open boundaries, best/worst
tiers, tied context, percentage fractions/points, missing values, zero range,
league sizes, attribution exclusions, strict quartiles, locked/reachable/fragile
signals and Strategy Map parity. API and frontend tests exercise the personal
endpoint, privacy boundary, loading, insufficient evidence, category and season
selection, league changes and normal rendering. Publication checks apply to the
new static walkthrough and the existing repository boundary.

**Stopping point:** The report remains one-category-at-a-time descriptive
history. It does not infer player cost, production correlation adjustment,
trades, 2027 strategy, scarcity, ROI, optimization or plan writes.

## GPT-6 orchestration V5 — September 27, 2026

**Accepted outcome:** Sol High owns leadership and implementation in one context;
Luna High handles bounded work and Astra High handles exceptional reasoning.

**Delivered:** Updated project defaults and policy, retired the separate engineer
and scientist roles into history, added the read-only frontier expert, preserved
decision-contract integrity and updated the publication allowlist and checks.
The lead remains explicitly user-overridable. See [V5](CODEX_AGENT_ORCHESTRATION_V5.md).

**Validation:** 31 focused publication tests passed and the working-tree audit
reported zero findings. Parsed TOML and preservation checks passed. These establish
configuration intent. Runtime role loading and workload performance require a
fresh chat and subsequent observed tasks; no live benchmark was run here.

**Stopping point:** Development workflow only; no application behavior, personal
global defaults, credentials, data or external publication changes.

## Historical Category Value Review implementation — September 12, 2026

**Personal question:** Across my newest completed ROTO seasons, which category
outcomes have jointly reviewed manager evidence and exact standings-tier context
without treating final outcomes as spending, intent or advice?

**Delivered:** Implemented contract `HCVR-2026-09-12-v1` as a pure domain
composition, fixed-window application read, personal-context API and My profile
review component. The five-season default and separately requested three-season
sensitivity preserve nested completed-season candidates, explicit exclusions,
native units, percentage-point display, lower-is-better deltas, average-tie
ranks and source lineage. The shared assignment resolver now rejects multiple,
shared, dated and unknown-scope current links before either personal report can
use them.

**Validation:** Synthetic domain, API/privacy and Angular journey coverage
exercise strict attribution, ties, directionality, percentage fractions,
zero-spread withholding, CAP/suggestive gates, nested windows, period-compatible
native summaries and endpoint validation. The implementation reads saved archive
data only and adds no schema, provider, credential or planning write.

**Stopping point:** This slice does not add scarcity, spending inference,
optimization, player/trade logic, projection or recommendation behavior. The
static synthetic review remains a prior artifact; production UI consumes only
the new local endpoint.

## Historical Category Value Review artifact — September 12, 2026

**Personal question:** Across my selected completed seasons, did my team
repeatedly finish beyond a historically useful category boundary while weaker
categories had comparatively nearby rank-gain opportunities?

**Result:** Added a synthetic, offline interactive HTML review with five-season
default scope, three-season sensitivity, manager-relative category emphasis,
exact standings-tier evidence, next-tier gaps, hold cushions, eligibility
counts, source lineage and keyboard-accessible category drill-downs. The
fixture demonstrates a conservative FT% possible excess-outcome pattern,
nearby AST/STL historical gains, a non-flagged BLK example, percentage-point
FG% handling, lower-is-better TO handling, ties and exclusions.

**Interpretation boundary:** The artifact deliberately does not infer auction
overspending, player scarcity, causality, feasible trades, or recommendations.
“Possible excess-outcome pattern” is a descriptive review signal about final
standings geometry, not a valuation or optimization result. The committed
artifact contains no private manager name, mapping, league identifier or real
league values.

**Stopping point:** No Angular/API/domain change or private local-data rendering
was added. The next step, if this review is useful, is to reconcile the same
bounded evidence against a small local archive sample without committing that
data, then decide separately whether any domain calculation deserves promotion.

## Analytics notebook pause and question-first reset — September 12, 2026

**Retrospective:** The notebook-first experiment established a reusable local
environment and reused backend calculations, but the user reports that the
resulting notebooks were not producing enough new insight and were not a good
interactive design experience. The recent commit sequence—from the MCP agent
interface lesson through the analytics showcase, UX refinement and notebook
infrastructure—shows that implementation momentum is ahead of the clarity of
the next analytical question.

**Decision:** Pause new notebook and dashboard implementation. Require a
user-authored question brief before another analytical slice: decision,
population/unit, scope, baseline, evidence gaps, useful-result criterion and
stopping rule. Use Sol for mathematical or statistical reasoning after that
brief is clear, and use implementation agents only for a settled, bounded
design.

**Stopping point:** Existing notebook infrastructure stays available locally,
but no new analysis question, visualization polish, Angular view, projection,
scarcity method or recommendation is authorized until the brief is reviewed.

## Notebook dashboards for historical analytics — September 11, 2026

**Personal question:** Can the next analytics questions be explored in a
readable, linked notebook workflow before any new Angular visualization is
built?

**Result:** Expanded the notebook adapter over the existing domain reports with
tidy manager/category, pressure, auction, and repeated-selection frames. The
category notebook now uses Panel as the Bokeh-backed layout and Plotly for the
heatmap, evidence table and category-specific pressure view. The auction notebook
adds separate tabs for observed spend concentration and repeated selections.
The layouts keep unlike units separate and retain coverage, keeper and shared-
management caveats instead of inferring intent.

**Runtime evidence:** Against the local archive, the adapter loaded 10 seasons,
8 categories, 109 auction rows and 1,735 selection rows; both Panel dashboards
constructed successfully. No database write occurred.

**Stopping point:** No new production statistical method, Angular widget,
projection, scarcity estimate, recommendation, or persistence change was added.
The notebook outputs were cleared before verification; real-data exploration
remains local and ignored.

## Notebook-first analysis workflow — September 11, 2026

**Personal question:** Can historical analytics be explored interactively with
the real local archive before we commit to another Angular visualization or
production calculation?

**Result:** Added an `analysis/` workspace with an `analysis` dependency group
for JupyterLab, pandas, Plotly, Bokeh, Panel, HoloViews, Matplotlib and Seaborn.
The first notebook reuses the existing historical category-pattern report and
loads the local DuckDB archive read-only. A small notebook-facing adapter keeps
exploration code separate from domain logic while making useful report rows
easy to inspect as pandas data frames.

**Guardrail:** Real league data remains local and ignored. A pre-commit notebook
audit rejects code-cell outputs, rendered payloads and personal/private paths;
the existing publication audit continues to reject local databases and raw
captures. A deliberate output test confirmed the notebook audit fails closed.

**Stopping point:** No Angular change, new domain calculation, persistence
schema, synthetic replacement of the local archive, or production
recommendation was added. Findings that survive exploration must still be
promoted into `src/` with tests before becoming application behavior.

## Category Strategy Map first slice — September 7, 2026

**Personal question:** Where did completed historical category standings require
larger or smaller production steps to move from one distinct value tier to the
next, and is one stopping boundary repeated strongly enough to label conservatively?

**Result:** Added a pure, on-demand historical transition-map calculation and a
purpose-built read-only API DTO. The existing League comparison view now lets the
user select a category, scan five normalized rank zones, inspect the conservative
classification and review every season's tiers, transitions, source lineage and
exclusions. Existing manager patterns, league pressure and auction comparison are
preserved.

The calculation groups exact ties, retains average ranks, normalizes with each
season's direction-aware P90–P10 range and gives each eligible season equal weight
per zone. `CAP_CANDIDATE` is possible only for one threshold that meets the
approved effect, support-count, quartile and leave-one-out stability contract.
Three-season results remain suggestive and unclassified. Missing values and
incompatible or incomplete rules are explicit exclusions, never zero values.

**Stopping point:** No ATTACK, PUNT, FLEXIBLE, player-pool scarcity, projection,
auction price, roster marginal value, recommendation, optimizer, cross-category
score, persistence change or schema migration was added.

## League comparison season-eligibility correction — September 7, 2026

**Personal question:** When five years or all history is selected, does the
category journey use every compatible completed season rather than only seasons
whose ESPN calendar endpoint happens to match 2026?

**Result:** Corrected the category-pattern compatibility boundary. Normalized
manager summaries and league-pressure distributions now include every completed
season with matching category semantics, complete team values and the required
reviewed manager attribution. The ESPN final-period calendar endpoint no longer
excludes otherwise comparable normalized results.

Raw counting-stat gaps and top-quarter thresholds retain a separate scale guard:
they summarize only seasons whose calendar endpoint is within five percent of
the selected reference season. Ratio categories remain directly comparable.
The UI states when dots cover more completed seasons than the raw summary.

The saved archive was audited before changing the calculation. All supported
seasons already contain complete category standings and reviewed mappings, so no
provider refresh or database write was needed. The oldest legacy season remains
excluded because its completion phase is unknown.

**Stopping point:** No category correlations, projections, live calculation
service, schema migration or ESPN import was added.

## League comparison history controls and evidence interaction — September 7, 2026

**Personal question:** Can recent seasons lead the comparison while older manager
history stays available, and can every league-pressure mark explain the archived
team evidence behind it?

**Result:** Implemented the approved iteration on the existing League comparison
journey. Last 3 years is the default, with Last year, Last 5 years and All history
options. Each change reruns the existing offline report against only the selected
saved archives and scopes the retained auction history to the same window. The
manager table orders reviewed 2026 participants by archived final rank, then
keeps legacy managers below them with explicit unavailable cells where needed.

The entire category-pressure row now supports pointer and keyboard selection.
Each distribution dot is a focusable control whose selected detail shows season,
team, value, rank, reviewed manager aliases and observation metadata. The old
Story 1/2/3 delivery labels were removed from analysis cards; the concise journey
navigation remains.

**Data readiness:** The existing local resumable import was run for every
supported season and all six archive datasets. Existing complete observations
were reused; additional available transaction and period-roster evidence was
saved. Unsupported legacy datasets retain explicit unavailable coverage.

**Stopping point:** No live calculation service, schema migration, category
correlations, projection, scarcity estimate or plan mutation was added.

## Historical category-pattern journey — September 6, 2026

**Personal question:** Across completed seasons, where did each reviewed manager's
teams repeatedly finish above or below that manager's own category baseline, and
what league separation sits behind one selected pattern?

**Result:** Implemented the approved three-story League comparison journey in one
bounded read-only slice. Story 1 scans all reviewed managers in a category
heatmap and toggles between shrunken relative emphasis and outcome level. Story 2
opens the selected manager/category cell into season rows, raw ranks, baselines,
assignment revisions and source metadata. Story 3 shows direction-aware raw
neighboring-rank gaps, top-quarter thresholds, ties, reviewed leader continuity
and season distributions. Team-level pressure remains available when manager
attribution is absent.

The report is derived on demand from immutable saved archives and reviewed
assignments. It requires no schema migration, persistence write or ESPN request.
Shared, dated, ambiguous, incomplete and rule-incompatible evidence is excluded
from personal aggregation rather than treated as zero. The existing auction
analytics remains below the three-story journey as secondary historical evidence.

**Stopping point:** No category-correlation matrix, 2027 player pool, projection,
scarcity claim, draft recommendation or plan mutation was added. The next product
gate is interpretation with real local history, not automatic expansion.

## Showcase architecture correction — September 6, 2026

**Review question:** Does each public architecture map describe the relationships
that actually exist in the current source, without forcing unlike experiments
through one visual template?

**Result:** Complete. The Layer Explorer now renders the application-backed
features from their feature-specific relationship labels and gives the
developer-only projection POC an explicit topology. The POC begins at its local
probe, branches to the public provider page, passes HTML through the semantic
parser, builds domain facts and writes an ignored local JSON artifact. It no
longer duplicates the domain, claims composition-root wiring or labels MCP STDIO
as HTTP. Regression tests reject duplicate/invented map nodes, while the existing
source-freshness and publication checks remain in place.

**Stopping point:** No runtime projection code, application service, FastAPI/MCP
surface, Angular flow or DuckDB persistence was added. The review also covered
all five published pages, their local links, shared style markers and browser
console output.

## Product-first showcase and dedicated Learning Lab — September 6, 2026

**Personal question:** Can a first-time visitor quickly understand the fantasy
basketball product while still finding the process and learning case study?

**Result:** Complete. The approved responsive mock is implemented as a static,
synthetic-only Pages refactor. The homepage now leads with the product question,
the three Explore / Review / Understand destinations, a compact product heartbeat
and product feedback. A single quieter Learning Lab entry follows those product
sections. The published `/learning-lab.html` route holds the five learning tracks,
product experiment, curated evolution, current lessons and changelog connection.

**Deliberately not built:** a new frontend framework, documentation platform,
CMS, feedback backend, runtime integration, analytics dashboard or public private
data. Pages continues to use an explicit static-file whitelist.

## Hashtag Basketball free projection POC — September 6, 2026

**POC question:** Can the public Hashtag table become a validated,
provider-neutral local projection snapshot before any premium purchase?

**Result:** Complete. Direct HTTP acquired the current public page without
authentication. A semantic parser handled the repeated provider header rows,
validated the 30 visible records, preserved field-goal and free-throw volume,
and captured provider IDs where present. The probe saves its normalized JSON
only in ignored local storage; no provider content enters source control.

**Purchase gate:** Ready to purchase premium through Hashtag's normal user flow.
The next experiment is limited to proving normal authenticated acquisition with
the same parser and contract. Do not add player identity, DuckDB persistence,
valuation, FastAPI, Angular or scheduled refresh work until that experiment
passes.

## Source-backed MCP architecture showcase — September 6, 2026

**Learning question:** Can a public, static architecture review explain the
completed local MCP proof while making drift between its claims and the repository
detectable?

The Architecture Review now opens on the local STDIO MCP thin slice, adds a
source-traced Codex → FastMCP → application services → saved evidence feature map
and request flow, records the accepted two-tool/read-only boundary, and embeds the
current server, DTO, composition-root and synthetic contract-test sources. The
Learning Laboratory homepage and curated changelog identify this as the latest
architecture update.

The source ledger was refreshed from the September 4 baseline to the current
implementation inventory. `tools/architecture_review.py` detects changed, added
or removed application source, and a showcase regression test prevents publishing
an architecture snapshot that silently drifts again. This is documentation and
publication work only; it adds no MCP capability or application runtime behavior.

**Architecture gate before remote transport:** the current local process builds
the full `ApplicationServices` bundle even though the tool surface is read-only.
Before Streamable HTTP, define a narrower MCP read-service composition or facade
so credential, provider, browser-login and planning capabilities are not merely
unused but absent from the remote-facing process boundary.

## Learning laboratory showcase — September 6, 2026

**Personal question:** Can the public showcase explain one personally useful
historical-analytics product while making the project's learning practices useful
for feedback and reflection?

The approved homepage flow is implemented as a bounded static extension of the
existing Explore / Review / Understand directory. It adds the active product
question, outcome and experiment, Now / Next / Later heartbeat, five learning
tracks, curated product evolution, latest product update and contextual feedback
exit. It reuses `showcase-theme.css`, ships no new framework or route, and keeps
the existing GitHub Pages whitelist and synthetic-only boundary intact.

**Deliberately not built:** a manifest/build system, documentation portal,
feedback backend, public runtime data, project-metric dashboard or new top-level
navigation tree. The product changelog stays a small repository document rather
than a fifth Pages artifact.

## Local MCP thin slice — September 6, 2026

**Personal question:** What saved league and historical category evidence can a
local Codex conversation inspect without refreshing ESPN or receiving any
credentials?

The STDIO POC is complete: FastMCP v3 is locked, the FastAPI and MCP adapters
share one `build_services()` composition root, and exactly two read-only tools
are available: `get_fantasy_context` and `get_season_results`. Their compact
DTOs omit provider payloads, credentials, filesystem paths and internal evidence
fields. Synthetic FastMCP-client contract coverage and a fresh local Codex CLI
session both discovered and invoked the tools over STDIO. No port, tunnel, UI,
write tool, refresh or import behavior was added.

**Later migration:** retain the tool layer, narrow its process-level service
capabilities, then mount FastMCP's Streamable HTTP app under `/mcp` in the FastAPI
process. Do not add that transport until multi-client or remote access is actually
needed.

## UI consistency correction — September 6, 2026

Align the published Analytics UI Review with the current Application Preview and
Showcase rather than the visualization renderer's independent theme. Reuse the
shared static product primitives in `docs/showcase-theme.css`, keep the approved
scan → inspect → pressure interaction intact, and retain explicit proposed-versus-
implemented language.

Future UI mocks must begin with `docs/ui-style-guide.md`, the current Angular
shell and the closest existing feature. `AGENTS.md` now makes that inspection and
reuse mandatory before mock creation or product-facing HTML changes.

## Public showcase delivery — September 6, 2026

The user approved the historical category-pattern mock for public design review.
Publish a three-part GitHub Pages showcase from `main`: a synthetic current-app
preview, the approved analytics UI concept and the source-backed architecture
review. The site root is the directory for those destinations. Status language
must keep proposed UI separate from implemented behavior, and publication remains
limited to audited static HTML and synthetic data. See
[showcase-strategy.md](showcase-strategy.md) and PRD amendment 42.

This publication is documentation and review infrastructure. It does not
implement the historical category metrics in the local application.

## Next confirmed design boundary — September 5, 2026

The next product question is historical and descriptive: summarize each reviewed
manager's category outcome level and relative emphasis, measure historical league
rank-gap pressure, and show recurring category relationships across completed
seasons. The user confirmed that 2027 projections and true player-pool scarcity
belong to a later phase.

The design is documented in
[historical category patterns](historical-category-patterns-design.md) and PRD
amendment 41. No implementation is authorized by that documentation pass. Before
production frontend work, use the required interactive context confirmation and
review a synthetic HTML mock of the bounded League comparison journey. The prior
next-priority note about shared category detail remains useful implementation
context, but this confirmed analytical boundary governs what that detail should
explain.

## Latest delivery agreement — September 5, 2026, confirmed MVP context

### UI streamlining — Stories 1–6 implemented

The approved profile-first flow is now the active configured-session shell:
My profile is the default, and planning, archive administration, rosters and
snapshot browsing are no longer mounted by the root component. Profile viewing
loads the existing historical read models without alias or mapping controls.

Competitor teams now lists only other reviewed 2026 identities, excludes My
profile, displays the provisional 2027-participation assumption, and opens the
same viewer. The normal viewer leads with draft spending and category results;
repeated player selections are retained as supporting evidence rather than a
routine list. Roster-derived counters and secondary roster analysis are not in
the first view. The confirmed private alias-review CSV has
now been reconciled through a local assistant-operated importer into append-only
whole-season historical assignments. The viewer requests every imported season,
so profile and competitor evidence is attributable across the saved archive.

Story 4 adds rank/team-count and last-to-first percentile labels to the scored
category heatmap, using the approved high-contrast palette without changing the
existing average-tie calculation. It also adds a bounded auction-overview read
model and My profile comparison view: HHI, top-one/top-three share, observed
spend and source coverage for each reviewed manager with eligible evidence. Missing
or ineligible evidence remains excluded rather than being represented as zero
spending.

Story 5 adds the approved cross-manager, cross-year auction pattern heatmap.
Users select top-one share, top-three share, HHI or observed $1–$3 purchase
count, then compare reviewed managers across completed seasons. Each cell
preserves data coverage and distinguishes unavailable evidence from an observed
zero; selecting a populated cell reveals its spend, source and assignment context.
Following user review, the heatmap is composed in Competitor teams and repeated
player selections are collapsed under supporting evidence on individual profiles.
The UI also defines top purchase budget share in plain language.

Story 6 implements the approved League comparison destination and removes the
league-wide auction heatmap from Competitor teams. Following the approved
`/private/tmp/story6-aligned-competitor-comparison-preview.html` refinement,
Competitor teams now uses one paired comparison board: My profile stays left,
the selected competitor stays right, and auction metrics align horizontally. The
approved follow-up comparison visualization overlays both spending curves on the
same budget-share graph (My profile green, competitor red) and renders two
same-shape category-by-year heatmaps side by side. On small screens, the paired
heatmaps scroll horizontally rather than collapsing into a misleading single
column. Comparison heatmap cells use compact rank/team-size labels (for example,
`7/13`) without visible percentile text, while accessible labels retain the
percentile context. Repeated
selections and search are absent from the routine UI while the historical records
and API calculations remain preserved.

**Next priority:** shared category detail and compact connection recovery.

Focused Angular coverage for the shell, profile viewer, competitor journey and
auction overview passes (35 tests). No stored plans, observations, mappings or
APIs were removed.

**Now:** the approved mock is being delivered as bounded stories. Story 1 adds
direct completed-season team comparison; Stories 2 and 3 will add the profile
insights and connection/refresh support. The historical insights are draft
spending, repeated selections and category results. Assume the 2026 participants
return in 2027; use reviewed local CSV identity links without a mapping UI.

The user approved `/private/tmp/manager-mvp-preview.html` on September 5, 2026.
The upfront context and mock-review gates are complete.

### Three-story delivery — approved flow

> Historical delivery snapshot. This was the September 5 handoff before the
> profile-first refactor; the latest delivery agreement above is authoritative.

The available implementation window is not sufficient for the whole personal
manager MVP without compressing important verification. The work is therefore
bounded into three stories. At that point, Stories 2 and 3 were unstarted.

The approved mock is `/private/tmp/manager-mvp-preview.html` (user approval
recorded September 5, 2026).

1. **Story 1 — Approved historical category comparison (implemented; frontend test runner blocked):** implement the approved
   Angular view using the existing FastAPI read model for direct completed-season/team
   selection, category results, accessible evidence, distribution detail, season
   reset, missing values and ties. Reuse `LeaguePatterns`; do not refresh ESPN
   or require identity mappings.
2. **Story 2 — Profile insights:** make My manager profile
   the default route and surface sourced historical draft-spend, repeat-selection
   and category-result summaries. Preserve existing planning and setup destinations
   without expanding mapping administration.
3. **Story 3 — Connection and refresh support:** wire the existing local
   connect/refresh status and useful cancellation/error states into the approved
   flow, preserving last successful observations on failure.

The prior plan below records earlier sequencing. The current brief in
[personal-product direction](personal-product-direction.md) takes precedence.

## Active plan — personal historical analysis, September 5, 2026

The user selected **understand past league results and category strengths**.
[PRD amendment 37](PRD.md#37-personal-product-first--accepted-scope-amendment-2026-09-05),
[workflow amendment 38](PRD.md#38-html-mock-review-and-newest-first-records--accepted-workflow-2026-09-05)
and the [personal-product direction](personal-product-direction.md) supersede the
older delivery sequences below. This update delivers documentation and learning
notes; it does not claim runtime UI changes or restored manager mappings.

1. **Review an HTML mock before frontend code.** Show a simple entry point,
   navigation, two-team comparison, category detail and return path with synthetic
   data and relevant empty/error states. Incorporate the user's UI/UX feedback
   and record approval of the flow and scope. Do not write frontend implementation
   while awaiting that feedback. This is the immediate next deliverable.
2. **Implement the approved comparison journey.** Reuse `LeaguePatterns` and
   existing Python category results. Offer direct season-team selection for the
   user's team and a comparison team, with reviewed links as optional shortcuts.
   Give the comparison a prominent entry point. Keep setup and manager
   administration secondary and the saved 2027 plan accessible.
3. **Verify the personal outcome.** With saved synthetic data and no assignments,
   compare two teams across scored categories, inspect a category distribution,
   and switch seasons without invalid team selections. Check ties, missing data,
   source details, keyboard access and existing link/plan compatibility. Then
   gather user feedback on one real historical question before adding more scope.
4. **Handle occasional mapping through conversation when needed.** Present
   candidate choices, save only reviewed links through existing local application
   operations, and verify revisions. Leave unresolved dates and identities open;
   a full-league mapping pass is optional, not an analytics prerequisite.

If the next observed need is saving a category insight, resolve the documented
edit-base revision issue before adding chart-to-plan writes. That issue does not
block the read-only comparison slice. Keep private data and mapping choices out
of the [learning journal](learnings/README.md).

### Outside the active backlog

Player price timelines, market calibration, draft simulation, new projection
integrations, live move analysis and predictive models await a specific user
decision. Identity administration gets fixes for actual blockers rather than new
general-purpose workflows. The scope guide records reconsideration triggers.
Preserve existing useful features, archived observations and assignment history.

## Earlier expansion tracks — removed from the active queue

The previous price-intelligence, draft-rehearsal and live-season sequences remain
recorded in PRD sections 33 and 36 and the analytics research. They are deliberately
not repeated here as upcoming work. Consult the current scope guide before
reactivating one. The 2027 planning target and data-quality requirements remain;
none of those future tracks is a prerequisite for historical team comparison.

The [deployment comparison](deployment-options.md) remains research only.
Implementation continues to bind solely to loopback.

## Cross-cutting delivery checks

- Every insight identifies covered seasons, source/effective/retrieval dates,
  statistical basis, calculation version and missing evidence. Include identity
  mapping scope when an insight attributes results to a manager.
- Manager preferences are descriptive inferences from fantasy choices. Display
  supporting records and sample counts; do not claim intent, causality or precise
  prediction probabilities from sparse historical observations.
- Historical prediction evaluation may use only information available before the
  target decision. Eventual season stats and current ADP are not past draft inputs.
- Keep one app process owning DuckDB writes. A later MCP process calls the local
  application interface and receives the same bounded evidence as the UI.
- Retain the launcher, sign-in flow, manual refresh and last successful data.
  The framework boundaries stay unchanged; introduce small modules for actual
  history, identity and draft use cases rather than speculative services.
- Continue meaningful synthetic tests and targeted local acceptance. No need to
  repeat live requests for fields already available in saved captures.
- Split growing frontend pages with lazy loading where useful before changing
  bundle budgets. Handle existing dependency deprecations with relevant updates.

No paid provider, cloud deployment, automated ESPN write or new framework is
required for the next historical-comparison slice.

## Delivery record

Entries are newest-first. They record prior implementation and acceptance, not
an instruction to continue the old milestone sequence. Keep new dated deliveries
above older ones, including same-day follow-ups.

## Delivered: personal scope and working agreements — 2026-09-05

Latest follow-up: recorded HTML mock review and user approval before frontend
implementation, token-conscious scope control, and newest-first tracking records.
Earlier today: captured the initial learning journal and personal-product pivot,
prioritizing historical results and category strengths. These are documentation
and working-agreement changes; the new mock and UI changes remain undelivered.

## Delivered: H1B linked-team category distribution — 2026-09-04

The first manager heatmap depends on confirmed assignment coverage. The follow-up
comparison keeps that evidence rule and adds a team-level path that works while
management dates remain unknown:

- Plot every team's within-season normalized category finish using the existing
  Python average-tie rank, with separate panels for each completed season.
- Compare the two linked teams across all categories in their latest unambiguous
  shared season; selecting a rank opens that category's league distribution.
- Highlight My manager's reviewed team link and a selectable comparison alias.
  Unknown-scope links select a team for display only; the detail labels the result
  as team-level and does not attribute full-season outcomes or intent.
- Show raw scored value, rank/team count and league median when a dot is selected.
  Keep the existing scored-record table as the complete accessible evidence view.
- Default the comparison to the other available alias so the first two reviewed
  examples produce a useful view without extra setup.

The connected local workflow created a user-requested provisional alias for one
exact team name observed in 2024–2026 and saved reviewed unknown-date links for
those seasons. Private names and values remain outside fixtures and public docs.
The UI uses saved patterns and identity mappings without a new provider request,
persistence model or frontend chart dependency.

## Delivered: H1 visual manager analytics — 2026-09-04

The September 4 [research](fantasy_basketball_2027_analytics_product_design.md)
and [implementation review](next-phase-review.md) make completed-season analysis
the first capability family. The first feedback slice adds to manager research:

- Pure Python auction summaries for observed non-keeper purchases: price-ordered
  cumulative budget share, top-one/top-three shares, HHI and low-cost counts.
- A responsive cumulative-spend curve with season selection, evidence details
  and a purchase table.
- An interactive season-by-category finish heatmap for the selected manager and
  optional comparison manager. Cells retain numeric average-tie ranks and expose
  scored values, medians, reconciliation and provenance on selection.
- Explicit language separating completed-season description from 2027 prediction
  and future live-season analysis.

This reuses manager profiles and saved archives without new ESPN requests,
persistence or chart dependencies. Synthetic domain and component scenarios cover
the calculations, rendering and selection behavior.

Validation: 137 Python tests and 29 Angular tests pass; Ruff formatting/lint and
strict mypy pass. The production Angular build passes with the existing non-blocking
initial-bundle and root-stylesheet warnings. The rebuilt loopback app reports
healthy and exposes the new typed auction profile; connected-data visual review is
left to the user so private league records do not enter screenshots or test output.

## Public architecture showcase — 2026-09-04

The public repository contains source, documentation and synthetic fixtures.
GitHub Pages serves the self-contained architecture review using a workflow that
stages only the reviewed HTML. Live ESPN access and all personal league storage
remain local. See [publication.md](publication.md) for the publishing process.

## Delivered: 5A, saved preparation and a user-led journey — 2026-09-04

The next-season workspace now turns the historical archive into local decisions:

- **Prepare for 2027** is the landing page for an existing league. Activities are
  Shape my plan, Research players & managers, and Set category priorities.
  Explore league history and Connection & data are secondary navigation.
- Create one persistent plan per league for 2027, with a selected historical rules
  snapshot, source observation, team count and explicit provisional status.
- Save manager/team context, auction budget or snake slot, keeper/strategy notes,
  historical analysis seasons and manager watchlists.
- Search the selected historical seasons, inspect draft costs and pick evidence,
  and save up to 100 players with target/watch/avoid, notes and personal bid ceilings.
  Names and source IDs come from the archive, not client-supplied provider facts.
- Show distinct seasons of reviewed non-keeper selections for each manager,
  retaining shared-management context in the underlying evidence. Unknown keeper
  status is excluded from the interest count; counts are not bid probabilities.
- Compare scored category references and reviewed personal results without pooling
  incompatible seasons. Save quantitative or qualitative category priorities.
- Retain unfinished preparation forms across in-app navigation and ordinary
  evidence refreshes. Saved revisions reject stale writes. Save before closing or
  reloading the browser; unsaved text is not durable storage.

DuckDB schema 4 stores plans alongside preserved archive observations. Migrations
back up schemas 1–3 before upgrading. Copied historical rules do not change when
new settings are imported; verified 2027 rule reconciliation remains future work.

Acceptance uses synthetic API, persistence, concurrency and component scenarios.
The local app is rebuilt and checked through its read-only APIs; see the latest
PRD implementation note for final counts and visual-inspection limitations.
The user's actual plan and manager selections are left for them to choose.

## Delivered: 4A–4C historical intelligence — 2026-09-04

The completed 2026 season is analysis evidence; 2027 remains the planning target.
Core milestones 4A–4C now ship together in the existing local app. The remaining
conditional transaction/timeline branch is explicitly gated on better evidence.

| Slice | Delivered behavior |
| --- | --- |
| 4A | Discover/import 2017–2026; dataset coverage; bounded, cached, resumable jobs; cancellation and restart recovery; separate legacy adapter |
| 4B | Season rosters/drafts/results; local aliases; manual and suggested manager links; co-managers, takeovers and reversible revisions; My manager/team |
| 4C | Repeat players, keeper-separated drafts, costs/budget shares, positions, overlap, scored outcomes versus retrospective profiles, comparison and league-wide selection search |

**Local acceptance:** modern and legacy archive imports, scored-category
reconciliation and preservation of earlier refresh history passed. Private league
counts, identities and captures are excluded from this public repository.

**Storage at 4A–4C delivery:** schema 3 (now schema 4 with 5A). Upgrades from v1/v2 checkpoint and create owner-only backup
files before transactional migration. Immutable archive observations contain
mapped domain records, not raw provider JSON. Import IDs plus dataset/attempt
identities make checkpoint recovery idempotent; deliberate refreshes append.
Manager revisions are independent of provider observations. A single shared
repository lock serializes DuckDB operations in the app process.

The legacy archive resolves draft names from saved same-season rosters where
available. Names can remain unavailable after a bounded metadata attempt; player
IDs and pick records remain visible.

**Coverage limits:** draft records are partial for full-draft coverage, eligible
pools and auto-draft status. Some older roster stats are unavailable. Retrieved
rosters have unknown effective dates. A 2026 bounded transaction sample and two
period-roster samples were recovered; pagination, executed-event coverage and
independent effective dates still need verification. Do not claim churn, holding
periods or a complete timeline. Legacy 2017 dated probes remain unsupported.

**Validation:** 117 Python tests and 22 Angular component/HTTP tests pass, along
with Ruff, strict mypy and the production build. Checks cover both migrations,
interrupted imports, cached retries, missing/incorrect provider records, isolated
league state, legacy array selection, identity corrections, dates/co-management,
ratio aggregation, tie math, rule changes, keeper separation and stale UI requests.
The build retains the existing non-blocking bundle/style size warnings; Python
reports two upstream test-client deprecations. The final visual pass could not run
while the Mac was locked; earlier archive navigation was inspected successfully.

## Earlier manager-research workflow — optional after September 5 pivot

1. Open Explore league history and import the available seasons for your league.
2. Create aliases in Manager profiles and select My manager explicitly.
3. Review season-team links, starting with 2026. Confirm full-season responsibility
   only where known; correct co-management or takeovers with separate periods.
4. Reuse suggested cross-year matches only after review. Missing/redacted source
   identity is resolved manually, never from Keychain or browser state.
5. Read profiles or search Player choices & category trends for supporting records.

No personal alias or assignment was invented during implementation. Team-level
results and draft browsing are usable before these identity reviews. The steps
above describe the existing UI; complete manager setup is no longer the intended
entry journey. Use assisted mapping only when the user's question needs it.

## Milestone 3: persistent league model

Implemented the next bounded slice after user confirmation of live connectivity:

- A DuckDB repository behind the application port, with versioned schema and
  transactional inserts for league settings, teams, players, and roster snapshots.
- Append each successful refresh; retain the previous state if a save fails.
- Import the existing latest JSON cache once, without deleting or rewriting it.
- Restore the most recent observation when reopening or switching back to a
  league and season; list and retrieve historical snapshots through FastAPI.
- Add Angular Material history paging and a separate saved-roster preview.
- Verify restart persistence, migration idempotence, empty rosters, schema version
  rejection, rollback, cross-league isolation, and recovery after UI errors.

Local acceptance passed: restarting the updated app imported the existing
observation, preserving its league contents and capture time. The saved-roster
preview was opened and visually checked in the browser without a new ESPN fetch.
Private league sizes and roster counts are omitted from public documentation.

The database stores the current mapped fields. Player statistics, full scoring
category definitions, roster-slot metadata, and projections remain future model
extensions. Raw captures remain available locally for that work. Earlier raw
captures are not backfilled automatically, and a snapshot comparison/diff is not
part of this milestone.

## Completed foundation

The Python probe, uv lockfile, safe JSON snapshots, synthetic fixtures, and
pre-commit hook are implemented. The user confirmed live browser sign-in and a
successful private-league refresh on September 3, 2026. This completes the
connectivity acceptance gate and authorizes the next roadmap milestone.

## Implemented slice: local browser workspace

The user approved a thin UI, browser sign-in, FastAPI, Angular Material, Domain
Driven Design, and Clean Architecture. This replaces the earlier instruction to
defer all UI work until after manual cookie setup.

1. Recorded the design amendment and dependency rules.
2. Added domain objects and application ports/use cases for settings, sign-in,
   cancellation, and refresh.
3. Implemented local settings storage, macOS Keychain, a dedicated browser sign-in
   adapter, and the ESPN domain mapper.
4. Exposed sanitized state through a loopback-only FastAPI API.
5. Built an Angular Material workspace for setup, connection, refresh, and rosters.
6. Added and launched the Mac app bundle; verified the local workspace opens.
7. Verified offline behavior, architectural boundaries, API security, frontend
   compilation, launcher behavior, and UI states. Preserved probe compatibility.

## Tradeoffs

- One process, one local user, one origin. FastAPI serves Angular and the API.
- Domain dataclasses stay framework-independent; adapters implement protocols.
- Keychain caches API cookies. A dedicated browser profile retains local sign-in
  state. The user completes ESPN login/MFA/CAPTCHA directly in that window.
- Serialize operations, surface progress, and keep the last successful snapshot
  on refresh errors. Switching leagues restores that league/season's saved state,
  or clears the displayed snapshot if there is no matching history.
- The existing .env probe remains a developer tool; the UI does not use .env.

## Acceptance

- Passed: 86 Python tests and 10 Angular component/HTTP tests using synthetic data.
- Passed: Ruff lint/format and strict mypy checks; production Angular build.
- Passed: cancellation during navigation, Keychain failure translation,
  credential-free responses, and failed-refresh snapshot retention.
- Passed: browser inspection of the initial workspace and invalid-input state.
- Passed: launched the generated Mac bundle from a stopped-server state and
  verified that the local UI became available.
- Passed by user confirmation: live ESPN sign-in and a private-league refresh.
  Offline tests independently verify behavior using synthetic data.

The first interactive attempt was reported slow while loading ESPN and later
timed out. The local API remained responsive. The initial implementation used
one generic sign-in message across all stages, so the original delay cannot be
attributed precisely from its diagnostics. The follow-up adds stage/timing
diagnostics, an earlier start to session detection, a slow-page notice, distinct
startup/navigation timeout errors, and cancellation-safe browser cleanup.
The user subsequently confirmed that sign-in and league fetching work. The
diagnostic improvements alone did not establish the original cause of the delay.
On the first retry with diagnostics enabled, Chrome startup took about 2.0 s,
the main ESPN document reached DOMContentLoaded at about 2.2 s total, and the
local state API responded in 3 ms. These timings do not establish when ESPN's
embedded sign-in form became usable or that account authentication succeeded.

The production build has non-blocking size warnings: the initial bundle is
635.78 kB against the default 500 kB warning threshold (below the 1 MB error
limit), and the workspace stylesheet is 6.01 kB against the default 4 kB warning
threshold (below the 8 kB error limit). The Python test runner reports two upstream deprecations from
the Starlette test client; all tests pass.
