# Today decision-first regression checklist · December 7, 2026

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
