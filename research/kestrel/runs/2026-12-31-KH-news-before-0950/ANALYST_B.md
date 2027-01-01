Educational only — not financial advice

# KH-10 ANALYST B — lane B, matched precision of the headline mark (DEV only)

Run 2026-12-31-20 KH, area KH-10. Written 2027-01-01 (market closed). **Every number is a bar study on Live
session bars with live-ingested Alpaca news stamps, DEV block only (16 sessions, 2026-10-20..2026-11-10).** Not
Live trades, not a 2-year backtest, not a Session replay. No trade is built, so no R and no cost line appear.
Only `universe10_dev.parquet` (sha256 first 12 `4d201b942c7b`) was opened; nothing under `locked/`, no purge
file. Target = `y` (KH-04's label, to 15:00; PREREG Amendment 1). Rule-change context: none applies (no live
trade or setup record is used; these are bars and news stamps).

**Configurations: 22 of 22 registered lane-B configurations scored on DEV** (B1, PB1, PB2, DB1 x 11, DB2, DB3,
DB4 x 2, DB5, DB6, DB7, DB8 as its DEV part) **+ 7 post-hoc rows (X1-X7: exploratory, counted, cannot be
finalists).** Controls that are not configurations: the 20-seed shuffle, and the control-against-control row of
each alternative matcher. HOLDOUT cells scored by this analyst: 0.

