Educational only — not financial advice

# KH-08 Move-rich days — NOTES (scored once, 2027-01-02, WK-05 weekend resume)

**Verdict: FAIL by the letter, with a useful measurement.** The number of big moves a session will hold CAN be
ranked at 09:50, but the plain "how many names were already busy in the first 20 minutes" count does it; the 34-fact
model does not beat that count by the registered bar. Stock-specific count (T2): close to PROMISING, not there.

Source of every number: **2-year history bars + Live session bars (bar-built counts)**. No trade, no Live journal,
no R of any setup or account. HOLDOUT = 141 sessions 2026-06-01..12-23 (88 on 2-year history bars, 53 on Live session
bars), scored ONCE after `FROZEN.md` was pushed (commit 7a958b4b5). DEV-score = 175 sessions (2-year history bars).
Rule / data context inside the window: bar tier changes 2026-10-06; short packs 12-02 and 12-15 and the 11-27
half-day are excluded. No MCF rule change matters here (no trades are read).

## 1. The answer in plain words

- **All names (T1, count of eligible names with a 0.86-ATR move after 09:50; median 71 a session on the holdout).**
  Rank correlation of forecast and actual: model 0.62, first-20-minute count (B4) 0.50, yesterday's count 0.36.
  Forecast error: model 0.551, B4 0.551 (ratio 1.000). The model is better on the 2-year tier (ratio 0.958) and
  WORSE on the Live tier (1.074). **FAIL.**
