# Gold intraday dataset for the IFVG (Asia-open) study

Research data only. Educational only — not financial advice.

## Files
| file | content |
|---|---|
| `gold_1m.csv` | `ts_et,open,high,low,close,src` — 1-minute spot XAUUSD bars, 2,324,994 rows, ts = bar OPEN time in US/Eastern with UTC offset (e.g. `2026-12-21 18:00:00-0500`) |
| `gold_15m.csv` | `ts_et,open,high,low,close,n_1m` — 15-minute bars resampled from `gold_1m.csv` on the ET clock (:00/:15/:30/:45, left-labelled, left-closed), 155,684 rows; `n_1m` = number of 1m bars inside (15 = complete) |

Range: session of 2020-01-02 (bars from 2020-01-01 23:00 ET) to 2026-12-22 08:59 ET. 1,701 weekday sessions kept.

## Sources (both read as data only; no code from them was run)
1. **2020-01-02 .. 2026-11-11 08:11 ET** — GitHub `parshant65-lang/Gold-XAUUSD-1m-2020-2025-Historical-Data` (shallow git clone, commit b2cfdc5), one CSV per day, `timestamp,datetime_utc,open,high,low,close,volume` (volume = tick count, dropped). Broker/MT5-style spot quotes (price side not stated; likely bid). `src=repo1`.
2. **2026-11-26 19:00 ET .. 2026-12-22 08:59 ET** — GitHub `mohammednour008-max/gold-m1-data`, file `recent.json` ("XAUUSD 1m BID candles from Dukascopy", updated every 12 h; full git history checked — earliest day held is 2026-11-27 UTC). `src=duka_recent`.
3. Cross-check only (not in the files): Alpaca GLD daily and 1-minute bars (SIP feed, data.alpaca.markets GET).

Not usable: Dukascopy direct (host not allowed by the network policy); other GitHub repos were samples or older.

## Timestamp handling (important)
- The "UTC" labels in source 1 are NOT UTC for 2020 to ~Sept 2025: they are broker server time (NY+7, i.e. UTC+2 winter / UTC+3 summer), so the daily reopen appears at labelled 01:00-01:05. From late 2025 the labels are true UTC, and in 2025 the two conventions alternate day by day.
- Fix: each session (split at gaps >= 30 min) was shifted by the whole hour (0-4 h) that puts its reopen bar at 18:00-18:09 ET (spot gold's daily break is 17:00-18:00 ET, same as CME Globex). 12 of 1,803 raw sessions had no reopen bar (mid-session data holes) and inherited the previous session's offset.
- Verification: for every session with GLD regular-hours data, 1-minute gold returns were correlated with GLD 1-minute returns at lags of -180..+180 min. After the fix, all 1,656 checked sessions peak at lag 0 (median corr 0.969, 5th pct 0.919). Two corrections came out of this check:
  - 2020-03-09 .. 2020-03-27 (US/EU DST mismatch weeks of 2020): shifted +60 min. In those 15 sessions the feed reopened at **19:05 ET**, so the 18:00-19:05 hour is missing.
  - 6 sessions where the two broker conventions were mixed inside one session were DROPPED: 2025-01-07, 2025-03-10, 2025-03-17, 2025-05-20, 2025-07-03, 2025-10-01.
- The overnight (Asia) hours cannot be checked against GLD (GLD has no overnight trading); they are right if the whole-session shift is right, and DST changes only happen on weekends.
- DST: all `ts_et` values come from tz-aware conversion with America/New_York, so EST/EDT are handled; the offset is printed in every timestamp.

## How the 18:00 ET open looks
First 1m bar of each session: 18:05 (2020-2022), 18:00-18:02 (2022-2024), 18:04 or 18:00 (2025-2026), 19:05 for the 15 March-2020 sessions, 19:00 for 2026-11-26 (Thanksgiving). So the first 15m bar (18:00) usually holds 10-15 1m bars, not 15 (see `n_1m`). Median 56 of 60 1m bars in the 18:00-18:59 hour. Sunday reopen sessions are labelled with the Monday session date.

## Gaps / exclusions
- **MCF locked block removed**: every session dated 2024-11-01 .. 2025-02-28 (bars 2024-10-31 18:00 ET .. 2025-02-28 17:00 ET; 113,688 1m bars) is not in either file. (They were read once for alignment/cross-checks only, no strategy was scored on them.) The raw intermediate that still contains them is kept away from `data/` in `../dl/work/`.
- **2026-11-11 08:12 ET .. 2026-11-26 19:00 ET missing** (between the two sources; ~11 sessions). Gold fell 4041 -> 3568 across this hole; GLD confirms the move (ratio check below).
- 6 dropped 2025 sessions (above); 15 intra-session gaps of 17-201 min (mostly June 2021, 2023-12-29, 2025-11-27/28).
- Sessions per year kept: 2020 259, 2021 258, 2022 258, 2023 257, 2024 217, 2025 211, 2026 241.

## Sanity checks
- Gold 15:59 ET close / GLD daily close, 1,710 days: the ratio moves smoothly from 10.62 (2020) to 10.92 (Dec 2026) — GLD's expense drag — with no day-to-day ratio change above 0.7% in either source. Spot checks: 2020-08-06 2063.05 (record high that week ~2,060-2,070), 2024-12-31 2623.36 (year-end ~2,624), 2025-10-17 4226.2, 2026-12-18 3647.18 vs GLD 333.99.
- Biggest 1m moves sit at 08:30 ET on data days (e.g. CPI 2022-11-10, NFP 2024-05-03) and at the Sunday reopen, as expected after alignment.

## Known limitations for testing GC/MGC
- This is **spot XAUUSD (likely bid), not the GC/MGC futures contract**: futures trade at a carry premium (tens of $) and roll every ~2 months; the levels differ but intraday shapes/gaps are close. A test in R units (stop and 1:1 target as distances) is mostly unaffected; round stops/targets to the 0.10 futures tick and apply futures costs. Bid-only candles slightly change where highs and lows print (spread widens at the reopen, which can create or remove tiny FVGs in the first bars).
- First 15m bar after the reopen is usually partial (feed starts 18:00-18:05). CME Globex also opens at 18:00 ET, so this is a minor difference.
- No volume (strategy needs none).
