Educational only - not financial advice

# KQ-01 BUILD_LOG (written by build_panel.py assemble)

Written 2026-12-28 04:11Z. Source labels: 2-year history bars (bars2y-*, sessions to 2026-10-05), Live session bars (bars-*, from 2026-10-06).

## Packs read
- 1min packs: 458 sessions 2025-03-03..2026-12-24 (6.62 GB downloaded, each deleted after reduction).
- by tier: 2y 401, live 57.
- 1min bars: 528,120,605 rows; duplicated (symbol, ts) dropped: 0; outside 09:30-15:59 ET dropped: 0; non-positive prices blanked: 0.
- median bars per symbol (median over sessions): 274 of 390; share of actual bars with H = L (mean over sessions): 0.272.

## Weekdays without a 1min pack
- 2025-04-18 (market holiday); 2025-05-26 (market holiday); 2025-06-19 (market holiday); 2025-07-04 (market holiday); 2025-09-01 (market holiday); 2025-11-27 (market holiday); 2025-12-25 (market holiday); 2026-01-01 (market holiday); 2026-01-19 (market holiday); 2026-02-16 (market holiday); 2026-04-03 (market holiday); 2026-05-25 (market holiday); 2026-06-19 (market holiday); 2026-07-03 (market holiday); 2026-09-07 (market holiday); 2026-11-26 (market holiday)

## 1day packs and footer checks
- footer checks done: 437 (only the parquet footer statistics of `ts` are read first); failed: 0
- earliest min(ts) seen in any accepted 1day pack: 2025-03-03 (ET date).
- sessions using their own 1day pack: 403; warm-up sessions with no daily data: 21.
- donor sessions (34; their own 1day packs were never downloaded): 2025-04-01..2025-05-19, all from donor 1day-2025-05-20

## Formula self-test (PREREG section 10 item 12)
```
{
 "driftless": {
  "pk1": 0.9596,
  "gk1": 0.9415,
  "rs1": 0.9399,
  "pk5": 0.9859,
  "gk5": 0.9731,
  "rs5": 0.9709
 },
 "drift": {
  "pk1": 2.4273,
  "gk1": 1.4317,
  "rs1": 0.9152,
  "pk5": 8.2383,
  "gk5": 3.3015,
  "rs5": 0.924
 },
 "diag_drift_0.5sd": {
  "pk1": 1.0551,
  "gk1": 0.9772,
  "rs1": 0.942,
  "pk5": 1.4582,
  "gk5": 1.1427,
  "rs5": 0.9687
 },
 "diag_driftless_8000steps": {
  "pk1": 0.9838,
  "gk1": 0.9768,
  "rs1": 0.9762,
  "pk5": 0.9897,
  "gk5": 0.9928,
  "rs5": 0.9947
 },
 "diag_drift_8000steps": {
  "pk1": 2.4729,
  "gk1": 1.487,
  "rs1": 0.9674,
  "pk5": 8.318,
  "gk5": 3.3603,
  "rs5": 0.9676
 },
 "pass_driftless": false,
 "pass_drift_rs": false,
 "pass_drift_pk_gk_rise": true,
 "yz_ratio": 0.9446101036451753,
 "yzrth_ratio": 0.9231782506101125,
 "pass_yz": true,
 "atr14_max_abs_diff_vs_system_code": 0.0,
 "pass_atr": true,
 "pass_fill": true,
 "pass_all": false
}
```

## Calendar
- sessions with a pack: 458; FULL (calendar K): 451; not FULL: 7.
- per block (sessions / FULL / not FULL / purge):
  - WARM: 21 / 21 / 0 / 0 (0.0% not FULL)
  - FIT: 190 / 187 / 3 / 0 (1.6% not FULL)
  - VAL: 123 / 123 / 0 / 5 (0.0% not FULL)
  - HOLD: 124 / 120 / 4 / 5 (3.2% not FULL)
- purge sessions: 2026-01-02, 2026-01-05, 2026-01-06, 2026-01-07, 2026-01-08, 2026-07-01, 2026-07-02, 2026-07-06, 2026-07-07, 2026-07-08
- non-FULL sessions:
  - 2025-07-03 (FIT, 2y): SPY bars 377 < 385; symbols with a bar at m>=330: 1392 < 2000; SPY bars 377, symbols 4303
  - 2025-11-28 (FIT, 2y): SPY bars 379 < 385; symbols with a bar at m>=330: 1238 < 2000; SPY bars 379, symbols 4854
  - 2025-12-24 (FIT, 2y): SPY bars 358 < 385; symbols with a bar at m>=330: 1026 < 2000; SPY bars 358, symbols 4468
  - 2026-11-27 (HOLD, live): symbols with a bar at m>=330: 1471 < 2000; SPY bars 388, symbols 5236
  - 2026-12-02 (HOLD, live): SPY bars 153 < 385; SPY last m 152 < 388; symbols with a bar at m>=330: 0 < 2000; SPY bars 153, symbols 5197
  - 2026-12-15 (HOLD, live): SPY bars 74 < 385; SPY last m 73 < 388; symbols with a bar at m>=330: 0 < 2000; SPY bars 74, symbols 5182
  - 2026-12-24 (HOLD, live): SPY bars 364 < 385; symbols with a bar at m>=330: 1052 < 2000; SPY bars 364, symbols 5216

## Row counts
- panel_dev.parquet: 4,723,206 rows; panel_holdout.parquet: 2,014,685 rows; panel_live_x.parquet: 1,181,987 rows.
- rows / elig rows per block (from sessions.csv; row counts only):
  - FIT: 2,684,890 rows, 2,068,006 elig, 187 K-sessions
  - VAL: 2,038,316 rows, 1,568,825 elig, 123 K-sessions
  - HOLD: 2,014,685 rows, 1,530,793 elig, 120 K-sessions
