Educational only — not financial advice

# B17 — does a wider stop keep the move while cost per R falls? (Explorer-B, 2026-12-27) — verdict: **FAIL**

**Short answer: no. On the same entries, a stop two or four times as wide caught no more of the move: −0.4 and −0.7 bp per trade in 2021-24 (100 bp = 1%), both within luck. Average R looks much better, from −0.106R to −0.024R, but 97% of that is only because 1R got bigger. No entry was shown to make money at any stop.**

- **After a stop-out, nothing happens on average.** From a 0.25-ATR stop to 15:55 the price moved −1.1 bp (2021-24) and −0.1 bp (2025-26) for the trade. "Stopped at the low, then it came back" is real, but the opposite is just as common.
- **In our accounts a wider stop means more money at risk, not a smaller position.** The roughly $500 slot sets almost every lot, so the shares stay the same. A 1.0-ATR stop risks about four times the dollars and saves about 5 cents a trade.
- **Live today this is a small issue:** 52 of the 63 setups with a known ATR use nearly the same stop (0.20 to 0.35 ATR).

![Smaller, not better](charts/smaller_not_better.png)

- **ATR** = a stock's normal daily range. **The house stop** is 0.25 ATR.
- **Source:** one-off 5-minute simulator (E4, B17) unless labelled Live. Costs in. MAIN = 2021-04 to 2024-09 (875 days). RECENT = 2025-05-28 to 2026-12-23 (389 days). The locked block was never read.
- **Entries:** 14 ordinary chart events, each up and down and traded both ways (56 versions); 166 generator pool rules in 14 groups, MAIN only because they were picked on the recent years; random minutes as a control.
- **Exit:** hold to 15:55. A second exit with a 0.5-ATR target gave the same picture, except that events at 1.0 ATR in RECENT become "unclear" by a hair.
- **Order:** plan pushed (e4fee5d2), then counts, then the empty survivor list (b93052a5), then RECENT opened once.

## 1. Does the wider stop catch more?
Extra move compared with the 0.25-ATR stop, same trades, before costs:

| | stop | extra move, bp | day t | 95% range, all rows corrected | label from the plan |
|---|---|---|---|---|---|
| Events, MAIN | 0.5 | −0.4 | −1.3 | −1.1 to +0.4 | **no material difference** |
| Events, MAIN | 1.0 | −0.7 | −1.4 | −2.1 to +0.6 | **unclear** (only a small harm is left open) |
| Events, RECENT | 0.5 | −0.3 | −0.9 | −1.1 to +0.5 | no material difference |
| Events, RECENT | 1.0 | −0.4 | −0.6 | −1.9 to +1.2 | no material difference |
| Pool, MAIN | 0.5 | +0.5 | 0.7 | −1.5 to +2.5 | **unclear** |
| Pool, MAIN | 1.0 | +1.0 | 0.9 | −2.0 to +4.0 | **unclear** |
| Random minutes, MAIN | 0.5 / 1.0 | −0.2 / −0.3 | −1.6 / −1.3 | −0.6 to +0.2 / −1.1 to +0.4 | control |

- **For the average event a gain of 2 bp or more is ruled out** in both periods and at both stops. One round trip costs 7 to 9 bp.
- **The pool's small plus is market exposure.** With SPY's move removed it is −0.05 and +0.02 bp (planned figure).
- **No difference from random minutes was shown for events** (+0.04 and −0.14 bp).
- **This is about averages.** No single event was shown to gain, but at 1.0 ATR none of the 56 is proven to be inside ±2 bp either.

## 2. Why R looks better
Average R per trade after costs (each group equal):

| | 0.25 ATR | 0.5 ATR | 1.0 ATR |
|---|---|---|---|
| Events, MAIN (n 4,683,786, 875 days) | −0.106 | −0.050 | −0.024 |
| … w/o best day | −0.108 | −0.051 | −0.024 |
| Pool, MAIN (n 592,919, 875 days) | −0.058 | −0.020 | −0.007 |
| … w/o best day | −0.068 | −0.027 | −0.011 |
| Random minutes, MAIN | −0.104 | −0.048 | −0.023 |
| Events, RECENT (n 2,870,206, 389 days) | −0.096 | −0.044 | −0.021 |

Day t: events MAIN −16.7 / −16.0 / −30.3, pool −2.4 / −1.4 / −0.9. No best-day share, because every total is negative.

- **Where the events' +0.082R comes from:** bigger 1R 97%, fewer costly stop fills 6%, price −3%. RECENT: 96%, 6%, −2%.
- **The same trades in dollars** at our lot size (events, MAIN): −$0.39, −$0.36 and −$0.34 a trade, with about $4, $8 and $16 at risk.
- **Checked against Live:** since 2026-12-07 the nine testing accounts' median lot was $393 to $486, with $5 to $8 at risk.

## 3. Does any entry make money at a wide stop?
**No survivor in 280 tests, so nothing went on to a confirmation.** The best day t was 1.56 against a luck line of 3.60. Best versions, exit H:

| | period | n / days | avg R | day t | w/o best day | best-day share |
|---|---|---|---|---|---|---|
| Pool "fade of an extended day", long, 1.0 | MAIN | 15,451 / 745 | +0.037 | 1.56 | +0.028 | 26% |
| Same, 0.5 | MAIN | 15,451 / 745 | +0.046 | 1.07 | +0.028 | 41% |
| Gap filled up, follow, 0.5 | MAIN | 3,724 / 581 | +0.041 | 0.39 | −0.031 | 169% |
| | RECENT | 3,359 / 315 | −0.019 | −0.43 | n/a | none, total negative |
| Up 10% on the day, follow, 0.5 | MAIN | 1,468 / 511 | +0.025 | 0.60 | −0.002 | 108% |
| | RECENT | 1,884 / 339 | +0.027 | 0.78 | +0.018 | 34% |

