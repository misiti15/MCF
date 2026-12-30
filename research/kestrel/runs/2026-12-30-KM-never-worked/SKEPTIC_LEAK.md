Educational only — not financial advice

# KM-02 — skeptic, leaks and data lens (2026-12-30)

**The verdict FAIL (mechanical) stands. Three of analyst A's headline numbers do not.** The primary label has a
pre-fill window in it, the top of the score is a group of lots whose target sits closer than the label's own
threshold, and leg 3 ("beats the setup's prior rate") does not survive either correction with fits of its own.

Every number is **Live** (paper fills), R after LR8 costs, out of sample (OOS) 36 sessions 2026-11-04..2026-12-24,
walk-forward by session date, day t = t of the per-session value. Rule-change context: ARENA from session
2026-12-02 sits inside the OOS window (19 sessions before, 17 from); LR8 basis on every row. Research only, report
only. Nothing committed. Script `skeptic_leak.py`, numbers `results/skeptic_leak.json` (this folder).

## 1. Corrected headline numbers (mine win where they differ)

| item | analyst A (journal label `nw_j`) | corrected | holds? |
|---|---|---|---|
| OOS never-worked rate | 24.1% | 24.6% on the corrected label (`nw_clean`, section 4) | |
| **M1 per-session AUC** | 0.598, day t 8.73 | **0.581, day t 7.05** (0.578 w/o best session, 0.575 w/o best two); 0.552 (t 4.1) with the 1,012 target-capped lots also left out | leg 1 holds |
| **Leg 2: M1 − M2** | −0.002, t −0.31 | **+0.001, t 0.09**; between −0.014 and +0.005 in every variant tried (largest t 0.58) | fails, as reported |
| **Leg 3: M1 − B1** | +0.044, t 3.39 (pass) | +0.032, t 2.36 with the registered fits; **+0.024, t 1.63 with fits trained on the corrected label**; +0.014, t 1.08 on the 5-minute bar label; +0.021, t 1.50 with target-capped lots out | **not robust** (needs t ≥ 2.03) |
| M1 − M3 | −0.001, t −0.12 | −0.001, t −0.13 | fails |
| Bridge V1 / V2 (M1 flag) | +0.018 / +0.014 | unchanged: +0.018 (t 0.66) / +0.014 (t 0.55); with `r` re-costed (section 7) the same | fails |
| Verdict | FAIL (mechanical) | **FAIL (mechanical)** — leg 1 holds, leg 2 fails; leg 3 fails too once the fit is not trained on the journal label | same |

- The same M1 fit scores 0.017 lower on the corrected label than on the journal label (paired day t 6.0; M2 0.020,
  t 6.8). About a sixth of M1's distance from 0.5 was the label, not the lots.
- Reproduction is exact: my re-fit of M1, M2, M3, M5 and B1 matches analyst A's per-lot scores with a largest
  difference of 0.0 on all 34,811 OOS lots.

## 2. Checks: pass / fail

