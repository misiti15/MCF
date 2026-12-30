Educational only — not financial advice

# KQ-04 BUILD_LOG (written by build_panel.py finalize)

Written 2026-12-30 22:26Z. Source labels: 2-year history bars (bars2y-*, sessions to 2026-10-05), Live session bars (bars-*, from 2026-10-06). Nothing scored.

## Packs read
- 1min packs: 457 sessions 2025-03-03..2026-12-23 (6.62 GB per pass, read twice (pass 1 and pass 2), each copy deleted after reduction).
- by tier: 2y 401, live 56.
- 1min bars: 527,454,047 rows; duplicated (symbol, ts) dropped: 0; outside 09:30-15:59 ET dropped: 0; non-positive prices blanked: 0.

## Weekdays without a 1min pack
- 2025-04-18 (market holiday); 2025-05-26 (market holiday); 2025-06-19 (market holiday); 2025-07-04 (market holiday); 2025-09-01 (market holiday); 2025-11-27 (market holiday); 2025-12-25 (market holiday); 2026-01-01 (market holiday); 2026-01-19 (market holiday); 2026-02-16 (market holiday); 2026-04-03 (market holiday); 2026-05-25 (market holiday); 2026-06-19 (market holiday); 2026-07-03 (market holiday); 2026-09-07 (market holiday); 2026-11-26 (market holiday)

## 1day packs and footer checks
- footer checks done: 457; failed: 0
- earliest min(ts) in any accepted 1day pack: 2025-03-03.
- own 1day pack: 402 sessions; donor sessions (55): 2025-03-03..2025-05-19, donor 1day-2025-05-20

## DST (bar-start stamps, UTC -> America/New_York)
| session | UTC hour of the first bar | SPY first m | SPY last m | SPY bars |
|---|---|---|---|---|
| 2025-03-07 | 14 | 0 | 389 | 390 |
| 2025-03-10 | 13 | 0 | 389 | 390 |
| 2025-10-31 | 13 | 0 | 389 | 390 |
| 2025-11-03 | 14 | 0 | 389 | 390 |
| 2026-03-06 | 14 | 0 | 389 | 390 |
| 2026-03-09 | 13 | 0 | 389 | 390 |
| 2026-10-30 | 13 | 0 | 389 | 390 |
| 2026-11-02 | 14 | 0 | 389 | 390 |
- UTC hours of the first bar seen over all sessions: [13, 14]; sessions whose SPY first bar is not m = 0: 0.

## Calendar
- sessions with a pack: 457; FULL (calendar K): 451; not FULL: 6.
- per block (sessions / FULL / not FULL / purge 1 / purge 2):
  - WARM: 21 / 21 / 0 / 0 / 0 (0.0% not FULL)
  - FIT: 190 / 187 / 3 / 0 / 14 (1.6% not FULL)
  - VAL: 123 / 123 / 0 / 5 / 0 (0.0% not FULL)
  - HOLD: 123 / 120 / 3 / 5 / 0 (2.4% not FULL)
- first shape session: 2025-03-24; first fitted session: 2025-04-22 (20 earlier shape sessions).
- purge = 1: 2026-01-02, 2026-01-05, 2026-01-06, 2026-01-07, 2026-01-08, 2026-07-01, 2026-07-02, 2026-07-06, 2026-07-07, 2026-07-08
- purge = 2 (FIT before the first fitted session): 2025-04-01, 2025-04-02, 2025-04-03, 2025-04-04, 2025-04-07, 2025-04-08, 2025-04-09, 2025-04-10, 2025-04-11, 2025-04-14, 2025-04-15, 2025-04-16, 2025-04-17, 2025-04-21
- non-FULL sessions:
  - 2025-07-03 (FIT, 2y): SPY bars 377 < 385; symbols with a bar at m>=330: 1392 < 2000; SPY bars 377, symbols 4303
  - 2025-11-28 (FIT, 2y): SPY bars 379 < 385; symbols with a bar at m>=330: 1238 < 2000; SPY bars 379, symbols 4854
  - 2025-12-24 (FIT, 2y): SPY bars 358 < 385; symbols with a bar at m>=330: 1026 < 2000; SPY bars 358, symbols 4468
  - 2026-11-27 (HOLD, live): symbols with a bar at m>=330: 1471 < 2000; SPY bars 388, symbols 5236
  - 2026-12-02 (HOLD, live): SPY bars 153 < 385; SPY last m 152 < 388; symbols with a bar at m>=330: 0 < 2000; SPY bars 153, symbols 5197
  - 2026-12-15 (HOLD, live): SPY bars 74 < 385; SPY last m 73 < 388; symbols with a bar at m>=330: 0 < 2000; SPY bars 74, symbols 5182

