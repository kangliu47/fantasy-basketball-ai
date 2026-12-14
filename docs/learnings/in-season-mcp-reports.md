# Saved in-season reports: currency is part of the result

## December 13, 2026 — Mac entry for the verified Pixel view

**User decision.** Keep the full Mac workspace and integrate the approved
Pixel view as a private read-only entry.

**Implementation lesson.** The existing season read already contains both
credited current-category totals and separately dated daily scores. Show
the daily change only between consecutive scored days. A shared entry contract
and paired static release avoid changing the Mac backend or its session.
[Release contract](../pixel-live-dashboard.md).

## December 13, 2026 — Pixel standings QA

**User feedback.** The live Pixel page worked on the device. The roto view
was hard to interpret and the saved details were too sparse.

**Review finding.** The bars encoded rank, while nearby labels described real
stat gaps. One labeled league rank scale, separate roto score, and columns
with category units make the measures readable. Dated player averages can
add roster context without turning eligibility into assigned lineup slots.
[Review contract](../pixel-live-dashboard.md#standings-and-roster-review--december-13-2026).

## December 13, 2026 — Today on Pixel

**User decision.** Bring the existing Today decisions to the Pixel over the
private Serve route while the Mac app continues collecting evidence.

**Implementation lesson.** The saved season read has dated team and roster
evidence, while lineup assignments and lock times need their own dated
provider fields. An overall waiver suggestion needs both the matching
decision signature and a current saved ownership check. The phone can
display older standings even when a swap needs new evidence.
[Dashboard contract](../pixel-live-dashboard.md).

## October 25, 2026 — first implementation

**User decision:** implement outlook and rankings first from the
[in-season MCP design](../in-season-mcp-design.md). Keep the UI and remaining
tool catalog outside this slice. This is an implementation scope decision,
not a new statistical method or an instruction to refresh the league.

**Assistant synthesis from implementation:** sharing an application calculation
does not itself make a multi-call report consistent. A saved view, player-fit
read and category read can each be correct while referring to different saved
inputs. The [report composition](../../src/fantasy_ai/application/season/agent_reports.py)
therefore checks component signatures and the final configured selection/evidence
before returning fit. A refresh starting during composition also invalidates
the actionable result. Watch revision is independent of the numerical key.

**Analytical lesson:** inverse roster ordering must use the same signed score.
Twice the FT attempts at a rate below the current team baseline makes the excess
makes contribution more negative. Greater volume can therefore move a roster
player earlier in the lowest-fit category review. Do not assume that doubling
production improves every category or replace ratio-impact order with percentage.

**Interface lesson:** calculate ranks before filters and bound both populations
afterwards. If response size reduces page capacity, advance the cursor by that
capacity, rather than the originally requested limit. The
[synthetic tests](../../tests/season/test_agent_reports.py) verify complete
pagination without duplicates/omissions, source parity, null missingness,
unreconciled/zero-span geometry, changing evidence and proxy isolation.

**Delivery boundary:** a fresh STDIO subprocess discovering tools proves server
startup/discovery. It does not establish registration in the user's actual
client. Record those as separate checks; see [setup](../in-season-mcp.md).
