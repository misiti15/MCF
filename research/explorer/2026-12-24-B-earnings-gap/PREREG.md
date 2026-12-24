Educational only — not financial advice

# B6 — Does a big news gap that holds keep going? Pre-registration (Explorer-B, 2026-12-24, written before any outcome was computed)

## Question and mechanism
The Outsider's rule s51 was PROMISING on 39 trades (2-year-plus 1-minute backtest, 159 names: +154 bp, +0.20R, day t 1.45, 54% of profit from one day).
Mechanism: a big overnight news gap on extreme early volume is under-reacted to; slow institutions keep buying (selling) all day, so price that
holds beyond its opening range keeps drifting. Falsified if the rule makes nothing after costs on names and years it was never seen on.

## What we already know (so nobody is surprised)
- SC1 (guild 1109): event-gap hold, lab names, 2 years: 0 of 12, rework about 0. ULT-28 EARN-GO: 0 of 12, check −0.048R. ER5 with-the-gap 2021-22: −0.098R,
  t −4.3. EVD1: after-close reporters lean AGAINST the gap by about 0.05 ATR. So the prior is negative; the honest expectation is FAIL.
- What is new here: (1) s51 exactly as frozen, with its volume >= 5x filter; (2) every US stock, dead ones included; (3) 2016-2020, years no MCF intraday gap study has used (2016-2018: no MCF earnings study either);
  (4) the real bid-ask spread at each signal, from recorded quotes.
- Lineage tries before this study: 869 (EVD1 family) + 12 (SC1) + 12 (ULT-28) + 6 (s51, t07, t10, t12 family) = about 899.
- Rule 26: not on the list (no gate on a live setup, no day-type switch, no latency project). Live trading blacks out earnings names for +-4 days, so
  any use on earnings days would need an owner exception.

## Data (label: 1-minute event backtest; Alpaca SIP, GET only)
- Universe per day, facts known before the open: US common stocks, active or delisted, prior raw close >= $5, 20-session mean dollar volume >= $20M,
  20 unbroken sessions. ETFs, funds, notes, warrants, units, preferreds are dropped by name. Alpaca's asset list leaves out many dead tickers (TWTR, SIVB, ATVI), so every other
  possible 1-4 letter ticker was tested for real volume: 3,159 found (code/s0_dead.py). Dead tickers have no name on file; those with a V1 / V2 / V9 signal are sorted into
  common stock / fund / unknown by ticker knowledge BEFORE scoring, blind to results; unknowns stay in and are counted. The name filter uses today's names;
  tickers later reused by a fund (FB) are put back from a fixed list (code/s2_intraday.py).
- **Not news gaps, removed before scoring:** (a) the adjusted and raw overnight moves differ by more than 1.5% (split, spin-off, special dividend); (b) a spin-off, split or stock-dividend
  ex-date in Alpaca's corporate-actions list; (c) every V1 / V2 / V9 signal with |gap| >= 15% is checked by date, ticker and gap only for an unadjusted spin-off or reorganisation. List saved.
- Event days 2016-02..2024-10-31 and 2025-04-01..2026-12-23. **Locked block 2024-11-01..2025-02-28 never requested** (the download helper refuses). Half days skipped.
- gap = 09:30 bar open / prior regular close − 1 (dividend- and split-adjusted). relvol = volume 09:30-09:44 / its mean over the 20 earlier sessions.

## The frozen rule (V1, primary, s51 copied unchanged)
|gap| >= 5% and relvol >= 5. At 10:00, long a gap-up whose 09:59 close is above the 09:30-09:44 high; short a gap-down whose 09:59 close is below that
range's low. Enter at the 10:00 bar's open (that minute must have volume). Stop = other side of the 09:30-09:59 range. No target. Exit at the 15:55 bar close.
Stop is checked first in each minute; a bar opening through the stop fills at its open. 1R = |entry − stop| (at least 5 bp). An open already at or through the stop = no trade, counted.
Missing minutes: no stop check without a print. No print at 15:55: the first later bar's open through 15:59, with stop costs; if none, the last traded price with stop costs, flagged "halted", never
dropped; V1 is repeated with each flagged trade at −1R if that is worse.

## Costs (always in; this is the scored basis)
Bars give trade prices, so each side pays half of the **measured** spread (median NBBO spread in the first 2 seconds of 10:00 for the entry and of 15:55 for the exit;
a stop pays the larger of the two). On top, LR8: entry 1 bp; time exit max($0.01, 1 bp); stop max($0.02, 4 bp); dated SEC / TAF fees. Shorts pay 5 bp borrow.
Uptick rule: a short in a stock that had traded 10% or more below its prior close before 10:00 pays the FULL spread at entry. V1 is also shown without those shorts and without names that are dead or
not easy-to-borrow today; if V1 only passes / is promising with them, it is FAIL (not tradable).
Missing or crossed quotes: the 75th percentile spread of the same price / volume group. The Outsider's own cost formula is shown beside it for comparison.

