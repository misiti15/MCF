# Options data scout — what MCF can actually use (2026-12-01)

*Educational only — not financial advice.* Research only: every call below is a read-only GET on
`data.alpaca.markets` (market data). No trading endpoints were called, no orders, no secrets written.
The locked block 2024-11-01..2025-02-28 was never requested (`optdata.assert_not_locked` refuses it).

## Bottom line
- **Real historical option prices exist from 2024-01-18 onward** (daily + minute bars and trades, OPRA),
  for every name tested (SPY, QQQ, IWM, DIA, AAPL, MSFT, NVDA, AMZN, META, GOOGL, TSLA, AMD, JPM, XOM,
  XLK, XLF, XLE, XLV, SMH, TLT, GLD; SPX and VIX options are also served).
- **No historical quotes (bid/ask), greeks or IV.** `/v1beta1/options/quotes` returns 404. Bid/ask, greeks
  and IV exist only in *today's* snapshot (`/v1beta1/options/snapshots/{underlying}`).
- So backtests = **real option bars where they exist (2024-01-18 → now: covers FIT and CHECK, and T2 only
  from 2024-01-18..2024-09)**, with a spread cost charged from today's measured spreads; **Black-Scholes from
  underlying bars for T2 2023-01..2024-01-17 and any gaps.**

## What was probed (small requests, 2026-12-01 ~15:24 ET)

| Endpoint (GET, data.alpaca.markets) | Works? | Coverage / notes |
|---|---|---|
| `/v1beta1/options/snapshots/{UNDER}` feed=`opra` (also `indicative`) | yes | Live chain. Filters: `expiration_date_gte/lte`, `strike_price_gte/lte`, `type`, `limit<=1000`, `page_token`. Fields: latestQuote (bp/ap/bs/as/exchanges), latestTrade, minuteBar, dailyBar, prevDailyBar, **greeks (delta, gamma, theta, vega, rho) + impliedVolatility** (greeks missing on same-day expiries). 21 names x (+-10% strikes, 0-50 DTE) = 28 calls, 17,804 contracts, 15 s. Doubles as the contract list for *live* expiries. |
| `/v1beta1/options/bars` (1Min, 1Day, ...) | yes | **First data 2024-01-18** (contracts trading before then return bars only from 01-18; Dec-2023 expiries return nothing). Fields o/h/l/c/v/n/vw. Bars only for intervals with trades. Up to ~100 symbols per call. Non-existent symbols return nothing silently. |
| `/v1beta1/options/trades` | yes | Tick trades from 2024-01-18 (price, size, exchange, condition). |
| `/v1beta1/options/quotes` (historical) | **404** | No historical bid/ask. |
| `/v1beta1/options/quotes/latest`, `/trades/latest` | yes | Today only. |
| `/v2/stocks/bars` symbols VIX, VXN | empty | Index levels are not served. VXX/VIXY ETFs are (proxy only). SPX/VIX *options* are served. |
| Expired-contract listing | not used | Data API cannot list expired contracts. Build OCC symbols yourself (`optdata.occ_symbol`) and probe several candidate strikes in one bars call; the ones that return are the real grid. (The trading API `/v2/options/contracts?status=inactive` would list them but is a trading-host endpoint — not used per the rules.) |

Rate limit header: `X-Ratelimit-Limit: 10000` per minute on this account (SIP/OPRA plan). Never hit.

**Fill-rate check (FIT, 2025-05-20..06-20, 22 sessions, the near-ATM June-2025 monthly call):** every one of
the 21 names had a daily bar on all 22 sessions. Median daily volume ranged from ~50 contracts (DIA, META
at that strike) to 3,700 (SPY). Weeklies and far-OTM strikes on ETFs like XLV/XLK/DIA will have gaps.

Local underlying data (already in the repo checkout, read-only): `data/cache_fresh/daily.parquet` and
`data/cache_fresh/1Min/` 2022-10-03..2024-09-13; `data/cache_hist/1Min/` 2024-09-16..2026-11-04 (load via
`mcf.data.store.BarStore`). Fresh SIP daily bars: `optdata.underlying_daily` (use `adjustment="raw"` to match strikes).
Earnings dates for avoiding IV crush on single names: `mcf.data.earnings.blackout`.

## Measured bid-ask spreads (full spread as % of mid)
Single snapshot, 2026-12-01 ~15:24 ET, after a volatile November (SPY 20-day realized vol 32%). Near-the-money
= strike within 2% of spot, calls and puts pooled; median. Full table incl. 75th pct, $ spread and IV:
`spreads_20261201.csv`; raw contracts (+-5% strikes): `chain_sample_20261201.csv.gz`.

