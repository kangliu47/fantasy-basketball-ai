# Live-season visual consistency

**Design review · December 8, 2026**

Open the [interactive mock](live-ui-consistency-preview.html) in Chrome. It uses synthetic data and the shared `fantasy-analytics-v1` theme. Review it at 1440×900 and 390×844 before applying the design to Angular.

## December 8 follow-up · Today charts and close-lead Hold

Use the synthetic `close-lead` scenario with the Angular build at `ccc1352` for the before captures. Start the loopback fixture server with `PYTHONPATH=src python -m tests.season.decision_preview --port 8824` and open `/?mode=close-lead`. The HTML mock records the same December 8 evidence. Today uses the same rank, dates, category gaps, injury report and Hold outcome. Standings, roster, the featured Team fit rows and trade player selections also come from that fixture. The mock abbreviates some supporting labels and values.

- **Trend.** Plot 41.5 on Dec 5, no point on Dec 6, 42.5 on Dec 7 and 48 on Dec 8. The dashed guide and “Missing” mark the unsaved date. Join only consecutive observations. Label the vertical scale in roto points and provide each exact reading in the accessible date list. The +5.5 change is Dec 7 to Dec 8.
- **Gaps.** Put the distance to tie the team above on the left and the lead over the team below on the right. Both halves use the same 0–15 count scale. Show the value on each side and use risk color for the 2-assist lead. Show the saved FT% lead separately in percentage points.
- **Hold.** Ellis for Moss gains 4.2 blocks and costs 2.4 assists over three starts each. The assists loss meets the released lead guard, so the scenario holds. The synthetic selection supplies no automatic ranked swaps. Exact comparisons and the two-team trade stay available through the existing entry points.
- **Layout.** At desktop width, use two columns for the charts and an aligned second row for the Hold and roster evidence. At 390 px, stack the evidence in reading order with the ranked-swaps action visible in the initial viewport.

## What the audit found

The December 8 loopback app was opened at its normal launcher URL. Today, Waivers, the trade from ranked swaps, League standings, My roster, and the More menu were captured at both widths, with writes and external requests blocked. Live captures stay in local audit storage.

| View | Production observation | Proposed treatment |
| --- | --- | --- |
| Today | The 40 px page title competes with the daily decision. Multiple near-identical sizes, dense colored date and gap chips, and separated evidence lines make the 390 px entry feel busy. | One evidence line, a compact dated sparkline and a scaled category-gap chart. Group the evidence and the Hold decision in one white surface. |
| Waivers | The player list, links and disclosure controls use different densities. Each nearby category is tinted inside a separate rounded block nested in a card. | Keep Trending, Team fit and ranking options. Use scan rows and a single category-gap panel with dividers. |
| Trade | The page title describes waiver alternatives. Player selects and four start assumptions flow in one wrapping row. | Use a trade title and a return to the shortlist. Keep both player selects prominent, summarize the scenario and expand its four editable assumptions. Present the two teams together. |
| Standings | The heatmap compresses names and ranks to roughly 9–11 px on a phone. The selected team's rank and color cues are harder to read. | Use a labeled, scrollable heatmap with readable rank text and aligned numerals. Keep exact values and pickup-scenario controls available. |
| My roster | Depending on a player's name or position length, status appears either beside the name or below it. “Eligible” repeats on every row. | Align player, eligibility and status with shared column headings. Use semantic color and visible wording for availability exceptions. |
| Navigation | Active workspace pills, selected ranking pills, the More menu and disclosures use distinct visual emphasis. | Underline the active workspace, use a blue selected state within control groups, and keep More and Search at their existing entry points. |

## Shared rules

| Element | Rule |
| --- | --- |
| Typography | Use the existing showcase font stack. Page title 32 px desktop and 28 px phone, weight 700. Section titles 18 px, weight 650. Body and controls 15 px. Labels and evidence 13 px. Use relative units and a 1.45 body line height. Reserve 24 px for the leading Today rank. |
| Numbers | Use tabular numerals in scores, standings, gap and comparison values. Align numeric columns right. Keep units and time windows readable beside values. |
| Spacing | Use a 4 px base with 8, 12, 16 and 24 px steps. Use 16 px page gutters at 390 px, 12 px interior padding on phones and 16 px on desktop. Keep control groups and their help adjacent. |
| Surfaces | One white surface per cohesive group. Use 10 px radii and the existing neutral line for passive separation. Use row dividers within lists and tables. |
| Actions | Reserve the filled green treatment for the main decision action. Use an outlined treatment for peer controls and a quiet text treatment for navigation and links. Keep a visible keyboard focus ring and a 44 px phone target for interactive controls. |
| Color | Use the existing green brand, blue selection and pale neutral surfaces. Use `#51665a` for secondary text, `#7f9385` where a control needs a visible outline, and `#8b4037` for risk text on white or the pale risk background `#f7ebe7`. Normal text targets 4.5:1 contrast and required control boundaries target 3:1. Show state in words, ranks and control semantics. |
| Evidence | Keep dates, coverage, missing samples, status, observed gaps and decision-changing caveats visible. Use disclosure for exact category detail, ranking options and editable assumptions. Keep a summary of applied assumptions in the collapsed control. |
| Charts and tables | Preserve heatmap category order, ranks, ties, and actual values. Use semantic table headers and allow contained horizontal scrolling at 390 px. Never shrink body data below the type scale to fit. Clearly distinguish the current team without relying on fill color. |

## Review path

1. Open Today. Locate the saved rank, missing Dec 6 sample, category gaps, Hold decision and Avery Lane’s reported Out status.
2. Open ranked swaps and choose **Steals & blocks**. Confirm it withholds a recommendation. Use **Compare moves** to compare Ellis for Moss over seven days with three starts each. Verify the assists lead warning, then switch the drop to Devon Stone.
3. Under ranked swaps, open **Compare a trade**. Choose synthetic Naz Reid and synthetic OG Anunoby, then compare. Review both teams and expand the seven-day starts.
4. Open Waivers, switch Trending and Team fit, then visit League standings and choose a category. At 390 px, scroll inside the ranks table to see additional categories. Open My roster and inspect a player.
5. Open More, dismiss it with Escape, and use Search to find Devon Stone. Use the mock footer to inspect stale, empty and error states.

The mock represents layout and behavior with a small fixture. The evidence rules, calculation methods, API calls and retained navigation belong to the existing implementation. Check the final Angular build against the existing [Today regression checklist](qa/2026-12-07-today-decision-first.md). The isolated preview and production launcher verification follow visual approval.
