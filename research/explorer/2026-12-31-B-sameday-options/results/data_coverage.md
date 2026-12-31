Educational only — not financial advice

# B22 data build — coverage, costs and power (2026-12-31)

**0 configurations scored.** This file holds counts, coverage, costs and the power numbers only. No slope, fade or trade result was computed on real afternoons. Source label for everything built from these bars: "10-year bars event study". Nothing here is a Live number.

Words: **bp** = one hundredth of a percent. **R** = the risk unit, 1R = 0.25 x ATR20. **ATR20** = average daily range of the prior 20 sessions. **m\*** = the 09:50-13:00 move divided by the usual daily range; **a\*** = the same for 13:00-15:55. **MDE** = the smallest effect the study can see (80% chance of detecting it).

## 1. What was pulled

- Clock: all pulls ran between about 02:05 and 02:30 ET on 2026-12-31 (checked with `TZ=America/New_York date` before and after), outside market hours. No throttling was needed; every bulk pull also refuses to start between 09:25 and 16:05 ET. Alpaca GET only.
- 5-minute SIP raw bars, 09:30-16:00: **142,022 symbol-sessions**, 180 symbols, 2,623 sessions (2016-04-01..2026-12-30 without the locked block). Scratch use: about 0.3 GB.
- Daily bars, raw and split-adjusted, for the same 180 symbols; raw daily bars of all US equities for the two ranking windows (8,898 and 11,178 symbols, including 346 and 203 tickers that are missing from Alpaca's asset list).
- Option-contract DATES (calls, expired and live) for all 180 symbols from 2024-01-12; 600 Block W candidates screened for Feb-Mar 2024.
- Quoted-spread sample: 1,320 ten-second quote windows (44 trade-grid symbols x 10 fixed random days x 13:05 / 14:05 / 15:55), 1,316 with quotes.
- **Locked block 2024-11-01..2025-02-28: never requested.** `lib.guard` raises in every fetch; `lib.guard_dates` raises in the panel builder, the power script and this report. Rows in the locked block in any file: **0** (asserted).

## 2. Coverage

- Symbol-sessions expected from each symbol's window start: 143,388. Pulled: 142,022. Missing: 1,366, all before a listing or after a delisting (table). **Missing sessions inside a symbol's own first-to-last day: 0.**

| symbol | sessions | first | last | expected | missing | why |
|---|---|---|---|---|---|---|
| BMNR | 395 | 2025-06-05 | 2026-12-30 | 461 | 66 | listed on a major exchange 2025-06 (control pool) |
| CRWV | 442 | 2025-03-28 | 2026-12-30 | 461 | 19 | IPO 2025-03-28 (control pool) |
| EA | 569 | 2024-01-02 | 2026-08-04 | 672 | 103 | taken private 2026-08 (Block W) |
| SPLK | 52 | 2024-01-02 | 2024-03-15 | 672 | 620 | acquired 2024-03 (Block W; its pair leaves in 2025Q1 at the latest) |
| XLC | 2065 | 2018-06-19 | 2026-12-30 | 2623 | 558 | fund launched 2018-06 (bridge) |

- Dead or absent symbols: none of the 180 came back empty. SPLK and EA have no name in the asset list (dead tickers found by the bar search).


**Panel rows (one row per symbol-day and block; `panel.parquet`, 139,552 rows).** Block E wave 1 = E1, wave 2 = E2. Block S wave 0 = control pool.

| block | wave | rows | symbols | days | first | last | news_days | expiry_days | rows_per_symbol_median |
|---|---|---|---|---|---|---|---|---|---|
| C | 0 | 6975 | 5 | 1395 | 2021-01-04 | 2026-12-30 | 751 | 2419 | 1395 |
| E | 1 | 1851 | 3 | 617 | 2021-11-01 | 2024-04-22 | 75 | 1410 | 617 |
| E | 2 | 2775 | 3 | 925 | 2022-11-15 | 2026-12-30 | 163 | 2637 | 925 |
| S | 0 | 12376 | 30 | 414 | 2025-05-01 | 2026-12-30 | 620 | 2465 | 414 |
| S | 1 | 3312 | 8 | 414 | 2025-05-01 | 2026-12-30 | 155 | 1401 | 414 |
| S | 2 | 1199 | 3 | 414 | 2025-05-01 | 2026-12-30 | 82 | 367 | 414 |
| W | 0 | 75589 | 120 | 636 | 2024-01-16 | 2026-12-30 | 3497 | 9370 | 636 |
| bridge | 0 | 35475 | 14 | 2582 | 2016-04-01 | 2026-12-30 | 753 | 10205 | 2581 |


**Rows dropped while building the panel, by reason.**

| block | reason | rows |
|---|---|---|
| S | INTC lost its weekday expiries (last 2026-10-19); rows after 2026-10-26 | 45 |
| C | half day | 50 |
| C | warm-up: fewer than 20 prior sessions for ATR20 | 100 |
| E | half day | 39 |
| E | warm-up: fewer than 20 prior sessions for ATR20 | 60 |
| S | half day | 203 |
| S | price bar missing at 09:50, 13:00 or 15:55 (no trade in the 15 minutes before either) | 4 |
| S | warm-up: fewer than 20 prior returns for beta | 1 |
| S | warm-up: fewer than 20 prior sessions for ATR20 | 15 |
| W | half day | 712 |
| W | price bar missing at 09:50, 13:00 or 15:55 (no trade in the 15 minutes before either) | 38 |
| W | warm-up: fewer than 20 prior returns for beta | 119 |
| W | warm-up: fewer than 20 prior sessions for ATR20 | 2379 |
| bridge | half day | 291 |
| bridge | price bar missing at 09:50, 13:00 or 15:55 (no trade in the 15 minutes before either) | 85 |
| bridge | warm-up: fewer than 20 prior returns for beta | 14 |
| bridge | warm-up: fewer than 20 prior sessions for ATR20 | 299 |

- Prices taken from the fallback (last close within 15 minutes) instead of the bar's open: 508 rows (by block: C 0, E 0, S 0, W 462, bridge 46).
- Half days: the fixed list of 21 matches what SPY's volume shows (after 13:05 SPY trades under 26% of its day on each of them and over 27% on every other day).
- News days stay in the file with `news_day = 1`; analysts must drop them. Share of rows: C 10.8%, E 5.1%, S 5.1%, W 4.6%, bridge 2.1%.


**Block S rows after the news-day rule, by wave and period (wave-1 calendar: BEFORE to 2026-01-15, AFTER from 2026-02-02).**

| wave | period | rows | days | symbols | expiry_days |
|---|---|---|---|---|---|
| 0 | AFTER | 6493 | 228 | 30 | 1284 |
| 0 | BEFORE | 4978 | 176 | 30 | 977 |
| 0 | GAP | 285 | 10 | 30 | 86 |
| 1 | AFTER | 1736 | 228 | 8 | 1047 |
| 1 | BEFORE | 1346 | 176 | 8 | 269 |
| 1 | GAP | 75 | 10 | 8 | 24 |


**The same on the wave-2 calendar (BEFORE 2026-02-02..07-10, AFTER from 2026-07-13; INTC ends 2026-10-26).**

| wave | period_w2 | rows | days | symbols | expiry_days |
|---|---|---|---|---|---|
| 0 | AFTER | 3352 | 118 | 30 | 626 |
| 0 | BEFORE | 3141 | 110 | 30 | 658 |
| 0 | UNUSED | 5263 | 186 | 30 | 1063 |
| 2 | AFTER | 297 | 117 | 3 | 177 |
| 2 | BEFORE | 315 | 110 | 3 | 65 |
| 2 | UNUSED | 505 | 184 | 3 | 99 |


## 3. Expiry check (dates only)

| symbol | wave | prereg_event | first_mon_expiry | first_wed_expiry | sessions_off | n_mon_wed_expiries | last_mon_wed_expiry | mon_wed_sessions_without_expiry | dates_without_expiry |
|---|---|---|---|---|---|---|---|---|---|
| NVDA | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 91 | 2026-12-30 | 2 | 2026-05-20 2026-08-26 |
| TSLA | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 91 | 2026-12-30 | 2 | 2026-07-22 2026-10-21 |
| AAPL | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 92 | 2026-12-30 | 1 | 2026-11-02 |
| AMZN | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 93 | 2026-12-30 | 0 |  |
| META | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 91 | 2026-12-30 | 2 | 2026-04-29 2026-07-29 |
| MSFT | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 90 | 2026-12-30 | 3 | 2026-04-29 2026-07-29 2026-10-28 |
| GOOGL | 1 | 2026-02-02 | 2026-02-02 | 2026-02-11 | 0 | 90 | 2026-12-30 | 3 | 2026-02-04 2026-04-29 2026-10-28 |
| AVGO | 1 | 2026-02-02 | 2026-02-02 | 2026-02-04 | 0 | 91 | 2026-12-30 | 2 | 2026-06-03 2026-12-09 |
| AMD | 2 | 2026-07-13 | 2026-07-13 | 2026-07-15 | 0 | 49 | 2026-12-30 | 0 |  |
| MU | 2 | 2026-07-13 | 2026-07-13 | 2026-07-15 | 0 | 48 | 2026-12-30 | 1 | 2026-09-30 |
| INTC | 2 | 2026-07-13 | 2026-07-13 | 2026-07-15 | 0 | 28 | 2026-10-19 | 21 | 2026-10-21 2026-10-26 ... 2026-12-30 |

- All 11 names have their first Monday expiry on the planned date. **No name leaves its wave.** GOOGL's first Wednesday expiry is 2026-02-11, not 02-04.
- Skipped Mondays / Wednesdays (1 to 3 per name) look like earnings weeks. They are left out of both sides of the weekday tests, as the PREREG says.
- **INTC lost its weekday expiries in October 2026.** Its last full one is 2026-10-14; 2026-10-19 shows one single contract. By the PREREG rule its rows after 2026-10-26 (last weekday expiry + 5 sessions) are dropped: 45 rows. Wave 2 is therefore AMD and MU for the full window and INTC for 3 months.
- Monday holidays: the expiry moves to Tuesday (2026-05-26, 8 names). The flag uses the exact date, so this is handled.
- Control pool: **none of the top 50 pool names shows a Monday or Wednesday expiry in 2026-01-20..2026-12-30.** So the pool is simply the 30 most liquid.


**ETF expiry days by weekday, 2024-01-12..2026-12-31 without the locked block (counts of dates).**

| symbol | Mon | Tue | Wed | Thu | Fri |
|---|---|---|---|---|---|
| GLD | 98 | 23 | 137 | 25 | 130 |
| IWM | 128 | 126 | 137 | 119 | 130 |
| QQQ | 128 | 138 | 137 | 132 | 130 |
| SLV | 98 | 5 | 137 | 8 | 130 |
| SPY | 128 | 138 | 137 | 132 | 130 |
| TLT | 98 | 4 | 137 | 9 | 130 |
| UNG | 0 | 1 | 124 | 7 | 124 |
| USO | 0 | 1 | 137 | 8 | 130 |
| XLB | 0 | 0 | 0 | 8 | 106 |
| XLC | 0 | 0 | 0 | 8 | 130 |
| XLE | 21 | 3 | 20 | 8 | 130 |
| XLF | 27 | 11 | 26 | 17 | 130 |
| XLI | 0 | 0 | 0 | 8 | 130 |
| XLK | 0 | 0 | 0 | 8 | 130 |
| XLP | 0 | 0 | 0 | 8 | 130 |
| XLRE | 0 | 0 | 0 | 2 | 30 |
| XLU | 0 | 0 | 0 | 8 | 130 |
| XLV | 0 | 0 | 0 | 8 | 130 |
| XLY | 0 | 0 | 0 | 8 | 130 |

- Facts new to this study: GLD, SLV and TLT show Monday expiries from 2024-09-09 (the scout had this as unconfirmed). **XLF has Monday / Wednesday expiries from mid-July 2026** (first Wednesdays 2026-07-15 2026-07-22 2026-07-29) **and XLE from mid-August 2026** (first Wednesdays 2026-08-19 2026-08-26 2026-09-02). The other nine sector ETFs stay Friday-only; XLRE is monthly-only. No configuration uses the XLF / XLE dates; they are noted for the analysts.
- For C17: SLV, TLT, USO and UNG show no regular Tuesday / Thursday expiries through 2026-12 (their few Tuesday / Thursday dates are holiday shifts and quarter-ends). GLD: first Thursday 2026-08-20, first Tuesday 2026-08-25.
- Before 2024-01-12 the flag comes from a weekday rule (`expiry_source = rule`). From 2024-01-12 the rule and Alpaca agree on 100% of SPY and QQQ days and 85-100% for the rest; the misses are later listings (IWM Tuesday / Thursday, GLD-group Mondays, XLF / XLE) and XLRE (the rule assumes Friday weeklies; XLRE has none). Rule-based flags matter only for bridge rows and E1.


## 4. Block S control pool and matching (pre-event stats, 2025-09-02..2026-01-15)

Rule: US common stocks, one class per company, close on 2026-01-15 at least $20, a bar on at least 80% of the window's sessions, ranked by median daily dollar volume. `median_tr_pct` = median daily true range as a share of the prior close in that window. Written before any intraday bar was pulled.


| symbol | rank | dollar_vol_$bn | tr_pct_% | close_2026_01_15 | fri_expiries_2026 | mon_wed_expiries_2026 | status | 3 nearest controls (C06) |
|---|---|---|---|---|---|---|---|---|
| TSLA | 1 | 35.2 | 4.1 | 439 | 45 | 91 | treated wave 1 | PLTR ORCL HOOD |
| NVDA | 2 | 32.5 | 2.98 | 187 | 45 | 91 | treated wave 1 | PLTR ORCL NFLX |
| AAPL | 3 | 11.9 | 1.75 | 258 | 45 | 92 | treated wave 1 | PLTR NFLX TSM |
| MSFT | 4 | 10.3 | 1.58 | 457 | 45 | 90 | treated wave 1 | NFLX PLTR TSM |
| AMZN | 5 | 9.69 | 2.22 | 238 | 45 | 93 | treated wave 1 | PLTR NFLX ORCL |
| GOOGL | 6 | 8.82 | 2.54 | 333 | 45 | 90 | treated wave 1 | PLTR NFLX ORCL |
| META | 7 | 8.77 | 2.22 | 621 | 45 | 91 | treated wave 1 | PLTR NFLX TSM |
| AMD | 8 | 8.58 | 4.18 | 228 | 45 | 49 | treated wave 2 | PLTR ORCL HOOD |
| AVGO | 10 | 7.74 | 3.65 | 343 | 45 | 91 | treated wave 1 | PLTR ORCL TSM |
| MU | 11 | 5.25 | 5.09 | 337 | 45 | 48 | treated wave 2 | ORCL MSTR HOOD |
| INTC | 17 | 3.4 | 4.37 | 48.3 | 45 | 28 | treated wave 2 | HOOD APP COIN |
| PLTR | 9 | 7.95 | 4.23 | 177 | 45 | 0 | kept |  |
| ORCL | 12 | 5.19 | 4.24 | 190 | 45 | 0 | kept |  |
| NFLX | 13 | 3.75 | 2.24 | 88 | 45 | 0 | kept |  |
| MSTR | 14 | 3.55 | 5.56 | 171 | 45 | 0 | kept |  |
| TSM | 15 | 3.45 | 2.78 | 342 | 45 | 0 | kept |  |
| HOOD | 16 | 3.42 | 4.82 | 110 | 45 | 0 | kept |  |
| LLY | 18 | 2.94 | 2.59 | 1.03e+03 | 45 | 0 | kept |  |
| CRWV | 19 | 2.78 | 7.65 | 95 | 45 | 0 | kept |  |
| COIN | 20 | 2.62 | 5.05 | 239 | 45 | 0 | kept |  |
| APP | 21 | 2.6 | 4.78 | 607 | 45 | 0 | kept |  |
| UNH | 22 | 2.59 | 2.51 | 339 | 45 | 0 | kept |  |
| JPM | 23 | 2.42 | 1.78 | 309 | 45 | 0 | kept |  |
| BABA | 24 | 2.27 | 3.28 | 171 | 45 | 0 | kept |  |
| COST | 25 | 2.17 | 1.43 | 957 | 45 | 0 | kept |  |
| BRK.B | 26 | 2.05 | 1.21 | 493 | 45 | 0 | kept |  |
| V | 27 | 1.98 | 1.68 | 328 | 45 | 0 | kept |  |
| CRM | 28 | 1.93 | 2.56 | 234 | 45 | 0 | kept |  |
| BAC | 29 | 1.8 | 1.73 | 52.6 | 45 | 0 | kept |  |
| BMNR | 30 | 1.78 | 8.42 | 30.9 | 45 | 0 | kept |  |
| AMAT | 31 | 1.72 | 3.39 | 319 | 45 | 0 | kept |  |
| IREN | 32 | 1.71 | 9.71 | 51.9 | 45 | 0 | kept |  |
| SOFI | 33 | 1.7 | 4.83 | 26.4 | 45 | 0 | kept |  |
| XOM | 34 | 1.69 | 1.69 | 129 | 45 | 0 | kept |  |
| NBIS | 35 | 1.68 | 7.18 | 104 | 45 | 0 | kept |  |
| GEV | 36 | 1.66 | 4.03 | 642 | 45 | 0 | kept |  |
| WMT | 37 | 1.65 | 1.68 | 119 | 45 | 0 | kept |  |
| LRCX | 38 | 1.59 | 3.74 | 217 | 45 | 0 | kept |  |
| JNJ | 39 | 1.55 | 1.42 | 220 | 45 | 0 | kept |  |
| GS | 40 | 1.54 | 2.33 | 976 | 45 | 0 | kept |  |
| BA | 41 | 1.54 | 2.11 | 248 | 45 | 0 | kept |  |

- **The match is poor, and that is a property of the event.** The 8 wave-1 names are 8 of the 10 most liquid stocks. Median dollar volume: treated $10.0bn a day against $2.0bn for the pool. Median range: 2.4% against 3.0%. The 3-nearest match (with replacement) leans on few names: of the 11 treated names, PLTR is a match for 9, ORCL is a match for 7, NFLX is a match for 6, HOOD is a match for 4, TSM is a match for 4. C06 is therefore close to "treated against PLTR ORCL NFLX HOOD TSM". Every pool name has Friday weeklies (45 Friday expiries in the window), so the contrast is weekday expiries, not weeklies.
- Spares (ranks beyond the 30 kept) are in `results/controls_S.csv`.


## 5. Block W pairs (weeklies against monthly-only, status from Feb-Mar 2024 contracts)

- 600 candidates (ranks 101-700 by median dollar volume 2023-07-03..2023-12-29, close at least $10): 249 weeklies, 319 monthly-only, 32 neither (9 of these because the contract list refused the ticker: MMC SPLG BK EQR PSTG ZI GPS PEAK CDAY).
- 60 pairs formed. **Pair W29 (B / DLR) is never used:** the ticker B belonged to Barnes Group in 2024 (monthly-only options) but today's bars under B are Barrick's. 59 usable pairs.
- Quarterly re-check: a monthly-only name "changed" in the first quarter with any non-third-Friday expiry; a weeklies name in the first quarter where under 80% of non-third Fridays have one. The pair leaves from that quarter on (`pair_active = 0`). **34 pairs are never dropped; 26 leave at some point** (2024: 5, 2025: 17, 2026: 4). 2025Q1 has only three testable Fridays (March), so a single missing date drops a pair there.
- Match quality (2023 window): median distance 0.13 standard units; dollar volume ratio weekly / monthly median 0.97; range ratio 0.99.
- Pairs (monthly-only / weeklies, quarter dropped from): ETN/CI (2025Q1); AMT/NEM; SNPS/EOG (2025Q3); MCHP/BX (2025Q1); SYK/VRTX (2024Q2); SHW/REGN; PLD/MAR; CB/ADP; ORLY/MCK (2026Q2); AZO/AZN (2025Q4); CCI/NVO; PGR/MMM (2024Q4); CDNS/DHI (2025Q3); BDX/SHEL; HCA/ULTA; O/BP; ZTS/FANG (2025Q3); DUK/SO; EQIX/HSY; MNST/GIS (2024Q3); ICE/CME (2024Q2); ODFL/UAL; EW/DLTR; AEP/PCG; PH/TSCO; HLT/BIIB (2025Q2); AON/KHC; MPWR/SPOT; B/DLR (2024Q1); SPLK/WM (2025Q1); ITW/ROST; KDP/EMR; CARR/LEN (2026Q2); MCO/EA (2025Q1); D/COF; XEL/NSC (2026Q2); HUBS/ALGN; JCI/MET (2025Q1); BKR/EBAY; APD/KMI; COR/GD; ROK/CNC; EXC/ADM (2025Q4); A/LNG (2025Q1); IQV/LVS; TRV/WMB; TT/DPZ (2025Q2); PSA/DOW; OKE/PPG (2026Q4); IDXX/NUE (2025Q4); LHX/DD (2025Q3); RMD/MGM (2025Q4); ROP/KMB; CTSH/KR; VRSK/CAH; PAYX/AIG; APH/ET; TDG/CLX (2025Q1); WELL/GEHC; YUM/AFL.


## 6. Costs and spreads (LR8, for the trade grid)

- Cost function `lib.leg_cost_bp` checked against `mcf.costs.lot_costs` at four prices (max difference under 0.001 bp): entry 1 bp, market exit max(1 cent, 1 bp), SEC / TAF / CAT fees.
- Measured half-spread (median of the 10 days, bp): SPY 0.12, QQQ 0.17, IWM 0.23; wave-1 names median 0.66 (max 1.42); wave-2 names median 1.87; pool median 2.20 (max 5.65, APP). Time of day barely matters: median 1.50 at 13:05, 1.32 at 14:05, 1.30 at 15:55.
- For the treated names the measured half-spread is at or below the LR8 lines on most names, so LR8 binds. The spread replaces the LR8 1 bp entry line only where it is larger: TSLA 1.01, META 1.39, AVGO 1.30, AMD 1.87, MU 1.86 among the treated names at 13:05, and 25 of the 30 pool names.
- `cost_bp` = round trip of the stock leg, exit 15:55. `cost_bp_60` = exit 14:05. `cost_hedge_bp` = beta x 2 bp (0 where not hedged). Add the hedge line for hedged configs.


**Trade-grid rows at each threshold (counts only; news days out; cost = stock leg + hedge leg).**

| universe | period | threshold | rows | days | symbols | median_cost_bp | median_cost_R |
|---|---|---|---|---|---|---|---|
| ETFs | CONFIRM | 0.5 | 239 | 132 | 3 | 2.21 | 0.063 |
| ETFs | CONFIRM | 0.75 | 88 | 53 | 3 | 2.21 | 0.063 |
| ETFs | CONFIRM | 1 | 25 | 17 | 3 | 2.21 | 0.061 |
| ETFs | FIT | 0.5 | 228 | 136 | 3 | 2.21 | 0.067 |
| ETFs | FIT | 0.75 | 78 | 50 | 3 | 2.21 | 0.068 |
| ETFs | FIT | 1 | 28 | 16 | 3 | 2.21 | 0.074 |
| stocks | CONFIRM | 0.5 | 74 | 45 | 10 | 5.6 | 0.062 |
| stocks | CONFIRM | 0.75 | 21 | 19 | 10 | 5.3 | 0.062 |
| stocks | CONFIRM | 1 | 4 | 4 | 4 | 6.42 | 0.084 |
| stocks | FIT | 0.5 | 49 | 30 | 8 | 5.14 | 0.063 |
| stocks | FIT | 0.75 | 17 | 13 | 8 | 5.18 | 0.074 |
| stocks | FIT | 1 | 8 | 6 | 5 | 5.1 | 0.076 |

- **Already visible from counts alone:** stock configs at the 1.0 threshold have 8 FIT rows and 4 CONFIRM rows, and at 0.75 have 21 CONFIRM rows. They cannot meet "at least 30 trades and 15 active days". Only the 0.5 stock configs (74 CONFIRM rows, 45 days) and the ETF configs at 0.5 and 0.75 can. Cost is about 0.06R a trade.


## 7. Power — the smallest effect each block can see (fixed before scoring)

From BEFORE rows only (all groups pooled; the spread of the morning move and of the afternoon move are measured separately and never related). Unit: slope points. 0.10 = a tenth of the morning move coming back. Holm level = one-sided 5% / 4.


| config | block | s_m | s_a | rho | days_before | days_after | k_treated | k_control | SE_DiD | MDE_holm | MDE_unadj | label | SE_from_moved_days | MDE_holm_from_moved_days |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | S wave 1 (PRIMARY) | 0.3589 | 0.2305 | 0.02 | 176 | 228 | 7.61 | 28.5 | 0.0290 | 0.0893 | 0.0720 | not underpowered | 0.0269 | 0.0829 |
| C03 | S wave 2 | 0.3694 | 0.2086 | 0.042 | 110 | 117 | 2.54 | 28.4 | 0.0516 | 0.1588 | 0.1281 | UNDERPOWERED | 0.0532 | 0.1639 |
| C07 | E1 SPY+QQQ vs IWM | 0.4526 | 0.3071 | 0.924 | 83 | 106 | 1.96 | 1 | 0.1404 | 0.4324 | 0.3488 | UNDERPOWERED | 0.0863 | 0.2658 |
| C08 | E2 IWM vs SPY+QQQ | 0.4332 | 0.3644 | 0.91 | 104 | 184 | 1 | 1.96 | 0.1441 | 0.4437 | 0.3580 | UNDERPOWERED | 0.0878 | 0.2704 |
| C16 | C Wed vs Tue/Thu | 0.4003 | 0.2818 | 0.207 | 122 | 96 | 4.62 | 4.61 | 0.0727 | 0.2239 | 0.1806 | UNDERPOWERED | 0.0729 | 0.2245 |
| C10 | W Fri vs Mon-Thu | 0.3814 | 0.2403 | 0.066 | 438 | 83 | 42 | 41.9 | 0.0316 | 0.0974 | 0.0786 | not underpowered |  |  |

- **Block S wave 1 (C01): MDE 0.089 at the Holm level, 0.072 unadjusted. Label: not underpowered, by a thin margin** (the line is 0.10). A pull-back smaller than about 9% of the morning move cannot be seen.
- **Wave 2, E1, E2 and Block C are UNDERPOWERED.** E1 and E2 need a slope change of 0.43-0.44 by the PREREG formula. The formula is pessimistic for E: SPY, QQQ and IWM move together (rho 0.91-0.92), so much of the noise cancels in a treated-minus-control difference; the moved-days check gives 0.27. Still far above 0.10. The label stays UNDERPOWERED either way.
- Block W (C10): 0.097, not underpowered, but it has no "before" (its 2024 rows stand in for the spread numbers) and its "after" cells are the Fridays.
- For C01 the formula (0.0290) and the moved-days check (0.0269) agree.


**Row counts above each morning-move threshold, per cell (counts only).**


| config | cell | rows | days | n_050 | n_075 | n_100 |
|---|---|---|---|---|---|---|
| C01 | control_before | 4978 | 176 | 730 | 256 | 83 |
| C01 | control_after | 6493 | 228 | 770 | 265 | 79 |
| C01 | treated_before | 1346 | 176 | 132 | 31 | 10 |
| C01 | treated_after | 1736 | 228 | 189 | 57 | 17 |
| C03 | control_before | 3141 | 110 | 442 | 162 | 57 |
| C03 | control_after | 3352 | 118 | 328 | 103 | 22 |
| C03 | treated_before | 315 | 110 | 50 | 14 | 7 |
| C03 | treated_after | 297 | 117 | 22 | 5 | 1 |
| C07 | control_before | 80 | 80 | 18 | 7 | 3 |
| C07 | control_after | 104 | 104 | 25 | 7 | 1 |
| C07 | treated_before | 164 | 83 | 47 | 17 | 7 |
| C07 | treated_after | 208 | 106 | 58 | 19 | 4 |
| C08 | control_before | 208 | 106 | 58 | 19 | 4 |
| C08 | control_after | 357 | 182 | 72 | 29 | 14 |
| C08 | treated_before | 104 | 104 | 25 | 7 | 1 |
| C08 | treated_after | 184 | 184 | 44 | 15 | 6 |
| C16 | control_before | 1084 | 242 | 216 | 81 | 30 |
| C16 | control_after | 871 | 189 | 162 | 62 | 22 |
| C16 | treated_before | 552 | 122 | 82 | 25 | 9 |
| C16 | treated_after | 444 | 96 | 78 | 30 | 12 |
| C10 | control_before | 18344 | 438 | 3033 | 977 | 344 |
| C10 | control_after | 3479 | 83 | 511 | 144 | 44 |
| C10 | treated_before | 18261 | 438 | 3049 | 969 | 307 |
| C10 | treated_after | 3488 | 83 | 495 | 164 | 54 |


**Fade measure (C02 style, |m\*| >= 0.5), smallest visible DiD.** PREREG formula: 2 x 3.08 x sd x sqrt(1/D_after + 1/D_before). sd = root mean square of the hedged afternoon move on qualifying BEFORE rows (its size only, never its sign against the morning).


| config | unit | sd_row | days_treated_after | days_treated_before | mde_holm_did | mde_unadj_did |
|---|---|---|---|---|---|---|
| C01 | bp | 118 | 121 | 85 | 103 | 83.3 |
| C01 | R | 1.15 | 121 | 85 | 1 | 0.808 |
| C03 | bp | 124 | 17 | 37 | 223 | 180 |
| C03 | R | 1.03 | 17 | 37 | 1.87 | 1.51 |

- **The fade measure is hopelessly weak as a test:** the smallest visible DiD is about 103 bp (1.0R) for wave 1 and 223 bp (1.9R) for wave 2. C02 can only describe. The slope (C01) is the test.


## 8. Planted-effect check (afternoons moved to other dates as whole days, 200 draws, seed 22)

Bars to pass: flags at most 10% of draws with nothing added; flags at least 70% with −MDE x m\* added to the treated-after rows. One-sided 5%. For Block S the p-value is the larger of the day-clustered p and the random-label p (2,000 label draws per moved panel here; the real score uses 5,000).


| config | planted_effect | flagged_nothing_added | flagged_planted | flagged_nothing_added_with_label_p | flagged_planted_with_label_p | mean_estimate_nothing_added | mean_estimate_planted | verdict |
|---|---|---|---|---|---|---|---|---|
| C01 | 0.089 | 0.040 | 0.955 | 0.035 | 0.945 | 0.002 | -0.088 | PASS |
| C03 | 0.159 | 0.075 | 0.925 | 0.065 | 0.920 | -0.006 | -0.165 | PASS |
| C07 | 0.432 | 0.050 | 1.000 |  |  | 0.008 | -0.424 | PASS |
| C08 | 0.444 | 0.080 | 1.000 |  |  | 0.001 | -0.443 | PASS |
| C16 | 0.224 | 0.050 | 0.935 |  |  | 0.008 | -0.216 | PASS |

- **All five pass.** The test code returns the planted effect with the right sign and size, and does not cry wolf on moved days. C10 has no periods to move days within, so it was not checked.
- Limit of the check: moving whole days keeps what names share within a day, but it also removes any real, ordinary link between morning and afternoon. It checks the code and the power, not the truth of the null.


## 9. Files and how to load them

Scratch (never committed):
- `/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22/panel/panel.parquet` — 139,552 rows, one per symbol-day and block.
- `/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22/panel/bars_1300_1555.npz` — `day`, `sym`, `x[row, field, bar]` (fields o h l c v; 36 five-minute bars 13:00..15:55; `times`), 44 trade-grid symbols, full sessions only.
- `/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22/panel/power.json`, `drops.csv`, `expiry_rule_agreement.csv`; `/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22/lists/expiries.parquet` (sym, date, wd, n_calls), `quotes.csv`, `cand_W.csv`; `/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22/bars/*.npz` (all 78 bars); `/tmp/claude-0/-home-user-MCF/b85be902-da4e-5d39-be2d-5047d6687d01/scratchpad/b22/daily/daily.parquet`.

In `results/` (written by this build; not in this commit, see deviation 1): `controls_S.csv`, `pairs_W.csv`, `expiry_check.csv`.


```python
import sys, pandas as pd; sys.path.insert(0, 'research/explorer/2026-12-31-B-sameday-options/code'); import lib
p = pd.read_parquet(lib.D + '/panel/panel.parquet'); lib.guard_dates(p.date)   # raises if a locked-block date is present
p = p[p.news_day == 0]                                                          # news-day rule, all groups
c01 = p[(p.block == 'S') & p.wave.isin([0, 1]) & p.period.isin(['BEFORE', 'AFTER'])]   # treated, post = the DiD cells
# power.design('C01' | 'C03' | 'C07' | 'C08' | 'C16' | 'C10') returns the same cells; power.did(d, d.a_star.values) is the tested slope DiD
```


**Columns of `panel.parquet`.** Returns are log returns in bp. Prices are raw dollars.

| column | meaning |
|---|---|
| `date, symbol` | session (YYYY-MM-DD), ticker |
| `block` | S, E, C, W or bridge. A symbol-day can sit in more than one block (SPY / QQQ / IWM are in E and bridge; E rows of 2022-11-15..2024-04-22 are in both E waves) |
| `wave` | S: 1 = wave-1 treated, 2 = wave-2 treated, 0 = control pool. E: 1 = E1 rows, 2 = E2 rows. Else 0 |
| `treated` | S: weekday expiries added. E1: SPY, QQQ. E2: IWM. C: 1 for all five. W: 1 = weeklies, 0 = monthly-only. bridge: 0 |
| `post, event_date` | post = date >= event_date. S controls carry the wave-1 date; use `period_w2` for wave 2. W and bridge: 0 and empty |
| `period` | S: BEFORE (to 2026-01-15) / GAP (01-16..01-30, unused) / AFTER, on the wave-1 calendar. E: BEFORE / AFTER. C: BEFORE / AFTER / LATE (from 2026-08-20, for C17). W: NA. bridge: the year |
| `period_w2` | S only: UNUSED (before 2026-02-02) / BEFORE (to 07-10) / AFTER (from 07-13). For C03 take wave in (0, 2) |
| `expiry_day, expiry_source, expiry_n_calls` | 1 if an option on the symbol expires that day; `alpaca` = exact date from the contract list (from 2024-01-12), `rule` = weekday rule (ETFs before that); number of call contracts expiring (0 under `rule`) |
| `weekday` | 0 = Monday .. 4 = Friday |
| `holiday_week, month_end, third_friday` | 1 if a weekday of that week was a holiday or a half day; last session of the calendar month; monthly expiry session (third Friday, or the session before when that Friday is a holiday) |
| `p0950, p1300, p1305, p1405, p1555` | open of that 5-minute bar (fallback: last close within 15 minutes before). p1305 / p1405 can be empty in a few W rows |
| `m, a` | morning move ln(p1300 / p0950) and afternoon move ln(p1555 / p1300), bp, not hedged |
| `spy_m, spy_a` | the same for SPY, bp |
| `beta, hedged` | slope of daily returns on SPY, prior 60 sessions (at least 20), 2/3 x beta + 1/3, clipped 0.2-3; hedged = 1 for S, W and bridge rows except SPY, 0 for E and C |
| `m_h, a_h` | m - beta x spy_m and a - beta x spy_a where hedged = 1, else m and a; bp |
| `atr20, atr_pct, r_unit_bp` | ATR20 in dollars on today's share basis; ATR20 / prior close (a fraction); bp per 1R = 0.25 x atr_pct x 10,000 |
| `m_star, a_star` | m_h and a_h divided by atr_pct (in daily ranges), clipped at ±3 |
| `prior_close_adj, gap_to_0950_h, news_day` | prior close on today's share basis; (hedged) move from it to p0950 in bp; 1 if that move is at least 1.0 x atr_pct in size |
| `dollar_vol_20d` | mean daily dollar volume of the prior 20 sessions |
| `spread_half_bp, spread_half_bp_1405, spread_half_bp_1555` | measured quoted half-spread per symbol (median of 10 days) at 13:05, 14:05, 15:55, bp; empty outside the 44 trade-grid symbols |
| `cost_bp, cost_bp_60, cost_hedge_bp` | LR8 round trip of the stock leg at p1305 with exit at 15:55 / at 14:05, bp; hedge leg beta x 2 bp |
| `match_id, pair_active` | W: pair id W01..W60 and 1 while the pair is still valid. S treated rows: S-<symbol>; their 3 matched controls are in `controls_S.csv` column `matched` |
| `fit_confirm, grid` | trade-grid period label (FIT / CONFIRM, by date); grid = 1 on the rows the trade grid may trade (treated stocks on Monday / Wednesday / Friday expiry days after listing; SPY, QQQ from 2022-11-17 and IWM from 2024-04-25 on E wave-2 rows, so each ETF day appears once) |
| `n_bars, n_fallback_prices` | 5-minute bars present that day (of 78); how many of p0950 / p1300 / p1555 used the fallback |

## 10. Deviations from the PREREG

Listed in full, with reasons, in the dated "Deviations" section at the end of `PREREG.md`. In short: reports merged into this file; no strike band in contract pulls; small reading choices in the ranking rules; Block W power uses 2024 rows; pair W29 unused (ticker reuse); INTC cut after 2026-10-26; extra helper columns; the asset list and contract list come from Alpaca's read-only reference endpoints.