Values are per-session differences in percentage points (unit rate − mean rate of the units' matched controls).
Day t = `mcf.analytics.robust.day_t`; carry t = Newey-West, 3 session lags. DEV rows are never "marked"
(16 sessions; DEV bar for the record 2.92).

## 0. MDE line (printed before any cell mean)

| sd of one session's B1 value | points | MDE 16 sessions, t 2.40 / t 1.71 | MDE 24 sessions, t 2.40 / t 1.71 |
|---|---|---|---|
| shuffle (headline flag permuted inside each session, 20 seeds) | 1.31 | 1.06 / 0.84 | **0.87 / 0.69** |
| real (DEV B1) | 2.04 | 1.66 / 1.31 | **1.36 / 1.07** |

- The shuffled flag does not give 0: its 16-session mean is **+0.30 points** (sd over seeds 0.35). The matcher
  alone leans positive. That is what PB1 measures and why the gate is net of PB1.
- PB1 is itself noisy (sd of a session value 2.88, more than B1's 2.04, because one name stands against four).
  On 24 sessions the standard error of PB1's mean is about 0.6 points, so the "net of PB1 >= +1.0" floor is
  read with about +/- 0.6 of placebo noise on top of B1's own.

## 1. Failures and weak points first

1. **Against the % label the lift is gone.** DB6 (B1 on `y_pct`): **−0.30 points** (3.41% vs 3.72%, ratio 0.92,
   day t −0.66, 7 of 16 sessions positive). Part of that is the control pool: 26% of controls are funds, and
   leveraged / inverse funds make the % list at 21% a session (they are 5% of controls, 0.1% of units). On
   common names only (post-hoc X7) it is **+0.39 points, day t 0.77, w/o top 2 days −0.01, best-day share 54%**:
   no reading. So the headline mark finds names that move far **in units of their own ATR**, not the biggest %
   movers. This is the stale-ATR check PREREG set, and it does not hold on DEV.
2. **The lift sits in names that are already busy at 09:50.** Top `or20` quintile +8.72, top gap tercile +6.46,
   top `rvol20` tercile +6.96; the quietest `or20` quintile is **negative (−1.21, day t −2.58, 2 of 16 sessions
   positive)**, the middle `rvol20` tercile is 0.00. Outside s9's top 50 (4,945 of 5,500 units) the lift is
   +0.85 points (3.77% vs 2.92%). A headline on a quiet opener marks nothing on DEV.
3. **DB4 "inside the top 50" (+20.9 points) is not a clean match.** Those 555 units sit in the open-ended top
   bins: median `rvol20` 4.08 against 2.98 for their controls, `or20` 1.36 against 1.11, mean s9 −1.40 against
   −1.51. Part of that gap is the controls being less extreme, not the headline.
4. **The match leaves two name traits unbalanced:** liquidity (`ladv` percentile 0.58 units / 0.45 controls,
   0.44 sd) and share of common stocks (95% / 74%). Both are registered checks and neither removes the lift
   (DB2 +3.75, DB7 +3.14), but the plain B1 is not balanced on them.
5. **The matcher alone produces +0.3 to +0.6 points** (shuffle +0.30; PB1 +0.57 with 89% of its sum on one day,
   2026-10-27, and −0.28 w/o the top 2 days). Nearest-by-s9 matching inside wide top bins is the likely cause
   (the finer 250-group matcher, post-hoc X6, has a placebo of −0.16).
6. **DEV is the Q3 results season.** 13.6% of DEV units carry a results headline against 2.2% in the HOLDOUT
   (BUILD counts). The DEV size of B1 should not be expected on the HOLDOUT; the results / other split is lane C.
7. **Not fresh.** KH-06 printed the neighbouring row on these sessions. DB8's DEV part reproduces it (+16.95
   points on 16 results-season sessions against KH-06's +11.07 on 44). Lane B's best verdict stays PROMISING.
8. 977 of 5,500 units have their only item in the 09:30 batch (stamp visibility = leak skeptic item 1). DB5
   drops them and keeps +2.69.

## 2. Gated cell and placebos (DEV read; the gate is HOLDOUT only)

| cell | n units | sessions | unit rate | control rate | ratio | mean | w/o best day | w/o top 2 | best-day share | day t | carry t | sessions > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **B1** matched precision, `hl_any` | 5,500 | 16 | 6.93% | 3.90% | **1.78** | **+3.03** | +2.70 | +2.46 | 16% (2026-10-28) | 5.93 | 7.77 | 15 |
| PB1 first control vs its other controls | 5,496 | 16 | 4.36% | 3.79% | 1.15 | +0.57 | +0.07 | −0.28 | 89% (2026-10-27) | 0.79 | 0.86 | 9 |
| **B1 − PB1** (the gate's size number) | 5,500 | 16 | — | — | — | **+2.46** | +2.13 | +1.82 | 19% (2026-10-28) | 3.19 | 5.22 | 12 |
| PB2 headline 5 good sessions earlier | 3,665 | 11 | 3.34% | 3.45% | 0.97 | **−0.11** | −0.39 | −0.71 | n/a (sum < 0) | −0.24 | −0.40 | 3 |

- Base rate of `y` on DEV: 3.88% of eligible names a session. Unmatched, headline names are movers at 6.93%
  against 2.61% without a headline; matching on range x gap x early volume takes the control rate to 3.90%
  and leaves about 70% of the raw gap.
- Units without a control: 0 of 5,500 (floor 20%). Units with fewer than 5 controls: 43. 27,431 pairs, 9,996
  distinct control rows; one row serves as a control up to 53 times. Median |s9 gap| unit to control 0.08
  (s9 sd 1.02). These counts equal the builder's `build/match_pool_counts.json`.
- **DEV reading of the Y rules** (for the record; the verdict is HOLDOUT): Y3 (DEV B1 > 0) **holds**. Net size
  +2.46 (floor +1.0), ratio 1.78 (floor 1.20). PB2 / B1 = −0.04 (rule: under half): the shifted flag marks
  nothing, so on DEV this is today's news, not a newsy-name trait. DB5 > 0.

## 3. Descriptive rows (DEV)

| cell | n units | sessions | unit rate | control rate | ratio | mean | w/o best day | w/o top 2 | best-day share | day t | carry t | sessions > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| DB1 `or20` quintile 1 (quietest) | 686 | 16 | 0.44% | 1.65% | 0.27 | **−1.21** | −1.45 | −1.59 | n/a | −2.58 | −2.83 | 2 |
| DB1 `or20` quintile 2 | 984 | 16 | 2.02% | 1.78% | 1.14 | +0.24 | −0.05 | −0.20 | 117% | 0.54 | 0.56 | 7 |
| DB1 `or20` quintile 3 | 1,058 | 16 | 2.56% | 1.63% | 1.57 | +0.93 | +0.72 | +0.52 | 28% | 1.80 | 1.43 | 11 |
| DB1 `or20` quintile 4 | 1,149 | 16 | 3.96% | 2.62% | 1.51 | +1.34 | +0.98 | +0.76 | 31% | 2.10 | 1.98 | 10 |
| DB1 `or20` quintile 5 (widest) | 1,623 | 16 | 17.22% | 8.51% | 2.02 | **+8.72** | +7.85 | +7.25 | 16% | 6.44 | 7.54 | 16 |
| DB1 gap tercile 1 (smallest) | 1,749 | 16 | 4.06% | 3.38% | 1.20 | +0.68 | +0.36 | +0.12 | 50% | 1.15 | 1.50 | 10 |
| DB1 gap tercile 2 | 1,776 | 16 | 3.98% | 2.82% | 1.41 | +1.16 | +0.83 | +0.56 | 34% | 1.76 | 2.86 | 11 |
| DB1 gap tercile 3 (largest) | 1,975 | 16 | 11.83% | 5.37% | 2.20 | **+6.46** | +5.77 | +5.40 | 16% | 5.74 | 7.18 | 15 |
| DB1 `rvol20` tercile 1 (lowest) | 1,603 | 16 | 2.23% | 1.54% | 1.45 | +0.69 | +0.49 | +0.34 | 33% | 1.76 | 2.36 | 9 |
| DB1 `rvol20` tercile 2 | 1,710 | 16 | 2.30% | 2.31% | 1.00 | −0.01 | −0.26 | −0.52 | n/a | −0.02 | −0.03 | 8 |
| DB1 `rvol20` tercile 3 (highest) | 2,187 | 16 | 13.84% | 6.88% | 2.01 | **+6.96** | +6.26 | +5.81 | 16% | 6.34 | 8.61 | 16 |
| DB2 `ladv` tercile added (135 groups; 54 units dropped) | 5,500 | 16 | 6.97% | 3.22% | 2.16 | +3.75 | +3.50 | +3.25 | 13% | 7.16 | 8.96 | 16 |
| DB3 unmatched (base rate 3.88%) | 5,500 | 16 | 6.93% | 2.61% | 2.65 | +4.32 | +4.09 | +3.85 | 11% | 8.59 | 9.49 | 16 |
| DB4 units inside s9's top 50 (match not clean, point 3) | 555 | 16 | 34.01% | 13.16% | 2.59 | +20.86 | +19.06 | +18.05 | 14% | 5.84 | 9.57 | 14 |
| DB4 units outside s9's top 50 | 4,945 | 16 | 3.77% | 2.92% | 1.29 | +0.85 | +0.65 | +0.49 | 28% | 2.75 | 4.06 | 13 |
| DB5 `hl_strict` (pool = `hl_strict` 0) | 4,523 | 16 | 7.53% | 4.84% | 1.56 | +2.69 | +2.45 | +2.18 | 15% | 6.21 | 10.10 | 16 |
| DB6 against `y_pct` | 5,500 | 16 | 3.41% | 3.72% | 0.92 | **−0.30** | −0.55 | −0.76 | n/a | −0.66 | −0.81 | 7 |
| DB7 common names only (5 units dropped) | 5,247 | 16 | 7.06% | 3.91% | 1.80 | +3.14 | +2.85 | +2.58 | 15% | 6.02 | 7.41 | 16 |
| DB8 DEV part only, not fresh (down-movers with a headline vs KH-06 controls) | 400 | 16 | 53.5% | 36.6% | 1.46 | +16.95 | +15.73 | +14.40 | 13% | 7.48 | 8.08 | 16 |

Best days: 2026-10-28 for B1, DB1 top bins, DB2, DB3, DB4-in, DB7; 2026-11-06 for DB5, DB8, DB4-out.
DB2's own control-against-control: +0.67 (day t 1.93), so DB2 net = about +3.1.
DB8's registered form (DEV + HOLDOUT + 2026-10-19, near +11) is the holdout script's; only its DEV part is here.

## 4. Post-hoc rows (exploratory, counted: 7; none can be a finalist)

| row | n units | sessions | unit rate | control rate | ratio | mean | w/o best day | w/o top 2 | best-day share | day t | carry t | sessions > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X1 B1 on PB2's 11 sessions | 3,961 | 11 | 7.09% | 3.63% | 1.95 | +3.46 | +3.01 | +2.66 | 21% | 5.39 | 5.71 | 11 |
| X2 headline 5 sessions earlier, none today, vs neither | 1,972 | 11 | 1.82% | 1.95% | 0.93 | −0.13 | −0.32 | −0.49 | n/a | −0.30 | −0.28 | 6 |
| X3 headline today, none 5 sessions earlier, vs neither | 2,268 | 11 | 8.58% | 3.99% | 2.15 | +4.59 | +4.00 | +3.70 | 21% | 5.21 | 5.18 | 11 |
| X4 DB5 with the pool = no headline at all | 4,523 | 16 | 7.53% | 4.04% | 1.87 | +3.50 | +3.12 | +2.88 | 16% | 6.42 | 7.88 | 16 |
| X5 controls nearest on the 3 matching percentiles (not s9) | 5,500 | 16 | 6.93% | 3.71% | 1.87 | +3.23 | +2.91 | +2.65 | 16% | 5.79 | 7.70 | 15 |
| X6 250 groups (`or20` decile x gap quintile x `rvol20` quintile); 260 units dropped | 5,500 | 16 | 7.10% | 3.96% | 1.79 | +3.14 | +2.82 | +2.51 | 16% | 5.42 | 7.38 | 14 |
| X7 `y_pct`, common names only | 5,247 | 16 | 3.37% | 2.98% | 1.13 | +0.39 | +0.19 | −0.01 | 54% | 0.77 | 0.77 | 9 |

Control-against-control of the alternative matchers: X5 +0.90 (day t 1.94), X6 −0.16 (day t −0.39).
Reading: the B1 size does not depend on the matcher's form (+3.0 to +3.2 under three matchers); the placebo
does (−0.2 to +0.9). Net of its own placebo every form stays above +2.3 on DEV.

## 5. Matching fairness (counts, no outcome; `analyst_b/dev_balance.csv`, `dev_fairness.csv`)

| fact | units | matched controls | all no-headline names | gap in sd, matched | gap in sd, unmatched |
|---|---|---|---|---|---|
| s9 | −3.30 | −3.31 | −3.69 | 0.02 | 0.39 |
| `or20` percentile | 0.581 | 0.575 | 0.466 | 0.02 | 0.40 |
| gap percentile | 0.519 | 0.519 | 0.492 | 0.00 | 0.09 |
| `rvol20` percentile | 0.547 | 0.542 | 0.480 | 0.02 | 0.23 |
| `ladv` percentile | 0.578 | 0.452 | 0.467 | **0.44** | 0.38 |
| `atr_pct` | 3.92% | 4.04% | 4.13% | −0.04 | −0.07 |
| prior close | $190 | $145 | $139 | 0.19 | 0.22 |
| common stock | 95.4% | 73.7% | 67.6% | **0.51** | 0.65 |

The three matched facts and s9 are balanced to 0.02 sd. Liquidity and name class are not (DB2, DB7 cover them).

## 6. What it says (plain words, DEV only)

- A name with a headline since yesterday's close is a mover about 1.8 times as often as a name with the same
  opening range, gap and early volume and no headline: 6.9% against 3.9%, 15 of 16 sessions, not a one-day
  result (16% best-day share).
- It is today's headline that counts: a headline five sessions ago marks nothing (−0.11; −0.13 when there is
  none today).
- It holds without the 09:30 batch (+2.69), on common stocks (+3.14) and with liquidity matched (+3.75).
- Weak side: it works for names already busy at 09:50 and not for quiet openers, and it is a lift in ATR units
  only; on the % label there is no reading. DEV is results season, so the HOLDOUT size will likely be smaller.
- Lane B measures precision inside matched groups. Whether it adds movers to a 50-name list is lane A's cell.

## 7. Frozen spec recommended for the holdout (lane B)

Nothing is fitted in lane B: no weight, no threshold, no DEV-chosen number. The spec is the registered one,
with the wording forks closed as below (each was decided on logic and is the form run on DEV above).

**B1 (gated).** Frame = `locked/universe10_holdout.parquet`, 24 sessions, rows sorted by (`session`, `symbol`).
1. Unit = row with `hl_any` = True. Pool = rows with `hl_any` = False.
2. Group = `session` x `or20_q5` x `gap_t3` x `rvol_t3` (builder columns, unchanged).
3. Controls of a unit = the 5 pool rows of its group with the smallest |`s9` difference|; pool sorted A-Z by
   symbol and a stable sort, so ties go A-Z; fewer than 5 -> all; none -> unit dropped and counted. Controls
   are drawn with replacement across units.
4. Per session: value = 100 x [mean `y` of matched units − mean over matched units of (mean `y` of the unit's
   controls)]. Ratio = mean over sessions of the unit rate / mean over sessions of the control rate.
5. Statistics over the 24 session values: mean, w/o best day, w/o top 2 days, best-day share (best value / sum,
   "n/a" when the sum is <= 0), `day_t`, Newey-West t with 3 lags (Bartlett), sessions in date order.
6. Code = `code/analyst_b_match.py` functions `match`, `cell_values`, `placebo_cc`, `stats`, `nw_t`
   (sha256 first 12 `5d50a21212d6`).

**PB1.** For every B1 unit with at least 2 controls: `y` of control rank 1 − mean `y` of control ranks 2..5;
session mean x 100. Net number of the gate = per-session (B1 − PB1), its mean against the +1.0 floor.

**PB2.** Units = `hl_any_shift5` = True, pool = `hl_any_shift5` = False, rows with `shift5_defined` only (all 24
HOLDOUT sessions are defined), same groups and matcher, label `y`. Y4 = PB2 mean under half of B1's mean.

**DB rows.** DB1 / DB4: B1's pairs, the value taken over the units of the sub-group (bin of the unit; `s9_rank`
<= 50 / > 50). DB2: `ladv_t3` added to the group. DB3: no match. **DB5: units `hl_strict` = 1, pool `hl_strict`
= 0** (a reader who cannot trust the 09:30 batch cannot use it to clear a control either). DB6: B1's pairs,
label `y_pct`. DB7: units and pool restricted to `common`. DB8: units = `y1530_dn`, pool = on neither `y1530`
list, groups `session` x `or20_q5` x `atr_t3` x `ladv_t3`, 5 nearest by |`or20` difference|, value = share with
`f3_kh06`, on DEV + HOLDOUT + `locked/universe10_repro1019.parquet`, two-sided, against KH-06's +11.07.

**For lane C's C1 (matcher note, analyst C owns the cell):** units = `hl_other`, pool = `hl_any` = False (names
with no headline at all), same groups and matcher. A results-headline name is never a control of an
other-headline unit.

