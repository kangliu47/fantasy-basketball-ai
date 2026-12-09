# Today and ranked waiver regression checklist

## December 8, 2026 · Value and lead acceptance review

Use the full saved season profile and established role context before
classifying a player as expendable. Verify the provider's drop restriction
and league setting independently. A modeled loss that reaches the saved
category cushion blocks every automatic lens and shows Hold in a named
scenario. Keep the existing comparison controls and both trade tables.

## December 8, 2026 · Roster-value safeguard

A seven-day comparison placed a core roster player on several waiver
shortlists. The Mac app first paused automated swaps. The corrected flow
screens drops and acquisition costs before any lens uses recent category
fit. Exact manual comparisons, standings and roster evidence remain available.
Use the [waiver drop contract](../waiver-drop-protection.md) to check all four
lenses, manual protection, scenario sensitivity and the bilateral trade.

## December 8, 2026 · Mac release scope

Kang approved both preview phases for the normal Mac launcher. Release the
same Today layout and ranked workflow on loopback port 8765. The compiled
app reads the existing workspace. The synthetic server stays independent
on port 8813.

Use the real saved league to check continuity, category movement, roster
evidence, shortlist freshness, and both sides of a hypothetical trade.
A current league connection and ownership check are required for live
rankings. Usable starts, lineup capacity and the claim cutoff remain
unverified. The dedicated ESPN connection and sync read the league.
Comparisons make no ESPN transactions.

The local rollback returns to `codex/daily-standings-snapshots` at
`f03323a` with its saved Angular build. Stop the verified listener on port
8765 before swapping the checkout and build, then reopen the same
`Fantasy Basketball.app`. Keep the workspace database and preferences
in place. This release has no schema migration.

## December 8, 2026 · Preview implementation approval

Kang approved both phases for an isolated preview, starting from the
`fantasy-analytics-v1` mock at `a77f03d`. Open the normal Angular Today
entry to explain the scored change, judge any reported lineup or role change,
and see one candidate drop for the leading pickup within 30 seconds. Verify at
desktop width and 390×844. Finish with a separate loopback, read-only preview,
passing checks and a feature branch with upstream. Production remains at its
existing checkout and service.

Use matched daily snapshots for category attribution. Use saved source
observations for news and the existing seven-day named move calculation for
pair and two-team comparisons. Rankings are conditional on a shared explicit
starts scenario and cover the saved pool only. When matchup or slot evidence
is absent, show the decision-changing unknown and an evidence link. Keep
Trending and full standings as research destinations.

### Preview ranking contract and fixtures

The Today read is scoped to one saved team, capture signature and seven-day
recent actuals. The shortlist scores each returned, ownership-consistent
pickup against compatible roster drops with at least two games each. Each
comparison assumes three starts for the pickup and three for Keep. Eligibility,
actual slots, clearance before the starts and remaining caps are unverified.
Known availability exceptions exclude pickups. Incomplete pairs are omitted.
A partial saved pool retains its coverage label. Dated ownership suppresses
the shortlist after 30 minutes, and stale or failed actuals cannot support it.

The server reuses the named move category arithmetic. For a positive change
it measures the fraction of the gap ahead and for a negative change the
fraction of the lead below, capped at one per category. A side with no
neighbor contributes no pressure. Rows with neither distance or missing
deltas or credited baselines cannot score. Overall weights categories
equally. Steals & blocks weights each eightfold and doubles the assists-loss
penalty, filtering pickups to SF/PF eligibility. Assists & shooting weights
assists fivefold and shooting threefold, with double penalty for losses in
those categories. Injury openings require a saved teammate injury report,
a linked player story, at least two played games on each side and a
five-minute observed increase. Those openings rank by minutes gained and then
fit. The shortlist keeps the best positive pair per pickup, up to ten per
lens. It shows the first tested lower pickup-start count that produces Hold,
when present. These are conditional research heuristics.

