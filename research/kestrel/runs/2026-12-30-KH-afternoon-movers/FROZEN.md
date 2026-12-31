Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — FROZEN spec for the single HOLDOUT run

Written 2026-12-30 (evening ET, market closed) by the freeze + holdout scorer, BEFORE any `*_holdout.parquet` or
un-suffixed data file was opened by this stage. Source of every number below: a bar study on 2-year history
bars, DEV 2025-04-07..2026-05-21 (280 sessions; rankers fitted on the first 100, scored on the last 175). Not
Live trades, not a 2-year backtest. Trade-form rows: engine "KH-04 bar-return event study with costs", 12:01
entry (1R = 0.25 x ATR14, stop 1R, exit at the close). Alpaca requests: 0.

**In plain words (weak points first).**
1. Direction is dead on DEV: the 50 ranked names neither continue nor reverse their morning move (B1 −0.007 ATR,
   day t −0.89 against a bar of 2.79). B1 is still scored once on the holdout as registered, but the WHICH WAY
   verdict is already FAIL and the trade form is FAIL ("no direction to trade"): **no holdout R is computed**.
2. The 12:00 ranker finds no more FRESH afternoon movers than the 09:50 ranker (A5 +0.52 point, t 0.94). Its
   gain is in names that were already on the morning list. So the best WHO verdict that DEV points to is
   PROMISING, worded "carried names only".
3. The headline cell is strong on DEV: A1 +7.01 points of recall@50 (30.65% against 23.64%), day t 11.5.
4. Six gated cells go to the holdout (2026-06-01..2026-12-23, 141 sessions): A1-A5 and B1. Everything is fixed
   here: cells, ranker weights, direction, the script and its hash. One run, no second try.

## 1. Check of the analysts (file reads and configurations)

- `grep` of `code/analyst_a_who.py`, `analyst_b_way12.py`, `analyst_c_trade_capture.py` for every `read_parquet`,
  `read_csv`, `open(`: the only data files opened are `universe12_dev.parquet` (A, B, C), `aftlist_dev.parquet`
  and `daylist_dev.parquet` (A). Each script asserts `split == dev` and the DEV date range. **No breach.**
- One read to note: analyst A opens KH-04's `frozen/ranker_coefs.json` and takes the key `["holdout"]["main"]["B"]`.
  That key is the NAME of KH-04's weight set (fitted on KH-04's 280 DEV sessions, on the morning target); it is a
  list of nine numbers, not holdout data. It is the registered row DA3.
- Registered against scored: A 26 registered (5 gated + 21 descriptive) + 2 post-hoc; B 11 registered (B1 + 10
  descriptive) + 0 post-hoc; C 7 registered (C1, C2, K1-K5) + 2 rebuilds (not new) + 2 post-hoc. Every scored
  cell is in PREREG section 7 or is labelled post-hoc. Not scored on DEV, as registered: DA11, DA15, DA16, DB9.
- Before writing this file I read the parquet SCHEMAS (column names only, no rows) of the three holdout files to
  confirm they match the DEV files. No holdout row, count or statistic was read.

## 2. Reproduction of the DEV numbers (own code: `code/freeze_holdout.py --mode dev`)

| cell | mine | analyst A | analyst B | analyst C | tolerance (PREREG 7) | agree |
|---|---|---|---|---|---|---|
| A1 recall@50 R1200 − R950, points (175 sessions) | +7.014 (30.654 vs 23.640), day t 11.47, carry t 11.89 | +7.01, t 11.47 / 11.89 | — | +7.014, t 11.47 / 11.89 | 0.3 point | yes |
| A2 R1200 − morning range alone | +2.007 (t 3.45 / 3.23) | +2.01 (t 3.45 / 3.24) | — | +2.01 (t 3.45 / 3.24) | — | yes |
| A3 R1200 − clock-and-ATR | +22.14 (t 23.1 / 13.7) | +22.14 (t 23.1 / 13.7) | — | — | — | yes |
| A4 % label | +1.305 (58.09 vs 56.78; t 3.02 / 2.70) | +1.30 (t 3.02 / 2.70) | — | — | — | yes |
| A5 fresh movers only | +0.522 (15.88 vs 15.36; t 0.94 / 1.06), best-day share 57% | +0.52 (t 0.94) | — | — | — | yes |
| B1 excess e, ATR (8,742 events / 175 sessions) | −0.0069 (t −0.89 / −0.92) | — | −0.0069 (t −0.89 / −0.92), n 8,742 | −0.0069, n 8,742 | 0.002 ATR, n within 1% | yes |
| T-REV long + borrowable shorts, LR8-strict, R (7,635 trades) | −0.122 a session-mean (t −4.21) | — | — | −0.122 session mean / −0.119 a trade | — | yes |
| T-CONT the same (7,392 trades) | −0.101 (t −3.05) | — | — | −0.101 / −0.103 | — | yes |