**Side check allowed by Amendment 1:** B1 once more on `y1530`, labelled "side check, y1530".

**Not proposed:** any change to the gate, the floors, the t bars, the bins or the session split. The post-hoc
rows X1-X7 are not part of the holdout run. Suggested reading aid only: print the 20-seed shuffle mean beside
PB1 on the HOLDOUT (a control, not a configuration), because PB1 alone is a noisy placebo.

## 8. Files

- `code/analyst_b_match.py` (registered cells + X1-X4), `code/analyst_b_posthoc.py` (X5-X7, fairness counts).
- `analyst_b/dev_cells.csv` (every row), `dev_per_session.csv` (session values of every cell),
  `dev_levels.csv` (rates by session), `dev_balance.csv`, `dev_fairness.csv`, `dev_shuffle.csv` (20 seeds),
  `dev_posthoc.csv`, `dev_posthoc_levels.json`, `dev_meta.json` (counts, MDE, hashes; its post-hoc count of 4
  covers the first script only, the total is 7).
- Re-run: `/home/user/kh10-scratch/venv/bin/python code/analyst_b_match.py` then `code/analyst_b_posthoc.py`.
- No git add / commit / push was run. No other analyst's file, REGISTRY, KNOWLEDGE, backlog, ledger, inbox or
  config was touched. Alpaca requests by this analyst: 0. MarcoFlow: 0.