- **Stock-specific (T2, common stocks, SPY's part of the move removed; median 71).** Rank correlation: model 0.78,
  B4 0.64. Error ratio 0.899 (bar 0.90), but the day t of the gain is 1.51 (PASS needs 2.5, PROMISING 1.65).
  Positive without its best day and without its top 2, best-day share 15%, positive in both tiers (2-year tier t
  2.32, Live tier t 0.35). **FAIL by the letter, one step under PROMISING.**
- **Registered wording (section 8):** "the count is forecastable at 09:50 by B4 alone; the other facts add nothing
  measurable" (B4's own rank correlation is 0.50 / 0.64, above the 0.40 line, and F is not PASS).
- **It is not just index volatility.** With SPY's opening range, prior-day range and ATR taken out, the forecast
  still ranks the count: partial rank correlation 0.51 (T1) and 0.68 (T2); bar 0.21. The stock-specific count is
  MORE forecastable than the plain one, so mechanism M5's "T1 only restates market volatility, T2 is harder" is
  wrong on this data.

## 2. Gated cells (HOLDOUT, F = ridge alpha 100 on 34 facts, vs N* = B4)

| target | Spearman F / N* | MAE F / N* | ratio | mean d | day t (NW 5) | NW 0 / NW 10 | 95% block bootstrap | w/o best day | w/o top 2 | best-day share | 2-year tier d (t) | Live tier d (t) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 N_atr | 0.616 / 0.501 | 0.5509 / 0.5508 | 1.000 | −0.0001 | −0.00 | −0.00 / −0.00 | −0.045 .. +0.056 | −0.008 | −0.016 | n/a (sum <= 0) | +0.024 (0.76) | −0.039 (−0.89) | FAIL |
| T2 N_own | 0.781 / 0.643 | 0.3671 / 0.4086 | 0.899 | +0.0415 | 1.51 | 1.64 / 1.56 | −0.008 .. +0.097 | +0.035 | +0.030 | 15% | +0.054 (2.32) | +0.021 (0.35) | FAIL (PROMISING needs day t 1.65) |

d = abs error of N* minus abs error of F on ln(1 + count), per session; positive = F better. Spearman after
dropping the 1 / 2 most helpful sessions: T1 0.608 / 0.600, T2 0.777 / 0.772. Smallest correlation this block can
tell from zero at 2.5: about 0.21. Study verdict = the better of T1 / T2 = FAIL.

## 3. All rows, failures first (HOLDOUT; same configurations as DEV, nothing new)

| forecast rule | T1 MAE | T1 Spearman | T2 MAE | T2 Spearman |
|---|---|---|---|---|
| B1 yesterday's count | 0.747 | 0.36 | 0.533 | 0.55 |
| B0 trailing-60 median | 0.702 | 0.07 | 0.604 | −0.05 |
| B2 5-session mean | 0.676 | 0.31 | 0.521 | 0.43 |
| B3 HAR (1 / 5 / 20 sessions) | 0.640 | 0.37 | 0.472 | 0.56 |
| B5 persistence + first-20-minute count + 3 facts | 0.565 | 0.54 | 0.376 | 0.74 |
| **B4 first-20-minute count + trailing gap (N\*)** | 0.551 | 0.50 | 0.409 | 0.64 |
| **F ridge alpha 100, 34 facts** | 0.551 | 0.62 | 0.367 | 0.78 |

DEV-score (175 sessions), for comparison: T1 F 0.528 vs B4 0.555 (ratio 0.952, day t 1.08); T2 0.356 vs 0.378 (0.943,
day t 0.78). Other models on DEV (T1 / T2 MAE): ridge 1 0.596 / 0.394, ridge 10 0.557 / 0.366, Poisson 0.695 / 0.437,
tree 0.563 / 0.412; shock week dropped 0.530 / 0.354 (under the 2% rule, kept). Full tables: `results/dev.json`,
`results/holdout.json`.

**Mechanisms (section 1).** M1 volatility clusters: weak; yesterday's count and the HAR mix beat the trailing median
but sit far behind the morning count. M2 first 20 minutes: carried, it is the whole forecast. M3 earnings batches: not
seen; C6 rank correlation of the T2 error with the number of names reporting since the prior close −0.05 (132 of 141
sessions have reporters). M4 macro days: not seen; without the 4 FOMC days the ratios are 1.02 (T1) and 0.91 (T2).
M5: falsified as written (section 1 above).

**Single facts (A6, DEV-score, description; Bonferroni bar 0.236).** Rank correlation with the count, T1 / T2: busy
names in the first 20 minutes 0.51 / 0.60; spread of first-20-minute moves 0.48 / 0.56; median opening range 0.47 /
0.54; median relative volume 0.39 / 0.42; gap spread 0.31 / 0.34; SPY ATR level −0.30 / −0.41 (a high ATR level
means FEWER ATR-sized moves: the unit is self-normalising); SPY opening range 0.21 / 0.08; VIXY gap 0.02 / −0.07.

## 4. Usefulness views (C1-C6, HOLDOUT; none is a gated cell)

| view | T1 | T2 |
|---|---|---|
| C1 same third as the actual count (33% by chance): F / N* | 55.3% / 51.1% (paired t 0.98) | 63.8% / 61.0% (0.85) |
| C2 of sessions F ranks in its own top fifth, share truly in the top fifth (base 22% / 21%): F / N* | 51.7% of 29 / 47.4% of 19 | 52.9% of 34 / 57.7% of 26 |
| C3 partial rank correlation given 3 SPY volatility facts: F / N* | 0.51 / 0.41 | 0.68 / 0.57 |
| C4 F vs B5: mean d, day t | +0.014, 0.86 | +0.009, 0.73 |
| calibration slope (actual on forecast; 1 = right) | 1.01 | 1.11 |
| Poisson deviance drop vs N* | 13.8 | 4.4 |
| share version (forecast vs count / eligible names) Spearman | 0.62 | 0.78 |

Thirds and fifths only score the forecast. No label is emitted, stored or proposed.

**C5 units check (F's recipe on the other two counts, each against its own best naive baseline).**
- T3, % moves (4.19%; N* = 5-session mean): Spearman 0.74, MAE ratio 0.906, day t 1.90, w/o best day +0.030, w/o top
  2 +0.025, best-day share 14%, both tiers positive: PROMISING-level numbers.
- T4, moves that clear 2R after the LR8 round trip (a label on bars, 1R = 0.25 ATR14; median 493 names a session;
  N* = HAR): Spearman 0.56, MAE ratio 0.82, day t 3.53 (NW 0 / 10: 3.55 / 4.18), bootstrap +0.027..+0.099, w/o best
  day +0.058, w/o top 2 +0.053, best-day share 8%, 2-year tier t 2.81, Live tier t 2.41: every PASS number is met.
  It is a secondary row, not a gated cell, so it does not change the verdict. Its baseline is also the weakest (the
  first-20-minute count is a poor baseline for T4: MAE 0.417), and against B5 the gain is smaller (day t 2.11).

## 5. Configurations and deviations

- **59 configurations, as registered: A 34, B 14, C 11. Post hoc: 0.** One holdout pass (`code/holdout.py` refuses a
  second). Gated cells: 2. Across all 59 the two-sided 5% Bonferroni bar is 3.34; only T4's day t (3.53) is above it.
- **Deviations (also in FROZEN.md, written before the score):** one scorer instead of three analysts and three
  skeptics (the original swarm run stopped on the usage limit with 0 configurations scored); the leak skeptic's
  raw-bar rebuild was not repeated (the build's own cut test stands: 0 changed cells on 4 packs); B4 / B5 on T2 use
  the common-stock first-20-minute count; C2 needs at least 20 earlier forecasts; C6 counts names whose reaction date
  is the session (intraday reporters left out).
- **Holdout re-use:** these 141 sessions were scored once each for other targets by KH-04 / 05 / 06 and KQ-01.
- Alpha 100 is the edge of the registered grid (1, 10, 100); nothing outside it was run.

## 6. What it is good for, and what it is not

- Allowed use (PREREG section 9): one report line, "expected opportunity today", so the Move Hunt capture rate can be
  read against how many moves there were. On this result that line needs no model: the first-20-minute busy-name
  count ranks the day at 0.50 (all names) / 0.64 (stock-specific).
- **Never a switch.** This is a count forecast only. No on / off rule, sizing dial, trade cap, sit-out or direction
  call follows from it (rule 26: regime_switch 0 of 74, daytype_1127 24 configurations FAIL, swarm1010 W4 0 of 16).
  No R of any book was cut by it, here or anywhere.
- Next (no new bars): the registered forward re-score on sessions from 2026-12-28 once there are 40 or more, recipe
  in `FROZEN.md` unchanged; T2 and T4 are the rows worth reading there.

Files: `PREREG.md`, `BUILD.md`, `FROZEN.md`, `code/kh08_score.py`, `code/dev.py`, `code/holdout.py`,
`results/dev.json`, `results/holdout.json`. No PROPOSALS.md (nothing to propose).
