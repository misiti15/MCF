# P2-B3 pre-registration: GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short
*Written 2026-12-10 05:23 UTC BEFORE any variant was simulated. Educational only - not financial advice.*

Base: geom `hold`, time stop none min, side short, struct stop False, target False, gap-down short fade (STOP2 set) True.

## Live profile used to pick the levers (all Live dup_first lots, 10-06..12-09; lever TYPE only, values fixed menu)
| n | p_mfe1 | gb1 | win_mae06 | stop_share | tgt_share | giveback | hold_corr |
|---|---|---|---|---|---|---|---|
| 126.0 | 0.198 | 0.24 | 0.071 | 0.365 | 0.0 | 0.845 | 0.739 |

## Levers (<= 2 exit-side changes)
- **TGT**: no target and mean give-back 0.84R on lots with MFE>=1R
- **STOP_WIDE**: fallback (pre-registered order)
- Excluded by rule 26 STOP2 (earlier exits on gap-down short fades, no new mechanism offered): STOP_TIGHT

## Configurations (15, all counted)
| id | change |
|---|---|
| A1 | tgt=('abs', 1.0) |
| A2 | tgt=('abs', 2.0) |
| A3 | tgt=('abs', 3.0) |
| B1 | k=1.25 |
| B2 | k=1.5 |
| B3 | k=2.0 |
| A1B1 | tgt=('abs', 1.0), k=1.25 |
| A1B2 | tgt=('abs', 1.0), k=1.5 |
| A1B3 | tgt=('abs', 1.0), k=2.0 |
| A2B1 | tgt=('abs', 2.0), k=1.25 |
| A2B2 | tgt=('abs', 2.0), k=1.5 |
| A2B3 | tgt=('abs', 2.0), k=2.0 |
| A3B1 | tgt=('abs', 3.0), k=1.25 |
| A3B2 | tgt=('abs', 3.0), k=1.5 |
| A3B3 | tgt=('abs', 3.0), k=2.0 |

Lever meanings: k = stop distance x k (target price kept); tgt abs x = target at x base-R, mult m = target distance x m, none = no target; trail (trr, tra) = trail trr R behind the best price once MFE >= tra R (trr = tra is a breakeven-then-trail move); tsm = time stop in minutes (path cut).

## Pass bar (fixed before any variant number exists)
- FIT (2-year backtest, 5-min lab engine, book-proxy rows, 2024-10 + 2025-03..08): pick ONE finalist = highest FIT avg R
  among the 15 configs with FIT avg R >= base + 0.01R AND FIT avg R w/o best day > base AND FIT worst day >= 1.10 x base
  worst day (not > 10% worse). None qualifies -> FAIL (no finalist, VALIDATE not run for this setup).
- VALIDATE (2025-09-01..2026-10-31, never used for fitting; only the frozen finalist + base are simulated):
  PASS = d avg R > 0 AND d avg R w/o best day > 0 AND worst day not > 10% worse AND Live not contradicting
  (Live + 5-min counterfactual exit: d avg R >= -0.02 or n < 20).
  NEAR = d avg R > 0 but exactly one of the other conditions misses (w/o best day within -0.005R, or worst day 10-20% worse,
  or Live contradicts); FAIL otherwise.
- Units: equal $ risk per trade (a stop-scaled copy is measured in its own stop distance, so a full stop = the same -R).
- Reported for every split: n, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t, worst day.

