# Project learning journal

## Lead with the next live-season decision · December 13, 2026

User feedback: the Mac interface is difficult to navigate and the phone view
needs a clear daily use. Assistant finding: place and recent scores took
priority over nearby category gaps. The waiver verdict also shared its
surface with a stronger invitation to review swaps. Put verified gain, risk
and action first, then disclose the evidence. The review preview is awaiting
product approval. [Rendered audit and review proof](../qa/2026-12-13-mac-pixel-ui-review.md).

## Protect roster assets before ranking category fit · December 8, 2026

User correction: a short slump gives no reason to release a core player.
Assistant finding: maximizing recent category gains over every drop can
select the player with the worst sample for the lens. Check market demand,
longer-window production, comparable replacements and acquisition cost
before scoring a swap. Preserve manual scenario math for an explicitly
chosen player and distinguish that calculation from a waiver recommendation.
[Waiver protection contract and verification](../waiver-drop-protection.md).

## Use the same keep branch for a stacked roster move — December 6, 2026

Assistant finding: if the proposed waiver drop would still start under a
trade-only offer, include its future contributions in both shooting ratios.
Its counting contributions cancel in the trade-only delta even when its
counting rate is unavailable. Compare the combined action against the same
keep branch so previously credited volume and unchanged starts are counted
once. [Scenario evidence rules](../roto-trade-waiver-scenarios.md).

## Preserve the date and slot behind roto usage — December 6, 2026

User decision: review roster checks and waiver comparison in the compiled local
app. Assistant finding: the current roster observation can identify a player's
team, eligible positions and injury designation. A dated assignment needs its
own source date and slot. Season-long roto usage additionally needs games the
league credited and a verified maximum at that same slot. Preserve those inputs
before estimating remaining games or pace.
[Source audit and evidence contract](../today-roster-evidence-contract.md).

## Sort observation keys before reading history payloads — December 5, 2026

Assistant finding: the live-season query could exhaust DuckDB memory as saved
observations accumulated because its window sorted full JSON documents. Order
the keys first and read payloads in bounded batches. Keep the same ordering and
history limit, and retain complete game logs only on the newest capture. Verify
with a large read-only history and a synthetic regression before restarting the
local backend.

## A morning brief needs two dated ownership checks — November 21, 2026