PREREG's reconciliation (C against A and B) is met: A1 differs by 0.00 point, B1 by 0.0000 ATR, n identical.
Funnel on my top 50: 8,750 rows, 8 dropped for a zero side (0.09%), 0 without entry or exit, 0 without a matched
control, 0 entries before 12:01.

Differences between analysts (none changes a conclusion):
1. **"Without best day" on a two-sided or losing row.** Analyst B drops the day that helps the SIGN most (B1
   −0.0056 / −0.0044); analyst C and PREREG's literal text drop the HIGHEST day (−0.0103 / −0.0120). The holdout
   tables print both (`wo_best` = highest dropped, `wo_best_sa` = sign-aware). For condition Y2 ("same sign
   without the best day") the sign-aware reading is the one that can fail, so it is the one applied.
2. **Basis.** A and B use the registered per-session mean; C's trade rows lead with the per-trade average. The
   holdout tables use the per-session mean and show the per-event average beside it for event rows.
3. **Rebuild depth.** C and I recomputed from the builder's table (own ranker fit, ranking, matcher and
   statistics), not from the raw packs. The raw-pack check that exists is the builder's (18 rows, 59 fields, 124
   re-downloaded packs; seam test 0 of 1,806,266 feature cells changed). Left to the leak skeptic.

## 3. What is scored on the HOLDOUT (PREREG section 8: all 6 gated cells, no finalist selection)

HOLDOUT bar: day t >= 2.04 = sqrt(2 ln 8), and the carry t (Newey-West, 5 session lags) must clear the same bar.

| # | cell | per-session value (PREREG section 7, unchanged) | DEV (175 sessions) | side | size floor |
|---|---|---|---|---|---|
| 1 | **A1 = P0-WHO** | recall@50(R1200) − recall@50(R950), target y | +7.01 points, t 11.47 / 11.89 | > 0 | +2.0 points |
| 2 | A2 | recall@50(R1200) − recall@50(BMOV = `rng_am` ranked, no fit) | +2.01, t 3.45 / 3.23 | > 0 | +1.0 point |
| 3 | A3 | recall@50(R1200) − recall@50(BCLK) | +22.14, t 23.1 / 13.7 | > 0 | +2.0 points |
| 4 | A4 | A1 with both rankers fitted on y_pct and scored on y_pct | +1.30, t 3.02 / 2.70 | > 0 | > 0 |
| 5 | A5 | recall@50 counted over FRESH movers only, R1200 − R950, sessions with >= 5 fresh movers | +0.52, t 0.94 / 1.06 | > 0 | > 0 |
| 6 | **B1 = P0-WAY** | excess e of the top 50 of R1200 over 5 matched controls, 12:01 open to CLOSE, SPY-hedged, ATR | −0.0069, t −0.89 / −0.92 | two-sided; **DEV sign = reversal (−)** | \|e\| >= 0.05 ATR |

- **C1 = P0-TRADE is NOT scored on the holdout.** The DEV part of Y1 fails (|t| 0.89 against 2.79), so by PREREG
  section 8 the TRADE verdict is FAIL ("no direction to trade") and no holdout R is computed. The direction B1's
  DEV mean would have fixed is recorded for completeness: **T-REV** (DEV: −0.122R a session after LR8-strict,
  −0.225R at the quote). The holdout mode of the script does not load any trade-R column (`tl_*`, `ts_*`).
- **No finalist on merit in lanes B and C.** Lane A has no finalist selection by design; only A1 gives the WHO
  verdict.

## 4. Fixed parameters

- **Rankers.** Logistic regression, L2, C = 1.0, lbfgs, `max_iter` 2000, `tol` 1e-8, on the per-session
  percentile columns `<f>_pr`; no search, no interactions, no re-weighting. Refitted on **all 280 DEV sessions**
  (2025-04-07..2026-05-21, 284,377 rows, 12,568 positives) and written to `frozen/ranker_coefs.json`, key
  `holdout` (sha256 `650a6e6c044b53af34d4db1bbaa6d8b1c24ff867aa2bac01e82463af4cad71e1`):
  - `main` (target y): R1200 = F9 + F12 (21 facts), R950 = F9 (9 facts), BCLK = `atr_pct`, `rr5`, `ladv`.
  - `pct` (target y_pct, 11,268 positives): R1200, R950 (cell A4).
  - `nolev` (target y, rows of leveraged / inverse funds removed, 273,779 rows; percentiles unchanged): R1200,
    R950 (row DA9, needed by W5).
  - BMOV has no weights: `rng_am` ranked directly. Random = 50 / eligible names.
  - Largest frozen R1200 weights: `rng_am` +1.62, `rrng_am` −1.26, `rng_30` +1.05, `rng_60` +1.00, `rvol_60`
    +0.89, `dist_ext` +0.61, `or20` +0.60. The key `dev_fit` holds the DEV-fit weights used for the DEV column.
  The holdout pass loads these numbers and fits nothing.
