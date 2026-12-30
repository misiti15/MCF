Educational only — not financial advice

# KH-04 Repeat movers — HOLDOUT result (scored once, frozen spec)

Scored 2026-12-30 with `code/freeze_holdout.py --mode holdout` (sha256 `90cc8913d3bb…`, unchanged since the freeze
commit `e2b8421d`), ranker weights `frozen/ranker_coefs.json` (sha256 `96fc00cb3c4a…`). One run; nothing re-windowed,
re-thresholded or re-run.

**Source of every number:** a bar study. DEV = 2-year history bars, 2025-04-07..2026-05-21, 280 sessions (rankers
scored on the last 175). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions: 88 on 2-year history bars + 53 on Live
session bars. Not Live trades, not a 2-year backtest. R rows: engine "KH-04 bar-return event study with costs"
(1R = 0.25 x ATR14, stop 1R, 90-minute exit, 09:51 entry). Alpaca requests: 0.

## Provisional verdict (PREREG section 7; the skeptic pass has the last word)

- **WHO: FAIL — absorbed.** Repeats are real; the 09:50 facts already carry them. A1 (P0-WHO) is −0.19 points on
  the holdout (day t −0.74; bar +1.67 and a +1.0 point size floor).
- **WHICH WAY: FAIL.** A repeat mover moves again, in no particular direction. B1 (P0-WAY) is −0.0019 ATR
  (t −0.57) against a frozen continuation direction; the sign flipped from DEV, and both are zero.
- **The measurement holds up strongly.** A5: repeat names make today's list 6.52% of the time against 3.98% for
  any eligible name (1.64 times, day t 11.6); it meets all five WHO conditions as the finalist.
- **Open reading for the skeptic.** PREREG's literal PASS line ("P0-WHO or the WHO finalist meets 1-5") would call
  WHO a PASS through A5. FROZEN.md section 5 fixed the cautious reading before the run: without A1, the verdict
  is "FAIL — absorbed". A5 is a base-rate fact, not a gain for a ranker that already sees 09:50.

## 1. The three frozen cells, DEV and HOLDOUT side by side

Values are per-session figures (A cells in percentage points, B1 in ATR units; 1R = 0.25 ATR).

| cell | block | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **A1 = P0-WHO**, recall@50 B+R − B | DEV | 197,597 | 175 | −0.03 | −0.09 | −0.14 | n/m | −0.13 |
| | HOLDOUT | 164,756 | 141 | **−0.19** | −0.25 | −0.31 | n/m | **−0.74** |
| **A5 = WHO finalist**, repeat rate − base | DEV | 51,414 | 280 | +2.16 | +2.13 | +2.09 | 1.9% | 13.68 |
| | HOLDOUT | 26,658 | 141 | **+2.54** | +2.47 | +2.40 | 3.4% | **11.57** |
| **B1 = P0-WAY**, excess e_90 (+ = continuation) | DEV | 51,385 | 280 | +0.0004 (+0.001R) | −0.0000 | −0.0004 | n/m | 0.14 |
| | HOLDOUT | 26,640 | 141 | **−0.0019 (−0.008R)** | −0.0029 | −0.0036 | n/m | **−0.57** |

- "n/m": best-day share is not meaningful where the sum of days is not positive.
- **A1 levels:** ranker B finds 23.72% of the day's movers in 50 names, B+R 23.53% (DEV 27.90% / 27.87%).
- **A5 levels:** 6.52% against 3.98%, ratio 1.64 (DEV 6.50% against 4.34%, ratio 1.50).

## 2. WHO: pass conditions

| condition | A1 (P0-WHO) | A5 (finalist) |
|---|---|---|
| 1. value > 0, day t >= 1.67 | no (−0.19, t −0.74) | yes (+2.54, t 11.57) |
| 2. > 0 without best day and top 2 days | no | yes (+2.47 / +2.40) |
| 3. > 0 on DEV and on both holdout tiers | no (DEV −0.03; 2-year bars −0.20; Live session bars −0.18) | yes (DEV +2.16; +2.16, t 8.9; +3.16, t 7.7) |
| 4. size | no (floor +1.0 point) | yes (ratio 1.64; floor 1.25) |
| 5. A6 > 0 with t >= 1.5, A4 > 0, DA9 > 0 | no (DA9-A1 −0.32, t −1.25) | yes (A6 +1.83, t 6.79; A4 +1.17; DA9-A5 +2.32, t 12.1) |

Supporting rows:

