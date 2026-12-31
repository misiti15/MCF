Educational only — not financial advice

# I8 pre-registration: ATR-scaled range and intraday volatility, incl. range expansion (Indicator Explorer, 2026-12-31)

**Question.** Does how much a stock is moving (bar range against its ATR, range expansion, the day's range so far, compression) help guess Hunch's next 3-minute bar,
does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows.
Protocol: `../INDICATORS.md`. Method: I1's (`../ind-vwap/`), with the standing checks the queue added in I2-I7. Written before any reading was compared with any outcome.

**Known before writing (not blind).**
- **Volatility has no side.** The label counts an unchanged close as "not up". A quiet stock ties more often, so an unsigned volatility reading can raise P(up) and P(down) together.
  That is skill at guessing ties, not direction. So: 12 of the 15 readings are **unsigned**, 3 are **signed** by the bar's own direction, and a **tie control** runs on every reading (T1, T2).
- **Volatility sorts names.** `atr_pct` and the daily ATR % are close to one number per stock; a table on them is mostly a per-ticker up-rate. Every reading is also scored over the ticker rate.
- **Hunch v2 already has volatility inputs.** As inputs: `atr_pct` (context half) and `rng_sig`, `sig_bp`, `dayrng_sig`, `rv10_sig` (micro half). As **scalers**: bar sigma divides `z0`-`z3`, `z10`, `zopen`, `cbv_z`, `vwap_z`, `tick_sig`, `m_last_z`;
  the 3-min ATR divides `ret1/3/5`, `vwap_atr`, `fo`, `orh`, `orl`, `pdh`, `pdl`, `own_m1`, `m1_resid`, `tick_atr`. Scalers stay in every version; only the inputs are removed.
- **`vol20` and `xs_rank_vol` are volume, not volatility** (`mcf/hunch/data.py`: bar volume / mean volume of the previous 20 bars; its cross-section rank). The brief listed them as v2 volatility inputs.
  They belong to I3 (relative volume). Here `vol20` is a control and the brief's removal list is one described version (NOVOL-B), not the verdict.
- **Back door:** `tick_sig` = tick / sigma and `tick_atr` = tick / ATR sit next to `tick_bp` and `log_price`, so a tree can rebuild sigma and ATR % from them. NOVOL therefore understates what v2 gets from the volatility level; NOVOL-T (described) closes the door.
- **In the code** (read, no outcome): `mcf/research/arena/indicators.py` "vol" family on 5-min frames: `atrPct`, `atr_d_pct`, `bar_range_atr`, `range_exp`, `day_range_atr`, `prev_range_atr`, `day_vs_prev_range`, `compress6_atr`, `rv12`.
  Word counts in strategy and generator files: `atr_d_pct` 29, `compress6_atr` 19, `bar_range_atr` 18, `range_exp` 12, `min_atr` 7. Nearly every setup uses ATR as a ruler for distances and stops; that is not "using volatility" (T3).
- I1 on these rows: WEAK; `ret1` alone +0.0624% (t 9.2); FULL over base +0.3136%; edges gone after the next bar's first minute; market-wide readings over-fit; extra columns cost skill even when scrambled (-0.0145%); the Live lean hung on 2026-11-25.
- **Reused holdout:** the test months were used by the Hunch studies and I1-I7; the setup holdouts Apr-Jun 2026 and 09-16..10-05 lie inside them, as in I1; no setup is chosen here. Live v2 guesses of 12-10..12-24: eighth use. Sessions 12-28..12-30: fourth Explorer use.
- Looked at while planning, no outcome attached: file layouts, setup rules, word counts, input definitions, and a build smoke test (3 sessions, 22 names: value ranges, a hand re-computation and a cut-off test of the readings).

## Data
- **2-year backtest bars** (1-min SIP, split-adjusted, Hunch's 200 names, 2025-03-03..2026-12-30; starts after the locked block, which is never read). First 24 sessions are warm-up.
  The pack runs from 2025-04-04 to 2026-12-30 (expected 437 sessions; the build prints the count).
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 that had a trade, with a next bar that had a trade. **Label M1:** next close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`): test months 2025-09..2026-12 (expected 335 sessions: I1's 332 + 12-28, 12-29, 12-30); fit on up to 240 sessions strictly before the month (102 for 2025-09, full from 2026-04).
- **December 2026 counts as a full month** (decided now): it holds 21 of its 22 sessions; only 12-31 is missing. So **16 full months**. The month bars are 75% and 60% of 16: **12 of 16** and **10 of 16**.
  If the pack ends before 12-30 for any reason, December is a part month again and I1's 12 of 15 and 9 of 15 apply.
- **Comparison with I1-I7 (same predictions, no refit):** every T1 pass and both T2 primaries are also printed on the rows to 12-24 only (I1's 332 sessions, 15 months). The December fold is fitted before 12-01 either way.
- **Gate before any T2 fit is read: FULL on the rows to 12-24 within +-0.0005 points of I1's +0.3136%.** If it fails: stop and look for a build bug. If the cause is refetched bars, this pack is used and every T2 sentence carries both FULL numbers.
- **Live** (paper): closed trades from 2026-10-06 to the last complete session, LR8 costs in (`mcf.costs` `with_cost_r`), run kind "paper", 1-min raw SIP bars. Live Graveyard always separate. **2-year screen:** see T3.
- Caveats: the 200 names were picked on late-2026 liquidity (survivorship); features are stored as float16; the daily ATR here is built from regular-session 3-min bars, not from the vendor's daily bars.
  Fixed readings: `code/build.py` as committed with this plan (`vol_feats`; list `vol` in `meta.json`).

## The 15 readings
At bar b's close, bars <= b only. range = high - low of the 3-min bar. **datr** = mean true range of the previous 14 sessions (at least 10; prior days only), as I1's `v_datr`.
**Expanded bar** = range at least 1.5 x the mean range of the six bars before it (one fixed cut, used everywhere).

| # | Reading | Side | What it is |
|---|---|---|---|
| 1 | `atr_pct` | unsigned | v2's own input: Wilder 14-bar ATR of 3-min bars, % of price (the code's `atrPct` on Hunch's bars) |
| 2 | `rv10_sig` | unsigned | v2's own input: realised volatility of the last 10 bars / the slow bar sigma (short against long) |
| 3 | `r_bar_atr` | unsigned | bar range / the 3-min ATR as of the bar before; 0..20 |
| 4 | `r_bar_datr` | unsigned | bar range / datr (the code's `bar_range_atr`) |
| 5 | `r_exp6` | unsigned | range expansion: bar range / mean range of the prior 6 bars of the day (the code's `range_exp`); 0..10 |
| 6 | `r_day_datr` | unsigned | the day's range so far / datr (`day_range_atr`) |
| 7 | `r_prev_datr` | unsigned | the prior day's range / datr (`prev_range_atr`, narrow-range-day compression); one number per stock per day |
| 8 | `r_comp6_datr` | unsigned | high-low of the last 6 bars / datr (`compress6_atr`) |
| 9 | `r_datr_pct` | unsigned | datr as % of price (`atr_d_pct`); one number per stock per day |
| 10 | `r_sq_day` | unsigned | squeeze: high-low of the last 6 bars / the day's range so far; 0..1 |
| 11 | `r_spy_exp6` | unsigned, market | SPY's `r_exp6` at the same bar |
| 12 | `r_xs_exp6` | unsigned, market | median `r_exp6` of the names with a traded bar b |
| 13 | `s_exp6` | **signed** | `r_exp6` x sign of the bar's close - open |
| 14 | `s_clv_exp` | **signed** | close location in the bar, ((c - l) - (h - c)) / (h - l), on expanded bars; 0 on the others |
| 15 | `s_expcat` (category) | **signed** | expansion up (+1: expanded and close > open), expansion down (-1), everything else (0) |

- Not 15 independent ideas; Holm and the queue bar treat them as 15, the strict side. 13 are new to v2 (3-15); 2 are v2's own.
- **Reference rows, counted, outside Holm, cannot make a WEAK:** `rng_sig`, `dayrng_sig`, `sig_bp` (v2's other three volatility inputs; close relatives of readings 3, 6 and 1).
- **Controls, not readings:** `ret1`; the per-ticker rate; `vol20` (is range expansion more than a volume surge?); `tick_atr` (tick size in ATRs, the mechanical driver of ties); `ctl_sgn` (sign of the bar's close - open, nothing volatility in it).
- Left out, said here: vol-of-vol (the squeeze took the place), `day_vs_prev_range` (a ratio of readings 6 and 7), `rv12` (5-min; `rv10_sig` and `sig_bp` cover it).
- Missing = its own cell in `Bin1`, the mean in the logistic parts. The category enters the logistic parts as its numeric code, as in I1.

## Statistics (all tests)
- Skill = 100 x (1 - loss / reference loss), for Brier (**primary**) and log-loss. 95% CI clustered by day (`ielib.skill`), always with the best day's share, the value without it and without the top 2 days.
- Every T1 and T2 number also carries the **day-and-ticker t** (`../ind-rs/code/rslib.py` `robust`). Where the two t disagree about a pass, the sentence says so and the lower one is quoted first.
- **T1 multiple testing:** two-sided p from the day-clustered t (days - 1 df), positive skill required. Holm across the 15 (first step |t| >= 2.96).
  **Queue bar t >= 3.73** (15 indicators x 15 readings, Bonferroni, as I1); next to it the bar for today's queue of 20 x 15, about t 3.8.
- Every fit is run once with the fixed settings. A bug fix means a re-run, recorded in AMENDMENTS.md with both numbers. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
- Model `ielib.Bin1`, fixed: 20 training-quantile bins, shrink weight k = 2000 rows toward the training base rate; `s_expcat` as a category. All training rows. Same folds as I1.
- Against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE (20 groups), calibration slope.
- **Controls (counted):** `ret1` alone, the per-ticker base rate (training up-rate by ticker, same k), `vol20` alone, `tick_atr` alone, `ctl_sgn` alone.
- **Standing checks, all 15:** (a) **over the last bar:** 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table; (b) **bounce:** the same model on the label
  "next bar's close > the close of its own first minute" (tie = no), against that label's base rate; (c) the scrambled placebo is in T2.
- **Tie control, all 15** (I3's): the same model fitted and scored on **changed closes only** (rows whose next close differs from this close), against that label's own base rate. A reading with no side should fall to about zero here.
- **Tie table, the 12 unsigned:** the same model on the label "next close unchanged", against the tie base rate. It shows how much of the reading is tie-guessing.
- **Over the ticker rate, all 15:** p = logit(ticker rate) + logit(Bin1) - logit(base), scored against the ticker rate.
- **"Expansion or just the bar's direction?"** joint tables: `s_exp6` and `s_expcat` over `ctl_sgn`; `s_clv_exp` over 20 bins of v2's `clv0`. **"Range or just volume?"** `r_exp6` and `r_bar_atr` over 20 bins of `vol20`.
- Holm over 15 is printed for the over-`ret1`, bounce, changed-closes and over-ticker tables too. None changes the verdict class, but **every sentence about a T1 pass carries those four numbers, the day-and-ticker t and the value without the top 2 days.**
- **Labels fixed now, in words only:** no reading passes Holm over 15 on changed closes -> the verdict line adds **"ties only"**. None passes over `ret1` -> **"(last bar only)"**. None passes over the ticker rate -> **"sorts names, not bars"**.
  **Scoreboard cell fixed now:** best of 15 alone, and the best of 15 on changed closes, side by side, each marked unsigned or signed.
- **Splits of the same predictions (described, no verdict):** the 5 time buckets; hindsight SPY day type (terciles of SPY open-to-close, cut on the test sessions only); the 3 name classes (`../ind-rs/results/name_class.csv`); unsigned against signed.
- Described: next-bar up / down / unchanged share by decile of `r_exp6`, `r_bar_atr`, `r_day_datr` (deciles cut on each fold's training rows) and by cell of `s_expcat`: 33 cells. A stand-out is "one of 33 cells".

## T2. On top of Hunch v2
Same v2-like model, settings, 1.0M training rows and seed 0 as I1 (micro half = mean of HistGradientBoosting 300 rounds, lr .04, 31 leaves, min leaf 5000, l2 1, no early stopping, seed 0, and `ielib.LR` l2 100 without ticker intercepts;
context half = `ielib.LR` l2 100 with ticker intercepts; logit mean of the halves). "v2-like", not v2.

| Version | Inputs |
|---|---|
| FULL | as v2 (gate above) |
| NOVOL | FULL minus `atr_pct`, `rng_sig`, `sig_bp`, `dayrng_sig`, `rv10_sig` as inputs. Every sigma- or ATR-scaled input stays as it is |
| NOVOL-T (described) | NOVOL minus `tick_sig`, `tick_atr` (the back door) |
| NOVOL-B (described) | the brief's list: FULL minus `atr_pct`, `rv10_sig`, `vol20`, `xs_rank_vol` (two of them are volume) |
| PLUS | FULL + the 13 new readings (3-15) in both halves |
| PLACEBO | PLUS with the 13 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no test session keeping its own; the 13 readings and 200 names stay together) |
| L-FULL | logistic parts only (micro LR and context LR, logit mean) |
| L-bar / L-day / L-market / L-signed | L-FULL + (`r_bar_atr`, `r_bar_datr`, `r_exp6`, `r_comp6_datr`, `r_sq_day`) / (`r_day_datr`, `r_prev_datr`, `r_datr_pct`) / (`r_spy_exp6`, `r_xs_exp6`) / (`s_exp6`, `s_clv_exp`, `s_expcat`) |

- **Primary: PLUS over FULL and FULL over NOVOL** (the verdict), **and PLUS over PLACEBO**, paired on the same test rows, 95% and 97.5% CI; each with the day-and-ticker t and the value without the best day and the top 2 days.
- **PLUS over PLACEBO is an over-fitting control in one direction only:** above 0 is never quoted as evidence of information; only its failure is ("not told apart from scrambled columns"). PLACEBO over FULL (what 13 useless columns cost) is described.
- The four L-groups are against L-FULL and only describe where a gain sits (L-signed against the three unsigned groups is the signed / unsigned answer). FULL over NOVOL-T and FULL over NOVOL-B are described.
- **Bounce versions:** FULL, NOVOL and PLUS refitted on the first-minute label; same paired skills.
- **Tie control** (I3's, no refit): the fitted FULL, NOVOL, PLUS scored on changed closes only, after one logit shift per version and month to that month's training up-rate among changed closes; same paired skills.
  **Label fixed now:** an incremental gain whose changed-closes skill is 0 or below is written "ties only" next to the verdict.
- **Forward check, scored once, no verdict weight** (`../ind-rs/code/t2_forward.py` adapted): logit(PLUS) - logit(FULL) of the December fold (fitted before 2026-12-01) added to the logit of the REAL live `p_v2`
  (`origin/mcf-data-hunch`, guesses, backfill rows out), against `p_v2` itself, on the live outcome. Two lines, counted as 2:
  (a) the 11 sessions 12-10..12-24 (eighth use), CI from t with 10 degrees of freedom; (b) the sessions 12-28..12-30 (fourth Explorer use): per-session values and their sign only, no interval.
  A session counts in (b) if its bars are complete and its guess file has a 15:51 bar; the list is written to `results/forward_sessions.txt` before scoring. If the live v2 model was refitted after 12-24, line (b) says so.
- If the machine cannot finish the tree fits in the time given: the logistic-only versions (L-FULL, L-NOVOL, L-PLUS) are reported, labelled so, and the verdict cannot be above WEAK.

## T3. In setups
- **Reading at entry**, on the rules' own scale (5-min bars, the code's definitions): the last 5-min bar that had ended by the signal time, built from 1-min bars of that day after 09:30.
  `range_exp` needs 6 earlier bars of the day (signals before 10:05 have none: counted). Daily ATR = the prior 14 daily true ranges from daily SIP bars (I1's `t3_live_daily.py`; GET, outside market hours);
  symbol-days whose prior close differs between raw and split-adjusted daily bars are dropped and counted. **Screen:** the frame's own columns (`range_exp`, `day_range_atr`, `atr_d_pct`...), which are what the rules see.
- **Primary: x1 = `range_exp` at entry (unsigned: was the entry bar an expansion bar?); x2 = side x `range_exp` x sign of that bar's close - open (signed: an expansion bar in the trade's direction).**
  **Described, all unsigned:** `day_range_atr`, `bar_range_atr`, `prev_range_atr`, `atr_d_pct`. Six readings; one signed, on purpose.
- **USES VOLATILITY** = an entry condition that is really evaluated for that setup tests the stock's own volatility or range size: `atrPct`, `atr_d_pct`, `bar_range_atr`, `range_exp`, `day_range_atr`, `prev_range_atr`, `day_vs_prev_range`, `compress6_atr`, `rv12`,
  a narrow-range / compression / wide-bar trigger, or a module or YAML floor or cap on ATR % (`min_atr`, `min_atr_pct`). Kinds, recorded per setup: `level` (ATR % floor or cap), `expansion` (bar range or range expansion), `compression`, `day_range`.
  **NOT** = everything else, including: **ATR used only as a ruler** (distances, stops, targets or sizes in ATRs), flagged `scaler_only`; volatility code the setup's own rule never runs; a volatility part inside a weighted score, flagged `vol_in_score`;
  setups that read only market volatility (`spy_prng`, `disp_prev`), flagged `market_vol`. The account-level cost filter and exits do not count. Rules that cannot be read: "unknown", left out.
  Decided by the rule that runs, as I1's `t3_live_rules.py`: the conditions the module evaluates (GEN: `CONDS`; ST family: `TRIGGER` + `FILTERS`; classes read by hand), **and** the module's `mask()` on real 5-min frames before and after those columns are shuffled.
  **The list goes to `results/t3_live_rules.csv` before any R is loaded** (start from I5's setup file; setups new since then are classed blind and added). Classed by today's rule, not the rule on the trade date (said with the result).
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 traded sessions = "too few to test", still printed and counted.
- **Test:** as I1 (R after costs on x, both centred within setup, setups with >= 20 trades, x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way).
  **Primary = 4 Live slopes** (x1, x2 times USES / NOT), **Holm over 4**, p from t with (days - 1) degrees of freedom. USES minus NOT is described.
- **For every result:** best day's share, without the best day and the top 2 days, the day t, without 2026-11-25, before / from ARENA 12-02, to 12-24 only, and the rule changes in the window (`../ind-rs/results/t3_live_rule_changes.csv`, refreshed, printed with every Live number).
  **For the 4 primary slopes:** the day-and-ticker t; **one trade per bet** (same stock, side, 5-min bar; the bet = mean R and mean x of its trades, centred within setup first); the same-bar same-side control (`../ind-rs/code/t3_live.py`).
- **Described subgroups (x1, x2):** USES `expansion` or `compression` only; NOT without the `scaler_only` setups.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades **and** the one-per-bet t is at least 2; otherwise "does not survive de-duplication". A setup that selects on volatility has a narrow range of x, so a flat slope there does not judge its rule.
  R is risk-scaled: a wider entry bar often means a wider stop and a larger cost in R, so an x1 slope can be a cost effect; cost R by third of x1 is printed next to it (same sample, not a configuration).
- **Live** and **Live Graveyard** separate, never pooled. **2-year screen** separate again (screen costs, not LR8): A14's method on the 200 Hunch names per `../ind-rs/code/RUNBOOK_T3.md` (scored months 2026-01, 02, 03, 08 and 09-01..15),
  labelled "2-year screen, 200 Hunch names". If the frames do not fit the disk or time budget, or it cannot be built: "not run", with the reason.

## T4. Stability
- **Months:** Brier skill per calendar month for the 15 readings, PLUS over FULL and FULL over NOVOL. "Share of months positive" uses the **16 full months** (December counts, see Data); the 15-month figure to November is printed next to it for I1-I7.
- **Horizon:** the 15 readings refitted on "close h bars later > this close" for h = 2 and 3 (h = 1 is T1), and on bar 2 alone and bar 3 alone, each against its own base rate; the h = 1 models scored at h = 2 and 3 for PLUS over FULL and FULL over NOVOL.

## Verdict rule (fixed; I1's with NOVOL in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOVOL; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 16**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**10 of 16**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed now: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it.

Printed next to the verdict, never raising or lowering the class: "ties only", "(last bar only)" and "sorts names, not bars" as fixed above, every control, split, described version, reference row, the day-and-ticker t, the 15-month figures and the forward check.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings x (alone, bounce, changed closes, over `ret1`, over ticker rate) = 75; + 12 tie tables; + 5 controls; + 5 joint tables (3 direction, 2 volume); + 3 reference rows x 4 (alone, bounce, changed closes, over `ret1`) = 12 | | 109 |
| T2 | 11 versions + 3 bounce + 3 tie + 2 forward | | 19 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) = 36; + 4 one-per-bet + 4 same-bar; + x1, x2 on 2 subgroups = 4 | | 48 |
| T4 | 15 readings x 4 = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **240** | **0** | **240** |

Splits of the same predictions (time, day type, name class, months, to 12-24), day / top-2 / 11-25 removals, before / after dates, other t-statistics and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted.
Skeptics' checks are counted on top and labelled. The queue stood at 298 (I1) with I2-I7 running. **0 configurations were scored for this file.**

## Changed or filled in against the brief
- **December counts as a full month** (21 of 22 sessions): 16 full months, bars 12 of 16 and 10 of 16. I1-I7 used 15 months to 12-24; the 15-month figures are printed next to ours.
- **`vol20` and `xs_rank_vol` are not treated as volatility** (they are volume, I3's). NOVOL removes v2's five real volatility inputs instead; the brief's list is NOVOL-B, described. `vol20` is a T1 control.
- v2's `rng_sig`, `dayrng_sig`, `sig_bp` are reference rows outside Holm, so the family stays at 15 and the queue bar stays I1's.
- The readings are rebuilt on Hunch's 3-min bars for T1, T2, T4; T3 uses the code's own 5-min definitions, because that is what the rules read.
- Taken from I2-I7 rather than I1: the over-`ret1` table, the changed-closes tie check, the over-ticker table for all 15, the whole-session PLACEBO, the day-and-ticker t, one trade per bet and the wording rule in T3.
- Added for this indicator: the tie table for the unsigned readings, the "ties only" label, the two joint-table families, NOVOL-T, the cost-by-third line in T3, the logistic-only fallback.
- `build.py` takes an optional `END` date; it is not used for the main pack. The smoke test before this commit ran on 22 of the 200 names (the download was still running) and read no outcome.

## Not allowed
No tuning after a result, no threshold, cut or band picked from the tables (the 1.5 expansion cut is fixed above), no per-setup Live filter or gate proposal from short samples (rule 26), no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
