Educational only — not financial advice

# PREREG — B19: forced traders instead of indicators (Explorer-B, 2026-12-28)

Written before any intraday outcome was computed. Three critics (statistics, mechanism and prior work, code and data) attacked the draft; their fixes are in this version.

**Question.** Four events where somebody MUST trade, whatever the price. Does the price move after 09:50 (and then give back, or keep going) by more than a round trip costs?

**Rule 26.** Measurement, then at most a NEW setup candidate (rule 28). No switch, filter, size, cap, pin gate or execution project for existing setups. No order is ever placed.

## Already tested, so not repeated
| Event | Earlier results |
|---|---|
| Leveraged funds rebalancing at the close | LETF1 0 of 4 (scout_1120); index funds s03 −0.5 bp (outsider_1222); 2x single-stock funds r08 −13.0 bp, t −2.38 and next-morning fade r07 (outsider_1222); day after a drop LETFDIP1 0 of 4 (scout_1223); I3 in B18 +0.9 bp before 2.4 cost |
| Month-end fund rebalancing | MEREB1 0 of 8 (scout_1127) |
| Option expiry, index funds and 2-year stock setups | s38 (29 trades), pod1022 strike-pin setups, steady_1201 M5 (SPY / QQQ pin on monthly expiry −0.195R on 20 trades, −0.082R on 24): all fail. T3 below is the 10-year stock version against fake strikes, which was never run |
| January rebound of losers | cwt-c-c5 (parked; short history). T4 is the 10-year, after-09:50, hedged version of open idea TAXLOSS1 |
| Index additions | IDXADD1 / IDXADD2 are ideas, never run; T2 is broader (all names by closing volume), so it does not close them |

## Common definitions
- **Bars:** Alpaca SIP, raw prices. 10-minute bars (T2-T4), 1-minute bars (T1). Locked block 2024-11-01..2025-02-28 never requested. Half days dropped as trade days.
- **Stocks per day, prior-day facts only:** raw close >= $5, 20-day dollar volume >= $50M (T1: >= $30M), funds, notes, warrants, units and preferreds removed, one share class per company (the more traded one), dead tickers included (3,175 found). Wrong spin-off adjustments removed as in B18. Beta: 60 daily returns, 2/3 beta + 1/3, clipped 0.2-3.
- **Returns:** entry = open of the first bar AFTER the decision bar has closed; exit = open of the 15:50 bar. A missing bar never drops a trade: the first later bar is used (entry no later than 15:20 in T1), else the official close, SPY over the same minutes. Each stock minus beta x SPY over the same minutes. bp; 100 bp = 1%.
- **Day value** = equal-weight mean over the event's stocks that day (for long/short tests the mean of long-leg and short-leg return). Per-trade mean shown too (B55 lesson). Short legs are printed for all names and for easy-to-borrow names (today's list, a known weakness); a candidate is built only from the latter (rule 28).
- **Cost, round trip:** LR8-style line: entry 1 bp + 1 cent (x1.4 before 10:30), exit max(1 cent, 1 bp), fees 0.4 bp, hedge beta x 2 bp. T1 uses the MEASURED quoted half-spread at entry and at exit when larger than that line.
- **Periods:** FIT = 2016-01..2020-12. CHECK = 2021-01..2024-10 and 2025-03..2026-12-24. Nothing is chosen on CHECK. CHECK includes the program's older holdouts, scored once here.
- Label: **event study** (returns, not a simulator, not Live).

## The tests (9)
**T1 Halt reopenings.** *Who is forced:* stop orders and margin accounts queued up during a 5-minute volatility (LULD) halt all fill in one reopening auction. *Story:* the auction overshoots, price comes back.
- Candidates: eligible stock-days whose high-low range from 09:30 to the end of the reopening minute is ALREADY >= 8% of the prior close. The full-day range >= 8% only chooses which bars to download; every day that meets the first condition meets it, so nothing after the entry decides who is in the sample. Halts on smaller moves are not covered.
- Volatility pause (inferred from 1-minute bars): 4 to 12 whole minutes in a row with no bar, first missing minute 09:46 or later; at least 9 of the 10 minutes before have a bar; last price before is >= 4% away from the open of the bar 5 minutes earlier (gives the direction); SPY has bars throughout. Longer gaps count as news halts, shown apart, never scored.
- Confirmation before scoring: 200 random FIT halts, SIP trades at the reopening, confirmed if a trade carries condition 5. Under 95% confirmed: check all and drop the unconfirmed.
- The first halt of the stock-day that meets all conditions, reopening 09:51..15:20. Decision on the close of the reopening minute, entry next minute's open. Trades that cross another halt stay in and are counted.
- **Control:** stock-days with the same rules (range so far >= 8%) and a >= 4% move in 5 minutes the same way but NO empty run of 4+ minutes before the entry (a later halt is allowed, because it is not known yet; changed before any scoring); first such minute 09:46-15:15, entry two minutes later; up to 5 per halt from the same month, direction and half of the day, closest move size.
- T1a down-halts to 15:50, T1b up-halts to 15:50, T1c down-halts +30 min, T1d up-halts +30 min. No stop.

