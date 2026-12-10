# P2-B3 pre-registration: GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long
*Written 2026-12-10 05:23 UTC BEFORE any variant was simulated. Educational only - not financial advice.*

Base: geom `t05s1`, time stop none min, side long, struct stop False, target True, gap-down short fade (STOP2 set) False.

## Live profile used to pick the levers (all Live dup_first lots, 10-06..12-09; lever TYPE only, values fixed menu)
| n | p_mfe1 | gb1 | win_mae06 | stop_share | tgt_share | giveback | hold_corr |
|---|---|---|---|---|---|---|---|
| 79.0 | 0.0 | 0.0 | 0.133 | 0.266 | 0.532 | 0.0 | -0.243 |

## Levers (<= 2 exit-side changes)
- **TGT**: target-capped: 53% of exits at target
- **TIME**: hold time vs R correlation -0.24 (long holds lose)

## Configurations (15, all counted)
| id | change |
|---|---|
| A1 | tgt=('mult', 0.75) |
| A2 | tgt=('mult', 1.5) |
| A3 | tgt=('mult', 2.0) |
| B1 | tsm=60 |
| B2 | tsm=120 |
| B3 | tsm=180 |
| A1B1 | tgt=('mult', 0.75), tsm=60 |
| A1B2 | tgt=('mult', 0.75), tsm=120 |
| A1B3 | tgt=('mult', 0.75), tsm=180 |
| A2B1 | tgt=('mult', 1.5), tsm=60 |
| A2B2 | tgt=('mult', 1.5), tsm=120 |
| A2B3 | tgt=('mult', 1.5), tsm=180 |
| A3B1 | tgt=('mult', 2.0), tsm=60 |
| A3B2 | tgt=('mult', 2.0), tsm=120 |
| A3B3 | tgt=('mult', 2.0), tsm=180 |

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

