# EDGE_12DAY — long entry signals for 1-2 day call-option holds (underlying study)

*Educational only — not financial advice.* Research only, backtest on daily bars (not paper, not live). No orders.
Alpaca market-data GET only; the locked block 2024-11-01..2025-02-28 was never requested.
Pre-registration: `PREREG.md` (commit f917e65398, before any scoring). Configurations tried: **12** (6 signals x 2 entry
times), no tuning. Scripts: `fetch.py` (data), `study.py` (scoring), `chart.py` (pictures). Raw: `results.json`, `trades.csv.gz`.

## Failures first
- **C3 index dip (SPY down >= 1%, VIXY not spiking) — FAILS.** T2 2023-24 lost (-0.07% / 2 days, excess -0.23%), FIT lost
  (-0.78%, only 5 events), pooled t 0.04. Worked in EARLY and CHECK only. Tiny samples (30 T2 days, 22 CHECK days).
- **C4 breakout to a 20-day high on 1.5x volume — FAILS.** T2 excess -0.31%; bought at the next open it loses in
  CHECK+T2 (-0.16%, t -2.0). But it gives the **biggest moves in both directions** (+1 ATR-first rate 33-42% vs 29%
  base): breakouts predict *size*, not *direction* — the same finding as turns_1130.
- **C5 turn of month — FAILS** (t 0.4-0.6; one week = 100% of CHECK's E1 total; EARLY flat).
- **No signal clears the try-count bar** (week-clustered t >= sqrt(2 ln 12) = 2.23). Best is 1.96.
- **The survivors did nothing in 2016-2022** (EARLY, ~3,000 trades: excess -0.03%) and nothing in FIT. The edge is a
  2023-2026 phenomenon — the same regime dependence ultimate_1119 found for long mean reversion. Treat as fragile.
- Process note: the first scoring run had a bug (the "no overlapping trade" filter compared positions across the
  locked-gap seam and dropped most segment-B trades). Fixed and re-run once; no rule or parameter changed.
- Universe count typo in PREREG: the fixed list is 80 names (15 ETFs + 65 stocks), not 81. Post-earnings drift was
  skipped (no historical earnings calendar locally); earnings days are inside the stock samples.

## Results (buy into the close = E1; 2-day hold to the close of day t+2; costs in; CHECK+T2 pooled)
| Config | Verdict | n | 2-day mean | median | excess vs same names | t (week-clust.) | +1 ATR before -1 ATR (base) | best-week share CHECK / T2 | names positive | EARLY excess |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 RSI2<10 & close>50DMA | survives | 1270 | +0.40% | +0.28% | +0.24% | 1.96 | 33% (29%) | 25% / 22% | 51/80 | -0.03% |
| C6 = C1 & SPY>50DMA | survives | 1023 | +0.42% | +0.32% | +0.26% | 1.89 | 34% (29%) | 31% / 19% | 50/80 | -0.03% |
| C2 2-ATR stretch down | survives (weak) | 3681 | +0.24% | +0.23% | +0.11% | 1.24 | 31% (29%) | 16% / 22% | 54/80 | -0.04% |
| C5 turn of month | fails | 2720 | +0.25% | +0.25% | +0.11% | 0.60 | 33% | 103% / 48% | 53/80 | -0.02% |
| C3 index dip | fails | 208 | +0.12% | +0.20% | +0.01% | 0.04 | 36% | 37% / neg | 1/4 | +0.24% |
| C4 breakout+vol | fails | 917 | +0.01% | -0.04% | -0.18% | -1.18 | 35% (29%) | 73% / neg | 31/79 | -0.02% |

Buy-next-open (E2) versions: C1 +0.31% (excess +0.21%, t 1.95), C6 +0.32% (+0.23%, 1.82), C2 +0.17% (+0.11%, 1.29)
also survive; C3/C4/C5 fail. **Buying into the close beats waiting for the open by ~0.1%** (the first night carries part
of the bounce). By split, C6 E1: T2 +0.36% (n 645), CHECK +0.51% (n 378), FIT +0.21% (excess -0.01%), EARLY +0.06%.
Calendar years C6 E1: 2018 -0.65%, 2019 -0.15%, 2023 +0.50%, 2024 +0.21%, 2025 +0.41%, 2026 +0.43%.
ETFs and stocks behave alike (C6: ETF +0.44%, stock +0.41%).

![edge by period](edge_by_period.png)

## Move size and timing (what an option needs)
For the survivors (C1/C6, CHECK+T2): typical daily range (ATR) ~2.0% of price; **median best price within 2 days
+1.4-1.7% (0.7 ATR)**; 2-day close: 10th/25th/75th/90th percentiles about -2.5% / -1.1% / +1.6% / +3.2%; win rate 56%.
Of the +1 ATR hits, ~55% arrive on day 1. The *close-to-close* drift is slower: day 1 +0.16%, day 2 cumulative +0.40%.
Hit rates before a -1 ATR drop (C6 vs any day): +0.5 ATR 60% vs 56%; +1 ATR 34% vs 29%; +2 ATR 9% vs 6%;
+1% 60% vs 57%; +2% 34% vs 33%; +3% 19% vs 18%.

![move odds](move_odds_c6.png)

**Plain reading for options:** the extra move is about **+0.25% over two days** on a name that normally moves ~2% a
day. A ~0.50-delta call 1-3 weeks out earns roughly half of that (~0.1-0.2% of the stock price), while two days of time
decay plus the round-trip spread (1-3% of the option on SPY/QQQ/IWM/NVDA/TSLA, 3-7% on other blue chips; see
`../data/DATA.md`) cost about as much or more. So these signals are **real but too small on their own to pay for a
1-2 day long call on average**; they are better used as a *filter* (which day/name to buy) than as a reason to buy.
The option pricing agents should confirm with real option bars.

## Base rate and checks
Base = every day of the same names in the same split, same entry/exit/costs (unconditional 2-day mean, which already
includes the 2023-26 bull drift). Day-clustered t uses ISO weeks (2-day holds overlap). One-big-week: all survivors
< 35% in each split; mean without the best week C1 +0.36%, C6 +0.37%, C2 +0.22% (CHECK+T2).
Survivorship: today's blue chips applied back to 2016. Segment B indicators restart after the locked gap
(signals from ~mid-May 2025), so April 2025 is not in the sample. E1 uses the daily close as both signal and entry
price (a buy at ~15:45 would differ slightly); E2 bounds that.

## Rule changes in effect
None apply: this is a standalone research study; no MCF setup, sizing or exit rule is involved.

*Educational only — not financial advice.*
