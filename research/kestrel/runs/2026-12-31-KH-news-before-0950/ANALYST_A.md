Educational only — not financial advice

# KH-10 analyst A — lane A (ADDED RECALL), DEV block

Run 2026-12-31-20 KH, area KH-10. Written 2027-01-01 (market closed). RESEARCH ONLY.

- **Source of every number:** a bar study on **Live session bars** with live-ingested news stamps (Alpaca
  `created_at`), 16 DEV sessions 2026-10-20..2026-11-10. Not Live trades, not a Session replay, not a 2-year
  backtest. No trade form, so no R and no cost line.
- **Target:** `y` (KH-04's label, decision points to 15:00), per PREREG Amendment 1. `y1530` is a side check only.
- **Opened:** `universe10_dev.parquet` only (sha256 `4d201b942c7b`, 18,607 rows, 721 movers, 5,500 headline
  rows). Nothing under `locked/`, no purge file, no holdout file. HOLDOUT unopened.
- **Configurations scored by this analyst on DEV: 23 registered** (A1, A2, DA1, DA2, DA3, DA4 x4, DA5 x8, DA6,
  DA7, DA8, DA9, DA10, DA11) **+ 1 exploratory post-hoc** (PH-A1) = **24**. Controls that are not configurations:
  the within-session shuffle (20 seeds, three forms) and the `y1530` side check of A1 / A2.
- **Rule / config changes inside the window:** not relevant to these numbers. No trade, setup or account
  record is used; bars and news stamps are not affected by any ledger change.
- Every DEV-fitted row is **leave-one-session-out** (weight fitted on the other DEV sessions).
- Cell value = per-session PAIRED difference in recall, in percentage points (2 points = about one mover).

## 1. Failures first

1. **A1 (the gated cell) shows no lift on DEV: +0.45 point, day t 0.59, carry t 0.79.** 7 sessions up, 5 down,
   4 unchanged. Without the best day +0.08; without the top 2 days **−0.28**. One session (2026-10-23, +6.0)
   is 84% of the total. Under the +1.0 floor; nowhere near any t bar.
2. **A2 (re-order inside the top 100) is negative: −0.29 point, day t −0.34.** Worst day −8.5 (2026-11-02).
3. **The interaction (DA3) and the extreme re-order (DA11) are negative:** −0.43 and −1.15 points.
4. **A1 in names: 170 names swapped in over 16 sessions (10.6 a session) bring 24 movers; the 170 pushed out
   held 21. Net +3 movers in 16 sessions.** The headline flag re-fills a fifth of the list for a net of one
   mover every five sessions.
5. **The price facts already hold the headline names.** 34.7 of s9's top 50 already carry a headline (69%,
   against 29.6% of all eligible names); S1 raises that to 45.3 of 50. This is M0 of the PREREG: by 09:50 the
   tape has voted.
6. **Stronger baselines shrink it further:** refitted nine facts +0.55 (t 0.50, best day 91% of the total);
   tree baseline t9 **+0.19** (t 0.37). The better the price baseline, the less the headline adds.
