# Mac and phone UI review · December 13, 2026

**Recommendation.** Keep Angular on the Mac and make Today answer “Where’s my
next roto point?” Lead with one category to chase and one lead to protect.
Show the waiver verdict beneath them, then a direct path to the roster. Use
the phone for that same saved decision and short evidence. Keep the
comparison tools and full league landscape in the Mac workbench.

[Open the interactive review preview](../mac-pixel-review.html). It uses a
fictional league and the shared product theme. The review stops at this
HTML proof and this proposed scope. Production changes need explicit approval.

## What the current app makes you do

The live Mac app was reviewed at 1440 × 900 and the existing private phone
page at 390 × 844, with a 320-wide overflow check. Measurements are CSS pixels
from the rendered page. Click times below are single browser observations,
rounded, and measure navigation to the named view. Reading and deciding take
additional time. The Mac and phone showed the same saved league time after
normalizing their date formats.

| Task | Mac today | Phone today | Proposed first screen |
| --- | --- | --- | --- |
| Find a gain and a risk | The landing has Chase and Defend in the status card. League standings opens in one click (~300 ms). The tight block cushion appears in the phone table while the Mac summary foregrounds other leads, without explaining the selection. | Standings takes one tap (~70 ms). In its default position the Category gaps heading starts 727 px down, after place, a rank track and league-score gaps. | See a saved tie gap and a lead in the original category units immediately. Open details in one action. Show how close a tie is and when a pass is a separate threshold. |
| Decide whether an injury warrants a pickup | The landing displays a no-swap verdict, then makes **Review ranked waiver swaps** its filled action. The Waivers tab opens Trending (~290 ms) and asks the user to enter Team fit or make another choice. Injury opportunities is under More. The dedicated injury read stayed busy during a 12-second check, so its completed result is unverified. | The waiver verdict starts around 1,366 px. One jump (~45 ms) surfaces the no-verified-move heading. The phone shows saved status and directs the user to check dated lineup assignments separately. | Show Hold with a reason only when a current comparison justifies it. If coverage or freshness blocks a decision, say what to recheck. A reviewable pair names both players, the gain and the cost. |
| Inspect a roster player or consider a trade | **My roster → player** works in two clicks (about 310 ms and 300 ms). The available action compares a waiver replacement. **Compare moves** opens a form for saved free agents/waivers and a possible replacement. A verified trade offer or ESPN-rater comparison was unavailable in this flow. | **Today → Saved roster** exposes the named player and eligibility/status in a disclosure. Dated starter, bench and IR assignments remain unverified. | Keep roster browse within two actions. Lead with player status and eligible positions. Use named incoming players and verified evidence for trade analysis if separately approved. |

## What to remove from the first screen

- **Navigation.** The 48 px product bar and 42 px daily tab row both compete
  for attention. More opens the injury route, while Waivers and Compare moves
  sit beside Today. Landscape adds a separate Back row. Keep one primary
  Today / Standings / Roster navigation. On Mac, put Injury opportunities and
  ranked swaps under waiver evidence, and comparison controls inside that task
  or a player detail. Keep Draft, History, Watchlist, phone access and Data &
  connection in the existing utility area.
- **Typography.** Mac chrome and body declared the same Inter-first stack.
  The issue reproduced as hierarchy: Today rendered at 40 px, card headings
  at 18.08 px, daily buttons at 14 px, and Landscape table headings at
  10 px alongside 16 px rows. These used browser-normal line height. The
  chart adds an 11 px label with a different fallback order. On the phone,
  13.44 px source labels, 14.08 px controls and 19.2 px section headings also
  use uneven steps. Use the shared family, four levels with explicit line
  heights, and tabular numerals for statistics. The preview uses 36/23/16/14
  px on Mac and 29/20/16/14 px on the phone. It shows text verdicts, preserves
  high-contrast keyboard focus, and gives primary phone controls 44 px targets.
- **Rank and history.** Move the rank, total roto score, daily deltas, change
  chips and date strip behind **League place and scoring method** or the
  existing dated trend in Standings. Move the full table, heatmap, category
  filters, approach controls and chart into the Mac landscape. On the phone
  keep nearby gaps, with the leaderboard, trend and additional categories
  available on demand. Avoid charts on the first screen.
- **Decision controls.** Today has one filled action for category detail.
  Keep waiver processing time, optional ranking controls, method notes and
  candidate lists in the relevant disclosure. Keep ownership freshness,
  incomplete coverage and missing starts visible whenever they affect the
  verdict. Roster status, position eligibility, dated assignment, usable
  starts and waiver eligibility each require their own label and evidence.

## Implementation boundary and acceptance

1. Keep the existing Angular shell, routes and saved model. If approved,
   consolidate primary navigation in the season shell and route existing
   Standings and Roster actions to it. Preserve Back and heading focus.
2. In Today, promote the verified gap summaries already provided by the
   saved evidence and show the checked waiver verdict inline. Agree on the
   rule for surfacing the chase and defense categories before changing it.
   Label a prioritized category as such when a scoring priority puts it
   ahead of a closer lead. Keep counts, percentage points, ties and missing
   comparisons distinct. Show no projected roto change without verified inputs.
3. Keep the existing phone renderer and its read-only contract. Project the
   same verified lead and verdict first. Offer the short categories and
   roster disclosures. Keep searches, scenarios, comparisons and sync controls
   on Mac. Use the same saved instant while distinguishing a stale pool
   or roster check from the latest available league totals.

The preview opens with the chase, defense and Hold visible without interaction.
On the current phone, the waiver verdict is below the first screen and the
category table starts near the fold. In the preview, the synthetic verdict and
both gaps fit within the first screen at 390 and 320 px with no horizontal
overflow. The detail table also fits at both widths. Desktop checks verified
one action from Today to gaps, zero actions to read Hold, one to open its
reason, and two to open a player. Keyboard checks covered heading focus,
disclosure activation, Back and retry. Test cases covered a checked pair,
a stale pool, no saved evidence and recovery from a failed read. Checks used
a desktop browser viewport, not physical phone input or human study timings.
