Educational only — not financial advice

# B14 — which stock behaviour pays when the market is quiet? (Explorer-B, 2026-12-26) — verdict: **FAIL**

**Short answer: none of the three we tried. On quiet tapes a range fade, a peer catch-up and an own-news carry each moved price by less than 1 bp in the trade's favour over an hour, in 2021-2024, against a cost of about 9 bp (100 bp = 1%). In 2025-26 all three were slightly negative before costs.**

- **As trades with stops, all three lost:** −0.049R, −0.042R and −0.078R after costs. Trading the opposite way lost too, so the problem is cost, not a wrong direction.
- **A flat rest of day can be known, but only weakly.** Even a perfect forecast would have left all three short of their cost on average.
- **Stocks do still move on quiet tapes** (only about 8% less than on loud ones). Nothing we tested says which way.
- **One lead, on loud tapes and found afterwards:** stocks that fell hard on low volume came back by the close. It is not a pass (section 5).

![Move against cost](charts/move_vs_cost.png)

- **Quiet tape:** at the decision (every half hour, 10:30 to 14:30), SPY's move and its range since 09:50 are both at or below their own 60-session median for that time. Loud = both above. Known at entry, no hindsight.
- **Data:** ordinary shares, $50M+ a day, easy-to-borrow for shorts. **5-minute event study** unless labelled. FIT 2021-04 to 2022-12, CHECK 2023-01 to 2024-09, RECENT 2025-05-28 to 2026-12-23. The locked block was never read.
- **Plan:** pushed (a68e50bd) before scoring; the three exits were frozen and pushed (92a488e0) before CHECK and RECENT were opened.

## 1. Can a flat tape be known? Only weakly
| SPY stays within 0.3% from entry to 15:55 | quiet | not quiet | difference (95% range) | t | w/o best day | best-day share |
|---|---|---|---|---|---|---|
| FIT+CHECK (7,875 slots, 875 days) | 62.9% | 51.6% | +11.3 points (+7.1 to +15.5) | 5.2 | +11.2 | 1% |
| RECENT (3,501 slots, 389 days) | 74.8% | 65.3% | +9.5 (+4.3 to +14.5) | 3.7 | +9.2 | 3% |

- We asked for a lower bound of +10 points before calling it useful. It is +7.
- **It is mostly calm following calm.** A calm 09:30-09:50 range alone does as well (+12.6 points), and the quiet label adds nothing once SPY's range and the opening range are known (post hoc).
- **Stocks shrink far less than SPY.** The average stock's hourly move, market removed, is 32 bp on quiet tapes and 35 bp on loud ones (ratio 0.92); SPY's ratio is 0.69. RECENT agrees (0.91 and 0.66).

## 2. The three ideas, before costs (60 minutes, market removed)
| Quiet tape | period | n / days | move, bp | day t | w/o best day | best-day share | cost, bp | result |
|---|---|---|---|---|---|---|---|---|
| **A** fade a stretched, low-volume range | FIT+CHECK | 91,323 / 547 | +0.16 | 0.35 | +0.08 | 51% | 9.3 | **FAIL** |
| | RECENT | 59,311 / 240 | −0.58 | −0.76 | −0.74 | none, total negative | 9.1 | |
| **B** follow the 10 closest peers | FIT+CHECK | 37,799 / 535 | +0.83 | 1.50 | +0.64 | 23% | 9.2 | **FAIL** |
| | RECENT | 21,573 / 233 | −0.29 | −0.31 | −0.51 | none | 9.3 | |
| **C** follow a big move of the stock's own, on 2x volume | FIT+CHECK | 3,366 / 367 | −0.38 | −0.15 | −1.02 | none | 9.6 | **FAIL** |
| | RECENT | 2,680 / 193 | −1.57 | −0.42 | −2.61 | none | 9.7 | |

- **These are real "no" answers, not weak tests.** The most A could be worth is about 1 bp, B 2 bp and C 5 to 6 bp, all below cost.
- **None is shown to be stronger on quiet than on loud tapes** (A −0.30, B −0.05, C +4.38 bp in FIT+CHECK; corrected p 0.56 or higher). For C this comparison is too noisy to say anything.
- **Long and short apart** (FIT+CHECK / RECENT, bp): A −0.13 / −0.71 long, +1.60 / +0.74 short; B +0.49 / −2.57 long, −0.08 / +1.67 short; C +3.01 / −6.10 long, +0.81 / −2.08 short. No side covers its cost.
- **B's small plus is from 2021-22** (+2.32 bp); it was −0.47 in 2023-24.
- **If we had known the rest of the day would be flat (hindsight, never evidence):** averages of +0.2 to +0.8 bp. C is noisy enough that hindsight on 2021-24 does not fully rule it out.

## 3. As trades (no hedge, R after costs, one-off simulator E4 reused from B13)
12 versions were tried on FIT; all lost. The least bad exit per idea was then scored once on CHECK + RECENT:

