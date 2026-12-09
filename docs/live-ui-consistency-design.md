# Live-season visual consistency

**Design review · December 8, 2026**

Open the [interactive mock](live-ui-consistency-preview.html) in Chrome. It uses synthetic data and the shared `fantasy-analytics-v1` theme. Review it at 1440×900 and 390×844 before applying the design to Angular.

## What the audit found

The December 8 loopback app was opened at its normal launcher URL. Today, Waivers, the trade from ranked swaps, League standings, My roster, and the More menu were captured at both widths, with writes and external requests blocked. Live captures stay in local audit storage.

| View | Production observation | Proposed treatment |
| --- | --- | --- |
| Today | The 40 px page title competes with the daily decision. Multiple near-identical sizes, dense colored date and gap chips, and separated evidence lines make the 390 px entry feel busy. | One evidence line or wrap, an unboxed date strip, and one white decision surface split by a divider. The rank and proposed action retain visual priority. |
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

1. Open Today. Locate the saved rank, missing Dec 6 sample, nearby gaps, leading swap and reported Out status.
2. Open ranked swaps. Choose **Steals & blocks**, compare Ellis for Moss and switch the drop to Devon Stone. Return to the same lens.
3. Under ranked swaps, open **Compare a trade**, choose Riley Moss and Avery Park, then compare. Review both teams and expand the seven-day starts.
4. Open Waivers, switch Trending and Team fit, then visit League standings and choose a category. At 390 px, scroll inside the ranks table to see additional categories. Open My roster and inspect a player.
5. Open More, dismiss it with Escape, and use Search to find Devon Stone. Use the mock footer to inspect stale, empty and error states.

The mock represents layout and behavior with a small fixture. The evidence rules, calculation methods, API calls and retained navigation belong to the existing implementation. Check the final Angular build against the existing [Today regression checklist](qa/2026-12-07-today-decision-first.md). The isolated preview and production launcher verification follow visual approval.
