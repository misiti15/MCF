Educational only — not financial advice

# KQ-05 dealer gamma — skeptic 1: data and look-ahead (run 2026-12-30-KQ)

Job: try to break the results through the data. Code `code/skeptic_1.py` (own regression, own Newey-West, own trade
loop), output `results/skeptic_1.json`, probe output `results/skeptic_1_probe.json`. This note measures; it proposes
no live switch or gate (rule 26).

## Numbers first

| check | result |
|---|---|
| Re-run of `signal.py` and analyst A / B / C scripts (DEV + HOLDOUT) in a scratch copy | signal.csv and cuts byte-identical; all 6 result json files identical (only C's time stamp differs) |
| Hashes of PREREG.md and signal.py vs PREREG.sha256 | match |
| My own code vs REPLICATION.md, primaries | A1 −0.0504 / t −3.08 (DEV), −0.0117 / t −0.83 (HOLDOUT); B1 +0.0090 / +0.23, −0.0174 / −0.39; C1 lift +2.72% / t 2.41, +2.42% / t 1.89: all equal |
| My own trade loop + LR8 vs analysts (A9-A12, B7-B10, both blocks) | 16 of 16 rows equal (n and avg R to 4 digits). Trade rows were NOT covered by REPLICATION.md; they are now |
| Locked block 2024-11-01..2025-02-28 | 0 bar rows, 0 OI sessions, 0 OI stamps, 0 prior sessions in it; the only date strings in the folder are the two boundary constants |
| Signal rebuilt from oi.csv.gz | 599 sessions, max difference 0.0000005, 0 sign flips |
| Does the OI count already contain the session's own trading? (post hoc P1) | no: slope of the OI centre on the session's move +0.003 (t 0.17) and +0.002 (t 0.08) in the two stamp eras, against a control slope of −0.12 (t −4.6) and −0.27 (t −7.4) |
| **Is the number in Alpaca's feed by 09:50? (probe, 1 observation)** | **no**: at 23:14 ET on 2026-12-30 the contracts expiring 12-30 still showed OI stamped 12-28 (D−2); the study used the D−1 stamp |
| Post-hoc cuts run by me | 5 (P1, P2, P3, P5, P6 below); none changes a verdict |
| API requests | 5 GET (3 contract lists, 2 dividend lists), 23:14 ET, nothing in the locked block |

**Verdict: Block A FAIL, Block B FAIL, Block C FAIL, run FAIL** under the prereg's bars. I could not break the
analysts' numbers; I found one thing that matters for any later use (finding 1) and three that move a number a
little (findings 2-4).

## Findings

### 1. The tested OI is public before the open, but this Alpaca endpoint delivers it about a day late — changes what can be claimed (no number changes)

- Evidence (probe, 2026-12-30 23:14 ET, after that session's close): 346 SPY contracts expiring 2026-12-30 were
  still listed "active"; all 256 with OI carried the stamp **2026-12-28** (total 234,299 contracts). The study's
  final value for an expired contract carries the stamp D−1 (here it would be 12-29). So the number the backtest
  used arrives in this feed only after the close of D.
- It fits the build notes: the 4 sessions excluded as "stale" show about half the OI of their neighbours
  (219 thousand vs about 400 thousand), and the probe shows 234 thousand. A live reader of this endpoint at 09:50
  would most likely see that half-size, one-publication-old count every day, i.e. the variant the prereg
  **excluded** as invalid.
- Not a look-ahead in the measurement: the clearing house publishes the D−1 count before the open of D, and
  finding 5 shows the count does not contain D's trading. The claim "known at 09:50" holds for the public number,
  not for this data source.
- One observation only (a single stale day cannot be ruled out; base rate about 1%).
- Correction: state in the run summary that the signal is "public, but not available live from the Alpaca
  contracts endpoint". Before anyone uses NGR as a feature: log the stamp at 09:25 ET for a few sessions, or name
  another OI source. No further backtest is implied by this note.

### 2. Ex-dividend days sit inside the morning-move control and ROD_pc — changes a number (small)

- `prior_close` is the raw close. On SPY's 10 ex-dividend sessions in the window (9 valid: 6 DEV, 3 HOLDOUT, all
  monthly-expiry Fridays or the Thursday before) the raw close overstates the base by 25-32 bp, which shifts g_s by
  0.25-0.60 daily standard deviations and ROD_pc by the same bp.
- Post hoc P3 (prior close minus the dividend on those days; measurement):

| test | registered | dividend-corrected |
|---|---|---|
| A1 b3, DEV | −0.0504, t −3.08 | −0.0504, t −3.08 |
| A1 b3, HOLDOUT | −0.0117, t −0.83 | −0.0113, t −0.79 |
| B1 b, DEV / HOLDOUT | +0.0090 (t 0.23) / −0.0174 (t −0.39) | +0.0102 (t 0.26) / −0.0191 (t −0.43) |
| C1 lift, DEV | +2.72%, Clark-West t 2.41 | **+2.30%, t 2.20** |
| C1 lift, HOLDOUT | +2.42%, t 1.89 | +2.44%, t 1.90 |

- The sign of ROD_pc flips on one session (2026-09-18), so one A-block trade would change side.
- Correction: none to the verdicts. Note the DEV C1 lift as +2.3% to +2.7%. A later prereg should use a
  dividend-adjusted prior close for returns (and keep the raw price against strikes).

### 3. The last-half-hour return stops at 15:59; the closing auction can be far away — changes a number on DEV only

- Registered PCL = close of the 15:59 bar. The official close (the next session's prior close) differs by 0.7 bp at
  the median, 2.3 bp at the 95th percentile, but **96 bp on 2025-04-09** (last trade 543.37, auction 548.62), one
  of the two sessions that carry the DEV A1 result.
- Post hoc P6 (return to the official close; measurement):

| | A1 b3 | A4 plain slope | sign(ROD) x LH: n, avg bp, w/o best day, best-day share, day t, w/o top 2 |
|---|---|---|---|
| DEV registered | −0.0504, t −3.08 | −0.0087, t −0.32 | 352, −3.26, −3.55, n/a, −2.57, −3.73 |
| DEV official close | −0.0773, t −3.35 | +0.0191, t +0.51 | 352, −2.60, −3.03, n/a, −1.95, −3.33 |
| HOLDOUT registered | −0.0117, t −0.83 | −0.0198, t −1.78 | 247, −2.69, −3.01, n/a, −2.30, −3.25 |
| HOLDOUT official close | −0.0162, t −1.03 | −0.0159, t −1.40 | 247, −2.46, −2.79, n/a, −2.08, −3.02 |

- The HOLDOUT A1 stays far from 1.96. The "about 3 bp against the day's move" fact is slightly weaker to the
  official close (day t −1.95 / −2.08) and the DEV paper slope changes sign because of one auction print.
- Also note: 2025-04-10's prior close is that 548.62 auction print, about 1% above the last traded price; its
  morning-move control inherits it. As registered; no fix proposed.
- Correction: keep the registered numbers; quote the reversal as "2.5-3.3 bp, day t about −2 to −2.6".

### 4. Analyst A's "fade on all days" figure was derived, not run — confirmed (post hoc P5)

- Direct run, 2-year backtest (this run's bar engine, LR8 in): DEV 352 trades, avg −0.044R, w/o best day −0.058R,
  best-day share n/a, day t −0.86, w/o top 2 days −0.072R (before cost +2.44 bp, cost 2.52 bp). HOLDOUT 247 trades,
  avg −0.063R, w/o best day −0.074R, best-day share n/a, day t −1.39, w/o top 2 −0.083R (+1.35 bp, cost 2.58 bp).
- Matches the analyst's −0.044R / −0.064R. The reversal is real in sign but smaller than the cost.

### 5. No look-ahead found in the OI stamp, in either label era — clears a risk (post hoc P1, P2)

- Test: OI-weighted centre of the strikes within ±3% of the prior close, in bp from the prior close, regressed on
  the session's own move. If the count included the session's same-day trading, the centre would follow that move.
- Control: the centre must lag the previous session's move (the count has really seen it).

| stamp era | n | control: slope on the D−1 move | slope on D's move (given D−1) | slope on the 09:50 -> close move |
|---|---|---|---|---|
| "same day (D)", 2024-03..2024-09 | 136 | −0.27, t −7.4 | +0.002, t 0.08 | −0.055, t −1.6 |
| "D−1", from 2024-09-23 | 463 | −0.12, t −4.6 | +0.003, t 0.17 | 0.000, t 0.0 |

- Rank correlation of the signal with the 09:50 -> close return: NGR +0.01 (D−1 era), −0.17 ("same day" era, n 136,
  unremarkable among 8 such numbers); ALT1 −0.00 / −0.08.
- Total OI does not grow with the size of D's move more than with D−1's (+3.8% vs +3.5% per 100 bp, t 1.9 / 1.6).
- The prereg's assumption (same number, two labels) stands. The whole HOLDOUT is in the D−1 era.

### 6. Bar labels, price points, clock changes, half days — clean (cosmetic)

- Bars are labelled by their start: the 09:30 bar has more volume than the 09:31 bar on 99.5% of sessions (median
  625 thousand vs 259 thousand shares) and its open is within $0.10 of the official open on all 630 sessions.
- `px_0950` equals the 09:49 bar close on all 630 sessions; returns start at the 09:50 bar open; the gap between
  the two is 0.15 bp at the median, 1.9 bp at most. The signal price is the last trade before 09:50:00.
- 624 full days with 391 bars and 6 half days with 211; 391 bars on both sides of all five clock changes.
  No half day among the 599 tested sessions. No valid session in March 2025 (volatility window restarts).
- Strikes vs prices: raw prices, no SPY split in the window, and the 09:50 price lies inside the listed strikes on
  all 599 sessions.
- The trailing volatility uses dividend-adjusted closes. The adjustment factors of 2024 embed later dividends
  (including those paid inside the locked block), but returns are unaffected by the factor. Cosmetic.

### 7. Costs and R — correct as registered (cosmetic notes)

- One checked trade (2026-04-06, long, entry 657.88, time exit), per 100 shares: entry $6.58 + market exit $6.59 +
  SEC $1.36 + TAF $0.02 + CAT $0.01 = $14.55 = 2.21 bp. Time-exit cost averages 2.00 bp in 2024, 2.00 bp in 2025,
  2.16 bp in 2026 (the fee table starts in 2025 and the SEC fee in April 2026, as the prereg says).
- 1R: median stop distance 20.7 bp (Block A) and 59.0 bp (Block B). Median cost = 11% of 1R in Block A, 3.6% in
  Block B. Sensible; Block A is cost-heavy by construction (29-minute hold).
- Decisions use the bar before the entry bar (15:29 close -> 15:30 open; 11:59 close -> 12:00 open). No entry at
  or before 09:50.

### 8. Family check — confirmed (cosmetic)

- The 18 HOLDOUT p-values sorted: C4 0.027, B3 0.029, C5 0.032, C7 0.089, A11 0.151, C3 0.181, C2 0.182, A2 0.308,
  the rest above 0.47. Benjamini-Hochberg thresholds at q 0.10: 0.0056, 0.0111, 0.0167, ... No survivor.
- C2-C5 enter with one-sided p-values and the others with two-sided ones; with two-sided values the answer is the
  same.
- `results/B_holdout.md` has a section added by hand after the run (it says so). No number in it differs.

### 9. What I could not check (cosmetic)

- Order of events ("blind" pre-registration): file times put PREREG.md at 04:05 UTC and all analyst results at
  04:08 UTC. The hashes match, but file times cannot prove the order. I ran no git commands.
- The live-feed timing (finding 1) rests on one evening.
- Odd prints inside 1-minute highs and lows (the Block C range target) cannot be checked from bars alone.

## Post-hoc cuts run by me (5; none registered, none used for a verdict)

| id | what | where |
|---|---|---|
| P1 | OI centre and largest-OI strike vs the session's move, by stamp era, with control and OI-level regression | finding 5 |
| P2 | rank correlation of NGR / ALT1 with the 09:50 -> close return, by stamp era | finding 5 |
| P3 | three primaries with a dividend-corrected prior close, both blocks | finding 2 |
| P5 | fade of the day's move 15:30 -> 15:59 on all valid days, LR8 in | finding 4 |
| P6 | A1, A4 and sign(ROD) x LH to the official close, both blocks | finding 3 |

(P4 was planned and not run.) The HOLDOUT was read again by P1-P3, P5 and P6; these are diagnostics and cannot
lift a verdict.

## Verdict under the prereg's bars

| block | verdict | why |
|---|---|---|
| A | **FAIL** | HOLDOUT A1 t −0.83 (needs 1.96 / 2.39); designated trade A10 −0.168R, w/o best day −0.209R; no secondary survives |
| B | **FAIL** | HOLDOUT B1 t −0.39, sign opposite to DEV; designated trade B9 −0.082R; B3 (p 0.029) is 92% one session and does not survive |
| C | **FAIL** | HOLDOUT Clark-West t 1.89 (1.90 dividend-corrected) against 1.96 / 2.39; no secondary survives |
| run | **FAIL** | no block passes or is promising. Not INFRA: data, code and costs hold up |

## What the results do support

1. The same-day-expiry OI count is a clean, pre-open public number in both stamp eras, and the build is
   reproducible to the last digit.
2. A small day-size association, same sign on both blocks: high NGR -> smaller 09:50 -> close range (coefficient
   −0.107 DEV, −0.144 HOLDOUT; lift +2.3% to +2.7% DEV, +2.4% HOLDOUT; HOLDOUT lift w/o best day +1.4%, w/o top 2
   +1.0%; signal model better on 50% of days). Below the registered bar, and it needs an OI source that this
   endpoint does not provide live (finding 1). At most a note for the feature list, for the owner to consider.
3. No direction information: NGR does not separate afternoon momentum from reversal in any registered form.
4. The last half hour of SPY leaned 2.5-3.3 bp against the day's move in both blocks, which is below the LR8 cost
   (fade on all days −0.044R DEV / −0.063R HOLDOUT). Knowledge, not a trade.

## Files

- `code/skeptic_1.py` — `checks` (from files on disk) and `probe` (5 GET requests)
- `results/skeptic_1.json` — every number above
- `results/skeptic_1_probe.json` — the OI-stamp probe
- `data/skeptic1_dividends.json` — 10 SPY ex-dividend dates and amounts used in P3
- `SKEPTIC_1.md` — this note
