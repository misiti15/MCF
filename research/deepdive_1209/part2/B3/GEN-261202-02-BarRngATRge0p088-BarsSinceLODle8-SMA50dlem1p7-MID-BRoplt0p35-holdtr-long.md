# P2-B3 pre-registration: GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long
*Written 2026-12-10 05:23 UTC BEFORE any variant was simulated. Educational only - not financial advice.*

Base: geom `holdtr`, time stop none min, side long, struct stop False, target False, gap-down short fade (STOP2 set) False.

## Live profile used to pick the levers (all Live dup_first lots, 10-06..12-09; lever TYPE only, values fixed menu)
| n | p_mfe1 | gb1 | win_mae06 | stop_share | tgt_share | giveback | hold_corr |
|---|---|---|---|---|---|---|---|
| 43.0 | 0.581 | 0.16 | 0.077 | 0.465 | 0.0 | 0.676 | 0.653 |

## Levers (<= 2 exit-side changes)
- **TRAIL**: MFE>=1R on 58% of lots and 16% of those closed < +0.25R (give-back)
- **STOP_TIGHT**: 46% stop exits while only 8% of winners dip <= -0.6R

## Configurations (15, all counted)
| id | change |
|---|---|
| A1 | trail=(0.5, 1.0) |
| A2 | trail=(1.0, 1.5) |
| A3 | trail=(0.75, 0.75) |
| B1 | k=0.6 |
| B2 | k=0.75 |
| B3 | k=0.9 |
| A1B1 | trail=(0.5, 1.0), k=0.6 |
| A1B2 | trail=(0.5, 1.0), k=0.75 |
| A1B3 | trail=(0.5, 1.0), k=0.9 |
| A2B1 | trail=(1.0, 1.5), k=0.6 |
| A2B2 | trail=(1.0, 1.5), k=0.75 |
| A2B3 | trail=(1.0, 1.5), k=0.9 |
| A3B1 | trail=(0.75, 0.75), k=0.6 |
| A3B2 | trail=(0.75, 0.75), k=0.75 |
| A3B3 | trail=(0.75, 0.75), k=0.9 |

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

