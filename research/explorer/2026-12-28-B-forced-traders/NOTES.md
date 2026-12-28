Educational only — not financial advice

# B19 — forced traders instead of indicators (Explorer-B, 2026-12-28) — verdict: **FAIL**

**Short answer: knowing that somebody must trade did not give us a trade.** We tested nine simple trades around four forced events over ten years. One qualified on 2016-2020, and it lost after costs in 2021-2026.

- **The one that qualified:** buy last year's losers in the first 5 January sessions, against middle-of-the-pack stocks. It made +7.8 bp a day after costs in 2016-2020 (100 bp = 1%) and **−7.7 bp in 2021-2026**. One of 5 seasons paid.
- **Expiry-day pull to round strikes:** less than 1 bp in 2021-2026, against a cost of 5 to 6 bp. Ruled out at a tradable size from 10:00 or 13:00.
- **Index rebalance push:** no bounce worth trading was found the next session (−3.2 bp before a 9.1 bp cost).
- **Trading halts:** stocks that halted on the way up later fell about 4% to the close in 2021-2026. The prices are real, but **this is not a setup**: the profit sits in stocks we probably could not have shorted (section 2).

![All nine trades](charts/forced.png)

Source: **event study** (returns, not a simulator, not Live). Liquid US stocks, dead tickers included, SPY hedge. The locked block was never read.
**Order:** plan pushed (15c0382a), pick frozen and pushed (080e2ee2), then 2021-2026 opened once.

## 1. The nine trades (bp per day, before cost; t is by day or event)
| Trade | 2016-2020 | t | 2021-2026 | t | Cost 2021-26 | After cost 2021-26 | w/o best day | What we can say |
|---|---|---|---|---|---|---|---|---|
| **January losers, long (the pick)** | +18.9 | 2.84 | +3.2 | 0.30 | 11.0 | **−7.7** | −11.8 | not shown |
| December losers, short | +3.5 | 0.79 | −3.8 | −0.51 | 10.9 | −14.7 | −17.2 | not shown |
| Index rebalance, fade the push next day | +1.6 | 0.30 | −3.2 | −0.60 | 9.1 | −12.3 | −14.1 | not shown* |
| Expiry, from 10:00, away from the strike | +1.5 | 1.33 | +0.9 | 1.25 | 6.1 | −5.2 | −5.5 | ruled out |
| Expiry, from 13:00, toward the strike | +0.1 | 0.15 | −0.2 | −0.41 | 5.4 | −5.7 | −5.8 | ruled out |
| Halt on the way down, buy, to 15:50 | +205 | 1.09 | −387 | −2.35 | 81 | −468 | −523 | sign flipped |
| Same, 30 minutes | +103 | 0.91 | −54 | −0.67 | 100 | −155 | −175 | not shown |
| Halt on the way up, short, to 15:50 | +126 | 1.24 | +413 | 3.56 | 75 | +338 | +315 | did not qualify; see 2 |
| Same, 30 minutes | +85 | 0.76 | +15 | 0.20 | 86 | −70 | −80 | not shown |

*Over all ten years together the rebalance trade and the December trade are ruled out at the size of their cost; pooling was decided afterwards.
- **Best-day share:** 48% of the January trade's profit in 2016-2020; not defined in 2021-2026 because the total is negative. For the up-halt short it is 7%.
- **To qualify, a trade needed** t of 1.5 or more, a move larger than cost, and still larger than cost without its best day, all on 2016-2020.
- **Number of units** (first / second period): January 20 / 25 days, December 47 / 44 days, rebalances 23 / 29, expiries 59 / 67, days with a down-halt 67 / 190, days with an up-halt 120 / 315.
- **Long/short trades show the average of the two legs,** so they compare with one round trip.

## 2. The halt pattern: interesting, but not ours to trade
We saw this only after it had failed to qualify, so its t-values flatter it. A skeptic tried to break the up-halt short in 2021-2026 (385 trades, 315 days):