## Blocks
- **N1** 2016-02..2020-12, all names: never used for an intraday gap-hold rule. Daily earnings reactions of 2019-2020 were studied (bdi/earnings, scan2_1207), so only
  2016-2018 is fully unseen. Shown also as 2016-2018 alone and without 2020.
- **N2** 2021-01..2024-10 and **N3** 2025-04..2026-12, only companies outside the Outsider's 159 (FB counts as META, GOOG as GOOGL). New names, but other studies have used parts of these years.
- **OLD** the 159 names since 2021: replication check only, never counted as new evidence.
- New evidence = N1 + N2 + N3.

## Configurations (12, one table, all reported)
V1 frozen rule. V2 relvol >= 3 (the Outsider's other setting). V3 long only. V4 short only. V5 earnings events (a report dated on the event day or the session before in the
Nasdaq calendar 2019+, the Yahoo list, or the news calendar from 2026-04-29) that could have caused the gap: pre-market on the day or after-close the session before; an untimed report on either date
counts; one timed after-close or in market hours on the day, or pre-market the session before, does not. V6 not earnings: no such report, and the same source has a report for the symbol within 120 days
before and within 120 days after. The rest is "unknown", counted. V7 5% <= gap < 10%. V8 gap >= 10%.
V9 failed gap: same event, but the 09:59 close is beyond the OPPOSITE end of the 15-minute range; trade against the gap, stop at the other side of the 30-minute range.
V10 the stock's 5-session move to the prior close was against the gap (fresh news, not a run-up). V11 dollar volume $20-100M. V12 dollar volume >= $100M.
V3-V8 and V10-V12 are cuts of V1. Holm at 5% over the 12 two-sided p-values of day-mean net R on new evidence.

## Controls (not rules)
C1 quiet gaps: same rule, relvol < 3, from a seeded 25% sample. Description only (few days, mostly spring 2020). C2 loud gaps that do NOT hold (|gap| >= 5%, relvol >= 5, not V1), traded with
the gap at 10:00, same stop and exit. V1 against C2 is compared in net bp: difference of the day-mean averages, SE from 10,000 bootstraps of whole days (seed 1224). C3 net bp minus side x SPY's move
from 10:00 to the trade's own exit minute, times 1.0 and 1.5: "not just the market" only if positive at both.
C4 random side: the V1 trades with sides flipped at random, stop the same distance on the other side, same costs, 1,000 draws (seed 1224).

## Statistics
One value per day = mean over that day's trades (net R, and net bp). Day-clustered t on those; also the pooled average per trade, average without the best day and the best 2,
best-day share, green days, SPY up / flat / down from 10:00 to 15:55 (+-0.25%), and each calendar year. Mean = average over days of the day-mean (each day weighs 1).
Without the best day = that average after dropping the day with the largest day-mean. Best-day share = largest day SUM of net R / total net R; a total <= 0 counts as failed.
Stated before scoring, from signal counts only: SE = 0.9R / sqrt(days) (0.9R from the Outsider's published spread); detectable with 80% power = 2.84 x SE at t 2.0, 4.14 x SE at t 3.3.

## Verdict on V1, new evidence, net R (fixed now)
- **PASS:** mean > 0 with day t >= 3.3 (rule 22's testing bar for about 911 tries), mean > 0 in each of N1, N2, N3, without best day > 0, best-day share < 50%,
  positive on SPY-up AND SPY-down days, beats C2 with t >= 2, above the 95th percentile of C4, at least 54% of traded months positive.
- **PROMISING:** mean > 0 with day t >= 2.0, N1 > 0 and at least one of N2 / N3 > 0, without best day > 0, best-day share < 50%.
- Both also need: pooled net R per trade > 0, day-mean net bp > 0, and day-mean net R > 0 with each trade clipped to [−3, +3].
- **FAIL:** anything else. "Ruled out" if the 95% upper limit of day-mean net R is below +0.05R, else "not proven either way".
- V2-V12 cannot rescue V1. One that clears Holm at 5% AND is positive in all three blocks with >= 30 trade-days each, best-day share < 50% and day-mean bp > 0 is
  reported as a lead for a NEW forward test only. A cut is called better than V1 only if it beats the rest of V1 with bootstrap t >= 2.

## Process
Two outcome-blind critics attacked this plan before it was pushed; their fixes are in the text above.
Data build -> this file pushed -> scoring by independent agents -> skeptics rebuild it in separate code and attack it -> NOTES. No setup, config, seat or rule changes.