The preview opens at `http://127.0.0.1:8813/` with the normal compiled Angular
entry and the actual saved-read FastAPI routes. The banner links to Current,
Single, Partial, Stale and Empty synthetic states. From an isolated checkout
with dependencies installed, build the frontend and run
`PYTHONPATH=src python -m tests.season.decision_preview --port 8813`.
The process uses in-memory fixtures and disables its application lifespan
and write methods. There is no provider account or database input.

Retest **Steals & blocks → Morgan Ellis for Riley Moss** at 3/3 for +4.2 BLK,
change the drop to Devon Stone for −2.1 BLK, then return to Moss and select
zero pickup starts for a Hold. Open the full category details to see exact
percentage-point changes and credited volume context. From the shortlist,
open **Compare a trade** and choose synthetic Naz Reid for synthetic OG
Anunoby. Both team tables should show their own keep and move branches. The
fixture makes no claim about those players’ real rosters, rates or interests.

### Observed preview results

Chrome 158 passed at 1440×900 and 390×844 using the launcher-started app.
The rank, +4 scored movement and category attribution, chase and defend gaps,
top named pair and reported Out status fit without scrolling at phone width.
The ranked lenses, exact pair and lens return, changed drop and starts,
weighted shooting and two-sided trade passed. Single, partial, stale and
empty states displayed the expected gaps or recovery. Browser traffic was
loopback GET only. These are browser checks in synthetic league states.

The Angular build passed with the existing initial-bundle budget warning.
All 195 Angular tests and 147 season backend tests passed. Strict types
passed for the affected season modules and tests. The full mypy run reported
the same 37 errors in two analysis modules on both the feature and its
starting commit. The daily Mac launcher and private league were outside
verification.

## December 7, 2026 · Ranked waiver revision

**Status:** Design review. The earlier Today mock was not approved. Open
[the synthetic ranked waiver mock](../today-ranked-waiver-preview.html)
in Chrome with the shared showcase styles and adjacent script. This review
stops at the mock and checklist.

The manager opens Today to decide whether to keep their roster or investigate
one waiver swap. Start at 1440×900 and again at 390×844. A useful result is
being able to explain the choice, including a hold, from the shortlist and
open the exact comparison in one tap.

| First action | Path and expected result |
| --- | --- |
| Explain what moved and what needs attention | Today. Find the position, +4 roto points since Dec 5, the explicit Dec 6 gap and the +2 STL / +1 BLK / +1 AST attribution above the fold. See the chase gaps, defend leads and the hold until SF/PF starts are verified. Processing and unverified claim cutoff are separate. |
| Find the best overall swap | Today → Review ranked waiver swaps. Overall shows 10 alternatives from the synthetic pool. Each is one pickup with its best candidate drop for the lens, conditional gains, costs, starts and a check that could change the call. |
| Use another lens | Steals & blocks puts Ellis for Moss first and filters to positional eligibility. Assists & shooting puts Reed for Lane first. Injury openings puts Wells first and explains the small minutes sample and the returning-starter check. The injury lens can return fewer than ten. |
| Test whether the drop changes the answer | Steals & blocks → Ellis for Moss → Compare. The exact names and 3/3 assumptions open on the first tap. Read +4.2 BLK, then change the drop to Stone and read −2.1 BLK. Switch back to Moss and set pickup starts to 0 to read −0.6 BLK and a keep verdict. Back returns to the original ranked pair and lens. |
| Explain a hold when evidence is limited | Use the preview state selector for incomplete recent sample, stale and first-launch states. Each withholds the ranking and points to Data & connection. The stale screen keeps its dated standings. |

### Evidence and ranking assumptions

- Reuse the [named scenario contract](../roto-trade-waiver-scenarios.md).
  Compare each observed pickup against plausible roster drops separately over
  the same seven-day horizon. The preview uses one common recent per-game
  source and three explicit credited starts on each branch. Count differences
  are in native units. FG% and FT% differences are in percentage points,
  using credited volume and branch makes/attempts. Manual starts are
  hypotheses. Verified lineup assignments, locks, clearance before starts,
  available SF/PF capacity and remaining caps require evidence from ESPN.