- **"Not shown" is not "proven to lose".** Only 80 of the 280 are proven losers. An edge under about 0.07R would usually be missed.
- **One weak hint:** after a stock is first up 10%, the wider stop caught more on average, but not beyond the luck line (0.5 ATR: +14.7 bp MAIN, +10.5 RECENT, t 2.6 and 1.9; with SPY removed MAIN is +7.1, t 1.4). It is one of many looks, the profit is within luck, and it needs new years.

## 4. What it means for us
1. **Compare stop widths in bp, or in ATR units, not in R.** A random entry averages about −0.10R at the house stop and −0.02R at 1.0 ATR. It is the same trade.
2. **A wide-stop loser can hide.** Our fixed lines (−0.10R to retire, −0.03R at admission) are much harder on a 0.25-ATR stop than on a 1.0. Observation only; no rule change is proposed.
3. **A wider stop does save a little cost,** about 1.6 bp a trade. It is not clearly a faster test: a true 10 bp edge still needs about 100 to 230 active days, before costs.
4. **More trades pass the 0.15R cost filter** (75%, 94%, 99%), and the average trade still loses at each of the three stops.

## 5. Live check (description only)
Live 2026-10-06 to 12-24, Testing A-H and Generator, no Graveyard, LR8 R. 75 setups with 30+ lots on 15+ days; 12 of them (funds and names outside the stock list) have no ATR, so ATR figures cover 63.

- **Stops are alike in ATR units,** so R is broadly comparable today. Avg R and stop width have no clear link among losers (rank correlation +0.05 in ATR units, range −0.22 to +0.36).
- **Re-read at the median Live stop (0.27 ATR), no setup changes sides of the −0.10R line** (avg R w/o best day; 0 of 63). Re-read at 0.5 ATR, 16 would, and at 1.0 ATR 33 (arithmetic, assuming the same move).
- **By stop width:**

| Stop, ATR | setups | lots / days | avg R per setup | avg R per lot | day t | w/o best day | move per setup, ATR |
|---|---|---|---|---|---|---|---|
| under 0.20 | 6 | 475 / 47 | −0.202 | −0.165 | −1.8 | −0.244 | −0.025 |
| 0.20 to 0.35 | 52 | 11,028 / 57 | −0.107 | −0.093 | −3.1 | −0.105 | −0.030 |
| over 0.35 | 5 | 1,750 / 37 | −0.076 | −0.049 | −1.9 | −0.059 | −0.044 |

  The widest group has the best R and the worst move per share. Five setups are an illustration, not proof.
- **Rule changes in the window:** cost filter 10-30 (part of testing) and 12-02 (all testing), LR8 booking 11-12 (earlier rows re-costed), stop rounding 11-20, burst brake 11-23, half stops on some NM-ETF lots 11-30, ARENA 12-02, scaled halt 12-03 (no fixed −20R halt; the −2R setup stop also counts open R).

## 6. Earlier studies agree
STOPLAB (+0.003 to +0.006R once size is removed), SIZESTOP (+0.0015R of price), p1_1029 (R rises toward zero, never crosses it in its check period) and STOPFLOOR (widening random trades helps as much). STOPLAB and SIZESTOP found a tiny plus, our events a tiny minus; neither matters. **New here:** four times the width, plain entries, and 2021-24 at scale.

## 7. Checks and limits
- **Configs:** 420 planned numbers, 280 tested, 12 answer rows. About 6,000 post hoc looks by five checkers are description only.
- **Before scoring,** three critics found four code bugs and overlapping verdict labels. All fixed before any result was seen.
- **Rebuild:** separate code from raw bars matched all 1,467,814 sampled trades and four of the 14 events. Scrambling later bars changed nothing.
- **Luck lines:** on made-up data the net R line gave 9 to 11% false alarms, not 5%. That is too lenient, which only strengthens a "none passed".
- **Stops of 0.10 to 2.0 ATR, no stop, and a 60-minute exit** all gave average extra moves within ±1.2 bp for events and random minutes (post hoc).
- **Fill bias is small:** price is about 1 bp worse by the end of the stop bar. If the stop is judged on bar closes and sold at the next open, the extra move is +0.13 / +0.07 bp in MAIN and −0.18 / −0.23 in RECENT (sample of 160 stocks).
- **Cost** is stricter than LR8 (entry, fees, and x3 after overnight gaps of 20%+). Plain LR8 changes no verdict.
- **Rule 31:** this is a private path loop. The existing stop-width engines do not hold these entries or years; flagged in PROPOSALS.md.
- **Planned descriptions kept in results/ only:** holding time and money tied up (an1_practical), by year (an1_by_year; events negative in all six years), w/o top 2 days (main.csv), other cost models (main_cost, recent_cost).
- **Not covered:** filtered setups, setups with their own targets or trails, real quote fills, dead tickers. April 2025 is in neither period.

Files: PREREG.md, PROPOSALS.md, code/ (stops, score, pool_fires, test_b17; an = analysis, sk = skeptics), results/, charts/. The bars were scratch and are deleted.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B17 is done: FAIL. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has one method note, one rule 31 deviation to record and one backlog line (record only).
- New topics B65 to B68 are in TOPICS.md. Commits: plan e4fee5d2, counts 6f43b587, frozen empty survivor list b93052a5, results and topics decd87cf.
