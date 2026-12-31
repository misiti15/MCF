Educational only — not financial advice

# I9 pre-registration: slope / trend (EMA slopes, slope from the open) (Indicator Explorer, 2026-12-31)

**Question.** Does the direction and steepness of a stock's recent path (EMA slopes, price against its EMAs, a fitted line through the last bars, the move from the open and from 09:50, a turn in the slope)
help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows.
Protocol: `../INDICATORS.md`. Method: I1's (`../ind-vwap/`), with the standing checks and conventions of I2-I8 (`../ind-vol/PREREG.md`). **Written before any reading was compared with any outcome. 0 configurations were scored for this file.**

**Known before writing (not blind).**
- **Every slope contains the last bar.** A 3-bar change, an EMA slope and a fitted line all include bar b's own move. I1 found the last bar alone scores +0.0624% (t 9.2), far above any VWAP reading.
  So the over-`ret1` table runs on all 15 readings, and one control asks whether the trend *before* the last bar matters at all (`lag1_lr6`).
- **Hunch v2 already has five own-stock slope / trend inputs:** `ret3`, `ret5`, `fo` (context half; changes over 3 and 5 bars and from the open, in 3-min ATRs) and `z10`, `zopen` (micro half; log moves over 10 bars and from the open, in bar sigmas).
  These five are removed in NOSLOPE. Single-bar inputs (`ret1`, `z0`-`z3`, `r0_bp`, `r1_bp`) stay: they are the last bars, not a slope (I12's side of the line).
- **Back doors, said now:** a tree can rebuild a 3-bar move from `z0`+`z1`+`z2`, and v2 also reads relatives of the same moves: `xs_rank3`, `xs_rank_fo` (cross-section ranks) and `resid3`, `resid_fo` (the move minus beta x SPY's, I5's inputs).
  So NOSLOPE understates what v2 gets from slope. NOSLOPE-W (described) removes those four as well; `z0`-`z3` are never removed.
- **In the code** (read, no outcome): frame columns on 5-min bars `emaDiff` = (EMA9 - EMA21) / EMA21 x 100, EMAs carried across sessions (`mcf/research/heat.py`); `sma20_slope_pct` = SMA20 change over 5 bars, % (`mcf/research/setup_lab.py`);
  `momentum`, `fromOpen`; and in `mcf/research/arena/indicators.py`: `emaDiff_chg3`, `ema9_slope_atr` (in-day EMA9 change over 3 bars / daily ATR), `slope6_atr` (least-squares slope of the last 6 closes / daily ATR), `fromOpen_atr`.
  Lines naming them under `config/`: `emaDiff` 43, `emaDiff_chg3` 43, `sma20_slope_pct` 25, `slope6_atr` 16, `fromOpen_atr` 12, `ema9_slope_atr` 0. `mcf/features.py` has no slope or EMA column.
- **Boundary (separate queue rows, not tested here):** I18 = ADX / DI / efficiency ratio (`adx7`, `di_diff7`, `eff6`); I15 = MACD (`macdPct`, `macd_hist`); I12 = streaks and bar shape (`hh_count6`, `ll_count6`, bodies, wicks);
  I2 = `rsiSlope`; I1 = VWAP slope; I5 = moves against SPY / QQQ; I11 = market direction; I14 = bands and z-scores. A setup that uses only those is NOT a slope setup in T3.
- I1 on these rows: WEAK; FULL over base +0.3136%; edges gone after the next bar's first minute; market-wide readings over-fit; extra columns cost skill even when scrambled (-0.0145%); the Live lean hung on 2026-11-25.
- **Reused holdout:** the test months were used by the Hunch studies and I1-I8; the setup holdouts Apr-Jun 2026 and 09-16..10-05 lie inside them, as in I1; no setup is chosen here.
  Live v2 guesses of 12-10..12-24: one more use after I8's eighth. Sessions 12-28..12-30: one more Explorer use after I8's fourth.
- Looked at while planning, no outcome attached: file layouts, input definitions, formulas, word counts, runbook timings. **No build, no smoke test and no data read happened before this file.**
- **Blindness until the real run:** every dry run uses the small sample with outcome labels shuffled within day (DRY=1) and says so in its output. No real-label score is printed or looked at before the full run.

## Data
- **2-year backtest bars** (1-min SIP, split-adjusted, Hunch's 200 names, 2025-03-03..2026-12-30; starts after the locked block 2024-11-01..2025-02-28, which is never read). First 24 sessions are warm-up.
  The pack runs from 2025-04-04 to 2026-12-30 (expected 437 sessions; the build prints the count).
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 (b = 6..126) that had a trade, with a next bar that had a trade. **Label M1:** next 3-min close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`): test months 2025-09..2026-12 (expected 335 sessions); fit on up to 240 sessions strictly before the month (102 for 2025-09, full from 2026-04).
- **December 2026 counts as a full month** (21 of 22 sessions; only 12-31 is missing): **16 full months**. The month bars are **12 of 16** (75%) and **10 of 16** (60%).
  If the pack ends before 12-30, December is a part month again and I1's 12 of 15 and 9 of 15 apply.
- **Comparison with I1-I7 (same predictions, no refit):** every T1 pass and both T2 primaries are also printed on the rows to 12-24 only (332 sessions, 15 months).
- **Gate before any T2 number is read: FULL on the rows to 12-24 within +-0.0005 points of I1's +0.3136%.** If it fails: stop and look for a build bug. If the cause is refetched bars, this pack is used and every T2 sentence carries both FULL numbers.
- **Live** (paper): closed trades from 2026-10-06 to the last complete session (the run prints it), LR8 costs in (`mcf.costs` `with_cost_r`), run kind "paper", 1-min raw SIP bars. **Live Graveyard always separate.**
- **2-year screen:** separate tables, screen costs, never pooled with Live (T3).
- Caveats: the 200 names were picked on late-2026 liquidity (survivorship); features are stored as float16; the daily ATR is built from regular-session 3-min bars, not the vendor's daily bars.
- The formulas in the table below are binding. `code/build.py` is committed before the first score, with a hand re-computation and a cut-off test (a reading at bar b must not change when bars after b are deleted). If code and table disagree, the table wins.

## The 15 readings
At bar b's close, bars <= b only. c = 3-min close. **ATR** = Hunch's Wilder 14-bar ATR of 3-min bars at bar b (`mcf/hunch/data.py`). **datr** = mean true range of the previous 14 sessions (at least 10; prior days only), as I1's `v_datr`.
**EMA9 / EMA21** = exponential averages of 3-min closes, alpha = 2 / (span + 1), carried across sessions (as the frame's `emaDiff`). **EMA9d** = the same EMA9 restarted at each session's first bar (as the code's `ema9_slope_atr`).
**SMA20** = mean of the last 20 closes, across sessions. **LR6** = least-squares slope per bar through the last 6 closes of the same session (b-5..b). **P950** = close of the last 1-min bar that ended by 09:50:00 (the owner's direction anchor).
One fixed parameter set each. No second span, window or cut is tried.

| # | Reading | Side | In v2? | Formula |
|---|---|---|---|---|
| 1 | `ret3` | signed | **yes** | (c[b] - c[b-3]) / ATR. v2's own 3-bar change |
| 2 | `fo` | signed | **yes** | (c[b] - session open) / ATR. v2's own slope from the open |
| 3 | `s_ema9` | signed | no | (EMA9d[b] - EMA9d[b-3]) / ATR (the code's `ema9_slope_atr` on Hunch's bars) |
| 4 | `s_ema21` | signed | no | (EMA21[b] - EMA21[b-5]) / ATR |
| 5 | `s_sma20` | signed | no | (SMA20[b] / SMA20[b-5] - 1) x 100, in % (the code's `sma20_slope_pct`); the one reading not scaled by ATR |
| 6 | `s_emadiff` | signed | no | (EMA9[b] - EMA21[b]) / EMA21[b] x 100 (the code's `emaDiff`; fast against slow average) |
| 7 | `s_pema21` | signed | no | (c[b] - EMA21[b]) / ATR (price against its EMA) |
| 8 | `s_stack` (category) | signed | no | +1 if c > EMA9 > EMA21; -1 if c < EMA9 < EMA21; 0 otherwise (EMA stack) |
| 9 | `s_lr6` | signed | no | LR6 / ATR (the code's `slope6_atr`, on the 3-min ATR) |
| 10 | `s_fo_datr` | signed | no | (c[b] - session open) / datr (the code's `fromOpen_atr`; the daily-ATR version) |
| 11 | `s_a950` | signed | no | (c[b] - P950) / ATR (slope from the 09:50 anchor) |
| 12 | `s_emadiff_chg3` | signed | no | `s_emadiff`[b] - `s_emadiff`[b-3] (the code's `emaDiff_chg3`; acceleration) |
| 13 | `s_turn` (category) | signed | no | +1 if LR6[b] > 0 and LR6[b-3] <= 0 (turned up); -1 if LR6[b] < 0 and LR6[b-3] >= 0 (turned down); 0 otherwise. Same-session bars only, so it exists from b = 8 |
| 14 | `s_xs_lr6` | signed (rank) | no | cross-section rank (0..1) of `s_lr6` among the names with a traded bar b at the same close |
| 15 | `u_lr6` | **unsigned** | no | abs(`s_lr6`): steepness with no side |

- Not 15 independent ideas; Holm and the queue bar treat them as 15, the strict side. **13 are new to v2 (3-15); 2 are v2's own (1, 2).** 14 signed, 1 unsigned.
- **Reference rows, counted, outside Holm, cannot make a WEAK:** `ret5`, `z10`, `zopen` (v2's other three slope inputs; close relatives of readings 1 and 2).
- **Controls, not readings:** `ret1` (the last bar's move); the per-ticker rate; `lag1_lr6` = least-squares slope through closes b-6..b-1 / ATR[b-1] (the trend before the last bar, nothing of bar b in it).
- Clips: ATR-scaled readings at +-20, `s_sma20` and `s_emadiff` at +-10 %, `s_emadiff_chg3` at +-5. Missing = its own cell in `Bin1`, the mean in the logistic parts. Categories enter the logistic parts as their numeric code, as in I1.
- Left out, said here: `momentum` (a blend of 5- and 10-bar % changes; `ret5` and `z10` cover it), a second LR window, EMA slopes at other spans, SPY's own slope (I11), `rsiSlope` (I2), VWAP slope (I1), and everything on the boundary list above.

## Statistics (all tests)
- Skill = 100 x (1 - loss / reference loss), for Brier (**primary**) and log-loss. 95% CI clustered by day (`ielib.skill`), always with the best day's share, the value without it and without the top 2 days.
- Every T1 and T2 number also carries the **day-and-ticker t** (`../ind-rs/code/rslib.py` `robust`). Where the two t disagree about a pass, the sentence says so and the lower one is quoted first.
- **T1 multiple testing:** two-sided p from the day-clustered t (days - 1 df), positive skill required. **Holm across the 15** (first step p <= 0.05 / 15, |t| >= 2.96).
- **Queue bar, kept from I1: t >= 3.73.** How it is computed: 15 indicators x 15 readings = 225 tests, Bonferroni, two-sided p <= 0.05 / 225 = 0.000222, which is t 3.73 at 331 df.
  Next to it, the bar for today's queue of 20 x 15 = 300 tests (p <= 0.000167, about t 3.8). The verdict uses 3.73.
- Every fit is run once with the fixed settings. A bug fix means a re-run, recorded in AMENDMENTS.md with both numbers. **Anything not in this plan is marked [added] and counted.**

## T1. Each reading alone (next-bar likelihood)
- Model `ielib.Bin1`, fixed: 20 training-quantile bins, shrink weight k = 2000 rows toward the training base rate; `s_stack` and `s_turn` as categories. All training rows. Walk-forward by month, same folds as I1.
- Against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE (20 groups), calibration slope.
- **Controls (counted):** `ret1` alone, the per-ticker base rate (training up-rate by ticker, same k), `lag1_lr6` alone, and `lag1_lr6` over `ret1`.
- **Standing checks, all 15:** (a) **last-bar control:** 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table; (b) **after the first minute:** the same model on the label
  "next bar's close > the close of its own first minute" (tie = no), against that label's base rate; (c) the scrambled dummy columns are in T2.
- **Tie control, all 15:** the same model fitted and scored on **changed closes only** (rows whose next close differs from this close), against that label's own base rate.
- **Tie table, the 1 unsigned (`u_lr6`):** the same model on the label "next close unchanged", against the tie base rate.
- **Over the ticker rate, all 15:** p = logit(ticker rate) + logit(Bin1) - logit(base), scored against the ticker rate.
- **Joint tables (2):** `s_a950` over 20 bins of `fo` (does the 09:50 anchor say more than the open?); `s_xs_lr6` over 20 bins of `s_lr6` (does the rank say more than the slope itself?).
- Holm over 15 is printed for the over-`ret1`, first-minute, changed-closes and over-ticker tables too. None changes the verdict class, but **every sentence about a T1 pass carries those four numbers, the day-and-ticker t and the value without the top 2 days.**
- **Labels fixed now, in words only:** no reading passes Holm over 15 on changed closes -> the verdict line adds **"ties only"**. None passes over `ret1` -> **"(last bar only)"**. None passes over the ticker rate -> **"sorts names, not bars"**.
  **Scoreboard cell fixed now:** best of 15 alone and the best of 15 over `ret1`, side by side.
- **Splits of the same predictions (described, no verdict):** the 5 time buckets; hindsight SPY day type (terciles of SPY open-to-close, cut on the test sessions only); the 3 name classes (`../ind-rs/results/name_class.csv`); signed against unsigned.
- Described: next-bar up / down / unchanged share by decile of `s_lr6`, `s_emadiff`, `s_a950` (deciles cut on each fold's training rows) and by cell of `s_stack` and `s_turn`: 36 cells. A stand-out is "one of 36 cells". Follow-through or fade is read from these, in words.

## T2. On top of Hunch v2 (incremental)
**Learner: the same as I1's `t2.py`**, same settings, 1.0M training rows, seed 0: micro half = mean of HistGradientBoosting (300 rounds, lr .04, 31 leaves, min leaf 5000, l2 1, no early stopping, seed 0) and `ielib.LR` l2 100 without ticker intercepts;
context half = `ielib.LR` l2 100 with ticker intercepts; logit mean of the halves. "v2-like", not v2. **Exactly 5 model versions x 16 months are fitted:**

| # | Version | Inputs |
|---|---|---|
| 1 | FULL | as v2 (gate above) |
| 2 | NOSLOPE | FULL minus `ret3`, `ret5`, `fo` (context) and `z10`, `zopen` (micro). `ret1`, `z0`-`z3` and every other input stay |
| 3 | PLUS | FULL + the 13 new readings (3-15) in both halves |
| 4 | PLACEBO | PLUS with the 13 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no test session keeping its own; the 13 readings and 200 names stay together) |
| 5 | NOSLOPE-W (described) | NOSLOPE minus `xs_rank3`, `xs_rank_fo`, `resid3`, `resid_fo` (the back door) |

- **Primary: PLUS over FULL and FULL over NOSLOPE** (the verdict), **and PLUS over PLACEBO**, paired on the same test rows, 95% and 97.5% CI; each with the day-and-ticker t and the value without the best day and the top 2 days.
- **PLUS over PLACEBO is an over-fitting control in one direction only:** above 0 is never quoted as evidence; only its failure is ("not told apart from scrambled columns"). PLACEBO over FULL (what 13 useless columns cost) is described. FULL over NOSLOPE-W is described.
- **Logistic parts, no extra fit:** `t2.py` already returns each version's logistic-only prediction. L-PLUS over L-FULL and L-FULL over L-NOSLOPE are printed as described companions of the same five fits.
- **After-first-minute check, no refit (changed against I1, because of the 5-version budget):** the fitted FULL, NOSLOPE and PLUS are scored on the first-minute label, after one logit shift per version and month to that label's training base rate; same paired skills.
  This is the bounce number the verdict uses. **STRONG safeguard (conditional, counted):** if a comparison meets every STRONG condition on that no-refit number, its two versions are refitted on the first-minute label (2 fits x 16 months, I1's method), and STRONG stands only if the refit's CI is above 0 as well; otherwise USEFUL.
- **Tie control (no refit):** the fitted FULL, NOSLOPE, PLUS scored on changed closes only, after one logit shift per version and month to that month's training up-rate among changed closes. **Label fixed now:** an incremental gain whose changed-closes skill is 0 or below is written "ties only".
- **Forward check on Live guesses, scored once, no verdict weight** (`../ind-rs/code/t2_forward.py` adapted): logit(PLUS) - logit(FULL) of the December fold (fitted before 2026-12-01) added to the logit of the REAL live `p_v2`
  (`origin/mcf-data-hunch`, guesses, backfill rows out), against `p_v2` itself, on the live outcome. Two lines, counted as 2:
  (a) the 11 sessions 12-10..12-24, CI from t with 10 degrees of freedom; (b) the sessions from 12-28 on that are complete: per-session values and their sign only, no interval.
  A session counts in (b) if its bars are complete and its guess file has a 15:51 bar; the list is written to `results/forward_sessions.txt` before scoring. If the live v2 model was refitted after 12-24, line (b) says so.
- If the machine cannot finish the tree fits in the time given: the logistic-only versions are reported, labelled so, and the verdict cannot be above WEAK.

## T3. In setups (setup value)
- **Reading at entry, on the rules' own scale** (5-min bars, the code's definitions): the last 5-min bar that had ended by the signal time. Daily ATR = the prior 14 daily true ranges from daily SIP bars (I1's `t3_live_daily.py`; GET, outside market hours);
  symbol-days whose prior close differs between raw and split-adjusted daily bars are dropped and counted. **Screen:** the frame's own columns, which are what the rules see.
- **All six are on the trade's own side (x = side x reading).** **Primary: x1 = side x `slope6_atr`; x2 = side x `emaDiff`.**
  **Described:** side x `emaDiff_chg3`, side x `sma20_slope_pct`, side x `fromOpen_atr`, side x (close - P950) / daily ATR (entries after 09:50 only; earlier ones counted).
- **USES SLOPE / TREND** = an entry condition that is really evaluated for that setup reads the stock's own `emaDiff`, `emaDiff_chg3`, `ema9_slope_atr`, `sma20_slope_pct`, `slope6_atr`, `fromOpen`, `fromOpen_atr`, `momentum`,
  `sma20_dist_pct` or `sma50_dist_pct`, or a hand-written rule of the same kind (EMA cross or stack, price above / below a moving average, rising / falling average, move from the open or from 09:50).
  Kinds, recorded per setup: `ema`, `ma_slope`, `lr`, `from_open`, `ma_dist`. Direction, recorded per setup: `with` (the rule wants the slope on the trade's side), `against` (a fade), `band` (both or unclear).
  **NOT** = everything else, including setups that use only: ADX / DI / efficiency (I18), MACD (I15), streak or higher-high counts (I12), `rsiSlope` (I2), VWAP slope (I1), relative strength (I5), the gap (I7),
  a market-only trend (`spy_fromOpen`, `qqq_fromOpen`, `breadth_med_fromOpen`; flagged `market_trend`), or a slope part inside a weighted score (flagged `slope_in_score`). Exits and the account cost filter do not count. Rules that cannot be read: "unknown", left out.
  Decided by the rule that runs, as I1's `t3_live_rules.py`: the conditions the module evaluates (GEN: `CONDS`; ST family: `TRIGGER` + `FILTERS`; classes read by hand), **and** the module's `mask()` on real 5-min frames before and after those columns are shuffled.
  **The list goes to `results/t3_live_rules.csv` before any R is loaded** (start from I5's setup file; newer setups are classed blind and added). Classed by today's rule, not the rule on the trade date (said with the result).
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 traded sessions = "too few to test", still printed and counted.
- **Test:** as I1 (R after costs on x, both centred within setup, setups with >= 20 trades, x scaled to one within-setup sd and clipped at 5: **slope in R per 1 sd**, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way).
  **Primary = 4 Live slopes** (x1, x2 times USES / NOT), **Holm over 4**, p from t with (days - 1) degrees of freedom. USES minus NOT is described.
- **For every result:** best day's share, **without the best day**, **without the top 2 days**, the **day-clustered t**, without 2026-11-25, before / from ARENA 12-02, to 12-24 only.
  **For the 4 primary slopes:** the day-and-ticker t; one trade per bet (same stock, side, 5-min bar; the bet = mean R and mean x of its trades, centred within setup first); the **same-bar same-side control** (`../ind-rs/code/t3_live.py`).
- **Described subgroups (x1, x2):** USES with direction `with`; USES with direction `against`.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades **and** the one-per-bet t is at least 2; otherwise "does not survive de-duplication". A setup that selects on slope has a narrow range of x, so a flat slope there does not judge its rule.
- **Live** and **Live Graveyard** separate tables, never pooled. **2-year screen** separate again (screen costs, not LR8): A14's method on the 200 Hunch names per `../ind-rs/code/RUNBOOK_T3.md` (scored months 2026-01, 02, 03, 08 and 09-01..15),
  labelled "2-year screen, 200 Hunch names". If it cannot be built in the budget: "not run", with the reason.
- **Rule and config changes inside the Live window are printed next to every Live number.** Source: `research/ledger.jsonl` effective dates from 2026-10-06 on (sizing, stops, filters, timing fixes, moves, lineup changes), written to `results/t3_live_rule_changes.csv`
  (start from `../ind-rs/results/t3_live_rule_changes.csv`, refreshed to the last session). Known now: 10-13 lots per symbol; 10-23 and 10-29 setup stop; 10-30 cost filter; 11-12 LR8 costs and wider halts; 11-17 half-size lots; 11-20 stop rounding; 11-23 burst brake;
  **12-02 ARENA** (0.125% size, -2R setup stop, 0.15R cost filter, SHOCK-V); 12-03 halt change; lineup changes through December; 12-24 half day.

## T4. Stability
- **Months:** Brier skill per calendar month for the 15 readings, PLUS over FULL and FULL over NOSLOPE. "Share of months positive" uses the **16 full months**; the 15-month figure to November is printed next to it for I1-I7.
- **Horizon:** the 15 readings refitted on "close h bars later > this close" for h = 2 and 3 (h = 1 is T1), and on **bar 2 alone** and **bar 3 alone**, each against its own base rate; the h = 1 models scored at h = 2 and 3 for PLUS over FULL and FULL over NOSLOPE.

## Verdict rule (fixed; I1's, with NOSLOPE in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOSLOPE; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (**t >= 3.73**), **and** incremental Brier skill with its 95% CI above 0 and at least **+0.02%**, positive in >= 75% of full months (**12 of 16**), and it survives the after-first-minute check (paired skill on the first-minute label, CI above 0; see the STRONG safeguard in T2).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**10 of 16**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm over 15 in T1).
- **NONE** = neither.
- Gaps closed as in I1: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it.

Printed next to the verdict, never raising or lowering the class: "ties only", "(last bar only)" and "sorts names, not bars" as fixed above, every control, split, described version, reference row, the day-and-ticker t, the 15-month figures and the forward check.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings x (alone, first-minute, changed closes, over `ret1`, over ticker rate) = 75; + 1 tie table; + 4 controls; + 2 joint tables; + 3 reference rows x 4 (alone, first-minute, changed closes, over `ret1`) = 12 | | 94 |
| T2 | 5 fitted versions + 3 first-minute scores + 3 tie scores + 2 forward lines | 2 first-minute refits (STRONG safeguard only) | 13 to 15 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) = 36; + 4 one-per-bet + 4 same-bar same-side; + x1, x2 on 2 subgroups = 4 | | 48 |
| T4 | 15 readings x 4 (h = 2, h = 3, bar 2 alone, bar 3 alone) = 60; + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **219** | **2** | **219 to 221** |

Splits of the same predictions (time, day type, name class, months, to 12-24), day / top-2 / 11-25 removals, before / after dates, other t-statistics, the logistic parts of the same fit and companion metrics are not extra configurations. Dropped or failed ones are still counted.
**Anything added later is marked [added] and counted.** Skeptics' checks are counted on top and labelled. The queue stood at 298 (I1) with I2-I8 running.

## Compute budget (binding): about 3.5 hours on 4 cores after the data pack
| Step | Planned time |
|---|---|
| T1 (94 tables, `Bin1`) | 60-75 min |
| T2 fit: 5 versions x 16 months, trees on 3 threads | 75-95 min |
| T3 Live + 2-year screen (200 names), on the fourth core next to the T2 fit | 30-40 min, no extra wall time |
| T2 score, first-minute and tie scores, forward check | 10-15 min |
| T4 (60 `Bin1` refits + carry-over scores), charts | 20-25 min |
| **Total** | **about 2 h 45 to 3 h 30** |

- T1 and T4 never run next to the T2 fit. The T2 fit is resumable.
- **If the run is late, cut in this order, and say so:** (1) NOSLOPE-W; (2) the reference rows' three extra tables each; (3) the 2-year screen ("not run"). The primaries, PLACEBO, the standing checks and T4 are never cut.
- The STRONG safeguard refit (about 30 min) runs only if it is triggered; it is the one item outside the 3.5 hours.

## Changed or filled in against the brief
- **The after-first-minute check in T2 is scored without a refit** (I1 refitted 3 versions). Reason: the binding limit of 5 model versions. A refit happens only as the STRONG safeguard. T1's first-minute check is a full refit, as in I1.
- No logistic group versions (I1's L-distance etc.): they would be extra fits. The logistic parts of the five fits are printed instead.
- v2's `ret5`, `z10`, `zopen` are reference rows outside Holm, so the family stays at 15 and the queue bar stays I1's.
- NOSLOPE removes own-stock multi-bar moves only (5 inputs). Ranks and SPY residuals of those moves are NOSLOPE-W, described. Single-bar inputs are never removed.
- The readings are rebuilt on Hunch's 3-min bars for T1, T2, T4 (the code's are on 5-min bars and mostly on the daily ATR); T3 uses the code's own 5-min definitions, because that is what the rules read.
- The 09:50 anchor uses the 1-min close at 09:50, so on the 09:51 row `s_a950` is one minute of movement. Said, not tuned.
- Taken from I2-I8 rather than I1: the over-`ret1` table for all, the changed-closes tie check, the over-ticker table for all 15, the whole-session PLACEBO, the day-and-ticker t, one trade per bet and the wording rule in T3, December as a full month, the FULL gate.
- Added for this indicator: the `lag1_lr6` control (trend without the last bar), the two joint tables, the with / against direction flag in T3.

## Not allowed
No tuning after a result, no span, window, threshold or cut picked from the tables, no per-setup Live filter or gate proposal from short samples (rule 26), no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