- The mock's ordering divides gains by the ahead gap and losses by the lead
  below, caps each contribution, and applies illustrated weights. The role
  lens orders the observed minutes change first and uses fit to break ties.
  These are provisional design choices. The existing named endpoint provides
  pair comparisons. A future ranking needs an approved method for the
  eligible pool, drop flags, weights and missing inputs. Each pair competes
  with Keep independently.
- The existing daily trend view returns total roto points by date. Category
  attribution needs compatible category roto points for both dates. Use
  matched saved evidence or show attribution as unavailable. Preserve the
  actual observation dates and separate changes in roto points from gaps in
  steals, blocks, assists and shooting.
- Treat missing rates and gaps as unavailable. An explicit zero-start branch
  contributes zero by assumption. Dated status and positional eligibility
  alone leave actual slot use and future playing time unknown. A shortlist
  ends in a league check or a conditional comparison.

**Checked in Chrome 158 at 1440×900 and 390×844.** First-screen visibility,
keyboard activation, the four lens orders, exact prefill, drop and start
sensitivity, weighted FG% arithmetic, back and focus, and all three evidence
fallbacks passed. The preview made only local GET requests. Its files and
figures use synthetic observations. The production launcher was outside this
design review.

---

## December 7, 2026 · First Today mock (superseded)

**Review status:** Synthetic flow checked in Chrome. Angular implementation
awaits approval of the mock. Reference base: `f03323a`.

## Manager task

Open the Mac workspace and answer what changed in the saved league standings,
which nearby category gap merits a look, and what to check next. Begin from
the normal Today entry at desktop width and at 390×844. Use the same tasks
after each relevant UI change.

| First attempted action | Path | Expected outcome at desktop and 390×844 |
| --- | --- | --- |
| Find my team's position and movement | Launch → Today → What changed | The first screen shows saved rank/team count, roto points, and a dated change when two comparable scored days exist. The saved position and daily sample have their own dates when they differ. Missing dates and unavailable points stay visible. A change across a collection gap is described using the actual dates. |
| Find a nearby category to investigate | Today → nearby gaps → League standings | Up to two observed gaps show native units and whether they are amounts to tie. Missing inputs stay unavailable. The supporting standings are one tap away. The full heatmap remains available for research. |
| Decide whether a waiver lead is worth a look | Today → Review waiver evidence → Compare with keeping roster | A verified research signal names the player and the reason to inspect. Processing is dated separately from the unverified claim cutoff. A processing entry alone carries no player endorsement. Eligibility and attribution remain visible in the evidence. |
| See what I'd gain or give up | Open a prefilled comparison from saved player evidence | For a complete per-game comparison, show the plain saved-fit verdict and available gain/cost before the fit index and setup. Keep roster stays at zero. Counts are per played game and ratio deltas use percentage points. Future starts remain unverified. Incomplete inputs show an unavailable result. |
| Look for an alternative based on my team | Today → Review team fit → Trending | The Today research link opens Team fit. Trending is reachable and continues to show market research. The two rankings keep their existing methods and coverage. |
| Check whether an Out player needs action | Today → Check lineup on ESPN | The dated status is visible. The app points to the lineup check because starting, bench and IR assignments are unknown. It supplies no lineup or drop decision from status alone. |
| Decide what to do when evidence is limited | Today with complete quiet, partial, stale/failed, single-sample and first-launch fixtures | Only complete quiet pickup and roster-status checks support a scoped hold. Partial data yields no verified recommendation. Stale/failed data retains dated standings and points to the data check. A single sample has no delta. With no capture, the first sync is the next check. |

## Run and record

- Test the compiled workspace from its normal Today entry on a separate
  loopback port. Use synthetic data or an authorized saved read that cannot
  write to the production workspace. Exercise browser focus, navigation and
  recovery at 1440×900 and 390×844. Record what fits before scrolling.
- Verify dated samples, missing categories, processing/cutoff and status/slot
  text with synthetic evidence. Check that the production app process,
  checkout and local league data are untouched.
- Record the branch, commit, upstream, preview URL and any checks that could
  not be run. Keep credential material and private league observations out of
  the review and Git.
