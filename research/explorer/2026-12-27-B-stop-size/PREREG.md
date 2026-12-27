Educational only — not financial advice

# PREREG — B17: does a wider stop keep the move while cost per R falls? (Explorer-B, 2026-12-27)

Written before any stop result of this study was computed.

**Question.** For NEW entries only: take the same entry and the same exit rule, and move the stop from the house 0.25 daily ATR to 0.5 or 1.0. Risking the same dollars, does the trade earn more, or does it only look better because the position is smaller?

**Why it needs a test.** Average R after costs = (move captured − cost) / stop size. A wider stop divides BOTH by a bigger number. So a losing entry loses less R and a winning entry earns less R, with no change in quality. The wider stop is only *better* if the move captured per trade, in basis points (bp, 100 = 1%), goes up. Only that can turn a loser into a winner.

**Mechanism if it is true:** a 0.25-ATR stop sits inside ordinary noise. Trades are sold at a local extreme and the price then comes back. B16 found an average give-back of about 2 bp after entry events, which points this way.
**Mechanism if it is false:** stop-outs are followed by nothing on average, and the only saving is the extra cost of a stop fill.

## Prior work: a pass is unlikely
- STOPLAB B (119 live setups, stop x0.75 to x1.5): x1.5 looked +0.025R better, but only +0.003 to +0.006R after removing the size effect.
- STOPFLOOR-1127: 0 of 18 rules passed; widening tight stops helped no more than widening random ones.
- pdl1030 S1 (3x stop): −0.067R became −0.021R, still negative. pdh1022, top5_1019/1021: gains equal on random entries.
- B13: the 111 pool shorts made 0.000R before costs on 2021-24 with their own stops. B16: 74 of 112 event cells move less than one round trip.
- **New here:** generic entries instead of tuned setups, stops 2x and 4x the house size, years no rule was picked on, one stop-effect number with a luck line, and a random-entry control.
- **Rule 26:** no live setup is tuned, no gate, cap, day switch or size tilt. Failed breaks and coils (CWT14, CWT12) stay out.

## Data
Alpaca SIP 5-minute bars, split-adjusted. Universe and dates as in B16: easy-to-borrow ordinary shares, raw price ≥ $5, ATR 1.5-12% of price, overnight jump ≤ 40%; events also need $50M+ a day (pool rules use their own volume floor). Label: **one-off 5-minute simulator (E4, B17)**; weight 0 toward any minimum. Rule 31 deviation: no project engine runs one entry at several stops on event entries in 2021-24; the path code is tested against a separate rebuild.
- **MAIN** 2021-04-01..2024-09-30. **RECENT** 2025-05-28..2026-12-23. The locked block 2024-11-01..2025-02-28 is never requested.
- Already seen: B16 read these events' plain moves at 15-120 minutes in both periods; B12/B13 read the pool rules on 2021-24. No stop comparison was seen.
- **Tilt:** today's symbol list; dead names are missing.

## Entries
1. **Events:** B16's 14 events, up and down, first of its kind per stock and day, decisions 09:55 to 13:50. Each is traded both ways, *follow* and *fade*: 56 families.
2. **Pool:** the 200 frozen GEN-POOL-1222 rules, grouped by mechanism class and side (classes with 3+ rules). MAIN only, because the rules were picked on the recent years.
3. **Control:** random stock-minutes (B16's placebo), long and short. Not a test.

Entry = open of the next 5-minute bar.

## Stops and exits
Stops 0.25 (base), 0.5 and 1.0 daily ATR. "No stop" is shown as a reference only.
- **H (primary):** hold to 15:55. With no target, a 5-minute path has no doubt about which came first.
- **T (secondary):** target at a fixed 0.5 ATR for every stop, else 15:55. If stop and target fall in one bar, the stop counts first; the other order is shown as a bound.
A stop opened through fills at that open. If a stock does not trade, the next real print is used.

**Cost** = LR8: entry 1.4x before 10:30 of (1 raw cent + 1 bp); market exit max(1 cent, 1 bp); stop exit max(2 cents, 4 bp); target exit 0; plus 1.4 bp. All x3 for overnight gaps ≥ 20%.

## Numbers
For each trade, net move in bp and net R = net bp / stop bp.
- **Stop effect** at stop s = net move at s minus net move at 0.25 ATR, same trades, in R units of the wide stop. It equals R(s) − R(0.25) x 0.25/s, the size-only control used by STOPLAB. Split into *price part* (before costs) and *saved stop cost*.
- A trade counts once. Standard errors and luck lines resample blocks of 10 sessions, all families together (2,000 draws).

## Tests (MAIN)
Families = 56 event families + the pool groups; stops 0.5 and 1.0; exits H and T.
- **Q1 is the wider stop better?** Per cell: stop effect beats the two-sided max-|t| line. **Overall answer:** the average of the 28 event-direction families, follow and fade together, and the pool average, H exit, each stop.
- **Q2 does any entry make money?** Net R > 0 at stop 0.5 or 1.0 beyond a one-sided max-t line.
- **A cell SURVIVES** if Q2 holds AND stop effect > 0 AND each-day-equal net R > 0 AND R w/o best day > 0 AND best-day share < 50%. The list is frozen and pushed.

## RECENT, opened once
Event survivors: PASS = net R > 0 with Holm one-sided p < 0.05, each-day-equal > 0, w/o best day > 0, share < 50%, stop effect > 0. PROMISING = all signs right, not significant. Pool survivors cannot be confirmed here; at most PROMISING. If nothing survives, RECENT is printed for the overall stop effect as a repeat check and for the rest as description.

## Verdict
- **PASS** if a cell passes; **PROMISING** if one is promising; otherwise **FAIL**.
- Beside it one sentence answers the question itself: **"better stop"** (overall price part > 0 beyond luck in MAIN, same sign in RECENT, and above the random control), **"only smaller"** (95% range of the stop effect inside ±0.02R at both stops), or **"unclear"**.

## Description only
Share of trades stopped; what the price does after a 0.25-ATR stop-out; holding time and money tied up per R (a wide stop needs fewer shares but holds the seat longer); by year; B13's stricter stop cost and a no-extra-stop-cost version.

## Counting
(56 + pool groups) x 3 stops x 2 exits. Everything else is post hoc and counted. Three critics (statistics, prior work and rules, code) attack this draft before any score; three skeptics (rebuild, statistics, meaning) attack the results.