- **Ranking.** Top K = the K highest scores among E12(s) of the session, ties A-Z. recall@K = movers in the top K
  / movers of the session, in %.
- **B1.** Event = top 50 of frozen R1200 with a 12:01..12:05 entry, a CLOSE exit and `side12` != 0. Control pool =
  names outside the top 50 with entry and exit, same session x `rng_am_q5` x `atr_t3`; the 5 nearest by
  |`mv_950` difference| (ties A-Z); fewer than 5 -> all; none -> dropped, counted.
  e = `side12` x `adjcl`(event) − mean(`side12`(event) x `adjcl`(control)).
- **Script.** `code/freeze_holdout.py`, sha256
  `dc3707569178b1d2fbb5befdff460429057a269fb4f35935966542e04805e855`. `--mode holdout` refuses to run when
  `holdout/holdout_scores.csv` exists and when this file is missing.
- **DEV column of every holdout row:** `frozen/dev_scores.csv` (68 rows; sha256 `5c2ee553faf5…`),
  `frozen/dev_per_session.csv`, `frozen/dev_funnel.json`.
- **Statistics.** One value a session, then the mean over sessions; "without best day / top 2 days" drops the
  highest session values; best-day share = best session / sum (blank when the sum is not positive); day t = t of
  the per-session values (`mcf/analytics/robust.py day_t` formula); carry t = Newey-West, 5 lags, sessions in date
  order (0 when there are 7 or fewer sessions).
- **Data files to be opened:** `universe12_holdout.parquet` (sha256 first 12 `f87bd89f6d81` in BUILD.md),
  `aftlist_holdout.parquet`, `daylist_holdout.parquet` (DA7 only), and `research/bdi/moves/moves.csv` rows to
  2026-12-23 (DA16 only).

## 5. Rows printed in the same pass (no gate; they feed the pass rules or describe the frozen cells)

- **Conditions:** DA11 A1 by bar tier (W3); DA9 A1 without leveraged / inverse funds (W5); DB9 B1 by bar tier and
  DB3 own hedged / own raw move (Y3).
- **Both bar tiers (DA11, description):** A1-A5 and the recall@50 levels of R1200, R950, BMOV on 2-year history
  bars (88 sessions) and on Live session bars (53).
- **Levels and capture (K1, K2, DA1, DA2):** recall at 50 / 100 / 200 and precision@50 of R1200, R950, BMOV, BCLK;
  R1200 − random; A1 at 25 / 100 / 200.
- **Fresh vs carried (DA6):** share of the afternoon 50 that are fresh; recall on carried movers; recall on fresh
  movers against BMOV; P(y) for morning-list names against the rest; share of the top 50 on the morning list.
- **Inside the whole day (DA7):** share of the afternoon 50 on the whole-day top 25; median move; decided before
  14:00.
- **Named splits:** DA8 / DB8 FOMC sessions (5: description only); DA9 A2 and DB7 without leveraged funds.
- **Holdout-pass rows registered as such:** DA15 A1 over movers inside / outside an earnings window (reading
  fixed now: recall@50 counted over movers with `earn_win` true / false, the top 50 still of all names, sessions
  with >= 1 such mover, pooled recall beside); DA16 stored Live Move Hunt catalogue (reading fixed now: rows of
  sets `all` + `lite-1m` to 2026-12-23 decided at or after 12:00, on HOLDOUT sessions; share whose name is in the
  top 50 of R1200 minus the same for R950, per session and pooled; a name outside E12(s) counts as a miss).
- **Lane B description:** DB1 continuation share, DB6 morning-up / morning-down.
- **Capture:** K3 side of flagged movers, K4 what is left to take (hindsight size, not a trade result), K5
  tradability of the top 50 (costs in bp and R on the three lines, `ssr12`, `etb`, `lev`, price, ADV20).
- Not re-scored on the holdout: DA3, DA4, DA5, DA10, DA12, DA13, DA14, DA17, DA18, DA19, DB2, DB4, DB5, DB10,
  DB11, C1, C2 and all 4 post-hoc looks. DA10 does not apply (no shock session in the holdout).