| Name | 3-7 DTE | 8-14 | 15-30 | 31-50 | ATM IV (15-30) |
|---|---|---|---|---|---|
| SPY | 1.4 | 1.2 | 1.2 | 0.8 | 14% |
| QQQ | 0.9 | 0.7 | 0.7 | 1.4 | 24% |
| IWM | 2.3 | 2.2 | 2.0 | 1.3 | 17% |
| NVDA | 1.3 | 2.1 | 1.3 | 1.6 | 59% |
| TSLA | 2.9 | 5.0 | 2.9 | 3.1 | 45% |
| AAPL | 3.2 | 6.4 | 3.5 | 4.9 | 23% |
| AMZN | 4.0 | 6.7 | 3.6 | 2.4 | 36% |
| META | 1.8 | 10.5 | 3.7 | 2.4 | 41% |
| MSFT | 4.5 | 4.7 | 3.9 | 2.8 | 33% |
| GOOGL | 5.0 | 6.3 | 4.1 | 3.2 | 36% |
| AMD | 2.9 | 6.8 | 6.0 | 4.5 | 69% |
| GLD | 5.5 | 4.4 | 2.6 | 1.8 | 27% |
| TLT | 8.6 | 5.6 | 3.1 | 2.1 | 12% |
| XOM | 10.7 | 11.3 | 8.2 | 6.1 | 27% |
| JPM | 16.4 | 9.6 | 7.3 | 8.9 | 24% |
| SMH | 12.8 | 10.7 | 7.9 | 6.3 | 46% |
| DIA | 17.5 | 16.4 | 15.9 | 16.0 | 14% |
| XLK | 16.5 | 16.7 | 12.0 | 11.3 | 30% |
| XLE | 21.8 | 16.5 | 10.4 | 8.6 | 23% |
| XLF | 27.2 | 28.4 | 19.5 | 13.2 | 17% |
| XLV | 51.7 | 45.3 | 30.7 | 20.1 | 18% |

0.30-delta calls are wider still for most single names (e.g. AAPL 15-30 DTE 6.1%, MSFT 5.5%, XLV 40%).
Plain reading: **SPY, QQQ, IWM, NVDA and TSLA options are cheap to trade (1-3% round trip); the big single
names cost 3-7%; sector SPDRs, DIA, JPM, XOM and SMH cost 8-50% and should be left out of a 1-7 day
long-option study** (a 1-2 day trade on XLF would need a ~30% option move just to pay the spread).

## Implied vs realized vol (how good is an RV-multiple fallback?)
`iv_history_monthly.csv`: on the first session of each month (2024-01-22..2026-11-02, locked months skipped)
the IV of the ~30-DTE near-ATM monthly call was backed out from the option's daily **vwap** vs the underlying
daily vwap (`optdata.implied_vol`), and compared with the prior 20-day realized vol.

| Name | months | median IV | median RV20 | IV/RV median (25th-75th pct) |
|---|---|---|---|---|
| SPY | 28 | 15% | 12% | 1.25 (0.97-1.40) |
| QQQ | 24 | 20% | 17% | 1.18 (1.02-1.39) |
| IWM | 28 | 21% | 18% | 1.15 (0.99-1.26) |
| AAPL | 29 | 26% | 24% | 1.11 (0.92-1.43) |
| MSFT | 29 | 25% | 21% | 1.18 (1.05-1.54) |
| NVDA | 29 | 44% | 42% | 1.02 (0.90-1.36) |

The ratio swings from 0.4 (SPY 2025-05-01, just after the April crash) to 2.3 (SPY 2025-10-01, calm tape).
**An RV multiple is a crude IV proxy — use it only where no option bars exist.** The live chain today shows
IV well *below* RV20 (SPY 14.4% vs 31.8%) because the November spike is already fading.

## Recommended pricing approach for the backtest agents
1. **Primary (2024-01-18 onward, = FIT 2024-10 + 2025-03..09, CHECK 2025-10..2026-11-27, T2 part 2024-01-18..09):**
   real option prices from `optdata.option_bars`. For realistic entry/exit use **1Min bars** at the decision time
   (e.g. vwap of 15:45-15:59 ET for a "buy near the close" rule), not the daily close — the daily close is the
   last trade and can be hours stale. Treat bar vwap as mid; if no trade in the window, back out IV from the
   nearest bar (`implied_vol`) and reprice with `bs_price` at the decision-time underlying price.
2. **Fallback (T2 2023-01..2024-01-17, EARLY, or missing strikes):** `bs_price(S, K, T, sigma)` from underlying
   bars with `sigma = IV/RV ratio x RV20` using the name's median ratio above (SPY 1.25, QQQ 1.18, IWM 1.15,
   AAPL 1.11, MSFT 1.18, NVDA 1.02; others 1.15), and report results with sigma x0.8 and x1.2 as a sensitivity
   band. Pre-register which period uses which method; never mix them inside one score.
3. **Costs (always in):** `optdata.round_trip_cost(under, dte_entry, mid_entry, mid_exit)` = half spread on each
   side using `SPREAD_PCT` (observed medians rounded up) x **1.5 stress** + $0.05/contract/side fees. Universe
   for long-option tests: SPY, QQQ, IWM, NVDA, TSLA, AAPL, MSFT, AMZN, META, GOOGL, AMD (+GLD/TLT for 15+ DTE).
4. Holding 1-2 or 3-7 days: buy **15-30 DTE** (or 8-14 for the 1-2 day hold) so theta per day stays small and
   the spread bucket is the cheaper one; avoid single-name earnings windows (`mcf.data.earnings.blackout`).
5. Re-snapshot spreads (`chain_snapshot`) at ~10:00 and ~15:30 ET on 2-3 more sessions before trusting the cost table.

## Files
- `optdata.py` — helpers: `chain_snapshot`, `option_bars`, `underlying_daily`, `occ_symbol`, `parse_occ`,
  `third_friday`, `bs_price`, `bs_delta`, `implied_vol`, `spread_pct`, `round_trip_cost`, `assert_not_locked`.
- `spreads_20261201.csv`, `chain_sample_20261201.csv.gz` (9,533 contracts), `iv_history_monthly.csv`,
  `rv20_20261130.csv` — read with `pd.read_csv(path, comment="#")`.

Configurations tried: none (data scouting only; nothing scored).