| | n / days | before costs | cost | after costs | day t | w/o best day | same-minute average stock | result |
|---|---|---|---|---|---|---|---|---|
| A, 0.5 ATR stop, 1R target | 109,252 / 532 | +0.006 | 0.055 | **−0.049** | −8.5 | −0.051 | −0.053 | FAIL |
| B, 0.5 ATR stop, out after 60 min | 43,908 / 526 | +0.007 | 0.049 | **−0.042** | −8.1 | −0.044 | −0.048 | FAIL |
| C, 0.5 ATR stop, 1R target | 4,861 / 493 | −0.018 | 0.060 | **−0.078** | −3.9 | −0.081 | −0.049 | FAIL |

- Best-day share does not exist: every total is negative. Every idea lost in every year.
- **B does pick slightly better stocks than average** (+0.006R per trade, clustered t 2.5 to 2.8, post hoc weighting). That is an eighth of its cost, so it changes nothing.

## 4. Live (description only)
Live 2026-10-06 to 12-23, Testing A-H and Generator, no Graveyard, LR8 R.

| Tape at entry | n / days | avg R | day t | w/o best day |
|---|---|---|---|---|
| Quiet | 2,356 / 18 | −0.123 | −4.3 | −0.143 |
| Mixed | 4,506 / 32 | −0.128 | −2.3 | −0.150 |
| Loud | 16,253 / 44 | −0.148 (−0.092 without 11-25) | −2.9 | −0.157 |

- **Live cannot tell quiet from loud yet.** Inside the same setup the gap is −0.018R (range −0.140 to +0.063). With 18 quiet days, only a gap of about 0.15 to 0.2R would show.
- Best-day share does not exist (totals negative). The table leaves out entries before 10:30 (6,032 lots) and five excluded sessions (2,486 lots).
- Rule changes in the window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA 12-02, HALT-SCALE 12-03.
- No filter or switch may be read from this (rule 26). results/t4_setups.csv is a description, not a filter table.

## 5. The one lead (post hoc, not a pass)
**Stocks down 1 daily ATR or more since 09:50 on low volume, on a LOUD tape, bought and held to 15:55, market removed:**

| | n / days | before costs, bp | day t | w/o best day | best-day share | after costs, each day equal | after costs, each trade equal |
|---|---|---|---|---|---|---|---|
| 2021-04 to 2024-09 | 14,052 / 338 | +9.7 | 4.8 | +9.1 | 6% | +0.5 (t 0.3) | **−4.7** |
| 2025-05 to 2026-12 | 7,263 / 177 | +14.8 | 3.6 (2.2 in 10-session blocks) | +13.8 | 7% | +5.6 (t 1.4) | +2.4 |

- **For it:** positive before costs in all six years, and the average stock at the same minute does not explain it.
- **Against it:** with a 1 ATR stop it lost 0.035R and 0.025R per trade. It pays on thin days and loses on crowded ones. It was picked after seeing about 100 cells. Today's symbol list leaves out fallers that died, which flatters it.
- It also contradicts idea A's story, which said fades should work best on quiet tapes.
- **Next step:** one frozen score on 2016-2020 with dead names included (topic B53). No setup until then.

## 6. What to take from this
1. **Stop building quiet-day setups from price and volume triggers.** About ten earlier designs and these three all fail. A simple blend of 17 such inputs moved 0.2 to 0.4 bp out of sample (post hoc).
2. **Do not spend effort on a better calm-day forecast.** Knowing the day is flat would not make these trades pay.
3. **What this does not say:** "nothing pays on quiet days". News, earnings, order flow, pairs, funds and small caps were not tested.
4. **A new quiet-tape idea should show about 10 bp before costs first,** and only then get stops and targets.

## Counting, checks and limits
- **Configs:** 21 planned; about 225 post hoc looks by analysts and skeptics (102 of them one grid of other quiet rules, holds and thresholds). In that grid no cell, in either direction, pays after costs in both periods.
- **Rebuild:** a skeptic rebuilt everything from raw bars with separate code. A and C match event by event (491,173); about 1% of B events differ (B becomes +0.84). All 114,113 A and C trades match. Deleting every later bar changed no signal (200 of 200). The 1b forecast model and the Live tables were not rebuilt.
- **Failed breaks were not scored:** they belong to the CWT14 family, which needs the owner's yes (rule 26).
- **Details the plan left open:** a stock needs a print in the 15 minutes before the decision; 18 of 20 sessions for relative volume; 7 of 10 peers present; missing 30-minute returns count as zero in the peer match. None moves a verdict.
- **Power was overstated in the plan:** the real noise was 1.3 to 2.3 times what we computed beforehand (worst for C). The bounds above use the real noise.
- **Dropped claims after the skeptics:** "generator shorts do worse on quiet tapes" (shuffled labels give it p 0.29) and "short range fades held to the close" (mostly the average short drifting).
- **Tilt:** the symbol and borrow lists are today's, so dead names are missing.

Files: PREREG.md, PROPOSALS.md, code/ (panel, lib, sim; t1-t4 = analysts, sk1-sk3 = skeptics), results/, charts/. The bars were scratch and are deleted; B12's fetch.py plus factor.py and panel.py rebuild them in about 30 minutes.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B14 is done: FAIL. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has one backlog line (record only) and a method note on noise estimates.
- New topics B53-B56 are in TOPICS.md. Commits: plan a68e50bd, frozen exits 92a488e0, results 63109e7aa, topics d96886d46.