- A surprise in any description row needs |t| >= max(3.2, sqrt(2 ln rows printed)) and is a lead for a new
  pre-registration, never a result.

## 6. Verdict rules (copied from PREREG section 8; applied by the script)

**WHO — only A1.**
- W1. HOLDOUT A1 >= +2.0 points with t >= 2.04; DEV-score A1 > 0 with t >= 2.79. *(DEV part: met, 7.01, t 11.47 / 11.89.)*
- W2. HOLDOUT A1 > 0 without the best day and without the top 2 days; best-day share < 50%.
- W3. HOLDOUT A1 > 0 on both bar tiers.
- W4. HOLDOUT A2 >= +1.0 point with t >= 2.04 and A3 >= +2.0 points with t >= 2.04; both > 0 on DEV-score. *(DEV part: met.)*
- W5. A4 > 0 on DEV-score and HOLDOUT; DA9's A1 > 0 on the HOLDOUT. *(DEV part: met.)*
- W6. HOLDOUT A5 > 0 with t >= 2.04.
- **PASS** = W1-W6. **PROMISING** = W1, W2, W3 hold and at least one of W4, W5, W6 fails, worded by what failed
  (W4 "the afternoon list is this morning's movers"; W5 "units / funds"; W6 "carried names only"); a named next
  step is required. **FAIL** = any of W1, W2, W3 fails; if A1 > 0 with t >= 2.04 but below +2.0 points: "FAIL —
  real but too small for a 50-name list".
- "t" = the day t AND the carry t, both, wherever a bar is applied (PREREG section 8, first line).

**WHICH WAY — only B1.** Y1: DEV |t| >= 2.79 and HOLDOUT e has the DEV sign with |t| >= 2.04. Y2: same sign
without the best day and the top 2 days, best-day share < 50%. Y3: same sign on both tiers; own hedged move has
that sign with |t| >= 1.5; own raw move has that sign. Y4: |e| >= 0.05 ATR. PASS = Y1-Y4; PROMISING = Y1-Y3;
FAIL otherwise. **The DEV part of Y1 has failed: the WAY verdict is FAIL whatever the holdout shows.**

**TRADE — only C1.** DEV part of Y1 failed: **FAIL ("no direction to trade")**, no holdout R.

**INFRA** (checked on counts by the script): >= 120 HOLDOUT sessions; median E12(s) >= 800; A5 needs >= 100
sessions with >= 5 fresh movers (else W6 counts as not met); lane B needs >= 5,000 events, <= 10% of the top 50
dropped, <= 20% without a control.

**Run verdict** = the three lane verdicts side by side, WHO first; the headline is the WHO verdict.
Provisional until the skeptic passes.

## 7. Expectations written before the run

- A1: holds, somewhere near +5 to +7 points (KH-04's 09:50 ranker kept its level on this holdout).
- A2: positive but thin (DEV: only 55% of sessions positive); at risk of missing t 2.04 on 141 sessions.
- A5: about zero -> W6 fails.
- B1: zero.
- Expected run verdict: WHO PROMISING ("carried names only", possibly also "the afternoon list is this morning's
  movers"), WAY FAIL, TRADE FAIL.

## 8. Configurations and looks

- Registered: 48. Scored on DEV by the analysts: **44 registered** (A 26, B 11, C 7) **+ 4 post-hoc** (A 2, C 2)
  = 48 looks; C's 2 rebuilds and my DEV pass (68 rows, all inside the registered cells) add none.
- To be added by the holdout pass: the 4 holdout-only rows (DA11, DA15, DA16, DB9) -> 48 registered + 4 post-hoc
  = 52 in all.
- Holdout looks before this file: 0 outcome numbers (the schema read of section 1 only). The script ran the
  holdout-only rows on DEV rows as a code-path check (with made-up stored-catalogue rows); those numbers were
  neither printed nor written.
- Caveats carried forward: 2-year history bars are survivor-biased (17 of 1,280 early names vanish later; names
  never pulled are invisible); the borrow flag and fund class are a December 2026 snapshot; the at-the-quote cost
  line is KH-04's 11:21 half-spread sample extrapolated to 12:01; `hist_gap` rows (1.2-1.4%) kept; A4's carry t
  (2.70) is below the DEV bar although its registered DEV condition (> 0) is met; the registered R950 baseline is
  about 1 point weaker on DEV than KH-04's frozen 09:50 weights (row DA3: A1 against those is +6.04, t 9.5); the
  holdout sessions were scored once each by KH-02 / KH-03 / KH-04 for other targets.