| Cut | After cost, bp | t |
|---|---|---|
| All trades, per day | +338 | 2.9 |
| On today's easy-to-borrow list (123 trades) | +10 | 0.1 |
| Not on that list (262 trades) | +474 | 3.2 |
| Under the uptick rule (198 trades) | +665 | 3.9 |
| Not under the uptick rule (187 trades) | −16 | −0.1 |
| With a 10% stop | +47 | 0.6 |

- **The profit is where we cannot easily trade.** Half the entries were under the uptick rule, which bans selling at the bid. Borrow fees are not in any number.
- **The easy-to-borrow list is today's,** so it is unfair to stocks that crashed later. Counting every dead ticker as borrowable lifts +10 to only +89 (t 0.8).
- **Without a stop the risk is extreme:** the worst short lost about 150%.
- **The halt itself is not shown to matter.** Similar stocks that never halted fell about as much (difference −32 bp, t −0.3).
- **The halts are real:** 98% carried the exchange's reopening code, and the 15 largest wins and losses matched the raw tape.
- **Down-halts flipped sign** between the two periods, so neither side is a rule.

## 3. The other events
- **January losers:** cleaning the data did not rescue them. Against equally jumpy stocks they made +8.8 bp in 2021-2026 (t 1.35), still below cost.
- **Index rebalance:** the push did not reliably come back overnight either (+16.8 bp in 2016-2020, −0.5 in 2021-2026, both less than on ordinary Fridays).
- **Leveraged-fund and month-end rebalancing** were already tested and failed, so they were not repeated. The table is in PREREG.

## 4. Costs are probably higher than assumed
On 137 sampled quotes, the median half-spread was 7.8 bp at 09:50, 10.6 at 10:00 and 5.9 at 13:00. Our line assumes 3.1, 2.5 and 1.7. Fills inside the quote are possible, so the truth lies in between. This makes the fails safer, and the January pick would probably not have qualified. B18 found the same at 10:00.

## 5. Limits
- **Halt tests are very noisy** (one day swings 10% to 15%), so small effects there cannot be seen.
- **Halts are covered only in stocks already up or down in a range of 8% or more that day,** with $30M or more in usual dollar volume.
- **January and December rest on few seasons,** and stocks under $5, where tax selling may be strongest, were left out. December 2026 has 5 of its 9 full sessions so far.
- **Option open interest was not available,** so this rules out a tradable pull after 10:00, not pinning as such.
- **2021-2026 includes the program's older holdouts;** they were scored once here.

## 6. Counting and corrections
- **Configs:** 9 planned tests, two directions each; 1 moved on. Three skeptics made about 413 later looks, description only.
- **Checked by rebuilding:** three agents rewrote the 2016-2020 scoring and three rebuilt or attacked 2021-2026. The trades match and no look-ahead was found in the trades.
- **Fixed before 2021-2026 was opened** (list in PREREG): two halts one minute too early, one missing control pairing, one after-hours SPY price, stale prices on reused tickers, seven false losers. A reconstruction of the old code picks the same trade.
- **The halt control is weak:** it matches the 5-minute move, not the day's gain. Its +242 bp edge in check_all.csv should not be read as a halt effect.
- **Small wording points:** the control rule for halts was edited in the same commit as the first results. Rebalance March 2025 drops out for lack of history after the locked block. Seven of 29 rebalance controls are shared days.
- No Live results are used, so no Live rule change affects these figures.

Files: PREREG.md, PROPOSALS.md, code/ (lib, net, s0-s3 data, trades, confirm, score, desc, chart), results/ (fit, power, check, check_all, halts, t4b_days). Bars were scratch and are deleted; s0 to s3 rebuild them.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B19 is done: FAIL. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has two method notes (measured spreads; borrow and uptick-rule lines in every short study on volatile stocks) and two record-only backlog lines.
- New topics B73 to B76 are in TOPICS.md. Commits: plan 15c0382a, pick frozen 080e2ee2, results 77dcf391.
- Scope slip, disclosed: while checking which sites were reachable, this run fetched one public README from another GitHub repository (fja05680/sp500), which is outside this session's repository scope. Nothing from it was used.
