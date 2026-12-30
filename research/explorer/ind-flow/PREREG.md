Educational only — not financial advice

# I6 pre-registration: order-flow proxies used by setups (flowsell / flowbuy, heat) (Indicator Explorer, 2026-12-30)

**Question.** Do our order-flow proxies (net buying or selling guessed from bars, and MarcoFlow heat) help guess Hunch's next 3-minute bar, do they add anything to what Hunch v2 already reads,
and do they separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.

**Method = I1's plan, unchanged:** `../ind-vwap/PREREG.md` (rows, label M1, folds, statistics, T1-T4 models and settings, verdict rule, "not allowed" list), with its code copied and given
new reading lists, plus the checks I2-I5 planned from the start (`../ind-rsi/`, `../ind-rvol/`, `../ind-or/`, `../ind-rs/PREREG.md`). Where they disagree, this file wins.
Written before any flow or heat reading was compared with any outcome. No scoring before this file is pushed.

## Known before writing (not blind)
- **None of this is real order flow.** We have no bid / ask or trade-side data. Every reading guesses the side from bars: a bar that closes above its open counts all its volume as buying.
- **What the code has** (read, no outcome):
  - `buyPressure` (`mcf/research/heat.py`): signed-volume share of the last 19 five-min bars, sign = close against open. **"flowsell" = `buyPressure` below a negative cut, "flowbuy" / "flowalign" = above a positive cut or on the heat's side**
    (cuts -0.25 in the MF- rules, -0.15 in RW5; `research/primitives/marcoflow/`, `research/bdi/rework1008/modules/`). The rolling window runs across the session break, in the lab and Live alike.
  - `flow3`, `flow9prev` (`mcf/research/setup_lab.py`): the same share over the last 3 five-min bars, and over the 9 before those. `flow_shift` = `flow3` - `flow9prev`; `obv6` = 6-bar sum of sign(return) x volume ratio (`mcf/research/arena/indicators.py`).
    The Setup Generator can pick `buyPressure`, `flow3` and `flow_shift`; `obv6` is research only.
  - **MarcoFlow heat** = volume + RSI + momentum + price position + trend + MACD + VWAP scores and a bonus. **It has no signed-flow part:** its volume part (`volumeHeat`) has no side.
    It is in this row because the queue names it and the flowsell rules pair it with `buyPressure`. `volumeHeat` overlaps I3.
  - **Hunch v2 already has five flow inputs:** `flow5`, `clvflow5`, `cbv_bp`, `cbv_z` (micro half) and `pressure` (context half; close location x relative volume).
    So "incremental" is two questions, as in I1: what v2 loses without them (FULL over NO-FLOW) and what 13 more readings add (PLUS over FULL).
- **Known by construction:** the side of a bar is the sign of its body, and v2 keeps `body`, `clv0`, `clv1`, the last returns and `m_last_clv`. So NO-FLOW removes less than five inputs' worth.
  The linear R-squared of each of the five on the inputs kept is printed before any fit (input against input).
- **Counted while planning, no outcome:** of the setup modules in `config/*.yaml`, 71 name a signed-flow column (26 of them with heat: the MF- / RW- flowsell family; 12 `flow3`; 9 `flow_shift`; 10 ST- modules name two), 4 are re-weighted heat scores.
  A name in the code is not use (I1: the ST family carries code its rule never runs); the list that counts is made as in T3.
- **I1 on these same rows:** WEAK; `ret1` alone +0.0624% (t 9.2), FULL over base +0.3136%, edges gone after the next bar's first minute, market-wide readings over-fit, extra columns cost skill even when scrambled (-0.0145%), Live lean hung on 2026-11-25.
- **Traps, checked for every reading:**
  1. **Bounce.** A bar that closes at its high probably closed on the ask; the next close is then more often lower. Signed flow and close location read exactly that.
  2. **The last bar.** The newest and usually largest term of every short flow reading is the last bar's direction. **One of them will almost surely pass T1**; what counts is what is left over `ret1`.
  3. **"Flow, or just price?"** Signed volume is the price move's sign times volume. Each reading is scored on top of the plain price move over the same bars.
  4. **Ties.** Volume changes how often the close is unchanged (I3). `f_volheat` and `f_obv6` carry volume level.
  5. **Stale 5-min values.** A 5-min reading is 0 to 4 minutes old at a 3-min close and fresh only every fifth bar.
  6. **Session break.** `f_bp5m` holds bars of the previous session until 11:05, `f_bp19` until 10:27.
  7. **Market-wide readings** (`f_spy`, `f_breadth`): one number per bar; I1 found that kind to over-fit.
  8. **ETFs:** 45 of the 200 names, 11 leveraged or inverse; an inverse fund's "buying" is the market's selling.