| row | block | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t | note |
|---|---|---|---|---|---|---|---|---|---|
| A6 matched repeat rate | DEV | 49,371 | 280 | +1.36 | +1.31 | +1.27 | 3.5% | 7.24 | 6.44% vs 5.09%, ratio 1.27 |
| | HOLDOUT | 26,187 | 141 | +1.83 | +1.74 | +1.65 | 5.5% | 6.79 | 6.45% vs 4.62%, ratio 1.40 |
| A4 % label, recall@50 B+R − B | DEV | 197,597 | 175 | +0.29 | +0.21 | +0.17 | 27% | 1.21 | |
| | HOLDOUT | 164,756 | 141 | **+1.17** | +1.11 | +1.06 | 5.7% | **4.39** | 55.05% vs 53.88% |
| A3 recall@50 B+H+R − B+H | DEV | 197,597 | 175 | +0.08 | −0.01 | −0.07 | 118% | 0.34 | |
| | HOLDOUT | 164,756 | 141 | +0.53 | +0.47 | +0.42 | 12% | 2.23 | 24.39% vs 23.87% |
| DA9 A1 without leveraged / inverse funds | DEV | 190,331 | 175 | +0.13 | +0.07 | +0.02 | 46% | 0.53 | |
| | HOLDOUT | 157,586 | 141 | −0.32 | −0.37 | −0.42 | n/m | −1.25 | |
| DA9 A5 without leveraged / inverse funds | DEV | 49,151 | 280 | +2.07 | +2.04 | +2.01 | 1.9% | 14.04 | ratio 1.48 |
| | HOLDOUT | 25,398 | 141 | +2.32 | +2.25 | +2.20 | 3.6% | 12.09 | ratio 1.59 |
| C2 extra movers in the top 50 (B+R − B) | DEV | 197,597 | 175 | −0.01 | −0.04 | −0.06 | n/m | −0.11 | precision 24.93% vs 24.95%, base 4.07% |
| | HOLDOUT | 164,756 | 141 | −0.08 | −0.11 | −0.14 | n/m | −0.66 | precision 21.59% vs 21.74%, base 3.98% |

- **A4 and A3 turned up on the holdout, A1 did not.** A4 (movers ranked in % instead of ATR) is +1.17 points
  (t 4.39) and A3 is +0.53 (t 2.23). Neither cleared the DEV bar (t 1.21 and 0.34), so neither is a finalist and
  neither can pass. Read with care: A4's % target mostly picks high-ATR% names (recall 55%), a different list
  from the ATR-ranked catalogue. It is a lead for a separate pre-registration, not a result.
- A1 is negative on DEV, on the holdout, on both tiers and without leveraged funds: four agreeing zeros.

Repeat rate by lag, count and list (base 4.34% DEV, 3.98% HOLDOUT):

| group | DEV n | DEV rate | DEV ratio | DEV day t | HOLDOUT n | HOLDOUT rate | HOLDOUT ratio | HOLDOUT day t | HOLDOUT lift w/o best / top 2 |
|---|---|---|---|---|---|---|---|---|---|
| member at lag 1 | 12,232 | 10.89% | 2.51 | 14.4 | 6,338 | 11.05% | 2.78 | 12.1 | +6.87 / +6.72 |
| member at lag 2 | 12,042 | 7.72% | 1.78 | 9.3 | 6,258 | 8.11% | 2.04 | 6.4 | +3.77 / +3.49 |
| member at lag 3 | 11,915 | 6.35% | 1.46 | 6.2 | 6,194 | 5.77% | 1.45 | 3.8 | +1.59 / +1.41 |
| member at lag 4 | 11,849 | 6.08% | 1.40 | 5.0 | 6,173 | 5.30% | 1.33 | 3.3 | +1.13 / +0.99 |
| member at lag 5 | 11,847 | 5.36% | 1.24 | 3.7 | 6,134 | 4.82% | 1.21 | 2.6 | +0.73 / +0.65 |
| count 0 | 244,949 | 3.88% | 0.90 | −13.6 | 138,098 | 3.50% | 0.88 | −11.8 | |
| count 1 | 44,286 | 5.78% | 1.33 | 10.6 | 22,827 | 5.98% | 1.50 | 10.4 | +1.93 / +1.86 |
| count 2 | 6,001 | 9.01% | 2.08 | 9.4 | 3,297 | 8.30% | 2.09 | 6.6 | +4.12 / +3.94 |
| count 3+ | 1,127 (253 s.) | 17.0% | 3.9 | 7.5 | 534 (131 s.) | 15.0% | 3.8 | 4.7 | +10.3 / +9.7 |

- **The list (DA3 / C1):** 189 names a session (16.2% of eligible) hold 26.5% of the day's movers, +10.2 points
  over the list's share (t 11.6; DEV 184 names, 26.3%, +8.7, t 13.7). Yesterday's list alone: 45 names (3.9%)
  hold 10.6% (+6.8 points, t 12.3; DEV 10.6%).