## Liquidity cut points (dv_med20, dollars; FIT `elig` rows of fitted sessions, 31 scored closes)
- cuts used: [35902731.35, 133950365.11500001]
- same over ALL FIT elig rows (incl. purge = 2 sessions), not used: [35848631.405, 133871303.9]

## Row counts (counts only)
```
{
 "rows": {
  "dev": 23083938,
  "hold": 9726686,
  "live": 1078324
 },
 "panel_rows_by_block": {
  "FIT": 13131681,
  "VAL": 9952257,
  "HOLD": 9726686
 },
 "shape_missing_rows_by_block": {
  "FIT": 0,
  "VAL": 0,
  "HOLD": 0
 },
 "no_p1_rows": {
  "dev": 82664,
  "hold": 36280
 },
 "shape_rows": {
  "dev": 309024,
  "hold": 128412
 },
 "projection_gb": 2.28,
 "fallback": [],
 "dropped_columns": [],
 "live_missing": {
  "2026-10-23": 1,
  "2026-11-12": 1,
  "2026-11-25": 1,
  "2026-12-08": 1,
  "2026-12-15": 2
 },
 "seconds": 298.4
}
```

## Files
```
{
 "panel_dev.parquet": {
  "dataset_sha256": "680dbd9e42d2f457964e4c2ffe1a6fef04b020bad0691911f99e7c734312d11f",
  "rows": 23083938,
  "bytes": 1581872729
 },
 "panel_hold_x.parquet": {
  "dataset_sha256": "30cc78181911f66edc05abb5681dbd5f1f57d4beec9087bb788b1074b7e34ee6",
  "rows": 9726686,
  "bytes": 513489356
 },
 "panel_hold_y.parquet": {
  "dataset_sha256": "3196e4ffcccbd27ec941dc243f3edb6358f1ffd21de0b72c8339beac2fc254e0",
  "rows": 9726686,
  "bytes": 160196369
 },
 "live_x.parquet": {
  "sha256": "ea17ce06aadb10fd64d3b8b408bf449fac1791bf94122f7e862cd4abef279349",
  "bytes": 52163363,
  "rows": 1078324
 },
 "live_b5.parquet": {
  "sha256": "32015c7c0aa83dc1a1b9f8d8ad47f18c44f7248c2cb1988329db7a41f3fcbf3e",
  "bytes": 7743685,
  "rows": 1368354
 },
 "shapes_dev.parquet": {
  "sha256": "39fabc73b41d28792434b18c23569ef32927da35c160a167fd1d28574fe344cd",
  "bytes": 3212213,
  "rows": 309024
 },
 "shapes_hold.parquet": {
  "sha256": "0963eeac9f7b92fbb8144e728c45620545cbbc0cacbf9314dcf64b1f0ace9894",
  "bytes": 1370419,
  "rows": 128412
 },
 "symday.parquet": {
  "sha256": "fb40df8dea3aee2e26cb83146d5e0bfc2e4008f7d52bc1743302b8854ed8f5b6",
  "bytes": 50309273,
  "rows": 2149142
 },
 "sessions.csv": {
  "sha256": "fa0fe5752ef9184d7d47f42830b82d4c070687e9d50c7901df077d33efc25170",
  "bytes": 32822,
  "rows": null
 },
 "live_lots.parquet": {
  "sha256": "5cc9153bc41783437b608347eb188cc37def570f79e7926348aa70f8dcd774fe",
  "bytes": 6448974,
  "rows": 31685
 }
}
```
