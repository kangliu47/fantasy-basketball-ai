# Today and ranked waiver regression checklist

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
