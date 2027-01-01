Educational only — not financial advice

# I11 pre-registration: market context — Market Compass reading, SPY day type, QQQ up / down (Indicator Explorer, 2027-01-01)

**Question.** Does knowing the state of the market (the Compass reading, how SPY has moved since 09:50, whether QQQ is up or down) help guess Hunch's next 3-minute bar,
does it add anything to what Hunch v2 already reads, and does trading with or against it separate winners from losers in our setups?
**Report only.** This run measures next-bar guess quality. No order, setup, exit or Hunch change follows from it, and **no result here may be written up as a gate, a switch or a filter** (owner stop list, rule 26: day-type switches, gates on proven setups, live per-setup filters from short samples).
Protocol: `../INDICATORS.md`. **Method = I1's plan** (`../ind-vwap/PREREG.md`): same rows, label, folds, models, settings, statistics and verdict rule, so results compare. Written before any reading was compared with any outcome.

## Known before writing (not blind)
- **A market-wide reading is one number per bar for all 200 names.** Alone it can only move P(next bar up) for all names together; it cannot pick stocks. Telling names apart is I5 (stock vs SPY), I17 (breadth itself) and I19 (beta / peer residuals), not this run.
- **Hunch v2 already has market inputs** (read in `mcf/hunch/data.py`, `v2.py`): SPY and QQQ last-bar move and % from the open (`spy_ret1`, `spy_fo`, `qqq_ret1`, `qqq_fo`), SPY's bar before (`spy_r1_lag`), SPY's and QQQ's last minute (`spy_m1`, `qqq_m1`), and `sector_ret1`, `sector_fo`, which are SPY's own values for the 188 of 200 names without a sector map. All nine sit in the context half. It also has universe-wide inputs (`breadth_open`, `breadth_ret1`, `breadth3`, `ew_r1`, `ew_r3`, `ew_fo`, `ew_r1_lag`, `disp1`, `lev_imb1`, `lev_imb3`, `lev_dv_rel`, `xs_r0`, `xs_r1`) and the beta-scaled SPY move (`exp1`). So "incremental" has two parts: what v2 loses without its index inputs (FULL over NOMKT) and what 14 more readings add (PLUS over FULL).
- **Known by construction:** NOMKT cannot remove the market. The universe's average move stays in (I17's inputs), and the linear context half can rebuild beta x SPY's move from `ret1` and `resid1`. FULL over NOMKT therefore measures what SPY and QQQ *by name* add beyond those.
- **I1 on these rows** (`../ind-vwap/NOTES.md`): three market-wide VWAP readings scored below the base rate alone (-0.008% to -0.011%) and caused the loss in the skeptic's refit; 13 extra columns cost -0.0194%, and scrambled dummy columns cost -0.0145%. Over-fitting, not proof of harm. `ret1` alone scores +0.0624%; the v2-like FULL +0.3136%; edges were gone after the next bar's first minute.
- **GATE1** (`research/bdi/gate1/NOTES.md`, 112 looks, 0 pass): the Compass reads "staying" (SPY closes on its side of the open: 89% / 89% / 97% for a move of 0.30% or more), but "heading" is a coin flip on every clock. "With the tape" did not separate R: VALID -0.063 to -0.005 (wrong sign at every checkpoint 10:00-13:00); 74% of the Live winners' R came from entries not in a confirmed state.
- **HC1 / COMP15** (`research/bdi/hc1/NOTES.md`, 68 configurations, 0 pass): Hunch's pooled calls flip together with SPY / QQQ (a one-factor swing); its share of "up" calls has about 0 correlation with SPY's next 30 minutes. The W60 clock confirms 30 minutes sooner than the 30-minute one but is 8-13 points less accurate at first.
- **A15 day-type coverage** (`../2026-12-27-A-daytype-coverage/NOTES.md`): the kind of day explained 7.6% of the swing between Live sessions, less than random labels (15.3%), p 0.92. **upshort_1222** (`research/bdi/upshort_1222/NOTES.md`): Live arena shorts -0.471R on SPY-up days, -0.117R flat, +0.148R down (hindsight day type, 54 sessions). So a side x market slope in T3 is expected to be positive for the hindsight type; the open question is whether the point-in-time reading at entry shows it.
- **In the code** (rules read, no outcome): Live rules read the market only through `mcf/strategies/lab_context.py` (`spy_fo`, `qqq_fo`, `qqq_vwap`, `breadth`, `breadth_open`; daily `spy_prng`, `disp_prev`) and the `index_dip_bounce` class. No Live rule reads the Compass, GATE1 or a 09:50-anchored SPY move. I5's rule file (`../ind-rs/results/t3_live_rules.csv`, 313 setups, written before any R) lists 105 setups that read SPY / QQQ direction and 84 that read breadth only.
- **These bars are not a virgin holdout.** The test months were used by the Hunch studies and by I1-I10. The setup holdouts Apr-Jun 2026 and 09-16..10-05 2026 lie inside them (no setup is chosen here; the T3 screen leaves them out). The live v2 guesses of 12-10..12-24 were scored by I1 and later runs, 12-28..12-31 by I5.
- Looked at while planning, no outcome attached: file layouts, rule texts, setup and trade counts, dates, and the self-test of `code/build.py` (shapes, value ranges, the live Compass code on the same bars, a cut-off test).