**T2 Index rebalance, the next session.** *Who is forced:* index funds must trade at the closing price on the rebalance day. *Story:* the closing push is not information and comes back.
- Rebalance closes: last session on or before the third Friday of March, June, September, December (S&P, Nasdaq-100), and Russell reconstitution (2016-06-24, 2017-06-23, 2018-06-22, 2019-06-28, 2020-06-26, 2021-06-25, 2022-06-24, 2023-06-23, 2024-06-28, 2025-06-27, 2026-06-26, 2026-12-11; the last one from a news summary, confirmed by volume). Q2020-03 is shown apart (S&P postponed it).
- On that day: push = return from the 15:50 open to the official close beyond beta x SPY; closing share = dollar volume printed 16:00-16:10 (shares x official close) divided by 20-day average daily dollar volume. Keep the top 20% of stocks by closing share; among them long the 20% most pushed down, short the 20% most pushed up. Next session 09:50 to 15:50.
- Control: the nearest earlier Friday (one or two weeks) that is not itself a rebalance day, paired event by event.
- Known weakness: papers say most of this push comes back overnight. T2 asks only what is LEFT after 09:50; close-to-09:50 is printed as description.

**T3 Monthly expiry, pull to the strike.** *Who is forced:* option dealers who are long options must sell above and buy below the strike to stay hedged. *Story:* prices near a big strike are pulled to it.
- Days: last session on or before the third Friday of every month.
- Strike grid $5 for prices $50-$200, $10 above $200 (under $50 not used). Distance at the decision time between 0.1 and 0.5 of 20-day ATR. Trade toward the strike, to 15:50.
- T3a decided at 10:00, T3b at 13:00. **Value = the real-strike trade alone.** Placebo: H = (real minus fake) / 2, where fake levels sit 0.3 of a grid to each side of a strike (less open interest, not none, so H is a lower bound). A stock between a real and a fake level is the same trade with the sign turned, hence the division by 2.
- Control: Tuesday of the week before expiry week (hardly any stock options expired on Tuesdays). The Friday one week earlier (a weekly expiry) is description only.
- Dealer positions and open interest are not observed. ATR in dollars uses the price at the decision time.

**T4 Tax-loss deadline.** *Who is forced:* taxable holders must sell losers by the last session of December to book the loss. *Story:* losers are pushed down in December and spring back in January.
- Losers = the 10% lowest return since the previous year-end close (2025: since 2025-03-03, because year-end 2024 is locked).
- T4a the last 10 calendar sessions of December except half days (2026: 5 of them so far, 12-17..12-23): SHORT losers against the middle 40-60%, 10:00 to 15:50. T4b first 5 sessions of January, ranking on the finished year: LONG losers against the middle 40-60%. January 2025 is locked, 2016's January has no ranking.
- Control: the same trade in 10 sessions of mid-November (T4a) and January sessions 9-13 (T4b).
- If the REVERSE of T4a wins it is evidence for TAXLOSS1, not a tax-selling pass.

## Score
Net value = frozen sign x move − cost. Main average: each day counts once.
1. **Unit:** T1 calendar day (month as a check), T2 and T3 the event, T4 the trade day with the season as a required check.
2. **FIT** fixes the sign (the reverse trade may win). A test moves on if |t| >= 1.5 on its unit (T1: by month too), |move| > cost, and still |move| > cost without its best day. Freeze and push `results/frozen.json`.
3. The smallest visible effect (80% power, at the Holm level that applies) for the net test and for event minus control is computed from FIT noise and CHECK counts and pushed BEFORE CHECK is opened. Above 3x cost = labelled UNDERPOWERED.
4. **CHECK** opened once, only for tests that moved on. p-values are one-sided sign-flips of net unit values (exact up to 20 units, else 100,000 draws, seed 19).
   **PASS, all of:** net > 0; Holm-adjusted p < 0.05; net > 0 without the best day and best-day share < 50%; entry one bar later still net > 0; event minus control (gross, paired by event; T1 halt minus its matched controls) > 0 with p < 0.05; short leg on easy-to-borrow names net > 0; T1 also per-trade net > 0 with day-clustered t >= 1; T3 also H > 0 with p < 0.05.
   **PROMISING:** same list with unadjusted p < 0.15, and event minus control (and H) > 0. If day-equal and per-trade averages have opposite signs, PROMISING is the ceiling. **T4 can reach PROMISING at most** (5 seasons), and needs 4 of 5 seasons net positive and net > 0 without the best season; it is outside the Holm family.
   Else FAIL with a 90% interval: "ruled out" only if the interval lies inside +-cost, else "not shown".
5. After that, all 9 tests are printed for both periods as description.
6. PASS / PROMISING only: one run in the existing Backtester (1 ATR stop, flat 15:50, LR8).

Expected from pure luck: about 1.2 tests pass |t| >= 1.5, fewer also clear cost. T1a/T1c, T1b/T1d and T3a/T3b share trades or days, so wins there count as one finding.

## Counting
9 tests, two directions. Everything else (cuts, controls, checks) is description and counted. Related open topics: B63 (halts as hidden cost), B22, B31, TAXLOSS1, IDXADD1 / IDXADD2.

## Amendments made before CHECK was opened (after three independent rebuilds of FIT)
- **Bug fixes:** T1 reopening from 09:51 on (two trades at 09:50 removed), last reopening 15:19; T1 missing quotes filled with the average measured spread; T2 push uses SPY's official close; T2 event minus control paired event by event (the two June events share a control day and one was lost); zero-volume filler rows (an old company's price on a reused ticker) treated as missing; no loser rank for five unadjusted corporate actions (BTI 2017, CCEP 2016, ALV 2018, PNR 2018, ETP 2017; in the CHECK years, found from ranking-year daily bars only, BAM 2022 and VYX 2023).
- **Stated:** 2016 rankings start from the first session of 2016. PROMISING asks event minus control > 0, without a p limit. T4b is also shown against non-losers of the same volatility, as description.
