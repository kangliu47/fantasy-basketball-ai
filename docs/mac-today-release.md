# Local Mac release · December 6, 2026

## December 13, 2026 · Phone view integration

The installed Mac app offers **More → Phone view**. The release adds a versioned
entry contract shared with the separate Tailscale phone gateway. Stage a
production Angular build and the phone archive together. The Mac release only
promotes static UI files after checking the running build and sync status. Keep
the previous Mac index and metadata and the previous phone archive for
rollback. [Paired build and release](pixel-live-dashboard.md#mac-and-phone-workspace-release--december-13-2026).

## December 6, 2026 · Today decisions

Decision: make the existing launcher answer the daily roster and waiver question from saved league evidence, then compare a named move under explicit credited starts. The approved Today flow leads. Waivers retains Trending, and Compare keeps its existing entry point. Finish at the verified local launcher on 127.0.0.1:8765. Publish no private evidence and do not merge into main.

Integrate from 199f5d5, which already includes the history memory fix. Include the Today flow at ae7a868, the product and evidence portions of 53a80b6, and the scenario engine at afa9061. Exclude the review launcher, fixture server and synthetic runtime. Use the existing local UI and MCP contracts. Compare seven-day candidate branches in native counting units and weighted shooting percentage points from credited volume plus explicit starts. Current ownership requires dated observations. Do not presume lineup feasibility, scoring changes, or extra starts.

Verify provider evidence through existing authorized reads. Dated lineup slots need a league calendar date and complete assignment evidence per team/player/slot. Games used and maxima need a verified common slot and as-of date. Leave unknowns and the ESPN fallback when either contract is unsupported.

Acceptance: full documented checks, isolated loopback GET-only smoke without production writes, saved real league and named scenario smoke, and existing launcher delivery with verified build, service, MCP and data continuity. Preserve the previous checkout/build pairing for immediate rollback. Check idle status before changing the daily launcher checkout. No auth, preferences or storage migrations in this release.

## Release scope and ESPN evidence

The Compare screen keeps the saved fit view and calls the named saved-read engine for
the selected waiver alternative when both seven-day start counts are supplied. The
comparison shows the credited baseline, both branches, shooting volumes and the
dated evidence limitations. Named two-sided trade and stacked trade plus add/drop
are available in the season MCP. A browser trade input flow requires its own review.

A local audit of credential-redacted historical captures confirmed that ESPN roster
entries can contain integer slot assignments. Those retained raw captures are for
a different season than the active live observation. Acquisition dates are
transaction dates. The active GET contract supplies one scoring-period number but
does not provide its verified league-calendar date or preserve assigned slots.
Historical settings contain fields named for slot and position limits, but no join
to a current credited-games ledger was verified. Current usage requires the provider
to identify league, season, team, capped slot, date, credited games and a maximum in
the same units. Future pace additionally needs an explicit horizon and defensible
usage assumptions. Today and My roster keep the ESPN fallback until that evidence
can be verified through the existing connection.

## Keep daily reads bounded

The first Mac cutover was rolled back when overlapping Compare requests exceeded
the production response gate. The trend now loads only the latest observation
from each New York calendar date, with the same newest-first tie rule and history
bound. Compare, ranking, research, evidence rechecks and sync status use the
latest saved capture. The repository still offers the complete bounded history to
callers that need it. It writes no schema or data changes for these reads.
