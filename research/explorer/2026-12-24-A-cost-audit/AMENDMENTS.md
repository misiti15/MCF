# AMENDMENTS — A5 cost audit (pre-registration critic, 2026-12-24, written BEFORE any scoring; overrides PREREG.md)
Only code, row counts, clocks, quote ages / widths and exit-reason counts were looked at. No margin, slippage or R figure was computed.
Educational only — not financial advice.

**1. Signs.** s = side (+1 long, -1 short); $/share, positive = paper flattered.
Entry add-on = s x (TAPE - paper): long ask, short bid. Exit add-on = s x (paper - TAPE): long bid, short ask. Negative values stay.
M = (LR8 ex-fee $ - shares x (entry + exit add-on)) / (|entry - stop| x shares), journal stop. LR8 ex-fee $ = `lot_costs` stop +
target + market + entry (NOT pnl - pnl_adj, which holds the fees). Check: `lot_costs` total = pnl - pnl_adj within $0.01; report misses.

**2. Clocks.** `signal_time` is stamped just after the submit call returns, so signal + 0.25 s is a fair arrival time. Keep 0.25 s.
Latency 0 / 1 / 2 s moves entry and stop together. Flatten / time / SPY exits stay at 0 s in the headline and move in the 1 / 2 s variants.

**3. "Stop moved" rule was biased: replaced.** Paper stops fill seconds after the print. A bounce in that lag is exactly the flattery
being measured, but the 0.02R rule would have relabelled it "stop moved" and hidden it. For exit_reason stop, in this order:
 a. `trig_round` exists with lead_s >= 0: TAPE = near side at trig_round + 0.25 s, whatever the paper price.
 b. `trig_round` with lead_s < 0 (tape touched after the paper exit): same as (a), unless the paper exit beats the journal stop by
    > 0.02R: then (c).
 c. No `trig_round` (moved stop, or odd-lot touch only): NBBO at paper exit + 0.25 s.
 If trig_round has no `q`, its time equals `trig`: use trig's `q`. Report n and mean M for a / b / c. (c) is about 1 in 6 stops on the two
 days checked and cannot show the paper lag, so name it as unaudited for lag.
 d. from_start_s < 1 with win_s > 89 = touched before the window: count. If > 2% of stops, re-pull those lots from the entry (GET only).
 e. Broker stop: 4 lots carry meta `stop_tight`: put them in (c). Before 11-20 the broker stop was rounded to the nearest cent, so it can
    sit up to 1c tighter than the journal stop: disclose. From 11-20 it rounds away from price; same trigger on whole-cent prints.
 The real election rule is uncertain (last sale vs quotes). Report [added] TRIG-ODD (`trig`, odd lots elect) and
 [added] TRIG-PAPER (all stops: near side at paper exit + 0 s, which removes the lag drift). Exact headline = a-d.

**4. Target rule.** L = broker limit = target rounded to the cent TOWARD the entry (long down, short up), not the journal target.
 - Filled at L if `best_print` is >= $0.01 beyond L, or a later 1-min bar goes >= $0.01 beyond L before the stop. TAPE add-on = s x (paper - L).
 - Bars start with the first full minute AFTER the paper-exit minute. Same bar: stop first. Stop fill = the worse of stop and bar open.
 - The run-on must obey the lot's own time stop from its setup block (time_stop_min; skip it if time_stop_min_r was already reached);
   else it ends at 15:55. SPY / trailing exits are not modelled: count the lots affected.
 - Run-on lots: add LR8's stop or market charge for the new exit to the TAPE side. LR8 side unchanged.
 - `best_print` or bars missing: left out and counted, never "filled". A no-fill can also turn out better for us: keep the sign.
**5. Half-day 11-27 (672 lots).** Close 13:00, flatten 12:55. The bar pull runs to 15:59 and holds after-hours bars: drop bars from 12:55.
 Its exits at or after 12:45 go in the "after 15:45" cell; its other exits by clock.