- **By tier (DA12):** A5 is +2.16 points on 2-year history bars (88 sessions, ratio 1.54, t 8.9) and +3.16 on
  Live session bars (53 sessions, ratio 1.80, t 7.7). A6: +1.32 (t 4.3) and +2.67 (t 5.5).
- **CAT95 (DA6):** A5 +2.61 points (7.16% vs 4.55%, ratio 1.57, t 11.7; DEV +2.26).
- **Earnings (DA12):** inside an earnings window (884 repeat rows, 116 sessions) every name is a likely mover:
  29.0% for repeats against 25.1% for all names there (ratio 1.15, t 1.9). Outside: 5.84% against 3.56%
  (ratio 1.64, t 10.6). The repeat effect is not an earnings effect.
- **Stored Live Move Hunt catalogue (DA13):** names on a stored list in the prior 5 stored sessions are on the
  stored list today 7.16% of the time against 3.44% (ratio 2.08, +3.72 points, w/o best +3.53, w/o top 2 +3.35,
  best-day share 8.3%, t 7.9; 4,979 rows, 29 sessions 2026-11-05..12-23). Caveats: the stored file mixes sets
  (`all` on 15 of the 29 sessions, other sets on the rest), is decided from 09:35 and has date gaps.
- **Post-hoc, without `hist_gap` rows:** A1 −0.15 (t −0.56); A5 +2.46 (t 11.7). No change.

## 3. WHICH WAY: pass conditions for B1 (frozen direction: continuation)

| condition | result |
|---|---|
| 1. DEV \|t\| >= 1.5 and holdout t >= 1.67 with the DEV sign | no (DEV t 0.14; holdout t −0.57, opposite sign) |
| 2. same sign without best day / top 2 days, best-day share < 50% | no |
| 3. same sign on both tiers; own hedged move t >= 1.5; raw move same sign | no (2-year bars −0.0004, t −0.08; Live session bars −0.0044, t −0.91; own hedged −0.0034, t −0.93; raw −0.0040) |
| 4. beats the ordinary-move control (DB8) and holds at the 09:55 entry (DB9) | no (−0.0023, t −0.76; −0.0020, t −0.60) |
| 5. tradable after LR8-strict on one side | no (table below) |

Trade form T-CONT, avg R per session-mean (per-trade average in brackets):

| side | block | n | sessions | before costs | after LR8 | after LR8-strict | strict w/o best day | strict w/o top 2 | strict day t |
|---|---|---|---|---|---|---|---|---|---|
| long | DEV | 24,896 | 280 | +0.035 | −0.026 | −0.092 | −0.100 | −0.106 | −3.68 |
| long | HOLDOUT | 13,027 | 141 | −0.051 | −0.110 | **−0.169** (−0.167) | −0.176 | −0.183 | −5.99 |
| short, easy to borrow and not restricted | DEV | 21,463 | 280 | −0.041 | −0.101 | −0.165 | −0.170 | −0.174 | −6.78 |
| short, easy to borrow and not restricted | HOLDOUT | 11,614 | 141 | −0.001 | −0.058 | **−0.112** (−0.114) | −0.120 | −0.127 | −3.38 |
| short, all names (beside) | HOLDOUT | 13,613 | 141 | +0.003 | −0.054 | −0.110 | −0.119 | −0.127 | −3.43 |

- Costs on the holdout: mean 0.059R LR8 / 0.118R LR8-strict (long), 0.057R / 0.111R (short); median quote
  2.5 bp LR8 / 5.9 bp LR8-strict. Stop rate 45% long, 42% short. Best-day share is not defined (negative totals).
- **The DEV "longs lose less" drift reversed** (long before costs +0.035R on DEV, −0.051R on the holdout; short
  −0.041R, then −0.001R). It was market drift, not a repeat effect.

Descriptive rows for B1 (ATR units, HOLDOUT; DEV beside):

