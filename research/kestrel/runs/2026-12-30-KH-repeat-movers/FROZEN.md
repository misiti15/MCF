Educational only — not financial advice

# KH-04 Repeat movers — FROZEN spec for the single HOLDOUT run

Written 2026-12-30 by the freeze + holdout scorer, BEFORE any `*_holdout.parquet` or un-suffixed data file was
opened by this stage. Source of every number below: a bar study on 2-year history bars, DEV 2025-04-07..2026-05-21
(280 sessions; rankers fitted on the first 100, scored on the last 175). Not Live trades, not a 2-year backtest.
Trade-form rows: engine "KH-04 bar-return event study with costs" (1R = 0.25 x ATR14, stop 1R, 90-minute exit).
Alpaca requests: 0.

**In plain words.**
1. Three cells go to the holdout (2026-06-01..2026-12-23, 141 sessions): **A1** (does catalogue history add
   movers to the 09:50 ranker), **A5** (do repeat names make the list more often than any name) and **B1** (does a
   repeat name move the same way as last time).
2. On DEV, A5 is strong (+2.16 points, day t 13.7), A1 is zero (−0.03 points, t −0.13) and B1 is zero
   (+0.0004 ATR, t 0.14).
3. My own code gives the same DEV numbers as the three analysts for A1, A5, A6, B1 and the trade form.
4. Everything is fixed here: cells, direction, ranker weights, the script and its hash. One run, no second try.

## 1. Reproduction of the DEV numbers (own code: `code/freeze_holdout.py --mode dev`)

| cell | mine | analyst A | analyst B | analyst C | tolerance (PREREG 8) | agree |
|---|---|---|---|---|---|---|
| A1 recall@50 B+R − B, points (175 sessions) | −0.029 (t −0.13) | −0.03 (t −0.13) | — | −0.02 (t −0.09) | 0.3 | yes |
| A5 repeat rate − base, points (280) | +2.162 (t 13.68), 6.50% vs 4.34%, ratio 1.50 | +2.16 (t 13.68) | — | +2.16 (t 13.7) | 0.1 | yes |
| A6 matched rate, points | +1.358 (t 7.24), ratio 1.27 | +1.36 (t 7.24) | — | — | — | yes |
| A4 % label, points | +0.289 (t 1.21) | +0.29 (t 1.21) | — | — | — | yes |
| B1 excess e_90, ATR (n 51,385 / 280) | +0.0004 (t 0.14) | — | +0.0004 (t 0.14) | +0.0002 (per-event average) | 0.002 | yes |
| T-CONT long, after LR8-strict, R | −0.092 (t −3.68) | — | −0.092 | −0.096 (per trade) | — | yes |
| T-CONT short (easy to borrow, not restricted), LR8-strict, R | −0.165 (t −6.78) | — | −0.165 | −0.164 | — | yes |

Extra checks made with own code:
- **Flags rebuilt from the catalogue lists** (`catalogue_dev.parquet`, sessions 6-280; 291,145 rows): CNT5 0
  mismatches, lag_last 0, target 0 (all rows), last_side 9 rows (names on both sides on the same lag session; the
  catalogue file and the builder's per-lag move columns order the two moves differently on 9 near-ties; of 51,414).
- **B1 excess rebuilt from the control pairs** (`controls_dev.parquet`): equal to the builder's `e90` on every event.

Disagreements between analysts (none changes a conclusion):
1. **"Without best day" on losing trade rows.** Analyst B's column drops the most negative day (T-CONT long
   strict −0.089); analyst C and I drop the highest day (−0.103 per trade / −0.100 per session). The holdout tables
   use "drop the highest day(s)" everywhere.
2. **Basis.** A and B use the registered per-session mean; C's trade rows are per-trade averages (−0.096 vs
   −0.092). The holdout tables show both, per-session first.
3. **A1:** A −0.03, C −0.02 (solver tolerance); both far inside 0.3.
4. **WHO finalist:** A recommends A5 as the extra finalist, C recommends none. Decided in section 2.
5. **PREREG section 8** gave analyst C a full rebuild of A5 / A1 / B1 from the raw packs. That was not done by
   anyone: C and I recomputed from the builder's tables. What exists instead: the builder's 14-row / 12-session
   independent recomputation (BUILD section 5) and my flag and excess rebuilds above. This is a deviation from
   PREREG and is carried into the verdict as a caveat.

## 2. What is scored on the HOLDOUT (k = 3 gated cells; HOLDOUT bar day t >= 1.67)

| # | cell | definition (PREREG section 6, unchanged) | DEV | direction |
|---|---|---|---|---|
| 1 | **A1 = P0-WHO** | recall@50 of ranker B+R minus ranker B, target CAT75, per-session paired difference | −0.03 points, t −0.13 | > 0 |
| 2 | **A5 = WHO finalist** | P(mover today \| REP5) − P(mover today \| all of E(s)), per session | +2.16 points, t 13.68, ratio 1.50 | > 0 |
| 3 | **B1 = P0-WAY** | excess e_90 of all REP5 events over 5 matched no-history names, 09:51 entry | +0.0004 ATR, t 0.14 | **continuation (+)**, the sign of the DEV mean |

- A5 is the DEV-passing WHO cell with the highest day t (13.68; A6 7.24). **No WAY finalist:** 0 of 12 B cells
  cleared the DEV bar (closest B11, t 2.11).