## Data
- **2-year backtest bars:** 1-min SIP, split-adjusted, Hunch's 200 names, 2025-03-03..2026-12-31 (462 sessions, about 22 months; starts after the locked block, which is never read). First 24 sessions are warm-up: the pack holds 438 sessions, 2025-04-04..2026-12-31.
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 that had a trade, with a next bar that had a trade. **Label M1:** next close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`, unchanged): test months 2025-09..2026-12, **336 sessions** (I1's 332 plus 12-28..12-31); fit on up to 240 sessions strictly before the month. **December 2026 is now complete: 16 full months, no part month.**
- **Parity check before any other fit:** FULL scored on I1's 332 sessions is printed next to I1's +0.3136%. Outside +-0.0005 points: look for a build bug first; if the cause is refetched bars, every T2 sentence carries both numbers.
- **Live** (run kind "paper"): closed trades 2026-10-06..2026-12-31, LR8 costs (`mcf.costs`), Graveyard always separate. **2-year screen:** see T3.
- Caveats as I1: the 200 names were picked on late-2026 liquidity; features are stored as float16 (buckets and categories are cut before rounding).

## The 16 readings
Built by `code/build.py` as committed with this plan (the docstring repeats these definitions). **Every reading at bar b's close uses only 1-min bars that closed by then.**
Thirteen are market-wide; one (`mk_spy950_bs`) differs by name; two are Hunch's own inputs. The pack also saves the market-wide ones minute by minute (`mkt_minute.npz`) for T3.

**Legs.** C_X = index X's last 1-min close so far today (X = SPY, QQQ, IWM). **P950_X** = X's last 1-min close among the minutes 09:45..09:49 (the last one ends at 09:50:00; the same price as `daytype.py`'s reference). **r950_X = 100 x (C_X / P950_X - 1)**, in %. Owner's anchor (2026-11-14): groups (b) and (c) start from the 09:50 state, not the open or the prior close.

**(a) Market Compass.** Rebuilt from the definitions in `mcf/report/compass_live.py`, which measure from the open; that is the Compass the owner sees, so it is not re-anchored. Read at the **latest 15-min mark T (09:45 .. 15:45) with T at or before the bar's close**; a mark uses bars that start before T. The self-test runs the live function on the same bars and must match on every mark.
At a mark: fo_X = C_X / X's open - 1; vw = SPY's close / SPY's session VWAP - 1; bo = share of the 200 names with a bar so far that are above their open (0.5 at 09:45, the Compass convention). Votes: v_fo = sign(fo_SPY); v_vwap = sign(vw); v_breadth = +1 / -1 / 0 for bo above / below / at 0.5; v_agree = v_fo if QQQ and IWM have the same sign, else 0; persist = v_fo if it is not 0 and was the same at every mark of the last 60 minutes.

| Reading | What it is |
|---|---|
| `mk_w60v` (category) | W60 signed vote count: v_fo + v_vwap + v_breadth + v_agree + persist, -5 .. +5 |
| `mk_w60c` (category) | W60 level, the "confirmed flag x side": +2 UP-confirmed (votes >= 4 with persist, at least 2 marks), +1 leaning up (votes >= 2), 0 mixed, -1 leaning down, -2 DOWN-confirmed |
| `mk_c30` (category) | 30-min GATE1 compass level, -2 .. +2, at the latest checkpoint (10:00, 10:30, .. 15:30), held between checkpoints: the same four votes + "same side as the checkpoint before"; confirmed needs 4 votes and three checkpoints in a row (09:45 counts for persistence only). Missing before 10:00 |
| `mk_gate1` (category) | GATE1 state at that checkpoint: +1 UP (SPY >= +0.15% from the open, above VWAP, bo >= 0.5, QQQ or IWM above its open), -1 DOWN (mirror), 0 MIXED. Missing before 10:00 |
| `mk_chk` (category) | 30-min checkpoint state from 10:30: +1 UP (SPY >= +0.30% from the open at the latest checkpoint), -1 DOWN (<= -0.30%), 0 UNCONFIRMED. Missing before 10:30 |

**(b) SPY day type, made point-in-time.** The dashboard's day type is SPY from 09:50 to the close, known only after the close. Here it is the same measure so far.

| Reading | What it is |
|---|---|
| `mk_spy950` | r950_SPY: SPY's % change since the 09:50 reference |
| `mk_bkt` (category) | running bucket with the day type's own cuts: +1 if `mk_spy950` > +0.3, -1 if < -0.3, else 0 |
| `mk_rngpos` | SPY against its 09:30-09:50 range: (C_SPY - low) / (high - low) - 0.5, high / low = of SPY's 1-min bars 09:30..09:49. Above +0.5 = above that range, below -0.5 = below it; clipped at +-5 |
| `mk_bkt_held` | how long the running bucket has held: `mk_bkt` x the number of minutes in a row (counted from 09:50, ending now) in the same bucket. Up > 0, down < 0, flat = 0 |
| `spy_fo` | Hunch's own input: SPY % from the open. The from-the-open form, scored next to the 09:50 form |

**(c) QQQ up / down.**

| Reading | What it is |
|---|---|
| `mk_qqq950` | r950_QQQ |
| `mk_qqq_sign` (category) | sign of `mk_qqq950`: +1 / -1 / 0 |
| `qqq_ret1` | Hunch's own input: QQQ's last 3-min bar, in % |
| `mk_qmS950` | `mk_qqq950` - `mk_spy950`: QQQ ahead of or behind SPY since 09:50 |
| `mk_agree950` (category) | +1 if SPY, QQQ and IWM are all above their own 09:50 reference, -1 if all below, else 0 |

**(x) The one per-name form, fixed now.** `mk_spy950_bs` = sign(`beta_spy`) x `mk_spy950`, `beta_spy` = v2's own input (3-min returns of the previous 20 sessions). It flips the market's move for names that move against SPY (inverse ETFs such as SOXS, SQQQ, PSQ, RWM, UVXY, and anything else with a negative beta). Only the sign is used: the size of beta is I19's.
No other interaction is scored. How inverse names behave under the 13 market-wide readings is shown as a split of the same predictions (beta sign; I5's name classes in `../ind-rs/results/name_class.csv`), not as new fits.

- Not 16 independent ideas; Holm and the queue bar treat them as 16, the strict side. Missing = its own cell in `Bin1`, the mean in the logistic parts. Categories enter the T2 models as ordered numbers.
- **Timing caveat:** a mark counts as known at T. The live card computes it from T + 1 minute, so on the bar closing exactly on a mark the pack is up to one bar ahead of the card (lag check in T1).

## Statistics (all tests)
- As I1: skill = 100 x (1 - loss / reference loss), Brier (**primary**) and log-loss; 95% CI clustered by day (`ielib.skill`), with the best day's share and the value without it and without the top 2 days.
- **Day-cluster caveat for this indicator, fixed now.** About 8 million test rows hold at most 336 x 121 = 40,656 different values of a market-wide reading, at most 8,400 Compass marks and 4,032 checkpoints. The independent unit is the day at best. **Day-clustered CIs are mandatory for every number**; a second standard error clustered by bar (date x bar) is printed next to each, and the verdict uses the day-clustered one. `Bin1`'s shrinkage (k = 2000 rows) counts rows, which is about 10 bars here, so it protects far less than in I1: that is what the placebo rows are for.
- **T1 multiple testing:** two-sided p from the day-clustered t (335 df), positive skill required. Holm across the 16 (first step |t| >= 2.98). **Queue bar: t >= 3.73**, the same as I1; next to it the bar for today's queue of 20 indicators x 16 readings (t 3.82).
- Every fit runs once with the settings below. A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
As I1: `ielib.Bin1`, 20 training-quantile bins, k = 2000, the 8 categories as categories, all training rows; against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE, calibration slope. Splits (no verdict): the 5 time buckets; hindsight SPY day type (open-to-close terciles cut on the 336 test sessions, and the 09:50-to-close bucket at +-0.3%); beta sign; name class.
- **Controls (counted, 3):** `ret1` alone; the per-ticker base rate; the **bar-of-day rate** (training up-rate by bar, 121 cells, same k).
- **For all 16 (counted):**
  1. **First-minute (bounce) label:** refit on "next bar's close > the close of its own first minute".
  2. **Over `ret1`:** 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table.
  3. **Over time of day:** p = logit(bar-of-day rate) + logit(Bin1) - logit(base), against the bar-of-day rate. Several readings are missing early or grow through the day, so a reading can look skilful only because the up-rate differs by time.
  4. **Tie check:** refit and scored on rows whose next close changed. A flat market has more ties, and a tie counts as "no".
  5. **Placebo:** the same reading taken from another session at the same bar and name (whole-session swap, one per fold, seed 0, training within training, test within the test month, no session keeps its own; I2's method, `../ind-rs/code/t2.py`). It keeps the reading's shape through the day and its one-value-per-bar structure, and breaks only the link to that day. Described: it shows how much "skill" such a column earns by chance.
- **Lag check, the 5 Compass readings (counted, 5):** the reading of one bar earlier.
- **Second baseline, only for readings that pass Holm (up to 16):** p = logit(ticker rate) + logit(Bin1) - logit(base), against the ticker rate.
- Holm over 16 is printed for checks 1-4. None changes the verdict, but **every sentence about a T1 pass carries those four numbers, the placebo's skill, and the value without the top 2 days.**
- **Label fixed now:** if no reading passes Holm in the over-`ret1` table, a WEAK is written "WEAK (last bar only)"; if none passes in the over-time-of-day table, "WEAK (time of day only)". Scoreboard cell: best of 16 alone and best of 16 over `ret1`, side by side.

## T2. On top of Hunch v2
Same v2-like model, settings, 1.0M training rows and seed 0 as I1 (micro half = mean of HistGradientBoosting and `ielib.LR`; context half = `ielib.LR` with ticker intercepts; logit mean).

| Version | Inputs |
|---|---|
| FULL | as v2 |
| **NOMKT** | FULL minus v2's nine index inputs: `spy_ret1`, `spy_fo`, `qqq_ret1`, `qqq_fo`, `sector_ret1`, `sector_fo`, `spy_r1_lag`, `spy_m1`, `qqq_m1` (all context half). The two `sector_*` go because they are SPY's values for 188 names; for the 12 mapped names (SMH / IBIT) this also removes a sector input (I13) |
| NOMKT-WIDE | NOMKT minus the universe-wide inputs too: `breadth_open`, `breadth_ret1`, `ew_r1`, `ew_r3`, `ew_fo`, `ew_r1_lag`, `disp1`, `breadth3`, `lev_imb1`, `lev_imb3`, `lev_dv_rel`, `exp1` (context), `xs_r0`, `xs_r1` (micro): 23 inputs. An upper limit that overlaps I17 and I19; described |
| **PLUS** | FULL + the 14 `mk_*` readings in both halves |
| PLACEBO | PLUS with the 14 scrambled by whole sessions (as in T1): the same number of added columns with the same one-value-per-bar structure |
| L-FULL | logistic parts only |
| L-compass / L-daytype / L-qqq / L-beta | L-FULL + group (a) 5 / group (b) `mk_spy950`, `mk_bkt`, `mk_rngpos`, `mk_bkt_held` / group (c) `mk_qqq950`, `mk_qqq_sign`, `mk_qmS950`, `mk_agree950` / `mk_spy950_bs` |

- **Primary: paired skill of PLUS over FULL and of FULL over NOMKT** on the same test rows, 95% CI (verdict) and 97.5% CI printed. The L-groups only describe where a gain sits.
- Printed before any fit (input against input): the linear R-squared of each removed input on the inputs kept, for NOMKT and NOMKT-WIDE.
- **Over-fitting or real harm? Fixed now, from PLUS over PLACEBO (paired) and PLACEBO over FULL:**
  - PLUS over FULL below 0 and PLUS over PLACEBO not below 0 (CI includes 0) = "costs skill the way scrambled columns do: over-fitting, no evidence the readings mislead".
  - PLUS over FULL below 0 and PLUS over PLACEBO with its CI below 0 = "worse than scrambled columns: real harm".
  - PLUS over FULL with its CI above 0 but PLUS over PLACEBO not above 0 = the verdict line carries "not told apart from scrambled columns".
  - PLUS over PLACEBO above 0 is never quoted alone as evidence of information.
- **Bounce check:** FULL, NOMKT and PLUS refitted on the first-minute label; the same paired skills. Ties: the two primaries on rows whose next close changed (a split, no refit).
- **Forward check, scored once, no verdict weight:** logit(PLUS) - logit(FULL) from the December fold (fitted on data before 12-01) added to the logit of the REAL live `p_v2`, against `p_v2` itself. Source: `origin/mcf-data-hunch`, guesses 2026-12-10..12-31 (15 sessions), backfill rows out. Its standard error is printed first. Shown for 12-10..12-24 and 12-28..12-31 (splits). These sessions were scored by earlier Explorer runs for other indicators, so it can agree or contradict, not prove.

## T3. In setups
- **Reading at entry:** the market reading at the last 1-min bar complete at the signal time, taken from the pack's `mkt_minute.npz` (same code as T1; Compass = the latest mark closed by then). **Side-signed: x = side x reading** (higher = the market was moving the trade's way). **Primary: x1 = side x `mk_spy950`, x2 = side x `mk_w60v`.** Described: side x `mk_qqq950`, `mk_qmS950`, `mk_bkt_held`, `mk_c30`. Signals before 09:50 have no x1: dropped there and counted.
- **USES market context** = an entry condition that is really evaluated for that setup reads an index's direction or state today: `spy_fo`, `qqq_fo`, `qqq_vwap`, the index-dip trigger of `index_dip_bounce`, or a Compass / GATE state if any rule has one. Decided by the rule that runs, not a word search. **NOT** = everything else that can be read, including: breadth only (`breadth`, `breadth_open`: I17; listed as BREADTH_ONLY, described subgroup), pre-open regime only (`spy_prng`, `disp_prev`), stock-minus-index differences with no index condition of their own (I5), and exits (`spy_exit_pct`). Unreadable = "unknown", left out.
  Start from I5's rule file, re-read for setups it lacks. **`results/t3_live_rules.csv` is written and committed before any R is loaded.**
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades or fewer than 20 traded sessions = "too few to test", still counted.
- **Test (as I1):** R after costs on x, both centred within setup (setups with >= 20 trades), x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way. **Primary = 4 Live slopes (x1, x2 times USES / NOT), Holm over 4**, p from t with (days - 1) df.
- **x is the same for every same-side trade in a minute**, so trades are not independent observations of it, and I1's same-bar-same-side control cannot be run (x has no spread inside such a cell). In its place, for the 4 primary slopes (counted): **one trade per bet** (same stock, side, 5-min bar); **one observation per date x 5-min bar x side** (mean centred R and x); **effective side** (side flipped for inverse products, list saved to `results/t3_levinv_symbols.csv` before R is loaded); **without leveraged / inverse symbols**.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades and the one-per-bar t is at least 2. A USES setup already fixes the market's side, so its x has a narrow range and a flat slope there does not judge its rule. A positive slope is a description of with-the-tape against against-the-tape trades. It is not a gate proposal (GATE1 already tested those: 0 of 112).
- **For every Live figure:** best day's share, without the best day and the top 2 days, day t, without 2026-11-25, **before / after ARENA 12-02** (described: size 0.125%, -2R per-setup stop, cost filter and SHOCK-V all start that day, so the split cannot credit one of them), and **the full rule-change list for 2026-10-06..12-31 rebuilt from `research/ledger.jsonl`** (`results/t3_live_rule_changes.csv`; 12-24 was a half day).
- **Live** and **Live Graveyard** are separate tables, never pooled. **2-year screen** separate again, never pooled: I1's recipe (A14's method, every Live lab setup with its own module, first qualifying bar per stock-day, own exits, screen costs, months 2026-01..03, 2026-08, 2026-09-01..15); if the frames do not fit the disk or time budget, the same months on the 200 Hunch names, labelled so; if that fails, "not run" with the reason.

## T4. Stability
- **Months:** Brier skill per calendar month for the 16 readings, PLUS over FULL and FULL over NOMKT. **All 16 months are full and all count.**
- **Horizon:** the 16 readings refitted on "close h bars later > this close" for h = 2 and 3, and on bar 2 alone and bar 3 alone, each against its own base rate; the h = 1 models of PLUS over FULL and FULL over NOMKT scored at h = 2 and 3.

## Verdict rule (fixed; I1's, with NOMKT in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOMKT; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 16**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**10 of 16**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed as I1: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it. Labels, qualifiers, controls, placebo rows, splits and the forward check are printed next to it and never raise or lower it.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 16 readings + 3 controls + 16 x 5 checks (bounce, over `ret1`, over time of day, tie, placebo) + 5 lagged Compass = 104 | up to 16 ticker second baselines | 104 to 120 |
| T2 | 10 versions + 3 bounce + 1 forward | | 14 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) = 36; + 4 x 4 checks of the primary slopes = 16; + x1, x2 on BREADTH_ONLY (Live) = 2 | | 54 |
| T4 | 16 readings x 4 = 64; + 2 comparisons x 2 horizons = 4 | | 68 |
| **Total** | **240** | **16** | **240 to 256** |

Splits of the same predictions (time, day type, beta sign, name class, months, sub-windows), day removals, before / after dates, the second standard error and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted. Skeptics' checks are counted on top and labelled.

## Changed or filled in against the brief
- **16 full months** (December 2026 complete): the 75% and 60% bars are **12 of 16** and **10 of 16** (60% of 16 is 9.6, rounded up). I1 had 15 full months (12 and 9).
- 336 test sessions, not I1's 332; FULL is printed on I1's 332 as a parity check. The queue bar stays t >= 3.73 although this run has 16 readings, not 15.
- The Compass is rebuilt as it runs (from the open); only groups (b) and (c) use the 09:50 reference. "QQQ last-bar move" is v2's own `qqq_ret1`; `spy_fo` is added as the from-the-open comparison.
- NOMKT has 9 inputs, not 7: `sector_ret1` and `sector_fo` are SPY's values for 188 of the 200 names.
- `mk_bkt_held` is 0 in the flat bucket. The per-name form is the beta sign only, and only for `mk_spy950`.
- Added from the start: the three checks I1 asked for (last-bar control, first-minute label, scrambled columns), plus over time of day, the tie check, the placebo per reading, the Compass lag check, the bar-clustered standard error, and the T3 replacements for the same-bar control.
- The pack drops I1's VWAP variants and `raw_vwap`, and adds `mkt_minute.npz`; `ielib.py` is I1's file, unchanged.

## Not allowed
As I1: no tuning after a result, no threshold, bucket or band picked from the tables, no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
And (rule 26): **no day-type switch, no market gate, no Compass filter and no per-setup Live filter proposal, for any setup or group, whatever T3 shows; nothing built on the BREADTH_ONLY subgroup.** The hindsight day type is a report split and never an input. PROPOSALS goes only to the Hunch synthesis.