User decision: try the daily brief in Codex. Assistant finding: current
availability, league availability changes, and ESPN-wide roster-share movement
answer different questions. The report needs explicit prior and current
ownership to call a player newly available. Preserve the saved morning report
and check current availability independently before doing a roster comparison.
[Evidence and delivery rules](../in-season-mcp.md#morning-brief).

## Freshness needs dependency order and a quiet summary — November 8, 2026, latest

User decision: consolidate current-season refresh into one global action, then
reduce information overload with icons and hover explanations. Assistant finding:
a public news check uses saved ownership and cannot make league availability
current. A shared coordinator must refresh ownership first and invalidate every
consumer; source clocks and failures remain independent. Two visible groups plus
source disclosures provide a quieter interface without hiding errors. See the
[contract](../data-sync-design.md) and
[delivery evidence](../qa/2026-11-08-data-sync-delivery.md).


## Verify realistic feed size and preserve one news history — November 7, 2026, latest delivery

User decision: implement desktop injury opportunities with explicit sources and
no model calls. Assistant findings: the full public ESPN payload needed a bounded
stat filter, and new collection needed to share the existing player-news cache.
Strict ID/name/team joins retain unmatched coverage; source failures preserve
last-good evidence; market history begins at observation. See the
[sourced learning](injury-opportunity-evidence.md) and
[delivery](../qa/2026-11-07-injury-opportunities-delivery.md).

## Less initial detail still needs visible provenance — November 7, 2026, latest follow-up

User correction: simplify injury research for a full-size local desktop and make
news sources explicit. Assistant finding: the existing ESPN player adapter
separately parses RotoWire fantasy updates and ESPN articles. Surface those
attributions beside the report, distinguish app inference, and move supporting
history behind disclosure. See the [learning](injury-opportunity-evidence.md) and
[adapter preparation](../injury-opportunities-adapters.md). The revised desktop
mock is for review; production collection is not yet implemented.

## Injury facts, role opportunity and pickup trends need separate evidence — November 7, 2026

User decision: design balanced injury-first and pickup-trend discovery with league
fit and risks. Assistant synthesis: a verified absence does not establish its
beneficiary, duration or local availability. Save dated market levels, preserve
unknowns, and revisit the thesis when the injured player returns. Decision review
follows a verified claim cutoff; collection follows NBA reporting and local-app
availability. The [sourced learning](injury-opportunity-evidence.md) and
[feature proposal](../injury-opportunities-design.md) distinguish research findings
from unverified ingestion capabilities. Design/mock only; UI approval is pending.

## An empty provider record is not a zero-game observation — October 28, 2026, latest

User decision: diagnose and fix unknown GP/minutes in recent-actuals rankings.
Assistant finding: a successful refresh can contain both valid played games and
literally empty daily stat objects. Rejecting the whole history loses recoverable
evidence; treating every empty object as zero invents completeness. Exclude an
empty placeholder only when the independent season GP total accounts for all
played appearances, and retain event/period checks. Empty records cannot prove
window coverage. The [synthetic regression cases](../../tests/season/test_research.py)
also preserve missing/malformed data, unreconciled totals and explicit DNP behavior.
See the [repair evidence](../qa/2026-10-28-recent-game-empty-records.md).

## A source-only review misses changed dependency risk — October 25, 2026, latest follow-up

User decision: check security before committing and merging the completed
in-season work. Assistant finding: unchanged dependency declarations still held
versions with newly published advisories. Review the full resolved locks, not
only package diffs or the installed platform subset, and verify again after
updates. Compatible updates can leave vulnerable versions pinned by upstream
packages; narrow documented overrides plus normal build/behavior checks close
that gap. Distinguish a zero-match advisory scan from a claim of universal safety.
See the [dated review](../qa/2026-10-25-release-security-review.md) for sources,
remediation and acceptance evidence.

## Decision controls need a visible place in the journey — October 25, 2026, latest

User annotation evidence: the working live-season rankings still hid category
context behind By category and repeated refresh/settings panels ahead of the
research tabs. The user requested an explicit landscape → focus → target →
comparison sequence and confirmed separate alternatives against one replacement.
Assistant synthesis: reducing prose is insufficient when a decision control has
no discoverable home. Make the scenario visible, carry it forward without an
Apply step, distinguish relative fit bars from predicted point gains, and put
method details in accessible help while keeping counts/unknowns visible. The user subsequently approved the
[reviewed workflow](../season-workflow-design.md). Production uses that sequence;
[delivery evidence](../qa/2026-10-25-season-workflow-delivery.md) records the
implementation and validation. This distinction matters: a priority-weight
heuristic and per-game stat difference remain research tools, not an expected
roto-point forecast.

## A visible actuals panel does not make a ranking actuals-based — October 24, 2026, latest

User feedback: whole-team fit should factor in current ESPN production after an
input audit exposed dependence on a dated projection's role assumption. They
confirmed actuals-first 7/15/30-day rankings with projections separate. Assistant
synthesis: identify which source actually drives the player vector; showing
recent games beside a projection score does not update that score. Reuse one
selected basis across both lists and conditional comparisons, retain source
cutoffs and sample sizes, and never silently fill missing actuals with a prior.
Observed per-game production already includes observed playing time. See the
[approved contract](../outlook-live-fit-design.md). The user subsequently approved
the preview and requested implementation; source selection now drives the actual
calculation and is retained in watch provenance.

## Discovery and move evaluation need different gates — October 24, 2026, latest delivery follow-up

User decision: implement the reviewed immediate waiver/roster lists and focused
investigation flow. The implementation shares per-game coordinate arithmetic with
the existing net-move calculation while deferring replacement/starts gates until
a move is requested. Assistant synthesis: preserve source and revision validation
without making scenario inputs a prerequisite for browsing. Treat roster research
as player context so a watch reason does not silently become a drop proposal.
Unknown roster details remain visible and unranked. The
[approved contract](../outlook-shortlist-design.md) and synthetic gross/net
reconciliation checks establish the quantity boundary.

## A useful calculation still needs a useful entry point — October 24, 2026, latest follow-up

User feedback: the overall-fit calculations work, but waiver research feels clunky
because standings, explanatory panels and scenario inputs precede the ranked
players. The user wants to browse holistic targets in order, then investigate,
and separately review roster players from low contribution upward. They confirmed
per-game fit for initial discovery. Assistant synthesis: separate the discovery
quantity from the later net-move quantity; do not require a hypothetical drop to
browse, and do not label missing evidence as weak contribution. The
[proposed flow and contract](../outlook-shortlist-design.md) await interface approval.

## Preserve context when a research index becomes useful — October 24, 2026, latest follow-up

User decision: implement the reviewed overall waiver-fit direction. The bounded
release uses current league geometry and dated projection rates, with explicit
manual starts. Assistant implementation lesson: a reproducible watch reason
needs the replacement, strategy, priority snapshot, method and source signature,
not just the candidate name. Unknown geometry must withhold the complete vector
instead of silently increasing the weight of covered categories. A zero-span
category cannot acquire an invented unit scale. See the
[approved decision contract](../waiver-recommendation-design.md) and synthetic
checks in `tests/season/test_recommendations.py`.

## Vector fit is a screen, not the roto objective — October 24, 2026, latest

User request: use a team category-need vector to find overall waiver targets;
confirmed season priorities and next-seven-day decisions. Assistant synthesis:
prioritize reachable gains and fragile existing points, preserve magnitude and
native units, and evaluate add minus drop. A fixed linear score subtracts the
same replacement constant from every candidate, so changing that drop alone
cannot change its ordering. Nonlinear category thresholds and feasible starts
can reverse the result. The synthetic example demonstrates a lower-fit player
winning a conditional point and the same move becoming harmful against another
drop. See the [derivation and worked cases](../waiver-recommendation-design.md)
and [primary cosine definition](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html).

## A successful refresh has a specific source boundary — October 23, 2026, latest

User decision: lead waiver research with recent ESPN performance and keep saved
projections separate. Assistant synthesis from the execution path: a successful
league refresh establishes a saved league observation, while player comparison
rates still depend on compatible Hashtag imports and reviewed identity links.
Expose coverage and each source date at the decision point. An empty comparison
can also result from explicit zero assumed starts; do not treat that as proof of
a failed provider read. See the [source review and mock proposal](../live-season-waiver-research-contract.md).

## Let the chat choose its model — October 22, 2026, latest

User decision: retire the repo's V5 agentic orchestration framework so a new
conversation can use the personal GPT-6.1 Sol default or a model selected at
start. Assistant synthesis: a project `model` setting overrides the personal
default, while `AGENTS.md` can continue to prescribe routing even after the pin
is removed. Retire both active controls, preserve the experiment as history, and
keep domain decision and verification rules independent of model choice. See the
[retirement record](../CODEX_AGENT_ORCHESTRATION_V5.md).

## A projection mean does not supply confidence — October 22, 2026, latest

User request: research early-season percentage fluctuations and Bayesian concern
using fresh league data. Assistant synthesis: preserve earned makes/attempts;
learn individual ability from correctly scoped player actuals; weight a future
team ratio by its future attempts. A dated point projection does not determine
prior strength, and a full-roster equal-games reference is not the current shooter
mix. Credible intervals for ability differ from predictive intervals for outcomes.
Validate priors and coverage on held-out data before turning probabilities into
Observe/Review/Compare labels. See the
[source-backed research](../early-season-percentage-research.md) and
[Stan pooling example](https://mc-stan.org/rstanarm/articles/pooling.html).

## Missing inputs should change the claim — October 21, 2026, latest

User decision: implement a clean season UI and league-context waiver research.
Assistant synthesis: manual starts support conditional player contributions,
but cannot establish pickup legality, a future team percentage or a gain in
future league points. Keep methods behind accessible help while preserving
unknowns and freshness. Source-linked rates, dropped production, waiver timing
and FAAB address different parts of the decision. See
[contract](../live-season-implementation-contract.md) and
[delivery](../qa/2026-10-21-live-season-delivery.md).

## Earned fantasy stats and roster potential have different grains — October 20, 2026, latest

User decision: after the draft, plan daily season outlook and seven-day roster
decisions using current league context. Assistant synthesis from source review:
the normal league snapshot retains roster identities, historical player mapping
selects whole-season actuals, and draft projection aggregation explicitly models
full-roster production. A current roster cannot reconstruct the fantasy points
already earned, and scheduled NBA games do not establish usable fantasy starts.
Build on official credited team totals, explicit lineup/cap assumptions and
versioned daily evidence before claiming marginal move value. Compare gains and
losses across all categories. See the [source-backed PRD](../live-season-decision-support-prd.md#3-codebase-review-and-reuse)
and its [analytical boundaries](../live-season-decision-support-prd.md#7-analytical-definitions-and-boundaries).

## A live-room display label is not its team identity — October 19, 2026, latest

Observed adapter failure: a practice room used full team names while its real
counterpart used short manager labels in Summary. Assistant synthesis: verify
actual settled-result parsing in addition to lobby access. Resolve display
references only through unique provider-declared current-room associations and
corroborating source IDs; reject ambiguity rather than guessing. Keep owner
references ephemeral and separate from reviewed historical manager identity.
See [repair evidence](../qa/2026-10-19-live-auction-mcp.md).

## Capacity does not imply willingness — October 19, 2026, latest

User decision: a simple rival guideline is enough, placed inside the inspected
player pane. Assistant synthesis: remaining cash can bound a bid but cannot
establish willingness to pay. A cash-per-slot normalization inflated late prices
in the practice replay, while the ESPN anchor already described its prices
closely. Cap a simple spending allowance at that anchor, show the legal ceiling
separately and label sensitivity assumptions. A good aggregate price replay
does not identify individual losing managers' hidden stops. See
[contract](../rival-bid-guideline-design.md) and
[delivery evidence](../qa/2026-10-19-rival-bid-guideline.md).

## Remaining cash is an allocation constraint — October 19, 2026, latest

User decision: expose remaining-room value beside the fixed baseline and keep a
dynamic acceptable range. Assistant synthesis: reserve minimum bids before
allocating discretionary money, exclude stranded cash on full teams, and retain
the full modeled population when display filters change. A room allocation and a
personal balanced-completion stop answer different questions; neither is proof
of a future clearing price. Reuse one freshness gate for both displayed guidance
values. See [contract](../auction-opportunities-design.md).

## Price anchors and recommendation scope — October 19, 2026, latest

User decision: compare a broad strategy-fit population with ESPN anchors, ignoring
old shortlist conviction and practice results. Assistant synthesis: fixed model
allocations, the provider's room-adjusted default value, average observed salary
and a personal completion ceiling answer different questions. Keep their source
dates and units explicit. A recommendation view can ignore old evidence without
deleting it; scope its live overlay to a reviewed session and invalidate
asynchronous advice after semantic state changes. See the
[approved contract](../auction-opportunities-design.md) and
[delivery evidence](../qa/2026-10-19-auction-opportunities.md).

## Source snapshots before event replay — October 19, 2026, latest

User decision: use Draft Summary for the current draft state instead of rebuilding
bidding history. Assistant synthesis: a complete settled-purchase snapshot plus
independent cash/maximum-offer checks gives a smaller recovery contract than a
bid-event stream. Joining late and reconnecting become the same reconciliation
problem. Preserve unknown identity and coverage explicitly; a freshly read page
is not proof of a healthy source. See [contract](../live-auction-mcp-contract.md)
and [acceptance record](../qa/2026-10-19-live-auction-mcp.md).

Started September 5, 2026. These notes capture what this project is teaching us
about building with an AI coding agent and managing a personal product.

- [Historical study reuse](historical-study-reuse.md): defining cheap points,
  preserving cohorts and ties, and verifying the approved flow on the user's screen.
- [Offline authentication boundary](offline-authentication-boundary.md): saved
  analysis lifecycle must not request live credentials; Python sessions stay in memory.
- [Vibe coding experiences](vibe-coding.md): delegation, feedback, verification
  and learning the implementation.
- [Retired Codex orchestration experiment](../CODEX_AGENT_ORCHESTRATION_V5.md):
  V5 and the [V3–V4.1 journey](../CODEX_AGENT_ORCHESTRATION_V4_1_AND_LEARNING_JOURNEY.md)
  remain available as history; the repo no longer pins a model or routes roles.
- [Product management insights](product-management.md): scope, user journeys,
  assisted workflows and deciding what deserves a feature.
- [MCP as an Agent-Computer Interface](mcp-agent-interface.md): why REST/OpenAPI
  and MCP can be sibling adapters optimized for different consumers.
- [Current personal-product direction](../personal-product-direction.md): the
  decisions that now govern the backlog.

## Auction decision density — October 19, 2026, latest

User decision: regular desktop monitors are the auction target. Assistant synthesis:
search and price guidance need to remain visible together; reducing explanatory
text alone leaves too much navigation cost. A manual bid comparison should name
an exact-stop bid explicitly, retain uncertainty, and never imply a live provider
feed or a guaranteed purchase. Short source headlines can stay visible while
long reports expand. See [approved review](../auction-night-ux-review.md).

## Completion feasibility versus bidding certainty — October 19, 2026, latest

The [balanced price delivery](../qa/2026-10-19-balanced-prices-delivery.md) separates
original value, room cash allocation and personal completion limits. A maximum
candidate price can bind at its reference while many completion costs remain
possible: label the returned witness reserve as an example, not a proved minimum.
Prefilling a recorded price is data-entry convenience, never evidence of a sale.

## Confirmed resets and ambiguous responses — October 19, 2026, latest

The [delivery QA](../qa/2026-10-19-clear-board-delivery.md) tests a reset that saves
but returns an error. Recovery must reload the authoritative revision before a
new confirmation. API readiness alone does not establish that the visible action
is connected; verify the built interface using a disposable board.

## Calculation, transport and pending states — October 19, 2026, latest

The [baseline QA lesson](balanced-auction-ceilings.md) separates arithmetic time,
compressed transfer, browser review state and an unanswered HTTP request. A
synthetic mobile viewport cannot establish the actual phone network's behavior.

## Source outlook at the decision — October 19, 2026, latest

The [player-context lesson](balanced-auction-ceilings.md) records the approved
news-first inspector, a previously omitted source field, independently meaningful
dates, and failed-check cooldown alongside successful-cache freshness.

## Practice reset and evidence correction — October 19, 2026, latest

The [reset lesson](balanced-auction-ceilings.md) distinguishes disposable tracking
from actual historical purchases, requires current recommendations to follow the
cleared state, and protects newer picks from stale reset confirmations.

## Established-star nominations — October 19, 2026, latest

[Established stars and nomination evidence](balanced-auction-ceilings.md)
distinguishes low projected-game value, current market discounts, earlier winning
bids and conditional nomination tactics. A hypothetical games sensitivity must
not silently become a new bid ceiling or an assumed waiver-recovery value.

## Report visibility — October 19, 2026

The [report-rendering lesson](balanced-auction-ceilings.md) records why a complete
embedded dataset can still leave an empty table, and why generated-file checks
and a useful script-free view are necessary alongside numerical validation.

## Balanced auction ceilings — October 18, 2026

[Balanced auction ceilings](balanced-auction-ceilings.md) records the user's
report-first scope, separate suitability policy, conditional completion limits,
spending-shape exceptions and the boundary between model verification and
predictive validation. Private player rows and league evidence remain ignored.

## Supplementary guidance and interaction — October 18, 2026

User decision: approve the compact Prepare/Auction mock and implement it.
Assistant synthesis from the [delivered UI](../qa/2026-10-18-ui-remediation.md):
move methods to accessible help while retaining dates, warnings and recovery at
the decision. A hover trigger and click trigger can interfere when both toggle
visibility; explicitly showing on click preserves access after hover. A small
global detail control can also pull a large dialog dependency into startup;
deferring the dialog keeps the initial bundle within the existing budget.

## Recovery at the point of action — October 18, 2026

Assistant synthesis from the [QA repairs](../qa/2026-10-18-ui-remediation.md): a
page-level error cannot recover an action inside a modal that hides the page.
Show recovery beside the failed action. Cache presence is also not cache success;
retain successful evidence while allowing failed first reads to retry. A failed
read does not establish missing identity setup. The user's request to reduce
explanatory text is a product decision; the proposed info-icon layout still needs
its own mock approval.

## Simple bidding guidance delivery — October 18, 2026

The approved [bid-guide delivery](../auction-bid-guide-design-review.md) uses two
prices and progressive disclosure. An explicit reserve is preferable to silently
calling a minimum-only completion plan prudent. Treat legal capacity, current
room allocation and a personal stop as different quantities. Pin board and plan
identities/revisions so a correct calculation is not shown for the wrong context.

## Auction bidding guide — October 18, 2026, latest

[Bid-guide framework](../auction-bid-guide-framework.md) separates an original
contribution baseline, a remaining-room allocation, a personal stopping rule and
legal affordability. A proposed discount range is a buying policy, not a price
confidence interval. Full-team cash and a room with no remaining rivals expose
why a money-ratio adjustment alone can mislead near the end of an auction.
The feature proposal and mock remain pending review.

## Player context — October 18, 2026, latest

[Player context](player-context.md) records capture-versus-import chronology,
stable player identity, separate provider notes and the live-source compatibility
boundary.

## UI build identity — October 18, 2026

[UI build identity](ui-build-identity.md) records loaded-versus-served version
semantics, safe build stamping, and the blank-note/readiness diagnosis.

## Auction Team board — October 18, 2026

[Auction Team board](auction-team-board.md) records the approved recording flow,
spending/category chart definitions, real-drag verification boundary and shared
ledger recovery requirements.

## Draft strategy stress tests — October 17, 2026

[Draft strategy stress tests](draft-strategy-stress-tests.md) records the separation
of contribution value, opponent demand and acquisition cost, with a framework-first
balanced-draft follow-up. Earlier entries cover bidding weights versus realized
outcomes, complete-room budget feasibility, held-out comparisons and visible
position-coverage failures.

## Premium acquisition boundaries — October 17, 2026

[Premium projection boundaries](premium-projection-boundaries.md) records the
separation of sign-in, access verification, complete provider coverage and ESPN
eligibility, plus staged activation and credential isolation.

## Auction allocation baseline — October 17, 2026

[Auction allocation baseline](auction-allocation-baseline.md) records the user's
valuation-first priority, separation of acquisition from method development,
the declared population and budget contract, and numerical/interpretation limits.

## Draft journey update — October 11, 2026

[Draft preparation boundaries](draft-preparation-boundaries.md) records the approved
manual companion, partial-data limits and browser verification lesson.

## How to maintain this journal

Insert a dated entry at the top of the entries when a conversation changes our
understanding, exposes a useful failure or establishes a reusable practice. Keep
newest first, including same-day follow-ups. Use this small structure:

```text
Date and lesson title
Conversation evidence: what the user said or what we observed; cite a source.
Interpretation: the lesson we draw from it, explicitly labeled as synthesis.
Practice: what we will do differently on the next relevant task.
Follow-up: what remains untested, if anything.
```

Keep the original lesson when later experience changes it; put the correction
above it and reference the older lesson. Apply newest-first ordering to decision,
amendment and delivery tracking records too, with current guidance above history.
Capture meaningful lessons rather than logging every implementation step. Put
accepted scope changes in the PRD amendment section and update the active plan;
the journal explains the reasoning but does not independently authorize features.
This is a manual, conversation-driven habit, with no scheduled capture task.

## Conversation sources

Dates below use America/New_York. Titles identify the existing conversations;
these are paraphrased learning notes, not transcript exports.

| Source | Conversation | Evidence used |
| --- | --- | --- |
| S30 | Category strategy verified and approved for publication — October 10, 2026 (this conversation) | User defines cheap points as small historical stat gaps, approves the League comparison mock and real flow, confirms the in-app update works, and authorizes remote-main integration with public learning updates |
| S29 | Remove Python Keychain access — October 10, 2026 (this conversation) | User rejects Python access to Keychain, requests ESPN browser sign-in plus a local token and affirms credential-free offline history |
| S28 | Reuse historical study calculations — October 10, 2026 (this conversation) | User asks to promote only calculations useful in the completed-season study, requests TDD and approves the bounded saved-only service plus HTTP/MCP scope |
| S27 | Implement Stats by rank — September 27, 2026 (this conversation) | After reviewing the revised Option F mock, the user approves it for the real local app and explicitly requests local verification, publication and merge to main |
| S26 | Flip the point-tier chart axes — September 27, 2026 (this conversation) | User likes the corrected point curve but asks to try rank positions on the horizontal axis and accumulated category stats on the vertical axis for a more intuitive reading |
| S25 | Correct the point-curve threshold orientation — September 27, 2026 (this conversation) | User notices that the mock's blue current-value marker should sit between the green worse-tier and orange better-tier markers; source review confirms a sign error in the worse marker position |
| S24 | ROTO point normalization review — September 27, 2026 (this conversation) | User approves the usefulness of A, B and C, then asks for a cross-category metric and mockups that relate adjacent category-stat gaps to ROTO-point tiers while helping them reason about resource allocation |
| S23 | Combined historical buffer view — September 27, 2026 (this conversation) | User likes the complementary full-league and across-category visual options, then asks for one mock that shows all ranks across all categories to better reason about potential ROTO-point gains and resource movement before deciding on implementation |
| S22 | Historical buffer visualization review — September 27, 2026 (this conversation) | User says the current numeric report is hard to interpret at a glance and asks to compare their 2026 position, adjacent rank gaps and category buffers through two synthetic visualization options before deciding on a feature change |
| S21 | Historical category allocation completion — September 27, 2026 (this conversation) | User confirms the bounded historical report, reviews the synthetic My Profile mock, then authorizes full application and documentation completion plus publication of the synthetic page |
| S20 | GPT-6 orchestration migration — September 27, 2026 (this conversation) | User challenges separate Sol engineer/scientist agents, chooses shared context and Sol High for leadership plus implementation, retains Luna High for bounded work and Astra High for hard problems, then authorizes implementation |
| S19 | Notebook-first analytics retrospective — September 12, 2026 | User reports that the notebook and model experiments produced weak insight despite strong mathematical reasoning, identifies insufficient problem context and unclear direction as the main iteration gap, and pauses further analytics implementation until a concrete question is articulated |
| S18 | Correct League comparison season eligibility — September 7, 2026 | User notices the four-season ceiling under Last 5 and All history, requests a completeness check before another ESPN pull, then authorizes the calculation fix after the archive proves complete |
| S17 | Refine League comparison recency and interaction — September 7, 2026 | User reports the category-pressure interaction regression, approves recent-history windows and 2026-rank ordering with legacy managers last, removes delivery labels, requests full local archive coverage, and requires interactive pressure dots |
| S16 | Implement the approved historical category-pattern journey — September 6, 2026 | User asks to deliver scan managers, inspect one pattern and check league context in one pass using real archives and reviewed mappings, while retaining auction history and stopping before correlations |
| S15 | Product-first showcase and dedicated Learning Lab — September 6, 2026 | User approves the revised static mock after moving product heartbeat above and Learning Lab below product feedback, then requests implementation |
| S14 | Hashtag Basketball free projection POC — September 6, 2026 | User provides a backend-only POC plan and asks for implementation; public-page acquisition, semantic parsing and private local persistence are verified before premium purchase |
| S13 | Publish the MCP architecture in the Learning Laboratory — September 6, 2026 | User clarifies the local server is a thin-sliced STDIO POC and asks for a current public architecture review plus an explicit check for drift from its earlier static snapshot |
| S12 | Learning laboratory showcase — September 6, 2026 | User provides the Learning Lab strategy, approves the homepage mock, and asks for the static public implementation |
| S11 | Local MCP thin-slice POC — September 6, 2026 | User supplies an implementation-ready two-tool STDIO design and requests delivery only through its Definition of Done |
| S10 | Align the public analytics UI review — September 6, 2026 | User identifies visual inconsistency across published pages and requires future UI mocks to start from the repository's current components and style |
| S9 | Review and publish the analytics mock — September 6, 2026 | User approves the historical category-pattern design and chooses a three-part GitHub Pages showcase for product exploration, UI review and architecture education |
| S8 | Refocus app on personal use — September 5, 2026, MVP reset and context confirmation | User requests a fresh profile-first MVP using local CSV mappings, assumes 2026 participants return in 2027, confirms three historical insight areas, and prefers upfront choices followed by autonomous work |
| S7 | Refocus app on personal use — September 5, 2026, UI/UX follow-up | User reports navigation confusion; requires HTML mock feedback before frontend code; identifies feature growth as token waste; requests newest-first learning and tracking records |
| S6 | Refocus app on personal use — September 5, 2026, priority reply | The user selected “Understand past league results and category strengths” as the leading outcome |
| S5 | Refocus app on personal use — September 5, 2026 | Request to record learnings, reduce nonessential features, resolve a small league's mappings conversationally, and focus on a personal product |
| S4 | Review PRD and plan analytics — September 4, 2026 | Request for a research prompt; historical/live separation; visual analytics for feedback; alias-workflow friction; request to prioritize useful two-team analytics |
| S3 | Research HTML architecture reviews — September 4, 2026 | The user's interest in reusing the interactive review format for understanding code and discussing next steps |
| S2 | Create fantasy basketball repo — September 3–4, 2026 | Browser sign-in and no-terminal use; learning FastAPI/Angular; completed 2026 versus future 2027; decision-oriented navigation; an HTML artifact to review the implementation |
| S1 | Brainstorm fantasy basketball app — September 3, 2026 | Personal league decisions, team-relative player value, conversational data access, and the intention to vibe code a local repository |

The first entries are grounded in these retrieved project conversations and the
current request. They are not an exhaustive account of other conversations or a
fresh audit of all previously reported implementation results. Technical findings
are linked to the relevant project review where useful.

## Publication boundary

Keep these versionable notes limited to generalizable project lessons. Do not
copy private team names, manager identities, actual league results, personal plan
contents, raw transcripts, credentials or machine-specific paths into them.
Actual mapping choices and private review notes belong in existing local storage,
outside Git and Pages. See [publication rules](../publication.md).
