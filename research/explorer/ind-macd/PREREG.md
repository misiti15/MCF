Educational only — not financial advice

# I15 pre-registration: MACD / momentum oscillators (Indicator Explorer, 2027-01-01)

**Question.** Do MACD (line, signal, histogram, turns and crosses), rate of change and the stochastic oscillator help guess Hunch's next 3-minute bar, do they add anything to what Hunch v2 already reads, and do they separate winners from losers in our setups?
**Report only.** No order, setup, exit, gate, filter or Hunch change follows from this run (owner stop list, rule 26).
Protocol: `../INDICATORS.md`. **Method = I1's plan** (`../ind-vwap/PREREG.md`) with the later clarifications of I14 (`../ind-bb/PREREG.md`): same rows, label, folds, models, settings, statistics and verdict rule, so results compare. Only what differs is written out in full. Written before any reading was compared with any outcome; no result file exists in this folder.

## Known before writing (not blind)
- **I1 (VWAP) result:** WEAK. Best reading +0.0052% Brier skill; the last bar's own move +0.0624% (t 9.2). Every MACD / ROC / stochastic reading contains the last bar's move, so a standalone pass here may be the same one-bar reversal. The last-bar control and the first-minute (bounce) check are in from the start.
- **How the code computes these** (read, no outcome):
  - `macdPct` = (EMA12 - EMA26) / close x 100 on 5-min closes, EMAs with alpha = 2 / (span + 1), carried across sessions (`mcf/research/heat.py` `heat_frame`). There is no signal line in the frame.
  - `macd_hist` = `macdPct` minus its in-day EMA9, started at the 09:50 bar (`mcf/research/arena/indicators.py`; a Setup Generator trigger, `spec.py` "MACDh").
  - `momentum` = 0.6 x (% change over 4 bars) + 0.4 x (% change over 9 bars), 5-min closes (`heat.py`, MarcoFlow's form).
  - `emaDiff` = (EMA9 - EMA21) / EMA21 x 100 and `emaDiff_chg3`: the same idea as a MACD line (a PPO 9/21). **Tested in I9 (slope)**; here only a reference row.
  - `ret1` / `ret3` / `ret6` / `ret12` (% change over 1, 3, 6, 12 five-minute bars), `ret3_atr`: the code's rate of change.
  - Heat score: `macdHeat` and `momentumHeat` are two of seven parts of a composite (I6's row).
  - Hunch's `mom20` baseline (`mcf/hunch/metrics.py`): for the up / down label, "yes" if close[b] > close[b-20], lag taken in the symbol's bar order (it reaches into the prior session early in the day).
  - **No stochastic, Williams %R, CCI, TSI or PPO column exists** in `mcf/features.py`, the indicator registry, `config/` or the strategies (word search: 0 lines in `config/`).
- Lines naming them under `config/`: `macd_hist` 28, `macdPct` 13, `ret3_atr` 21, `ret3` 11, `ret12` 2, `momentum` 0.
- These dates were used in earlier Hunch work and by the earlier Explorer runs; the 200 names were picked on late-2026 liquidity. Nothing here is a virgin holdout.
- Looked at while planning, with no outcome attached: formulas, config line counts, file layouts, the queue file.

## Which of this Hunch v2 already has
Hunch v2 inputs (`mcf/hunch/v2.py`): micro half = 43 (`MICRO` 39 + `M1MIN` 4), context half = 26 v1 inputs (`mcf/hunch/data.py` `ALL_FEATURES`) + `SET_A` 26 + `SET_B` 5 + `tick_atr`, `log_price`, per-ticker intercept, 5 time-of-day dummies.
- **v2 has no MACD, no EMA difference, no signal line, no stochastic.** None of the 18 readings below is a v2 input.
- **v2's own momentum relatives:** `ret3`, `ret5` (close change over 3 / 5 bars in 3-min ATRs, context half), `z10` (10-bar log move in bar sigmas, micro half). `roc5` and `roc10` below are the same moves in % instead of ATR / sigma units. These three are removed in NOMOM.
- Other relatives that stay in every version: `ret1`, `z0`..`z3`, `r0_bp`, `r1_bp` (single bars: I12), `fo`, `zopen` (from the open: I9), `rsi14`, `rsi5` (I2), `vwap_atr`, `vwap_z` (I1). `mom20` is a live baseline column, not a v2 input.
- I9's NOSLOPE also removed `ret3`, `ret5`, `z10`; a FULL-over-NOMOM result is therefore not independent of I9's.

## Data
As I14: 1-min SIP bars 2025-03-03..2026-12-31 (2-year backtest bars; after the locked block 2024-11-01..2025-02-28, which is never read), Hunch's 200 names, built through Hunch's own code (`code/build.py`, I1's with the readings below in place of the VWAP ones). Rows: Hunch's 3-min bars closing 09:51..15:51 that had a trade and whose next bar had a trade. Label M1: next close > this close, tie = no.
Folds: test months 2025-09..2026-12, fit on up to 240 sessions strictly before the month. Expected 438 pack sessions, 336 test sessions, **16 full months**; the actual counts are printed.

## The 18 readings (at bar b's close, bars <= b only; fixed in `code/build.py`)
c = Hunch's 3-min close (no-trade bars carried flat, as Hunch builds them). EMA_n = recursive exponential average of c, alpha = 2 / (n + 1), carried across sessions (as the frame's `macdPct`; the pack has 24 warm-up sessions). "In-day EMA" = the same recursion restarted at the session's first bar, seeded with that bar's value (the form of the code's `macd_hist`). "Category" = scored as categories in `Bin1`. Comparisons with an earlier bar are made inside the session only.

| # | Reading | Formula |
|---|---|---|
| 1 | `mc_line` | MACD line, % of price: (EMA12 - EMA26) / c x 100 (the code's `macdPct` on 3-min bars) |
| 2 | `mc_sig` | signal: in-day EMA9 of `mc_line` |
| 3 | `mc_hist` | histogram: `mc_line` - `mc_sig` (the code's `macd_hist` on 3-min bars) |
| 4 | `mc_hist_sig` | `mc_hist` in bar-sigma units: `mc_hist` x 100 / v2's `sig_bp` |
| 5 | `mc_hturn` | category, sign and turn of the histogram: +2 above 0 and rising (`mc_hist`[b] > `mc_hist`[b-1]), +1 above 0 and not rising, -1 below 0 and rising, -2 below 0 and not rising; exactly 0 or no earlier bar = missing |
| 6 | `mc_xsig` | category, fresh signal-line cross: the most recent sign change of `mc_hist` at bars b-2..b: up (<= 0 then > 0) = +1, down (>= 0 then < 0) = -1, none = 0 |
| 7 | `mc_xzero` | category, fresh zero-line cross: the same on `mc_line` |
| 8 | `mc_line_5m` | the code's `macdPct` itself: EMA12 / EMA26 of 5-min closes on the 09:30 grid, carried across sessions, read at the last complete 5-min bar j = floor(3(b+1)/5) - 1 |
| 9 | `mc_hist_5m` | the code's `macd_hist` itself: `mc_line_5m` minus its in-day EMA9 started at the 09:50 five-minute close |
| 10 | `mf_hist` | fast MACD (5, 13, 4) histogram on 3-min bars: (EMA5 - EMA13) / c x 100 minus its in-day EMA4 |
| 11 | `roc5` | (c[b] / c[b-5] - 1) x 100 |
| 12 | `roc10` | (c[b] / c[b-10] - 1) x 100 |
| 13 | `roc20` | (c[b] / c[b-20] - 1) x 100 |
| 14 | `mom20s` | category, Hunch's `mom20`: 1 if c[b] > c[b-20], else 0 |
| 15 | `mom_mf` | the code's `momentum` on 3-min bars: 0.6 x (c[b] / c[b-4] - 1) x 100 + 0.4 x (c[b] / c[b-9] - 1) x 100 |
| 16 | `st_k` | stochastic %K (14, 3): 3-bar mean of 100 x (c - LL14) / (HH14 - LL14), HH14 / LL14 = highest high / lowest low of bars b-13..b; zero range = 50 |
| 17 | `st_kd` | %K minus %D, %D = 3-bar mean of `st_k` |
| 18 | `st_x` | category, fresh stochastic cross: the most recent sign change of `st_kd` at bars b-2..b: up = +1, down = -1, none = 0 |

- ROC lags (11-15) and the stochastic window (16-18) run in the symbol's bar order, across the session boundary early in the day, exactly as Hunch's `mom20` and `ret5` do.
- **Left out, said here:** Williams %R (14) = the un-smoothed %K minus 100, the same information as reading 16; CCI and TSI (not in the code); PPO (= reading 1 divided by EMA26 instead of the close; `emaDiff` is PPO 9/21, done in I9); %D as a level (a smoothed reading 16); MACD of SPY / QQQ and cross-sectional ranks (I11 / I5; I1 found market-wide extras over-fit); RSI (I2: a named reference row only).
- Not 18 independent ideas (2-7 are functions of 1, 14 of 13, 17-18 of 16); Holm and the bars treat them as 18, the strict side. Several passing together is one finding. Missing = its own cell in `Bin1`, the mean in the logistic parts; categories enter the T2 models as ordered numbers. Features are stored as float16.

## Statistics
I1's: skill = 100 x (1 - loss / reference loss) for Brier (**primary**) and log-loss; 95% CI and t clustered by day (`ielib.skill`), always with the best day's share and the value without the best day. Every fit is run once with the fixed settings; a bug fix means a re-run recorded in AMENDMENTS.md; anything outside this plan is marked [added] and counted.
**Multiple testing (T1, next-bar label, Brier skill, positive side only), recomputed for this plan with 335 df:**
- Holm across the 18 readings: first step |t| >= **3.01**.
- **Queue bar used in the verdict: t >= 3.73**, I1's (15 rows x 15 readings = 225 tests, Bonferroni), kept so every row of the queue is judged by the same bar.
- Printed next to it, not used to raise a verdict: today's queue of 20 rows x 18 readings = 360 tests gives t >= **3.86**; and if every configuration counted so far were a test (queue file's running count 298, which holds only I1 because I2-I14 are unfinished, plus this plan's 137 to 194 = 435 to 492) t >= **3.90 to 3.93**. A reading that passes 3.73 but not 3.93 is labelled "passes I1's bar, not the all-configurations bar".

## T1. Each reading alone
I1's T1 unchanged: `ielib.Bin1`, 20 training-quantile bins, k = 2000 toward the training base rate, all training rows; readings 5, 6, 7, 14, 18 as categories. Against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE (20 groups), calibration slope.
- **Splits (described, no verdict):** the 5 time-of-day buckets after 09:50; hindsight SPY day type (terciles of SPY open-to-close, cut on the test sessions only).
- **Controls (counted):** `ret1` alone; the per-ticker base rate.
- **Reference rows (counted, outside Holm, cannot make a WEAK):** `rsi14` (I2's, the named RSI control) and `emadiff` = (EMA9 - EMA21) / EMA21 x 100 on 3-min bars (I9's).
- **Last-bar control, all 18:** each reading on top of `ret1` (two-way table: 5 training `ret1` quintiles x the reading's bins, missing its own bin, k = 2000), paired Brier skill against `ret1` alone (same 5 quintiles, same k).
- **After-first-minute (bounce) check, all 18:** the same model refitted on "next bar's close > the close of its own first minute" (tie = no; bars without a first-minute trade dropped), against that label's base rate.
- **Missing-cell rule (I14):** each reading's skill is also printed on the rows where it exists; a Holm or queue-bar pass counts only if it holds there too. Same fit, not an extra configuration.
- **Second baseline, only for readings that pass Holm:** p = logit(ticker rate) + logit(Bin1) - logit(base), scored against the ticker rate.
- A Holm pass whose last-bar CI is not above 0, or whose first-minute skill is <= 0, is reported as "WEAK (last-bar echo / bounce)". The verdict word does not change; the label is mandatory.

## T2. On top of Hunch v2
I1's v2-like model per month (1.0M training rows, seed 0, the same rows for every version; micro half = mean of HistGradientBoosting 300 rounds / lr .04 / 31 leaves / min leaf 5000 / l2 1 / seed 0 and `ielib.LR` l2 100; context half = `ielib.LR` l2 100 with ticker intercepts; logit mean). "v2-like", not the frozen v2; FULL's skill over base and its match with the real live `p_v2` are printed once.

| Version | Inputs |
|---|---|
| FULL | as v2 |
| NOMOM | FULL minus `ret3`, `ret5`, `z10` |
| PLUS | FULL + the 18 readings in both halves |
| PLUS-MACD | FULL + readings 1-10 (described: where a gain sits) |
| PLUS-OSC | FULL + readings 11-18 (described) |
| PLACEBO | FULL + 18 scrambled columns: each reading's values moved to another session of the same name (seed 0; one permutation of the pack's sessions per name, the same for all 18 columns, by bar number; drawn once before any fit) |

- **Primary: paired Brier skill of PLUS over FULL and of FULL over NOMOM** on the same test rows, 95% CI (verdict), 97.5% CI printed. PLUS over PLACEBO is printed next to PLUS over FULL; if PLUS beats FULL but not PLACEBO the verdict line says "not told apart from scrambled columns".
- FULL over NOMOM alone says v2's existing `ret3` / `ret5` / `z10` matter; it is not evidence that the 18 new readings add anything and is not written up as such. The verdict line names the comparison that carried it.
- **Bounce versions** (FULL, NOMOM, PLUS on the first-minute label) are run only if a primary comparison has its CI above 0.
- **Forward check, once, no verdict weight:** logit(PLUS) - logit(FULL) from the December fold added to the logit of the real live `p_v2`, against `p_v2` itself (`origin/mcf-data-hunch` guesses 2026-12-10..12-31, backfill rows out). Standard error printed first. Earlier Explorer runs have scored these days too.

## T3. In setups
I1's T3 method. **Live**, **Live Graveyard** and the **2-year screen** are separate tables and separate columns, never pooled.
- **Reading at entry** (x = side x reading, so + = momentum on the trade's own side), from 1-min bars up to the last complete minute before the signal:
  **primary x1 = side x `macd_hist` and x2 = side x `macdPct`, both in the code's own 5-min form** (09:30 grid, last complete 5-min bar, the form the setups read).
  Described: side x `mc_hist` (3-min), side x `momentum` (code form, 5-min), side x `roc20` (3-min), side x (`st_k` - 50) (3-min). 3-min bars are stepped back from the last complete minute, a leading part-bar dropped.
  The carried EMAs need at least one full prior session of 1-min bars for the symbol; symbol-days without it are dropped and counted. One anchoring only; a second would be [added].
- **USES MACD / MOMENTUM** = an entry condition that is really evaluated for that setup reads the stock's own `macdPct` or `macd_hist` (sub **MACD**), or `momentum`, `ret3`, `ret6`, `ret12`, `ret3_atr` or a hand-written multi-bar rate of change / MACD / stochastic of the same kind (sub **ROC**). Direction recorded per setup: `with` (momentum on the trade's side), `against` (a fade).
  **NOT** = everything else, including setups that use only: the heat score (MACD and momentum are two of its seven parts; sub HEAT, shown apart; I6), `emaDiff` / `emaDiff_chg3` / slopes / move from the open (I9), `ret1` or single-bar shape (I12), RSI (I2), the gap (I7), relative strength (I5), index-level momentum such as `intraday_momentum` (market, I11). Unreadable = unknown, left out and counted.
  I9 filed `momentum` under slope; a setup can be USES in both runs.
- **How the list is made** (`code/t3_live_rules.py`, adapted from I14's; not a word search): Generator modules and Workbench layers have their conditions parsed from the module (`CONDS`, `_wb_ind`); every other module / class has its code (comments and strings stripped) searched for `macd`, `momentum`, `ret3`, `ret6`, `ret12`, `roc`, `stoch`, `ewm`, `pct_change`, `shift(` and every hit is opened and read. Setups are classed by today's rules. **The list is written to a file before any R is loaded** (setup ids and trade counts only).
- **Test:** R after costs (**Live: LR8 basis**; screen: screen costs) on x, both centred within setup (setups with >= 20 trades), x in within-setup sd clipped at 5: slope in R per sd, day-clustered CI and t, the value without the best day and without the top 2 days, best-day share; best-minus-worst within-setup third; AUC; the within same side-and-5-min-bar control.
- Live primary = 4 tests (2 readings x USES / NOT), Holm. USES minus NOT is described; subs MACD / ROC / HEAT are described. If USES has fewer than 500 trades or 15 sessions its rows are shown as "too thin" and the Live family is the 2 NOT tests.
- 2-year screen = A14's method as in I1 / I12 (`../ind-micro/code/t3_screen_*.py`), months 2026-01..03, 2026-08, 2026-09-01..15; fallback: the 200 Hunch names only, labelled so; then "not run".
- Rule changes inside the Live window (2026-10-06..12-31) are printed with every Live figure, from `research/ledger.jsonl`; a before / after 12-02 (ARENA) split is described.

## T4. Stability
- **Months:** Brier skill per calendar month for the 18 readings and both T2 primaries; share of the 16 full months positive.
- **Horizon:** the 18 readings refitted on "close h bars later > this close" for h = 2 and 3 (h = 1 is T1), each against its own base rate; bar 2 alone and bar 3 alone for any reading that passes Holm in T1.

## Verdict rule (fixed; I1's, NOMOM in place of NOVWAP, 16 months as I14)
"Incremental" = PLUS over FULL **or** FULL over NOMOM; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 16**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**10 of 16**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one of the 18 readings passes Holm in T1).
- **NONE** = neither.
- "Partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- T3, controls, reference rows, placebo, splits and the forward check are printed next to the verdict and never raise it. If the month count differs from 16, the bars are 75% and 60% of the actual full months, rounded up.

## Planned configurations
| Test | Always | Conditional | Count |
|---|---|---|---|
| T1 | 18 readings + 2 controls + 2 reference rows + 18 last-bar + 18 bounce | up to 18 second baselines | 58 to 76 |
| T2 | 6 versions + 1 forward | 3 bounce | 7 to 10 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) | | 36 |
| T4 | 18 x 2 horizons | up to 18 x 2 single-bar | 36 to 72 |
| **Total** | **137** | **57** | **137 to 194** |

Splits, monthly tables and companion metrics of one fit are not extra configurations. Dropped or failed ones are still counted. Skeptic checks are counted separately. Parameter variants inside the list (MACD 12/26/9 on 3-min and 5-min bars, fast 5/13/4, ROC 5 / 10 / 20, one stochastic 14/3) are all among the 18; no other span is tried.

## Changed or filled in against the brief
- 18 readings, the top of the "12-18" range: the two code-form 5-min readings (8, 9) are kept so the setups' own columns are tested as they are.
- The signal line restarts each session (the code's `macd_hist` form), not the textbook carried signal; one form only.
- Williams %R and CCI are not tested (reasons above). `emaDiff` is a reference row, because I9 owns it.
- The verdict keeps I1's t 3.73; the recomputed bars (3.01 Holm, 3.86 queue, 3.90 to 3.93 all configurations) are printed beside it.

## Not allowed
No tuning after a result, no span, threshold or zone picked from the tables, no per-setup Live filter or gate proposal from short samples (rule 26), no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