- **Reused holdout:** the test months were used by the Hunch studies and I1-I5; the setup holdouts Apr-Jun 2026 and 09-16..10-05 lie inside them, as in I1. Live v2 guesses of 12-10..12-24: sixth use.
- Looked at while planning, no outcome attached: file layouts, setup rules, the module count above, and `code/build.py` run for mechanics on 6 names x 3 sessions (shapes, missing shares, value ranges,
  `flow5` rebuilt = v2's `flow5`, and no change in any reading of bars up to 11:00 when all later 1-min bars are cut off).

## Data (differences only)
- **Main pack: `code/build.py` with `END=2026-12-24`**: T1, T2, T4 on I1's 332 test sessions (2025-09..2026-12-24, 15 full months + part of December). The Hunch inputs and raw columns are built exactly as in I1.
- **Gate before any fit: FULL within +-0.0005 points of I1's +0.3136%.** If it fails: stop and look for a build bug. If the cause is refetched bars, this pack is used and every T2 sentence carries both FULL numbers.
- Name classes: `../ind-rs/results/name_class.csv` (155 single stocks, 34 plain ETFs, 11 leveraged or inverse).
- Live, Live Graveyard and the 2-year screen: as I1 / I5, see T3.

## The 15 readings
At bar b's close, bars <= b only; definitions are `code/build.py` as committed with this plan. **Signed volume** of a bar = its volume with the sign of (close - open); **share** = signed volume / volume over the window, -1..+1.
**5-min readings** come from the setups' own functions (`heat_frame`, `extra_features`) on true 5-min bars and are read from the last 5-min bar that ended at or before bar b's close, same session.

| Reading | What it is |
|---|---|
| `flow5` | **in v2:** share over the last 5 three-min bars of the session (15 min). The 3-min counterpart of the setups' `flow3` |
| `clvflow5` | **in v2:** the same with each bar's close location (-1 at the low .. +1 at the high) in place of the sign |
| `f_bp5m` | **headline, the setups' `buyPressure` (flowsell / flowbuy):** share over the last 19 five-min bars (95 min), across the session break as Live |
| `f_bp19` | the same rule mapped onto 3-min bars by bar count: 19 three-min bars (57 min), across the session break |
| `f_flow3_5m` | the setups' `flow3`: share over the last 3 five-min bars |
| `f_shift5m` | the setups' `flow_shift`: `flow3` minus the share over the 9 five-min bars before (flow turning) |
| `f_obv6` | the arena's `obv6` mapped onto 3-min bars: 6-bar sum of sign(close - previous close) x volume / 20-bar mean volume |
| `f_heat` | MarcoFlow heat on 5-min bars, -100..+100 |
| `f_volheat` | heat's volume part on 5-min bars (no side; overlaps I3) |
| `f_tick3` | tick rule inside bar b: each 1-min bar signed by its close against the previous 1-min close (unchanged = the last sign); share over the bar's 3 minutes |
| `f_tick15` | the same over the last 5 three-min bars (15 one-min bars) |
| `f_turn` (category) | flow turned: `flow5` above 0 now and at or below 0 three bars ago (+1); below 0 now and at or above 0 three bars ago (-1); else 0 |
| `f_div` (category) | flow against price over 15 min: price lower than 5 bars ago while `flow5` > 0 (+1); price higher while `flow5` < 0 (-1, "selling into strength"); else 0 |
| `f_spy` | SPY's `flow5` at the same bar (market-wide) |
| `f_breadth` | share of the names with a traded bar whose `flow5` is above 0 (market-wide) |

- Not 15 independent ideas; Holm and the queue bar treat them as 15, the strict side. 13 are new to v2 (`f_*`); 2 are v2's own.
- A window without volume: `flow5` = 0 (v2's rule), the `f_*` shares are missing. Missing = its own cell in `Bin1`, the mean in the logistic parts.
- **Reference rows, counted, outside Holm, cannot make a WEAK:** `cbv_z`, `cbv_bp`, `pressure` (v2's other three flow inputs).
- **Controls, not readings:** the price move over the same bars with no volume in it: `ctl_oc1` (bar b's close against its open), `ctl_oc5` (5 three-min bars), `ctl_oc19` (19 three-min bars), `ctl_oc5m19` (19 five-min bars), `ctl_spy_oc5` (SPY's); and `vol20` (v2's unsigned relative volume) next to `f_volheat`.

## Statistics
As I1: skill = 100 x (1 - loss / reference loss), Brier primary, log-loss beside it; 95% CI clustered by day (`ielib.skill`), best day's share and the value without it. Holm across the 15 (two-sided p from the day-clustered t, 331 df, positive skill required).
**Queue bar t >= 3.73** (15 indicators x 15 readings, Bonferroni); next to it the bar for today's queue of 20 x 15, about t 3.8. Every fit is run once with the fixed settings. A bug fix means a re-run, recorded in AMENDMENTS.md with both numbers. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
`ielib.Bin1`, 20 training-quantile bins, k = 2000, all training rows; `f_turn`, `f_div` as categories. Against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE, calibration slope. For all 15:
- **Controls (counted):** `ret1` alone (the last-bar control), the per-ticker base rate, the five `ctl_*` and `vol20` alone.
- **Bounce check:** the same model on the first-minute label (next bar's close > the close of its own first minute; tie = no), against that label's training base rate.
- **Over `ret1`:** 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table. **Tie check:** rows with a changed next close only, against that label's own base rate.
- **"Flow, or just price?"** the same joint table over 20 bins of the price move over the reading's own bars, against that price-only table: `flow5`, `clvflow5`, `f_flow3_5m`, `f_shift5m`, `f_obv6`, `f_tick15`, `f_turn`, `f_div` over `ctl_oc5`;
  `f_tick3` over `ctl_oc1`; `f_bp19` over `ctl_oc19`; `f_bp5m`, `f_heat` over `ctl_oc5m19`; `f_spy`, `f_breadth` over `ctl_spy_oc5` (14 tables; `f_volheat` has no side and gets the tie check and `vol20` instead).
- **Second baseline, only for readings that pass Holm:** p = logit(ticker rate) + logit(Bin1) - logit(base), against the ticker rate.
- Holm over 15 is printed for the bounce, `ret1`, tie and price tables too. None changes the verdict, but **every sentence about a T1 pass carries those four numbers, the day-and-ticker t** (`../ind-vwap/code/skeptic_t1_score.py`) **and the value without the top 2 days.**
- **Label fixed now:** if no reading passes Holm over 15 in the over-`ret1` table, a WEAK is written **"WEAK (last bar only)"**. **Scoreboard cell fixed now:** best of 15 alone and best of 15 over `ret1`, side by side.
- **Splits of the same predictions, no new fit:** the 5 time buckets; hindsight SPY day type (terciles cut on the 332 test sessions); the 3 name classes; for the 5-min readings "fresh" (the 5-min bar ended with bar b) against 1-4 minutes old.
- Described: next-bar up / down / unchanged share by `f_turn` and `f_div` cell and by decile of `f_bp5m` and `f_heat`, full and first-minute label (26 cells; more by time bucket). A stand-out is reported as "one of N cells".

## T2. On top of Hunch v2
Same v2-like model, settings, 1.0M training rows and seed 0 as I1 (micro half = mean of HistGradientBoosting 300 rounds, lr .04, 31 leaves, min leaf 5000, l2 1, seed 0, and `ielib.LR` l2 100 without ticker intercepts; context half = `ielib.LR` l2 100 with ticker intercepts; logit mean).

| Version | Inputs |
|---|---|
| FULL | as v2 (gate above) |
| NO-FLOW | FULL minus `flow5`, `clvflow5`, `cbv_bp`, `cbv_z` (micro) and `pressure` (context) |
| NO-FLOW-WIDE | NO-FLOW minus `body`, `clv0`, `clv1`, `m_last_clv`, `at_hi`, `at_lo` (so the bar's side cannot be rebuilt). Also removes bar-shape information (I12): an upper limit, described |
| PLUS | FULL + the 13 `f_*` readings in both halves |
| PLUS-OWN | FULL + the 11 own-stock `f_*` (without `f_spy`, `f_breadth`). Described |
| PLACEBO | PLUS with the 13 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no test session keeping its own) |
| L-FULL | logistic parts only |
| L-setup / L-heat / L-tick / L-market | L-FULL + (`f_bp5m`, `f_bp19`, `f_flow3_5m`, `f_shift5m`, `f_obv6`) / (`f_heat`, `f_volheat`) / (`f_tick3`, `f_tick15`, `f_turn`, `f_div`) / (`f_spy`, `f_breadth`) |

- **Primary: PLUS over FULL and FULL over NO-FLOW** (the verdict), **and PLUS over PLACEBO**, paired on the same test rows, 95% and 97.5% CI; each with the day-and-ticker t and the value without the top 2 days.
- **PLUS over PLACEBO is an over-fitting control in one direction only:** above 0 is never quoted as evidence of information; only its failure is ("not told apart from scrambled columns").
- **Described:** PLACEBO over FULL; FULL over NO-FLOW-WIDE; PLUS-OWN over FULL; the four L-groups against L-FULL (where a gain sits). The two primaries are also printed by name class (split).
- **Bounce versions:** FULL, NO-FLOW, PLUS refitted on the first-minute label, same paired skills. **Tie check** (I3's, no refit): the fitted FULL, NO-FLOW, PLUS scored on changed closes only, after one logit shift per version and month to that month's training up-rate among changed closes.
- **Forward check, scored once, no verdict weight** (`../ind-rs/code/t2_forward.py` adapted): logit(PLUS) - logit(FULL) of the December fold added to the logit of the REAL live `p_v2` (`origin/mcf-data-hunch`, backfill rows out), against `p_v2`. Two lines, counted as 2:
  (a) the 11 sessions 12-10..12-24 (sixth use), CI from t with 10 degrees of freedom; (b) the sessions after 12-24: **per-session values and their sign only**, no interval.
  A session counts in (b) if its bars are complete and its guess file has a 15:51 bar; the list is written to `results/forward_sessions.txt` before scoring. If the live v2 model was refitted after 12-24, line (b) says so.

## T3. In setups
- **Reading at entry:** the setup's own 5-min frame (`heat_frame` + `extra_features` on raw SIP 1-min bars with the prior sessions Live carries), at the last 5-min bar complete at the signal time; the 1-min readings from minutes that had ended by the signal time.
- **Primary, side-signed** (higher = flow or heat was already going the trade's way): **x1 = side x `buyPressure`; x2 = side x `heat`.** **Described:** side x `flow3`, side x `flow_shift`, side x `f_tick15`.
- **USES FLOW** = an entry condition that is really evaluated for that setup reads the stock's own signed-volume column (`buyPressure`, `flow3`, `flow9prev`, `flow_shift`, `obv6`).
  Decided by the rule that runs, as I1's `t3_live_rules.py`: the conditions the module evaluates (GEN: `CONDS`; ST family: `TRIGGER` + `FILTERS`; classes read by hand), **and** the module's `mask()` on real 5-min frames before and after those columns are shuffled (mask changes = it reads them).
  A word search is not enough. Exits do not count. **Heat alone is NOT flow** (no signed part): setups that read `heat`, `volumeHeat` or a heat formula but no signed-volume column are filed NOT, flagged `heat_only`.
  Rules that cannot be read: "unknown", left out. **The list is written to `results/t3_live_rules.csv` before any R is loaded.**
- **Described subgroups** (flags in the same file): the flowsell / flowbuy family (rule reads `buyPressure` together with `heat`); the other flow users; heat readers (`heat_only` + the flowsell family) for x2; NOT from 12-02 on.
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 traded sessions = "too few to test", still counted.
- **Test:** as I1 (R after costs on x, both centred within setup, setups with >= 20 trades, x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way).
  **Primary = 4 Live slopes** (x1, x2 times USES / NOT), **Holm over 4**, p from t with (days - 1) degrees of freedom.
- **For every result:** best day's share, without the best day and without the top 2 days, the day t, without 2026-11-25, before / after ARENA 12-02, to 12-24 only, and the rule changes in the window (`../ind-rs/results/t3_live_rule_changes.csv`, refreshed).
  **For the 4 primary slopes:** the day-and-ticker t; **one trade per bet** (same stock, side, 5-min bar; the bet = mean R and mean x of its trades, centred within setup first); and the **same-bar same-side control** (x and R centred within the same side and 5-min bar of the day).
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades **and** the one-per-bet t is at least 2; otherwise "does not survive de-duplication". A USES setup already cuts on the reading (a flowsell short has `buyPressure` below its cut by rule), so its range of x is narrow and a flat slope there does not judge its rule.
- **Live** (run kind "paper", 2026-10-06 to the last complete session, LR8 costs via `mcf.costs`) and **Live Graveyard** are separate tables, never pooled. **2-year screen** (screen costs) separate again: the 200 Hunch names, I1's recipe and months (2026-01..03, 2026-08, 2026-09-01..15), labelled "200 names"; if it cannot be built: "not run", with the reason.

## T4. Stability
- **Months:** Brier skill per calendar month for the 15 readings, PLUS over FULL and FULL over NO-FLOW. **15 full months count; December is shown, not counted.**
- **Horizon:** the 15 readings refitted on "close h bars later > this close" for h = 2 and 3, and on bar 2 alone and bar 3 alone (that bar's close > the close before it), each against its own base rate; the h = 1 models scored at h = 2 and 3 for PLUS over FULL and FULL over NO-FLOW.

## Verdict rule (fixed; I1's with NO-FLOW in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NO-FLOW; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1, **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 15**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**9 of 15**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed as in I1: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it.

Printed next to the verdict, never raising or lowering it: the labels fixed above, every control, split, described version, reference row and the forward check.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 8 controls + 15 bounce + 15 over `ret1` + 15 tie + 14 over price = 82; + 3 reference rows x 4 (alone, bounce, over `ret1`, tie) = 12 | up to 15 ticker second baselines | 94 to 109 |
| T2 | 11 versions + 3 bounce + 3 tie + 2 forward | | 19 |
| T3 | 5 readings x 2 groups x (Live, Graveyard, screen) = 30; + 4 one-per-bet + 4 same-bar; + x1, x2 on each of flowsell family, other flow users, heat readers, NOT from 12-02 = 8 | | 46 |
| T4 | 15 readings x 4 = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **223** | **15** | **223 to 238** |

Splits of the same predictions (time, day type, name class, fresh / stale, months), day / top-2 / 11-25 removals, before / after dates, other t-statistics and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted.
Skeptics' checks are counted on top and labelled. The queue stood at 298 (I1) when this was written; I2-I5 are running at the same time.

## Changed or filled in against the brief
- Heat is kept (2 of 15 readings, x2 in T3) although it has no signed-flow part; that fact is stated wherever heat is reported, and heat-only setups are not counted as flow users.
- v2's flow inputs are taken as five (`pressure` in the context half added to the four micro ones). Plain relative volume stays with I3; `vol20` is only a control here.
- The setups' 5-min definitions are kept on true 5-min bars (4 readings + heat); `flow5` (v2), `f_bp19` and `f_obv6` are the 3-min mappings, and each is labelled so.
- The mechanics test had no SPY-wide panel (6 names), so cross-name v2 inputs were not checked there; the FULL gate checks them on the real pack.

## Not allowed
As I1: no tuning after a result, no threshold or band picked from the tables, no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
And (rule 26): **no flow or heat filter, cut change or gate proposal for the flowsell setups or any other setup from these tables, nothing built on the described subgroups, and no day-type language.** PROPOSALS goes only to the Hunch synthesis.