| row | HOLDOUT n | avg | w/o best | w/o top 2 | day t | DEV avg (day t) |
|---|---|---|---|---|---|---|
| lag 1 | 6,334 | −0.0027 | −0.0053 | −0.0069 | −0.40 | +0.0035 (0.56) |
| lag 2 | 5,572 | +0.0033 | +0.0018 | +0.0002 | 0.50 | +0.0053 (1.08) |
| lag 3 | 5,154 | +0.0053 | +0.0037 | +0.0022 | 0.82 | −0.0086 (−1.65) |
| lag 4 | 4,909 | −0.0148 | −0.0160 | −0.0171 | −2.26 | −0.0040 (−0.84) |
| lag 5 | 4,671 | −0.0017 | −0.0031 | −0.0045 | −0.22 | +0.0031 (0.55) |
| CNT5 = 1 | 22,812 | −0.0016 | −0.0025 | −0.0032 | −0.48 | −0.0008 (−0.30) |
| CNT5 = 2 | 3,294 | −0.0037 | −0.0053 | −0.0068 | −0.50 | +0.0014 (0.23) |
| CNT5 = 3+ (131 sessions) | 534 | −0.0078 | −0.0143 | −0.0209 | −0.35 | **+0.0348 (2.09)** |
| without leveraged / inverse funds | 25,380 | −0.0020 | −0.0030 | −0.0037 | −0.58 | +0.0007 (0.28) |
| cost tier low | 21,805 | −0.0041 | −0.0051 | −0.0058 | −1.13 | +0.0003 (0.12) |
| cost tier high | 4,835 | +0.0083 | +0.0066 | +0.0052 | 1.49 | +0.0014 (0.33) |
| inside an earnings window (116 sessions) | 884 | +0.0070 | −0.0016 | −0.0084 | 0.20 | — |
| post-hoc, without `hist_gap` rows | 26,279 | −0.0016 | −0.0026 | −0.0033 | −0.48 | +0.0002 (0.07) |

- **Continuation share (DB1):** 49.4% on the holdout (DEV 50.0%).
- **Analyst B's one lead did not hold:** CNT5 3+ was +0.035 ATR (t 2.09) on DEV and is −0.008 ATR (t −0.35) on
  the holdout. Signs by lag also shuffle between blocks. No pattern.

Capture C1:

| row | DEV | HOLDOUT (w/o best / top 2; day t) |
|---|---|---|
| share of the day's 50 moves on repeat names | 26.6% (chance 17.6%) | 26.8% (26.5 / 26.2; chance 16.2%) |
| ... with the move on the prior side | 13.30% | 13.38% |
| prior side minus opposite side, points | +0.01 (t 0.01) | −0.04 (t −0.05) |
| per repeat name: mover on the prior side | 3.65% | 3.56% |
| matched controls, same side | 2.20% | 2.14% |
| repeat minus matched, points | +1.45 (t 11.9) | +1.41 (+1.34 / +1.27; t 6.8) |

## 4. What can be kept (optimistic, honest)

1. **A solid base-rate fact for Move Hunt.** A name on yesterday's list is on today's list 11% of the time (2.5
   to 2.8 times the base rate) in both blocks and on both bar tiers; three or more appearances in 5 sessions
   gives 15-17%. Useful as a pre-open watchlist before any 09:50 data exists.
2. **It is not a ranker feature at 09:50** when today's movers are ranked in ATR units: four agreeing zeros.
3. **No side information at all.** 13.4% of moves on the prior side, 13.4% against it.
4. **One lead for a separate pre-registration, not a proposal:** on the % label the history added +1.17 points
   of recall@50 on the holdout (t 4.39) after +0.29 (t 1.21) on DEV. It was not a finalist, so it counts for
   nothing here.

## 5. Caveats

- PREREG section 8's full raw-pack rebuild of A5 / A1 / B1 by analyst C was not done; the checks that exist are
  in FROZEN.md section 1 (builder's 14-row / 12-session recomputation; flags and excess rebuilt by this stage).
- 2-year history bars are survivor-biased (names never pulled into the packs are invisible); the 53 Live session
  bar sessions are the cleaner universe and show the larger A5.
- Borrow flag and fund class are a December 2026 snapshot (14% of rows unknown); no spread data.
- The holdout dates were scored by KH-02 / KH-03 for other questions; this is their first repeat-mover scoring.
- INFRA floors pass: 141 holdout sessions, 26,640 B1 events, median 190 repeat names and 1,163 eligible names.
- Configurations: 59 rows on DEV and 72 on the holdout in this pass (3 gated; the rest supporting, descriptive,
  trade form, capture; 3 post-hoc). Analysts' DEV counts: 36 / 33 / 17 (overlapping). Holdout runs: 1.

## 6. Files

- `holdout/side_by_side.csv` (every row, DEV and HOLDOUT columns), `holdout/holdout_scores.csv`,
  `holdout/holdout_per_session.csv`, `holdout/da13_stored_per_session.csv`, `holdout/verdict.json`.
- `frozen/dev_scores.csv`, `frozen/dev_per_session.csv`, `frozen/ranker_coefs.json`, `FROZEN.md`.
- Run log (scratch, not in git): `/home/user/kh04-scratch/holdout_run.log`.