7. **`hl_other` (news that is not results) adds +0.15 (t 0.40) and its fitted weight is NEGATIVE** (c / b =
   −0.15 on the full DEV). Whatever the flag adds on DEV sits in results headlines (`hl_res` +2.10). DEV is
   the Q3 results peak (749 `hl_res` rows; the build counted 154 on the HOLDOUT's 24 sessions), so that part
   is the piece least likely to carry over.
8. **Next-session carry (DA9) is negative:** −0.80 point.
9. **Power.** The measured sd of the per-session A1 difference is 3.0 points, so the HOLDOUT (24 sessions)
   can only see +2.0 points at the gated bar and +1.6 at the lead bar. A true lift the size of the DEV
   estimate (+0.45) cannot clear either bar.

What does hold on DEV (for balance, not a result):
- The fitted headline weight is positive and stable: c > 0 in all 16 folds (c / b 0.43 to 0.53). **W3 holds
  on DEV** (c > 0 and leave-one-out A1 > 0).
- The real flag beats a shuffled flag: with the same weight a within-session shuffled flag LOSES 1.05 points
  (20 seeds, range −2.03 to +0.08); the real A1 (+0.45) is above all 20. So the flag carries information; it
  is just information s9 mostly has already.
- The shifted-day placebo (DA8) is −0.42 with a negative fitted weight: on DEV there is no sign of the
  "newsy name" reading (M2).
- `hl_res` +2.10 (day t 2.04, carry t 3.81; DEV bar 2.92 not met on day t) and `hl_fresh` +0.82 (day t 2.38,
  11 sessions, 4 up / 0 down / 7 unchanged). Descriptive rows, 16 and 11 sessions, results season; neither
  can be a finalist, and `hl_res` sits behind the KH-29 fence.

## 2. MDE line (printed before any cell mean)

MDE = (t bar + 0.86) x sd / sqrt(sessions), in points of recall@50.

| sd source | sd | DEV 16, t 2.40 | DEV 16, t 1.71 | HOLDOUT 24, t 2.40 | HOLDOUT 24, t 1.71 |
|---|---|---|---|---|---|
| A1 real (DEV per-session differences) | 3.01 | 2.45 | 1.93 | **2.00** | **1.58** |
| A1 shuffle, real weight (c / b 0.469) | 2.99 | 2.44 | 1.92 | 1.99 | 1.57 |
| A1 shuffle, weight refitted on the shuffled flag | 1.14 | 0.93 | 0.73 | 0.76 | 0.60 |
| A2 real | 3.40 | 2.77 | 2.18 | 2.26 | 1.78 |
| A2 shuffle | 3.83 | 3.12 | 2.46 | 2.55 | 2.01 |

- The refitted-shuffle sd is small because the fit gives a shuffled flag about zero weight (S1 then ranks as
  s9). The honest noise for a flag that actually moves 10 names a session is the 3.0 line.
- Shuffle means: A1 with the real weight −1.05 (seed means sd 0.61); A1 refitted +0.11 (sd 0.24); A2 −2.12
  (sd 1.00). Real A1 and real A2 are above all 20 seeds of their own shuffle.

## 3. Gated cells on DEV (HOLDOUT decides; these are DEV readings)

| cell | n | sessions | level | baseline | mean diff | w/o best day | w/o top 2 | best day (share) | day t | carry t | up / down / flat |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1** recall@50(S1) − recall@50(s9) | 18,607 | 16 | 32.80 | 32.35 | **+0.45** | +0.08 | −0.28 | 2026-10-23 +6.0 (84%) | 0.59 | 0.79 | 7 / 5 / 4 |
| **A2** top 100 by s9, headline first, keep 50 | 18,607 | 16 | 32.06 | 32.35 | **−0.29** | −0.60 | −0.93 | 2026-10-22 +4.3 (n/a, total < 0) | −0.34 | −0.47 | 6 / 5 / 5 |

- n = eligible name-sessions scored; 721 movers. Worst day: A1 −4.4 (2026-10-21), A2 −8.5 (2026-11-02).
- Side check, `y1530` (not a configuration): A1 +0.45 (day t 0.60), A2 −0.28 (day t −0.33). Same picture.
- A1 on the 11 sessions from 2026-10-27 (the span of DA8 / `hl_fresh`): +0.31 (day t 0.37).

Per-session A1 / A2 (points): `analyst_a/da10_levels_per_session.csv`.

| session | movers | hits s9 | hits S1 | hits A2 | A1 | A2 | names swapped (S1) |
|---|---|---|---|---|---|---|---|
| 2026-10-20 | 47 | 10 | 10 | 10 | 0.00 | 0.00 | 11 |
| 2026-10-21 | 45 | 18 | 16 | 16 | −4.44 | −4.44 | 13 |
| 2026-10-22 | 46 | 11 | 12 | 13 | +2.17 | +4.35 | 13 |
| 2026-10-23 | 50 | 13 | 16 | 15 | +6.00 | +4.00 | 11 |
| 2026-10-26 | 42 | 12 | 12 | 11 | 0.00 | −2.38 | 12 |
| 2026-10-27 | 41 | 21 | 22 | 21 | +2.44 | 0.00 | 7 |
| 2026-10-28 | 40 | 22 | 22 | 22 | 0.00 | 0.00 | 3 |
| 2026-10-29 | 43 | 16 | 17 | 17 | +2.33 | +2.33 | 7 |
| 2026-10-30 | 39 | 13 | 15 | 13 | +5.13 | 0.00 | 9 |
| 2026-11-02 | 47 | 12 | 10 | 8 | −4.26 | −8.51 | 14 |
| 2026-11-03 | 44 | 20 | 19 | 19 | −2.27 | −2.27 | 11 |
| 2026-11-04 | 49 | 15 | 16 | 15 | +2.04 | 0.00 | 11 |
| 2026-11-05 | 47 | 5 | 6 | 6 | +2.13 | +2.13 | 8 |
| 2026-11-06 | 48 | 20 | 19 | 18 | −2.08 | −4.17 | 12 |
| 2026-11-09 | 44 | 10 | 10 | 11 | 0.00 | +2.27 | 13 |
| 2026-11-10 | 49 | 12 | 11 | 13 | −2.04 | +2.04 | 15 |

## 4. Descriptive rows on DEV (no gate; none can be a finalist)

"Share" = best day / total, shown only when the total is positive. DEV rows are never marked (DEV bar 2.92).

| row | what | n | sessions | level | baseline | mean diff | w/o best | w/o top 2 | best day (share) | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DA1 | nine facts + `hl_any` against nine facts, both refitted | 18,607 | 16 | 33.95 | 33.40 | +0.55 | +0.05 | −0.43 | 10-23 (91%) | 0.50 | 0.62 |
| DA2 | tree t9 + `hl_any` against t9 | 18,607 | 16 | 35.50 | 35.32 | +0.19 | +0.03 | −0.13 | 10-28 (83%) | 0.37 | 0.46 |
| DA3 | S1 + `hl_any` x s9 | 18,607 | 16 | 31.92 | 32.35 | −0.43 | −0.75 | −1.09 | 10-22 (n/a) | −0.48 | −0.69 |
| DA4 | A1 at recall@25 | 18,607 | 16 | 23.16 | 22.53 | +0.63 | +0.22 | −0.06 | 11-09 (67%) | 0.80 | 0.64 |
| DA4 | A2 at recall@25 (top 50, keep 25) | 18,607 | 16 | 22.89 | 22.53 | +0.36 | −0.07 | −0.38 | 11-09 (119%) | 0.39 | 0.34 |
| DA4 | A1 at recall@100 | 18,607 | 16 | 44.10 | 43.18 | +0.91 | +0.38 | −0.08 | 10-21 (61%) | 0.81 | 1.43 |
| DA4 | A2 at recall@100 (top 200, keep 100) | 18,607 | 16 | 42.75 | 43.18 | −0.44 | −1.12 | −1.83 | 10-27 (n/a) | −0.32 | −0.53 |
| DA5 | `hl_strict` (09:30 batch left out) | 18,607 | 16 | 32.77 | 32.35 | +0.42 | −0.09 | −0.46 | 10-23 (119%) | 0.45 | 0.53 |
| DA5 | `hl_on` (overnight) | 18,607 | 16 | 32.33 | 32.35 | −0.02 | −0.71 | −1.09 | 10-30 (n/a) | −0.03 | −0.03 |
| DA5 | `hl_pm` (pre-market) | 18,607 | 16 | 33.20 | 32.35 | +0.84 | +0.37 | −0.09 | 10-23 (59%) | 0.99 | 1.41 |
| DA5 | `hl_open` (09:30-09:50) | 18,607 | 16 | 32.20 | 32.35 | −0.15 | −0.16 | −0.17 | 10-20 (n/a) | −1.00 | −1.17 |
| DA5 | `hl_n` (0-3) | 18,607 | 16 | 32.07 | 32.35 | −0.28 | −0.45 | −0.64 | 11-09 (n/a) | −0.55 | −0.60 |
| DA5 | `hl_res` (results headline) | 18,607 | 16 | 34.45 | 32.35 | **+2.10** | +1.75 | +1.39 | 10-27 (22%) | 2.04 | 3.81 |
| DA5 | `hl_other` (not results) | 18,607 | 16 | 32.50 | 32.35 | +0.15 | −0.01 | −0.17 | 10-30 (106%) | 0.40 | 0.60 |
| DA5 | `hl_fresh` | 12,955 | 11 | 35.18 | 34.35 | +0.82 | +0.65 | +0.47 | 10-30 (28%) | 2.38 | 2.91 |
| DA6 | A1 lists against `y_pct` | 18,607 | 16 | 13.38 | 12.89 | +0.49 | +0.21 | −0.10 | 10-22 (59%) | 0.66 | 0.81 |
| DA7 | A1 lists, common-stock movers only (615 of 721) | 18,607 | 16 | 36.17 | 34.98 | +1.19 | +0.81 | +0.46 | 10-23 (37%) | 1.53 | 2.22 |
| DA8 | PLACEBO: `hl_any` of 5 sessions earlier | 12,955 | 11 | 33.94 | 34.35 | −0.42 | −0.46 | −0.51 | 10-27 (n/a) | −1.48 | −2.27 |
| DA9 | today's S1 top 50 on the NEXT session's movers | 17,376 | 15 | 5.93 | 6.72 | −0.80 | −1.28 | −1.57 | 10-22 (n/a) | −1.01 | −1.18 |
| DA10 | levels: recall@50 of s9 minus random (50 / eligible) | 18,607 | 16 | 32.35 | 4.31 | +28.05 | +26.55 | +25.11 | 10-28 (11%) | 9.45 | 9.80 |
| DA11 | all headline names first in s9 order, keep 50 | 18,607 | 16 | 31.20 | 32.35 | −1.15 | −1.52 | −1.92 | 10-22 (n/a) | −0.97 | −1.78 |

- DA10 levels: recall@50 s9 32.35 / S1 32.80 / random 4.31; precision@50 s9 28.75% / S1 29.12% / base rate
  3.88%. Names swapped a session: S1 10.6, A2 14.3.
- Full-DEV fitted ratios c / b: `hl_any` 0.469; `hl_strict` 0.508; `hl_on` 0.263; `hl_pm` 0.538; `hl_open`
  0.023; `hl_n` 0.205 per item; `hl_res` 1.435; `hl_other` −0.151; `hl_fresh` 0.577; shifted-day −0.128.
  DA2: 0.307 on t9. DA3: s9 0.820, `hl_any` 1.775, product +0.501 (headline counts for less at low s9).
- `hl_open` moves a name on one session in 16 (weight about zero): the 09:30 batch carries nothing here.
- DA7 reads better than A1 (+1.19) when only common-stock movers are counted (615 of 721). 16 sessions,
  day t 1.53; a description, and the reason for the gap was not examined.

**Exploratory, post-hoc (1, counted, cannot be a finalist) — PH-A1, mover rate by s9 rank band** (all 16 DEV
sessions pooled; `code/analyst_a_posthoc.py`):

| s9 rank | no headline: n / movers / rate | headline: n / movers / rate |
|---|---|---|
| 1-50 | 245 / 39 / 15.9% | 555 / 191 / 34.4% |
| 51-100 | 424 / 32 / 7.5% | 376 / 46 / 12.2% |
| 101-200 | 1,038 / 57 / 5.5% | 562 / 41 / 7.3% |
| 201+ | 11,400 / 215 / 1.9% | 4,007 / 100 / 2.5% |

- This is why the re-order fails: a headline name at rank 51-100 (12.2%) is a mover LESS often than a
  no-headline name already inside the top 50 (15.9%). A headline lifts a name's odds inside every band, but
  not by enough to jump a band.
- The one place the flag separates strongly is INSIDE the top 50 (34.4% against 15.9%), which changes who is
  in a shorter list, not who is in the 50. That is a different question (a rank inside the list) and is not
  registered here; a lead for a later pre-registration at most, and next to the KH-29 fence.

## 5. Decisions made without asking (unattended run)

1. **DA6** = the A1 lists (weight fitted on `y`) counted against `y_pct`. No new weight: PREREG's freeze list
   has no DA6 weight.
2. **DA9** denominator = the next session's full mover count; a name not eligible next session counts as a
   miss; 15 sessions (the last DEV session has no next session in its block).
3. **`hl_n`** enters as one number 0-3 (one weight). **DA3** uses the raw product `hl_any` x s9.
4. **`hl_fresh` and DA8** are fitted and scored on the 11 DEV sessions from 2026-10-27, against s9 on the
   same 11 sessions.
5. **Shuffle control** printed two ways (weight refitted on the shuffled flag; real full-DEV weight with the
   shuffled flag) because the first gives a flag that moves no names.
6. **Carry t** uses 3 session lags (PREREG section 7); KH-06's code used 5.
7. Fit = `LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)` (KH-04 `fit_lr`) on the raw s9 logit and the
   0 / 1 flag, scikit-learn 1.10.0 (prints a rename notice for `C`; same fit).

## 6. Exact frozen spec recommended for the HOLDOUT (lane A)

**A1 (gated).**
- S1 = s9 + **0.468539** x `hl_any` (full-DEV fit on 16 sessions, 18,607 rows, 721 movers: intercept
  −0.170990, b = 1.060086, c = 0.496692; the ratio c / b is the only number that matters for the ranking).
- Baseline arm = `s9` as built (builder's column; its top 50 equals `s9_rank` <= 50 on every DEV session).
- Per session: sort eligible names by score descending, ties by symbol A-Z; top 50; recall = movers (`y`)
  in the list / movers that session, in points; value = recall(S1) − recall(s9). 24 HOLDOUT sessions.
- Gate as PREREG section 8: >= +1.0 point, day t and carry t (Newey-West, 3 lags) >= 2.40; W2-W6.

**A2 (gated, no fitted number).** Names with `s9_rank` <= 100; `hl_any` names first, each group in `s9_rank`
order; keep 50; same recall and difference.

**Descriptive weights to freeze with it** (`analyst_a/candidate_coefs.json`; the freeze script's own fit is
binding, this file is the cross-check):
- DA1: nine percentile facts refitted, with and without `hl_any` (16 sessions).
- DA2: 0.920330 x t9 + 0.282252 x `hl_any`. DA3: 0.819585 x s9 + 1.775084 x `hl_any` + 0.501062 x product.
- DA5 (b on s9, c on the fact): `hl_strict` 1.058941 / 0.537598; `hl_on` 1.114396 / 0.293554; `hl_pm`
  1.072623 / 0.577260; `hl_open` 1.136990 / 0.026078; `hl_n` 1.077345 / 0.220613; `hl_res` 0.889670 /
  1.276358; `hl_other` 1.137731 / −0.171892; `hl_fresh` 1.170236 / 0.675717 (11 sessions).
- DA8: 1.220594 x s9 − 0.156155 x shifted flag (11 sessions).
- DA4, DA6, DA7, DA9, DA10, DA11 use S1 / s9 and no further number.

**What to expect, said before the score.** DEV gives +0.45 point with an sd of 3.0. On 24 sessions the gated
bar needs about +2.0 and the lead bar about +1.6. The most likely HOLDOUT reading for lane A is **"FAIL — no
lift over the price facts (effects above about 2 points ruled out)"**. The HOLDOUT has far fewer results
headlines than DEV, and the results headlines are where the DEV gain sits, so a smaller number than DEV would
be no surprise. The cell is still scored once, as registered.

## 7. Files

- `code/analyst_a_recall.py` (sha256 first 12: `63cc0c724e23`), `code/analyst_a_posthoc.py`
- `analyst_a/lane_a_dev_rows.csv` (23 rows, all statistics), `analyst_a/lane_a_dev_per_session.csv`,
  `analyst_a/da10_levels_per_session.csv`, `analyst_a/a1_loso_folds.csv`,
  `analyst_a/candidate_coefs.json`, `analyst_a/lane_a_dev_summary.json`,
  `analyst_a/posthoc_rate_by_band.csv`
- Re-run: `/home/user/kh10-scratch/venv/bin/python code/analyst_a_recall.py` (about 1 minute), then
  `code/analyst_a_posthoc.py`.
- Alpaca requests by this analyst: 0. MarcoFlow: 0. No git add / commit / push by this analyst.