**6. Exclusions.** Drop every lot with `exit_parts` (283, not only the ~240 scaled); count by account. The 16 lots closed the next
 morning (09:3x) stay in, in the "before 10:30" cell, listed. Exits after the close (16:00, or 13:00 on 11-27) stay in the headline
 and are listed. `trunc` or `cut` true: count.
**7. Wide / stale quotes.** Headline untouched. [added] one robustness line drops lots where any used quote is > 5% wide or > 30 s old,
 with n and which way it moves M. If that line changes the verdict, say so next to it.

**8. Missing side of the audit: stops paper never took.** Only paper STOP exits are checked for a stop touch, so a real stop-out that paper
 missed (then booked as a target or flatten) is invisible, and it flatters paper. [added] For target lots (bars exist): full minutes strictly
 between the entry minute and the exit minute where the bar goes >= $0.01 beyond the journal stop. Report n, share, and the R change if
 stopped there with LR8's stop charge. Not in the headline; if it would turn pooled M <= 0, the verdict is at most PROMISING.
 Flatten / time-stop lots have no bars: extend pull_bars.py's filter to them if time allows, else state "not checked".

**9. Cells and weights.** Pooled, size and time cells use the 9 testing accounts only. Holm family = the 18 testing cells (Graveyard outside).
 - Bootstrap whole sessions jointly across accounts (the same signal often fills in several accounts). Also compute the
   session-clustered t (G-1 df) for each cell and use the LARGER p: 29 clusters are few.
 - Beside the per-lot pooled M show: equal-weight mean of the 9 accounts, $-weighted M (sum $ / sum risk $), median lot, and M without its best
   session. If per-lot and equal-account disagree in sign: verdict at most PROMISING.
 - Always show pooled M by leg (entry, stop, target, market). A plus on one leg must not hide a minus on another.
**10. Verdict rule.** With n = 100 the "-0.01R" limb can fire on noise; the Holm limb alone misses real shortfalls. Split the label, keep
 the PASS bar exactly as strict:
 - **UNDER-CHARGED:** M < 0 and Holm-significant, or M < -0.01R with n >= 100 and unadjusted one-sided p < 0.10.
 - **WATCH:** M < -0.01R with n >= 100 but p >= 0.10. **THIN:** n < 100 or < 10 sessions (no verdict for that cell).
 - **PASS** needs pooled lower bound > 0 and no UNDER-CHARGED and no WATCH cell. Otherwise PROMISING / FAIL as in PREREG.
 - A pooled PASS that turns <= 0 (point) under TRIG-ODD, TRIG-PAPER or 1 s latency is reported as PROMISING.
**11. Size.** The NBBO is the price for the displayed size only. Quote sizes are in SHARES (not lots). For order > displayed size
 TAPE understates the loss: report that share by size cell. [added] repeat with same-symbol, same-side, same-minute testing orders added up.

**12. LR8b fit, fixed now.** Four multipliers / constants, one per leg, fitted on 11-12..12-07 only: entry bps; stop (scales the 2c and the
 4 bps together); market (scales the 1c and the 1 bp together); target (new bps charge on top of at-limit). Each is the smallest value >= 0
 whose leg mean M has a session-bootstrap one-sided 80% lower bound >= 0 on train (a zero-mean fit would fail "pooled M >= 0" out of sample half the time).
 No other form is tried. Score once on 12-08..12-23, same cells and exclusions.
**13. Wording.** TAPE is a model of a real fill (no queue, no impact, no real order sent). A PASS means "LR8 charged at least this tape
 estimate", never "safe for real money". All results: Live paper vs SIP tape; target run-ons: Live + 1-min counterfactual.
**Configurations:** 6 planned + [added] TRIG-ODD, TRIG-PAPER, wide/stale line, missed-stop check = 10. Anything further is counted on top.
