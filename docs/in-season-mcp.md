# In-season MCP

**Fantasy Basketball In Season** serves saved evidence for My team, separately
from historical research and the live-auction server.

| Tool | Use |
| --- | --- |
| `get_morning_brief` | Read today's standings movement, last game day's NBA lines and up to three pickup signals |
| `get_in_season_outlook` | Start here for configured live scope, standings, priorities, source dates and a small waiver/roster shortlist |
| `rank_in_season_players` | Rank both populations under an explicit actuals/projection scenario, overall or in one category |
| `compare_in_season_moves` | Compare named trades for both teams and a named add/drop, independently or combined |

Open the local app with its normal Mac launcher. Saved evidence works while
disconnected from ESPN. Choose My team in Live season if setup is incomplete.
These tools never connect to ESPN, collect data, change settings or append notes.
The existing app's independently configured daily collector retains its policy.

## Morning brief

Open the local app, choose **My team** and use **Data & connection → Sync data**.
With automatic checks enabled, the local app also checks from 9 a.m. New York
time while running, awake and connected. Ask Codex “Give me my morning brief.
Who became available, and who should I investigate first?” The tool accepts no
arguments. Restart the local backend and let Codex discover the in-season
server after updating the project.

- The first sync with completed-game and player-pool checks after 9 a.m. saves
  one brief per league, season, team and New York date. It can still show partial
  provider coverage. Before a brief is saved, the tool shows today's preview
  using whatever evidence exists. This includes dates from a saved older league
  snapshot when today's league check is missing.
- Credited roto changes compare compatible league captures from different
  New York dates. The timestamps bound the comparison even across a missed day.
  Positive rank change is an improvement. `current` standing ratio values and
  gaps are fractions. Ratio `value_change` is expressed in percentage points.
- The previous New York date defines the NBA game window. The brief samples up
  to three completed game lines for the roster at the saved check, ordered by
  minutes. The lines describe NBA performance. Credited contributions come from
  ESPN team totals. An empty list can reflect no covered games or incomplete data.
- Explicit rostered → waiver or free agent and waiver → free agent transitions
  come from two dated league checks. A missing prior row does not establish a
  transition. Public roster-share growth or newly published, attributed injury
  context can flag another candidate. Fit reuses the balanced seven-day actuals
  method. A small sample, out/doubtful status and unknown waiver timing matter.
  The shortlist sorts reviewable names first, then by fit. Counts cover the
  compared rows, including transitions outside the shortlist.
- `availability_current=false` means use the pickup list as dated research and
  recheck ownership in My season. Later syncs can supersede ownership even though
  the saved morning edition stays stable. Use outlook and rankings for later
  category questions. Email delivery is a separate future slice.

## Named trades and add/drop

Pass the outlook's `context` and choose `basis` (`recent` or `projection`)
and `days` (7, 15 or 30). A `trade` contains `send` and `receive` lists with
one or two players each. For each player, pass `player` (saved name or ESPN
ID), `starts_if_kept` on the current team and `starts_if_traded` on the
receiving team. An optional `add_drop` contains `add`, `drop`, `added_starts`
and `dropped_starts` for My team. Use 0–7 assumed credited starts per player
over the same seven days. A standalone add/drop omits `trade`.

The response compares each alternative with keeping the affected players.
The trade shows both teams. A stacked add/drop also shows My team's combined
result. FG% and FT% branch rates are fractions, with deltas and saved
gaps/buffers in percentage points. Counting values use native totals. For
example, compare moving a 3PM lead into STL/BLK, then check whether the
combined move recovers the AST loss. Rerun with fewer assumed starts if a
slot is crowded. Saved position labels help review the assumption, while
actual lineup slots, cap/pace and ESPN Player Rater are unverified in v1.
The result is `partial` even when all eight deltas are computable. Use ESPN
to check current ownership, waiver clearance and creditable starts.
[Scenario decision contract](roto-trade-waiver-scenarios.md).

## Server entry point

Use the project's Python interpreter as the STDIO command, with arguments:

```text
-m fantasy_ai.interfaces.mcp.season_server
```

Keep the existing historical and auction server entries. Register or rediscover
the in-season STDIO server in Codex before invoking its tools. Restart the
backend to load the new facade before using the proxy.

The proxy calls `/api/health` and the `/api/season/agent/morning-brief`,
`/api/season/agent/outlook`, `/api/season/agent/rankings` and
`/api/season/agent/moves` routes on
`http://127.0.0.1:8765`. It checks the app identity,
follows no redirects, ignores environment proxies and validates typed results.
The STDIO process never builds application services or opens the workspace DB.
The running app retains the existing repository and shared connection lock.

## Request sequence

1. Call `get_in_season_outlook()` to resolve the saved live league and My team.
   Optional league/season values assert configured scope; they cannot select an
   arbitrary remote league or use the historical archive filter.
2. Pass the returned `context` to `rank_in_season_players` with a full `scenario`:
   `basis` (`recent`/`projection`), `days` (7/15/30), `strategy`
   (`balanced`/`chase`/`protect`) and `focus_categories` (default empty).
3. For a category list, set `ranking="category"` and `category_code` to a current
   league code. Otherwise omit the category code. FT%/FG% order uses excess
   makes above the current team rate, rather than a player's percentage alone.
4. Reuse `next_cursor` with identical scope/scenario/filter/limit arguments to
   continue. On `context_changed`, read a new outlook and explicitly rerun the
   desired scenario. Do not splice pages across evidence versions.

Available players rank strongest first; own-roster players rank lowest first
as review prompts. Ranks are calculated across the full eligible returned
population before query, position/status filters or truncation. Competition ties
remain 1, 1, 3. Status exclusion is explicit. Missing metadata/history, zero games
and missing geometry retain null ranks/scores; `include_unranked=true` returns
those rows after rankable players. Counts always describe the full population.

The response includes a canonical `analysis_ref`, source/window/method evidence,
coverage, units, top helpful and harmful coordinates, limitations and next
actions. Extra focus doubles selected raw weights before normalization across
all categories. Actuals never fall back to projections; observed minutes are
supporting context and are not multiplied into production a second time.
Category list units differ from weighted overall fit units; the helpful/harmful
coordinates still describe the shared overall-fit scenario.

The outlook returns at most five rankable available and three roster rows and
the latest two saved daily point observations, with a missing-date count. Reports
target 12 KB for outlook and 40 KB for rankings, shortening pages with explicit
`has_more`/cursor metadata. `page_limit` records any reduction from
`requested_limit`; the cursor advances by the delivered page capacity. Full
category analysis, player research/news, watch reads/writes and refresh
controls remain later slices in the [design](in-season-mcp-design.md).

## Local facade and recovery

The HTTP routes are GETs. Outlook, rankings and moves accept a single `request`
query value containing JSON validated by closed nested Pydantic models. The morning
brief takes no query arguments. The existing local host and origin protections
apply to the season routes.

The application composes existing use cases and rechecks the selection/signature
after composition. Changed observation, projection version, team, league or a
running refresh withholds actionable fit. Watch revision changes do not change
the numerical reference. The live season constant is shared with the existing
HTTP default and collector; no wall-clock season inference is introduced.

`SETUP_REQUIRED` and `TEAM_SELECTION_REQUIRED` lead to local setup.
`APP_UNAVAILABLE` means open/update the running app through the launcher.
`CONTEXT_CHANGED` requires a new outlook. `INVALID_CURSOR` requires a first-page
read. Transport errors never appear as empty successful rankings. Saved dates
describe the evidence, not current availability, participation or medical status.

See [synthetic verification](qa/2026-10-25-in-season-mcp.md).
