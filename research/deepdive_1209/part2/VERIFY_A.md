# VERIFY_A: adversarial review of the P2 group A finalists (cross-setup)

*2026-12-10. Educational only - not financial advice. Read-only: no repo edits, no config, no PRs, no orders.*
Scripts: `p2/verifyA/` (vA_load.py, vA_r9.py, vA_placebo.py, vA_placebo2.py; placebo outputs vA_placebo_symday.csv and vA_placebo_feat.csv).
Sources: FIT and VALIDATE are the **2-year backtest (5-min lab engine)**, book-proxy rows, LR8. LIVE is **Live**, LIVE_OOS 11-02..12-08, dedup lots. The A2 Live exit numbers are **Live + 5-min counterfactual exit**.
Rule changes inside the Live window: LR8 11-12, C3-NS5 11-19, foot race and burst brake 11-20, ARENA 12-02, HALT-SCALE 12-03.

## Verdict table
| Finalist | Author verdict | Skeptic verdict | Decisive reason |
|---|---|---|---|
| A1-R9: skip longs when the stock's 09:30-09:50 range > 1.0 ATR | PASS | **REFUTED** | A placebo of random gates with the same pass-through passes the same bar 18-23% of the time. The VALIDATE gain is +0.0017R, with a session-bootstrap 95% interval of -0.0018..+0.0051. |
| A1-R5: skip longs when the SPY opening range is < 0.4% | FAIL (near miss) | **REFUTED (FAIL confirmed)** | 4 setups get worse by more than 0.05R, down to -0.28R. The day-bootstrap interval of -0.011..+0.135 includes 0. The rule keeps only 72 of 294 days. Live w/o best day does not improve. |
| A1-R7: skip longs when SPY rv20 < 14 | FAIL (near miss) | **REFUTED (FAIL confirmed)** | 3 setups get worse by more than 0.05R. The interval of -0.028..+0.139 includes 0. Avg R w/o top-2 days on VALIDATE is -0.0167. Live gets worse. |
| A1-R1, R2, R3, R4, R8, R10, R11 | FAIL | **FAIL confirmed** | VALIDATE reverses sign (not re-run beyond the author's files; the numbers reproduce from the code). |
| A2-X1_1.0_1300: index-turn short cover | FAIL (near miss) | **REFUTED (FAIL confirmed)** | The gain sits in a few days. On VALIDATE, all shorts total +125.4R, but only -15.3R without the top-2 days. The whole Live gain comes from ONE session (11-25), mostly one setup. |
| A2-X2_0.4_1100: index roll-over long exit | FAIL | **REFUTED (FAIL confirmed)** | VALIDATE totals -374.8R over all longs and -495.1R without the top-2 days. Live totals -47.1R. |

**Net result for group A: 0 survivors.**

## Integrity checks (all A1 and A2 finalists)
- **Locked block:** 0 rows dated 2024-11-01..2025-02-28, either in the pack (235,083 backtest rows) or in the loaded set. FIT runs 2024-10-01..2025-08-29 and VALIDATE 2025-09-02..2026-10-30.
- **Costs:** the backtest R includes the LR8 multiplier `cm` inside `sim()`, plus 1.2 bp of short borrow. Live uses `r_lr8`. 4 rows have a null r_lr8; they are harmless, but they produce NaN in `boot_ci`.
- **Look-ahead in R9:**
  - Live `or_range_atr` uses 5-min bars with close_ts <= 09:50. The backtest uses the head rows plus the 09:50 bar.
  - Backtest entries start at tod 955 and later. In Live, 0.43% of lots sit at tod 950, which is the signal floored to 5 minutes, so the signal comes at or after 09:50.
  - No look-ahead was found.
- **Look-ahead in X1 and X2:** the trigger is a SPY bar close, and the exit is at that same bar's close. That is the standard convention for the 5-min engine and is slightly optimistic. It does not decide the result.
- **Leakage:** FROZEN.json and the PREREG stamps come before VALIDATE and Live were read. I found no re-fit.
- **Reproduction:** the R9 FIT, VALIDATE and Live pooled numbers, the per-setup tables and the Live interval (-0.0146..+0.0502) all reproduce exactly.
- **One correction to the A1 RESULTS:**
  - The A1 RESULTS say removed rows averaged "-0.009R" and kept rows "+0.019R" on VALIDATE.
  - Pooled, removed rows are n 2,900, avg -0.0164R, w/o best day -0.0199. Kept rows are avg +0.0013R and w/o best day -0.0038R.
  - The +0.019 / -0.009 figures are not the pooled values.

## A1-R9 in detail: why it is refuted
1. **Placebo with matched selectivity, scored through the same pipeline** (the a1lib `evaluate` and the same pass bar):
   - **(a) 150 random symbol-day gates, each skipping 10% of long symbol-days:**
     - 35% are FIT-eligible.
     - 18% pass VALIDATE bars 1 and 2.
     - 23% of the FIT-eligible ones (12 of 53) pass VALIDATE.
   - **(b) 56 gates on other decision-time features**, at the FIT 10% or 90% quantile (28 features x 2 directions):
     - 39% are FIT-eligible.
     - 23% pass VALIDATE.
     - 5 of 22 FIT-eligible gates (23%) pass. This includes `fr_dist_lod_atr` high, which is close to R9 in spirit, and also `tod` high, `atr_pct` low, `spy_gap_pct` high and `fr_breadth_open` high.
   - **Conclusion:** with 10 finalists and a null pass rate of about 0.2, P(at least one null pass) is about 0.89-0.93. One pass out of 10 is what chance produces. Bar 2's "no setup worse by more than 0.05R" is almost free for a gate that removes about 10% of rows.
2. **Size and noise:**
   - VALIDATE pooled change is +0.0017R. The session-bootstrap 95% interval is -0.0018..+0.0051, which includes 0.
   - By half: +0.0006 (2025-09..2026-02) and +0.0021 (2026-03..10).
   - Day t stays negative: -1.17 -> -1.04.
   - Avg R w/o best day stays negative: -0.0050 -> -0.0038. W/o top-2 days: -0.0082 -> -0.0071.
3. **Breadth is thinner than "9 of 12" suggests:**
   - 3 of the 9 setups counted as improved changed by less than 0.0025R: GEN-261019-04 +0.0018, GEN-261027-01 +0.0022, and CWT14-WB5 -0.0001, which is effectively zero.
   - 8 of the 12 affected setups are GEN, which are screen-contaminated on the backtest.
   - Non-GEN setups only: avg R -0.0074 -> -0.0065, 3 of 5 improved.
4. **On FIT the rule lost total R:** +70.2R on improved setups against -75.2R on worse ones. The pooled avg R rose only because n fell.
5. **Live:**
   - Pooled +0.102 -> +0.124, with an interval of -0.015..+0.050 that includes 0.
   - Avg R w/o best day stays below 0: -0.023 -> -0.014. W/o top-2 days: -0.069 -> -0.068.
   - GEN-261019-03 gets worse by 0.110R. 7 of 9 setups improved, but the net is only +5.4R.
6. **Conflict with earlier evidence:** this is a gate on proven setups, which rule 26 lists. The prior result was w4_conditions, 0/31 passed. Nothing here beats the placebo, so the prior stands.

**Corrected R9 line:** VALIDATE (2-year backtest) avg R -0.0004 -> +0.0013 (d +0.0017, 95% interval -0.0018..+0.0051); w/o best day -0.0050 -> -0.0038; w/o top-2 days -0.0082 -> -0.0071; day t -1.17 -> -1.04; matched-placebo pass rate 18-23%.
**Verdict: REFUTED. Do not build the 7 proposed Workbench copies on this evidence.**

## A1 near misses R5 and R7 (day-level gates, keep about 30% of VALIDATE rows)
- **R5:**
  - Keeps 72 of 294 VALIDATE days.
  - Change +0.065R, with a day-bootstrap interval of -0.011..+0.135.
  - By half: +0.059 and +0.066.
  - W/o top-2 days 0.0125, day t 0.40.
  - Worse by more than 0.05R: GEN-261026-02 -0.280, GEN-261026-06 -0.161, GEN-261023-08 -0.151, GEN-261019-04 -0.055.
- **R7:**
  - Keeps 72 days.
  - Change +0.054R, with an interval of -0.028..+0.139.
  - W/o top-2 days -0.0167.
  - Worse by more than 0.05R: GEN-POD1022-01 -0.194, GEN-261019-02 -0.119, NM-ETF-late-dip -0.060.
  - Live change: -0.062 -> -0.073.
- **What they show:** both work as "only trade longs on the active ~25% of days" switches. The sign holds in both VALIDATE halves, which makes them the most interesting non-passers.
- **Why they do not survive:**
  - They are not significant at the day level.
  - Breadth fails.
  - Live cannot test them: 86% and 82% of Live rows are kept, because the Live window was an active tape.
- **Status:** a fresh pre-registered Market Compass-style family study only. It is not a per-setup gate. FAIL stands.

## A2-X1_1.0_1300 (index-turn short cover)
- **FIT:** the rule fires on 24 days. Over all shorts it adds +502.8R, of which +103.0 (2025-04-09), +79.8 (03-04) and +66.0 (04-30) come from crash-period days.
- **VALIDATE:** the rule fires on 22 days and adds +125.4R over all shorts.
  - W/o best day: +54.9R. W/o top-2 days: **-15.3R**.
  - Single days swing the result: +70.5 (2025-11-07), +70.2 (2026-03-03), -126.9 (2025-11-14).
- **Affected-set numbers (pooled, author's definition):**
  - avg R +0.0089 -> +0.0129; 2 of 6 better.
  - GEN-261023-09 (screen-contaminated) supplies +45.9R of the +57.6R.
- **Live counterfactual:** the rule fires on ONE session, 2026-11-25.
  - The change is +40.9R across all shorts, of which L3-gap-slope-rsi5hi-FD-WB4 is +35.7R over 42 lots.
  - "10 sessions" counts the base sessions, not the days the rule fired. Live evidence = 1 day.
- **Same mechanism family as earlier failures:** swing1118-L15 and swing1130-L20 both failed.
- **Verdict: REFUTED.** FAIL confirmed: bar 2 is 33% against the 60% required, the gain disappears without the top-2 days, and Live rests on n = 1 day.

## A2-X2_0.4_1100 (index roll-over long exit)
- **VALIDATE:**
  - Over all longs the rule fires on 150 days.
  - The change is -374.8R; w/o best day -436.7R; w/o top-2 days -495.1R.
  - Affected set: 4 improved, 11 worse.
- **FIT:** net +12.9R, which turns to -77.3R without the top-2 days. FIT eligibility was itself marginal.
- **Live counterfactual:** -47.1R, 4 improved and 9 worse.
- **Verdict: REFUTED.** FAIL confirmed.

## Count of configurations
- **A1:** 165 configs on FIT, plus 3 post-hoc R9 reads.
- **A2:** 47 configs.
- **This review:** 206 placebo gates (150 symbol-day + 56 feature) plus 5 re-scorings. None of these are candidate configurations.

Educational only - not financial advice.
