Educational only — not financial advice

# PREREG — B19: forced traders instead of indicators (Explorer-B, 2026-12-28)

Written before any intraday outcome was computed. Read so far: daily bars only.

**Question.** Four events where somebody MUST trade, whatever the price. Does the price move after 09:50 (and then give back, or keep going) by more than a round trip costs?

**Rule 26.** Measurement, then at most a NEW setup candidate (rule 28). No switch, filter, size, cap, pin gate or execution project for existing setups. No order is ever placed.

## Already tested, so not repeated
| Event | Earlier results |
|---|---|
| Leveraged funds rebalancing at the close | LETF1 0 of 4 (scout_1120); index funds s03 −0.5 bp (outsider_1222); 2x single-stock funds r08 −13.0 bp, t −2.38 and next-morning fade r07 (outsider_1222); day after a drop LETFDIP1 0 of 4 (scout_1223); I3 in B18 +0.9 bp before 2.4 cost |
| Month-end fund rebalancing | MEREB1 0 of 8 (scout_1127) |
| Option expiry, index funds and 2-year stock setups | s38 (29 trades), pod1022 strike-pin setups: all fail. T3 below is the 10-year stock version against fake strikes, which was never run |
| January rebound of losers | cwt-c-c5 (parked; short history). T4 is the 10-year, after-09:50, hedged version of open idea TAXLOSS1 |

## Common definitions
- **Bars:** Alpaca SIP, raw prices. 10-minute bars (T2-T4), 1-minute bars (T1). Locked block 2024-11-01..2025-02-28 never requested. Half days dropped as trade days.
- **Stocks per day, prior-day facts only:** raw close >= $5, 20-day dollar volume >= $50M (T1: >= $30M), funds, notes, warrants, units and preferreds removed, one ticker per company, dead tickers included (3,175 found). Wrong spin-off adjustments removed as in B18. Beta: 60 daily returns, 2/3 beta + 1/3, clipped 0.2-3.
- **Returns:** entry = open of the first bar AFTER the decision bar has closed; exit = open of the 15:50 bar. Each stock minus beta x SPY over the same minutes. bp; 100 bp = 1%.
- **Day value** = equal-weight mean over the event's stocks that day (for long/short tests the mean of long-leg and short-leg return). Per-trade mean shown too (B55 lesson).
- **Cost, round trip:** LR8-style line: entry 1 bp + 1 cent (x1.4 before 10:30), exit max(1 cent, 1 bp), fees 0.4 bp, hedge beta x 2 bp. T1 uses the MEASURED quoted half-spread at entry and at exit when larger than that line.
- **Periods:** FIT = 2016-01..2020-12. CHECK = 2021-01..2024-10 and 2025-03..2026-12-24. Nothing is chosen on CHECK. CHECK includes the program's older holdouts, scored once here.
- Label: **event study** (returns, not a simulator, not Live).

## The tests (9)
**T1 Halt reopenings.** *Who is forced:* stop orders and margin accounts queued up during a 5-minute volatility (LULD) halt all fill in one reopening auction. *Story:* the auction overshoots, price comes back.
- Candidates: eligible stock-days with day range >= 8% of prior close (only a data-saving screen: a 5% band halt cannot happen on much less).
- Halt from 1-minute bars: at least 4 whole minutes in a row with no bar at all, the first missing minute 09:46 or later; at least 9 of the 10 minutes before it have a bar; the last price before is >= 4% away from the open of the bar 5 minutes earlier (that gives the direction, up or down); SPY has bars throughout (no market-wide halt). A sample is confirmed on trades with the reopening condition code.
- First halt per stock-day, reopening 09:51..15:20. Decision on the close of the reopening minute, entry next minute's open.
- T1a down-halts to 15:50, T1b up-halts to 15:50, T1c down-halts +30 min, T1d up-halts +30 min. No stop.

**T2 Index rebalance, the next session.** *Who is forced:* index funds must trade at the closing price on the rebalance day. *Story:* the closing push is not information and comes back.
- Rebalance closes: last session on or before the third Friday of March, June, September, December (S&P, Nasdaq-100), and Russell reconstitution (2016-06-24, 2017-06-23, 2018-06-22, 2019-06-28, 2020-06-26, 2021-06-25, 2022-06-24, 2023-06-23, 2024-06-28, 2025-06-27, 2026-06-26, 2026-11-13).
- On that day: push = return from the 15:50 open to the official close beyond beta x SPY; closing share = volume printed from 16:00 to 16:10 divided by 20-day average daily volume. Keep the top 20% of stocks by closing share; among them long the 20% most pushed down, short the 20% most pushed up. Next session 09:50 to 15:50.
- Control: the same on the Friday one week earlier.

**T3 Monthly expiry, pull to the strike.** *Who is forced:* option dealers who are long options must sell above and buy below the strike to stay hedged. *Story:* prices near a big strike are pulled to it.
- Days: last session on or before the third Friday of every month.
- Strike grid $5 for prices $50-$200, $10 above $200 (under $50 not used). Distance at the decision time between 0.1 and 0.5 of 20-day ATR. Trade toward the strike, to 15:50.
- T3a decided at 10:00, T3b at 13:00. Value = real-strike day value minus the same trade toward FAKE strikes half a grid away. Control: the Friday one week earlier.

**T4 Tax-loss deadline.** *Who is forced:* taxable holders must sell losers by the last session of December to book the loss. *Story:* losers are pushed down in December and spring back in January.
- Losers = the 10% lowest return since the previous year-end close (2025: since 2025-03-03, because year-end 2024 is locked).
- T4a the last 10 sessions of December except half days: SHORT losers against the middle 40-60%, 10:00 to 15:50. T4b first 5 sessions of January, ranking on the finished year: LONG losers against the middle 40-60%. January 2025 is locked, 2016's January has no ranking.
- Control: the same trade in 10 sessions of mid-November (T4a) and mid-to-late January sessions 9-13 (T4b).

## Score
1. Clusters: T1 calendar day (and month as a check); T2, T3 one event = one cluster; T4 one season = one cluster.
2. FIT fixes the sign (the reverse trade may win). A test moves on if |t| >= 1.5 (clustered), |move| > cost, and still |move| > cost without its best cluster. Freeze and push `results/frozen.json`.
3. Smallest visible effect (80% power) is computed from FIT noise and CHECK counts and pushed BEFORE CHECK is opened.
4. CHECK opened once. **PASS:** net > 0; one-sided sign-flip p over clusters < 0.05 after Holm over the tests that moved on; net > 0 without the best day and best-day share < 50%; entry one bar later still net > 0; event minus control > 0 with p < 0.05 (T2-T4); short legs on easy-to-borrow names (today's list) still net > 0. **PROMISING:** same list with unadjusted p < 0.15 and event minus control > 0. Else FAIL, shown with a 90% interval: "ruled out" only if the interval lies inside +-cost, else "not shown".
5. All 9 tests are printed for both periods as description.
6. PASS / PROMISING only: one run in the existing Backtester (1 ATR stop, flat 15:50, LR8).

Expected from pure luck: about 0.13 x 9 = 1.2 tests pass |t| >= 1.5 and fewer than that also clear cost.

## Counting
9 tests, two directions. Everything else (cuts, controls, checks) is description and counted. Related open topics: B63 (halts as hidden cost), B22, B31, TAXLOSS1, IDXADD1 / IDXADD2.