- **Not scored on the holdout:** A2, B2-B12, T-REV, and every descriptive row not listed in section 4.
- **Trade form:** T-CONT only (trade `last_side`), long and short apart, shorts only easy to borrow and not
  under the short-sale restriction (all shorts shown beside).

## 3. Fixed parameters

- **Rankers.** Logistic regression, L2, C = 1.0, per-session percentile features, no search. Refitted on all 280
  DEV sessions and written to `frozen/ranker_coefs.json` (sha256 `96fc00cb3c4a…`): B, B+R, B+H, B+H+R on the
  CAT75 target; B, B+R on the % label (A4); B, B+R without leveraged / inverse fund rows (DA9). The holdout pass
  loads these numbers and fits nothing.
- **Script.** `code/freeze_holdout.py`, sha256
  `90cc8913d3bb8dde532a808f5878855344877d68d2e7b0ba1287684993a6c7ad`. `--mode holdout` refuses to run when
  `holdout/holdout_scores.csv` exists.
- **DEV column of every holdout row:** `frozen/dev_scores.csv` (59 rows), `frozen/dev_per_session.csv`.
- **Statistics.** One value a session, then the mean over sessions; "without best day / top 2 days" drops the
  highest session values; best-day share = best session / sum (blank when the sum is not positive); day t =
  t of the per-session values. Event rows also show the per-trade average with best days by total R.
- **Data files:** `universe_holdout.parquet` (sha256 first 12 `2217fbc3c10c`), `controls_holdout.parquet`
  (`d233d28527ca`), and `research/bdi/moves/moves.csv` for DA13 only.

## 4. Rows printed in the same pass (no gate; they feed the pass rules or describe the frozen cells)

- **WHO rule 5 and wording:** A6, A4, A3 (only for the "usual suspects" sentence of a PASS), DA9 (A1, A5, A6
  without leveraged / inverse funds).
- **Both bar tiers (DA12):** A1, A5, A6, B1 on 2-year history bars (88 sessions) and Live session bars (53).
- **Earnings (DA12):** A5 and B1 inside / outside an earnings window.
- **Stored catalogue (DA13):** raw repeat rate with the stored Live Move Hunt lists as both flag and target:
  stored sessions in date order (fixed exclusions removed), rows of set `all` where a date has them, else all
  rows; flag = on a stored list in the prior 5 stored sessions; names = E(s).
- **Descriptive for A5:** DA1 (lags 1-5), DA2 (counts), DA3 (share of the day's movers on the list), DA6 (A5 on CAT95).
- **WAY rules 3-4:** DB3 (own hedged and raw move), DB8 (ordinary-move control), DB9 (09:55 entry).
- **Descriptive for B1:** DB1, DB5, DB6, DB11, DB13.
- **Trade form** T-CONT (before costs, LR8, LR8-strict) and **capture** C1, C2.
- **Post-hoc, labelled, cannot pass anything:** A1, A5, B1 without `hist_gap` rows (the builder's recommendation).
- DA8 / DB10 do not apply (no shock session in the holdout).

## 5. Verdict rules (PREREG section 7, applied by the script; readings fixed now)

- **WHO.** PASS if A1 meets conditions 1-5 (size floor +1.0 point). PROMISING if A1 meets 1-3 only.
- **Reading fixed now, because PREREG is ambiguous here.** PREREG says "PASS: P0-WHO or the WHO finalist meets
  1-5" and also "if A5 and A6 pass their DEV bar while A1 does not: FAIL — absorbed". A5 is a raw rate, not a
  ranker gain. I take the cautious reading: **if A1 does not pass, the WHO verdict is "FAIL — absorbed"** even if
  A5 meets its five conditions. A5's five conditions (ratio floor 1.25; rule 5 with DA9-A5) are scored and
  reported as a measurement, and the literal alternative ("PASS through the finalist") is stated beside for the
  skeptic to rule on.
- **WAY.** B1 already misses condition 1 on DEV (|t| 0.14 against 1.5), so it cannot PASS or be PROMISING
  whatever the holdout shows. It is still scored once, as registered.
- **Condition 5 (tradable):** T-CONT average R after LR8-strict > 0 and > 0 without the best day, on one side,
  on both the per-session and the per-trade basis.
- Run verdict = WHO and WAY side by side. Provisional until the skeptic pass.

## 6. Expectations written before the run

- A1: no added lift (DEV −0.03 points; MDE 0.57 points from its own daily sd, below the 1.0 floor).
- A5: holds at about 1.5 times the base rate.
- B1: zero; T-CONT loses about 0.09R (long) and 0.16R (short) after LR8-strict.
- Expected run verdict: WHO "FAIL — absorbed", WAY "FAIL — no particular direction".

## 7. Configurations and looks

- Analysts: A 36 (29 registered + 7 post-hoc), B 33 (31 + 2), C 17 (9 + 3 seen + 5 post-hoc). These overlap;
  distinct registered configurations scored on DEV = the 60 of PREREG's 62 that apply to DEV (DA12, DA13 are
  holdout-only), plus 14 post-hoc looks. My DEV pass re-scored 59 rows and added none.
- Holdout looks before this file: 0 outcome numbers. Disclosure: before writing this file I printed the header,
  the first 2 rows and the rows-per-date count of `research/bdi/moves/moves.csv` (dates in the holdout range)
  to write the DA13 rule; no rate, overlap or return was computed.
- Caveats carried forward: 2-year history bars are survivor-biased (19 of 1,301 early names vanish later; names
  never pulled are invisible); borrow flag and fund class are a December 2026 snapshot; no spread data;
  `hist_gap` rows (1.3%) kept.
