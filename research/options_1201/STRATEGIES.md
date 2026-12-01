# Early options strategies — plain-language summary (2026-12-01)

*Educational only — not financial advice.* Research only, paper ideas, no orders. Sources: `edge_12day/`, `edge_37day/`, `options/`, `lit/`, corrected by `REVIEW.md`. 44 pre-registered configs tried (12 + 10 + 22); none cleared its bar. No MCF live rule change applies (stand-alone daily-bar study).

## 1. Honest verdict
No tested way of buying calls on MCF signals beat buying the same call on a random day, after costs. After the skeptic re-priced thin fills, all 22 option setups lose in the latest period (2025-10..2026-11, -3% to -14% of premium). The stock edge after a dip (+0.26% over 2 days, 2023-26 only) is smaller than the toll a call charges: a 0.50-delta call (moves ~half as much as the stock) needs ~+0.4% just to break even. So: nothing is ready to trade for real. What is worth starting tomorrow is a **paper log** of Strategy B with fixed rules, and using the entry rules in Strategy A on any call you buy.

## 2. Strategies

### A. "Buy the call right" — **Supported** (as risk control, not an edge)
- **Look for:** any bullish idea you already have.
- **Option:** delta 0.60-0.70 (slightly in-the-money); expiry at least 3x the hold (2-day hold -> 14+ days; 5-day hold -> ~40 days). Plain call, not a call spread (spreads pay two spreads; lost more in 8/8 tests).
- **Entry:** ~15:45 ET, using that bar's price.
- **Avoid:** earnings inside the hold, names with wide spreads (XLK/XLF/XLE/XLV/DIA, XOM, JPM: 6-50%).
- **Numbers:** 0.70-delta wins 45-51% vs 34-42% for 0.30-delta; 14-day beat 7-day at every delta (2-day hold, 0.50-delta: -0.7% vs -4.1% avg).
- **Risk:** still loses on average if the idea has no edge.

### B. RSI(2) dip, 2-day hold — **Lead** (stock-level; options not proven)
- **Look for:** RSI(2) below 10 (2-day momentum gauge: very oversold), close above its 50-day average, SPY above its 50-day.
- **Option:** prefer the stock; if a call, 0.70-delta, 14 days to expiry; SPY/QQQ/IWM first.
- **Entry:** 15:45 ET signal day. **Exit:** close of day 2.
- **Numbers (stock):** n 1023, +0.42%/2 days, +0.26% above normal, t 1.89, 56% wins (2023-26). Zero edge 2016-22 (+0.06%). As calls (#4): -1.3% vs -2.4% random, n 143. ETF-only calls looked good (+10%) but IWM carried it and re-priced it is +2.7%; not proven.
- **Risk:** regime — works only in some markets.

### C. 2-ATR stretch, 5-day call — **Idea-only** (failed after correction)
- **Look for:** price 2 ATR (2 typical daily ranges) below its recent average.
- **Option:** 0.50-delta, ~40 days; sell at +50%, -50% or day 5.
- **Numbers:** headline +2.0% vs -1.6% random (n 342) became **-1.6%** after re-pricing; latest period -1.1% (re-priced -5.3%); all gain from the 2025 rebound (+13.7%). Top 5 of 354 trades = 85% of profit (#13).
- **Risk:** a few big days and earnings gaps carry it.

## 3. Pre-trade checklist (any long call)
1. Do I have a reason the stock rises more than ~0.5% within my hold?
2. Expiry at least 3x the planned hold.
3. Delta 0.60-0.70, not cheap out-of-the-money.
4. No earnings, FOMC, CPI or payrolls inside the hold.
5. Spread under ~5% of mid (stocks) or 2% (ETFs).
6. Exit date and max loss written down before entry.
7. Is the stock itself a cheaper way to get this move?
8. Paper only until 30+ logged trades.

## 4. Chart data
Pictures already made: `options/fig_breakeven.png`, `options/fig_configs.png`, `options/fig_by_period.png`, `edge_12day/move_odds_c6.png`, `edge_12day/edge_by_period.png`.

**Avg return on premium by delta** (2-day hold, 14 days to expiry):
| Delta | Avg | Median | Win |
|---|---|---|---|
| 0.70 | -1.3% | -7% | 45% |
| 0.50 | -0.7% | -10% | 41% |
| 0.30 | -0.8% | -16% | 38% |

**By days to expiry** (2-day, 0.50-delta): 7 days -4.1% (median -19%); 14 days -0.7% (median -10%).

**Signal vs random day, re-priced** (avg / random): #5 2-day -2.8% / -1.7%; #13 5-day 21d -> +2.1% / -1.5%; #16 5-day 40d -> +0.4% / -1.2%; #20 bracket -> -1.6% / -2.4%.

**By period, Strategy C call #13** (T2 2024 / FIT 2025 / CHECK 2025-26): +1.6% / +35.2% / -5.1% (re-priced CHECK -7.9%).

**Stock path after signal (cumulative close, %)**:
| Day | B (C6) | C (stretch) |
|---|---|---|
| 0 | 0 | 0 |
| 1 | +0.16 | — |
| 2 | +0.40 | — |
| 3 | — | +0.03 |
| 5 | — | +0.18 |
| 7 | — | +0.41 |

**Hit rates, B vs any day** (target before -1 ATR): +0.5 ATR 60% vs 56%; +1 ATR 34% vs 29%; +2 ATR 9% vs 6%.

**Break-even:** 0.50-delta call needs ~+0.4%; then acts like ~18x stock (14-day, 2-day hold) or ~10x (40-day, 5-day hold). 2-week at-the-money SPY call held 5 days needs +0.65%; SPY got there on 42% of days.

## 5. Shorts / puts
Not pursued, matching the owner's view that downside moves are news- and momentum-driven. Evidence: turns_1130 found speed/stretch/volume predict big moves (AUC 0.73-0.77) but not direction; edge_12day C4 breakouts gave bigger moves both ways (+1 ATR-first 35% vs 29%) with no upside edge. Literature: option buyers overpay on average (Carr & Wu 2009); hedged index calls lose more when volatility is high (Bakshi & Kapadia 2003). Next step, if any, is a direction-neutral test (straddle after a fast stretch), not puts.

*Educational only — not financial advice.*