| # | check | result | number |
|---|---|---|---|
| 1 | Sessions after 2026-12-24, locked block | **pass** | dataset 2026-10-06..12-24; OOS file 11-04..12-24; 5-minute bars to 12-24; daily bars from 2026-08-17; every journal SELECT in `v2_build_dataset.py` (2) and `build_checks.py` (2) carries `date <=` / `day <= '2026-12-24'`; `v2_train.py` has no SQL and no request code |
| 2 | Entry-time fields from `signals.info`, never `trades.meta` | **pass** | `spread_bps`, `stop_cost_r` equal `signals.info` on 47,822 of 47,822 lots; signals rows are insert-only in `mcf/journal.py`; signal time ≤ fill on 47,819 of 47,819; `stop` / `target` equal the signals row on 47,819 of 47,819 |
| 3 | Setup form and prior never-worked rate use only lots CLOSED before entry | **pass** | 200 OOS lots × 14 columns from raw journal timestamps: 2,799 of 2,800 equal; the one difference is tie order (two lots closed in the same microsecond the day before). 173 of the 200 would differ if "entered before" had been used, so the check has teeth |
| 4 | Bar features end at or before the entry | **pass** | 200 lots × 8 columns rebuilt from the per-date bar files: 0 differences |
| 5 | Any input built at / after the entry minute | **fail** | five inputs use the entry FILL (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`), and the journal label's window opens up to 59 s BEFORE the fill (section 3) |
| 6 | Permutation drop | **explained** | `tgt_r` 0.026 (5 seeds, sd 0.001), `stop_atr` 0.015, `mins_from_open` 0.010, all others ≤ 0.005. `tgt_r` is not a rewritten field: it is the target cap (section 5) plus a read-out of the fill |
| 7 | Missingness predicts the label (the v0 leak) | **pass** | `stop_cost_r` is missing by account, not by lot: Graveyard 99.5%, Gen 72%, Primary 52%, the other seven accounts 0%; inside a (session, setup) cell it is all-or-none in 100% of cells. A model on missing-flags alone: AUC 0.525 (t 3.0) |
| 8 | Journal `mfe_r` code path | **fail, three ways** | entry-minute bar counted from its start (421 OOS lots wrongly "worked"); exit under-measured (213 OOS lots "never-worked" that banked ≥ 0.15R gross); target closer than 0.15R (1,012 lots, label fixed by construction) |
| 9 | Under-one-bar lots, split-basis lots, halt / watchdog flattens | **pass** | dropping 2,233 / 77 / 141 lots moves M1 by ≤ 0.002 and M1 − M2 by ≤ 0.001 |
| 10 | Duplicates / overlapping lots | **pass on the verdict; lots are not independent** | 23.3% of lots have a twin (same symbol, side, entry minute, another setup); twins share the label 93.6% of the time (63.5% if independent). One lot per twin group: M1 0.600, M1 − M2 −0.002 |
| 11 | Folds, purge, families | **pass** | 8 folds, 1 purged session each, 0 training lots exit at or after the first test entry; family codes from training rows only (matches on every lot) |
| 12 | A cost model in disguise? | **not a spread model; a stop-width and target-distance reader** | spread + stop cost alone: AUC 0.555; quoted spread in R units: 0.490. One column, no fit: `stop_atr` 0.608, above M1 (0.598) and M2 (0.600) |
| 13 | `r` = LR8 on every row | **fail (small)** | 114 lots (65 in OOS) are costed as one exit although they closed in several parts; largest error 0.10R, net +0.04R over all lots; the bridge does not move |

## 3. Look-ahead: the fill is in five inputs and the label starts before the fill

- **Code path** (`mcf/execution/runner.py` `_excursions`, lines 2328-2345): MFE = best 1-minute high (low for
  shorts) from `floor(entry_time, 1 min)` to the exit, measured from the fill. The whole entry-minute bar counts,
  including prints before the fill.
- **Confirmed on data.** I pulled raw 1-minute SIP bars for 2,671 OOS lots (all 1,224 lots where the two labels
  disagree in the "journal worked" direction, plus 1,500 random lots). The journal's window rebuilt this way
  matches the journal value within 0.02R on 92.3% of lots (97.2% allowing for a missing exit-minute bar) and gives
  the same label on 99.1%. The same window started one bar later matches within 0.02R on only 70.4%.
- **How often it decides the label.** In the random sample 18 of 1,500 lots (1.2%) are "worked" only because of the
  entry-minute bar. Over all OOS lots that is **421 lots**. They are stop-outs: avg R −1.196 (−1.198 w/o best
  day, −1.198 w/o top 2 days, best-day share n/a, day-clustered t −36.3).
- **It is pre-fill, not a bounce after the fill.** Fills in the first 20 seconds of the minute: 0.2% of lots flip.
  Fills from second 20 on: 1.6%. A bounce after the fill would show the opposite pattern.
- **It is tied to the inputs.** `stop` and `target` are fixed at the decision; the five fill-built inputs therefore
  read where the fill landed against the decision price. `tgt_r` minus its nominal value has rank correlation
  −0.99 with that gap (`slip_r`). Where the fill was more than 0.15R better than the decision price (8.9% of lots):

| group (random 1-minute sample; never-worked rates) | journal label | 1-minute bars after the entry minute, floored at the gross exit | 5-minute bar label | "worked" only through the entry-minute bar |
|---|---|---|---|---|
| fill > 0.15R better than the decision price (143 lots) | 10.5% | 19.6% | 23.1% | 9.1% |
| middle (1,264 lots) | 25.0% | 24.4% | 26.8% | 0.4% |
| fill > 0.20R worse (93 lots) | 31.2% | 22.6% | 35.5% | 0.0% |

  The favourable-fill group over all OOS lots (3,080 lots, Live, LR8 R): avg R −0.256, −0.290 w/o best day,
  −0.304 w/o top 2 days, best-day share n/a (total negative), day-clustered t −2.92. Among lots the bar label calls
  never-worked, the journal calls this group "worked" 30% of the time for fills in seconds 0-19, 56% in seconds
  20-39 and 71% in seconds 40-59 (middle group: 6%, 9%, 9%).
- **The model learned it.** `p_nw` has rank correlation +0.26 with `slip_r` (day t 18.9); the same model trained on
  the bar label has −0.01. This is why analyst A's lowest tenth of `p_nw` holds the worst R (−0.384; −0.407 w/o
  best day, −0.426 w/o top 2 days, best-day share n/a, day-clustered t −3.04): 28% of that tenth is the favourable-fill group, against 9% of all
  lots. Its never-worked rate is 23% by the journal and 31% by the bar label.
- **With decision-time geometry in place of the five fill-built inputs** (post-hoc re-fit): M1 0.568 (t 5.7),
  M2 0.577, M1 − M2 −0.009 (t −0.95), M1 − B1 +0.014 (t 1.08). The fill is worth 0.030 of AUC to M1 (paired t 6.5).
- The v0 docstring ("everything stamped strictly before the entry minute") is not true for those five columns.
  The fill is known at entry, so they are fair inputs for a label that starts after the fill. They are not fair
  against a label that starts before it.

## 4. Label: three faults, and the corrected label

1. **Entry-minute bar** (above): 421 OOS lots called "worked" that were not.
2. **Exit side under-measured.** The journal MFE sits below the lot's own gross exit by more than 0.02R on 20.7% of
   target exits (touch fills; the exit-minute bar is not always held when the lot is paired). 213 OOS lots are
   labelled never-worked although they banked ≥ 0.15R gross (160 target, 52 end-of-day flatten, 1 scaled): avg R
   +0.241 (+0.252 w/o best day, +0.246 w/o top 2 days, best-day share 10%, day-clustered t +11.1).
3. **Target-capped lots.** When the target is closer than 0.15R to the fill, the lot cannot reach 0.15R before it
   is closed at a profit. 1,012 OOS lots (2.9%), mostly `CWT14-failbrk-pdl-p05-R2A-short` / `-long` (nominal target
   0.17R): never-worked 73.9% by the journal, 88.9% by the bar label, 66% of them exit at their target, avg R
   −0.112 (−0.117 w/o best day, −0.119 w/o top 2 days, best-day share n/a, day-clustered t −3.70) against −0.129
   for all scored lots (−0.136, −0.141, n/a, −4.76). They are **26% of M1's flagged top tenth**. For them "never worked" mostly means "hit its target".

Exit paths (OOS): stop 11,256 lots, labels agree 91.4% (962 journal-worked / bar-never-worked); target 9,403,
96.8%; end-of-day flatten 12,169, 99.0%; timestop 1,446, 99.2%; halt-type flatten 141 (all 2026-12-18), 99.3%;
scaled+target 129, 68.2%; closed on a later day 16, 62.5%. `mfe_r` is missing on 0.4% of OOS lots.

**Corrected label `nw_clean`** (post-hoc): the journal label, except (a) a lot the journal calls worked and the
5-minute bar label calls never-worked is decided on raw 1-minute bars that start after the entry minute, floored
at the gross exit; (b) a lot the journal calls never-worked and the bar label calls worked is worked. 421 + 230 of
34,656 OOS labels change. It still drops the seconds of the entry minute after the fill, and about 1% of lots stay
ambiguous at the exit minute (13 of 352 sampled).

| scored on (36 sessions) | lots | M1 (day t) | M2 | B1 | M1 − M2 (t) | M1 − B1 (t) |
|---|---|---|---|---|---|---|
| `nw_j`, registered fits (analyst A) | 34,656 | 0.598 (8.7) | 0.600 | 0.554 | −0.002 (−0.31) | +0.044 (3.39) |
| **`nw_clean`, registered fits** | 34,656 | **0.581 (7.1)** | 0.580 | 0.549 | **+0.001 (0.09)** | **+0.032 (2.36)** |
| `nw_clean`, fits trained on `nw_clean` | 34,656 | 0.571 (5.8) | 0.576 | 0.547 | −0.005 (−0.58) | +0.024 (1.63) |
| `nw_bar`, registered fits | 34,811 | 0.575 (6.5) | 0.576 | 0.548 | −0.001 (−0.08) | +0.027 (2.03) |
| `nw_bar`, fits trained on `nw_bar` (M5 + its M2) | 34,811 | 0.569 (6.2) | 0.579 | 0.555 | −0.010 (−1.04) | +0.014 (1.08) |
| `nw_j`, journal MFE floored at the gross exit | 34,656 | 0.595 (8.4) | 0.596 | 0.553 | −0.001 (−0.08) | +0.042 (3.16) |
| `nw_j`, target-capped lots dropped | 33,644 | 0.570 (5.9) | 0.573 | 0.536 | −0.003 (−0.37) | +0.034 (2.55) |
| `nw_clean`, registered fits, target-capped dropped | 33,644 | 0.552 (4.1) | 0.552 | 0.531 | 0.000 (0.05) | +0.021 (1.50) |
| `nw_clean`, own fits, target-capped dropped | 33,644 | 0.542 (3.3) | 0.548 | 0.530 | −0.006 (−0.59) | +0.011 (0.75) |
| `nw_bar`, registered fits, target-capped dropped | 33,776 | 0.539 (3.0) | 0.540 | 0.527 | −0.001 (−0.10) | +0.012 (0.85) |
| `nw_j`, all suspect lots dropped (8,296) | 26,360 | 0.563 (5.0) | 0.562 | 0.544 | +0.001 (0.07) | +0.018 (1.42) |

"All suspects" = no full 5-minute bar, split-repaired, journal MFE below the gross exit or below zero, labels
disagree, target-capped, halt-type flatten, fill outside its own bar. Some of these depend on the outcome, so read
that row as a bound, not an estimate.

## 5. Is the score a cost model? No — it is stop width and target distance

| score, no fit unless stated | AUC vs `nw_j` (day t) | vs `nw_bar` (day t) |
|---|---|---|
| **`stop_atr` alone** (wider stop = higher) | **0.608 (11.5)** | 0.575 (8.1) |
| `tgt_r` alone (closer target = higher; lots with a target) | 0.586 (6.6) | 0.556 (4.9) |
| fill against the decision price (`slip_r`) | 0.547 (6.2) | 0.516 (2.2) |
| `spread_bps` | 0.541 (6.5) | 0.535 (5.5) |
| quoted spread in R units | 0.490 (−1.3) | 0.499 (−0.1) |
| fit on `spread_bps` + `stop_cost_r` only (post-hoc) | 0.555 (8.7) | 0.548 (7.6) |
| M4, registered (no geometry, no cost columns) | 0.558 (4.1) | 0.547 (3.3) |

- M1 − `stop_atr` alone: −0.010 (paired day t −0.97). The 32-column model does not beat one column.
- M1 − the two-cost-column fit: +0.043 (t 3.96). The score is more than a spread model.
- **Analyst A's "tight-stop geometry" has the direction backwards.** M1's top tenth has WIDE stops: median
  `stop_atr` 0.40 against 0.26 for the rest, `stop_pct` 2.30% against 1.27%, `tgt_r` 0.18 against 0.78. A wide stop
  makes 0.15R a long way to travel.

| fifth of `stop_atr` (Live, LR8 R; 6,931 lots each) | median `stop_atr` | never-worked (journal) | avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|---|
| 1 tightest | 0.21 | 15.5% | −0.190 | −0.214 | −0.222 | n/a | −3.42 |
| 2 | 0.25 | 21.0% | −0.133 | −0.138 | −0.147 | n/a | −3.75 |
| 3 | 0.27 | 22.9% | −0.117 | −0.124 | −0.131 | n/a | −4.26 |
| 4 | 0.29 | 23.2% | −0.116 | −0.123 | −0.129 | n/a | −4.77 |
| 5 widest | 0.38 | 37.7% | −0.089 | −0.095 | −0.098 | n/a | −5.09 |

- That table is the bridge result in one line: the lots most likely to be never-worked in R units are the
  wide-stop lots, and those lose the least R per lot. `p_nw` against R: +0.052 (t 2.31). With the clean-label fit
  +0.041 (t 1.98); with the bar-label fit +0.023 (t 1.05). The sign is geometry, only partly the label fault.

## 6. Bridge to R, tried in the other direction

The R bridge fails at the registered bars under every correction. Flag = top tenth by score inside each session.

| score | V1 pooled (t) | V2 inside setups (t) | V2b setup-mates (t) | flagged avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|---|---|
| M1 `p_nw` (registered) | +0.018 (0.66) | +0.014 (0.55) | −0.013 (−0.53) | −0.093 | −0.099 | −0.104 | n/a | −5.40 |
| M1 trained on `nw_clean` (post-hoc) | +0.021 (0.79) | +0.021 (0.82) | −0.046 (−2.07) | −0.091 | −0.100 | −0.107 | n/a | −4.16 |
| M5 `p_nw_bar` (registered fit; bridge post-hoc) | −0.033 (−1.13) | −0.032 (−1.08) | −0.072 (−3.33) | −0.148 | −0.158 | −0.166 | n/a | −5.11 |
| M5, target-capped lots dropped | −0.035 (−1.13) | −0.029 (−0.92) | −0.066 (−2.48) | −0.154 | −0.167 | −0.178 | n/a | −4.36 |
| M1, target-capped lots dropped | +0.017 (0.57) | +0.015 (0.53) | −0.025 (−0.80) | −0.088 | −0.094 | −0.102 | n/a | −4.81 |

- Needed: V1 ≤ −0.10R and V2 ≤ −0.05R, each with t ≤ −2.0. None comes close. "The flag does not reach R" stands.
- One thing the summary does not say: the setup-mate gap (V2b) is negative at t ≤ −2 for four geometry-type
  scores (M2 −0.044, M3 −0.056, M5 −0.072, clean-label M1 −0.046). It is a companion line, read after the fact
  across several scores, and V2 next to it is flat. It is not a pass and I propose nothing from it. Any use as a
  per-setup skip would be a live filter from a short sample (guardrail STOP2: 0 of 31 passed, −58.2R,
  `research/crunch/w4_conditions/RESULTS.md`) and would need the owner asked first.

## 7. Smaller data findings

- **`r` on 114 lots.** `cost_r_lr8` reads the exit parts from the frame's `meta` column; the loaders (v0, v1, v2)
  put `signals.info` there, so the 114 multi-part exits before 2026-11-12 are costed as one part. Largest error
  0.10R, net +0.04R in total, 65 lots in OOS. Bridge V1 / V2 with the true value: +0.018 / +0.014 (unchanged).
  Largest shift in `setup_avg_prior` among 200 checked lots: 0.0003R.
- **Twins.** Same symbol, side and entry minute under another setup: 23.3% of OOS lots; label correlation inside a
  twin group 0.83, inside a symbol-day-side 0.32, inside a session-setup 0.16. The crowding inputs carry nothing
  (permutation drops ≤ 0.001), so nothing leaks through them. Lot-level t values mean little; the session is the
  right unit, as analyst A used.
- **`stop_cost_r`.** The 5-point label gap analyst A flagged (21.0% missing against 26.2% present, t −4.3) is which
  account wrote the field. It cannot vary inside a setup-session, so it is setup mix, not a lot-level leak.
- **Prior-rate timing.** 10 of 200 lots have a same-setup lot closing within 60 s before the entry. B1 with a
  5-minute knowledge lag: AUC 0.5543 against 0.5542.
- **Shuffled-label null at 0.517.** Not `stop_cost_r` (rank correlation of the mean null score with its presence
  flag +0.006). The mean null score ranks the label at 0.538 (t 3.2) and correlates +0.21 with `p_nw` (t 7.5): the
  within-session shuffle keeps between-session structure. Not a leak; M1 is still above all 30.
- **`trades.meta`.** In these journals the quote inside `trades.meta` equals `signals.info` on every lot once the
  `;touch_fill` / `;costs=lr8` suffix is stripped. The v0 leak was the suffix breaking the JSON parse on target
  exits. The v2 loader never reads `trades.meta`, which is also why finding 13 exists.

## 8. What I did not break

- The date fence, the walk-forward folds, the purge, the training-only family codes, the point-in-time bar
  features, the closed-before-entry rule, and the reproduction of every registered score.
- Leg 2. M1 does not beat geometry on the journal label, the corrected label, the bar label, with decision-time
  geometry, with capped lots out, with twins collapsed, or on first lots per symbol-day (+0.005, t 0.58 at best).

## 9. Configurations and requests

- **Registered configurations re-fitted for checking: 4** (M1, M2, M3 on `nw_j`; M1 on `nw_bar` = M5), 32 fits.
- **Post-hoc configurations: 9**, 72 fits, none pre-registered, none decides a verdict: M1 and M2 on `nw_clean`;
  M2 on `nw_bar`; M1 and M2 with decision-time geometry on `nw_j` and on `nw_bar`; the two-cost-column fit; the
  missing-flags fit.
- No-fit scores read: 13 (`stop_atr`, `tgt_r`, `stop_pct`, `spread_bps`, spread in R, `stop_cost_r`, `slip_r`,
  |`slip_r`|, `mins_from_open`, B1 with a lag, the mean null score, the `stop_cost_r` flag, `stop_atr` with capped
  lots out). Re-score rows (label × subset × fit) in the JSON: 42.
- **Alpaca: 133 GET requests** for raw 1-minute SIP bars, dates 2026-10-13..2026-12-24 only, 5 s apart (about 11
  per minute), keys from the environment, cached in scratch `km02/bars/m1_skeptic/`. Analyst A's run made none.
- No session after 2026-12-24 was loaded (SQL fence in every statement, asserted on every frame); the locked
  block was not read.

## 10. For the next build (not done here; v2 files untouched)

1. Start the MFE at the first 1-minute bar after the entry minute and floor it at the gross exit.
2. Leave out, or score separately, lots whose target is closer than the label threshold.
3. Hand `trades.meta` to `cost_r_lr8` so multi-part exits before 2026-11-12 are costed as booked.
4. State in the builder that five inputs use the fill, and pair them only with a label that starts after it.

## 11. Limits

- 36 OOS sessions, one market stretch; ARENA changes the lot mix mid-window. Paper fills.
- `nw_clean` is built from 1-minute bars only where the two existing labels disagree; a random 1,500-lot sample
  found 0 of 1,087 "both worked" lots and 13 of 352 "both never-worked" lots that 1-minute bars would relabel (the
  13 are post-exit prints inside the exit-minute bar).
- The post-hoc fits and re-scores here are many. They are used to test whether the reported result is fragile,
  not to find a result.
