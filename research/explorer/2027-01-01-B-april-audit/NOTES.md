Educational only — not financial advice

# B25 — April 2025 audit (Explorer-B, 2027-01-01) — verdict: **FAIL**

**Short answer: yes, the generator pool's good numbers hang on that week. Take out the 7 sessions 2025-04-03..04-11 and only 54 of the 160 pool rules that were positive after costs keep at least half their average (34%). But it is not an "April effect": the pool only pays on a handful of extreme market days, and April 2025 holds the biggest of them.**

FAIL here means "our history results DO depend on that week" (the plan's rule: under 50% keep). It is not a verdict on any setup, and nothing is moved, tuned or filtered from it.

![Taking out any one week](charts/placebo.png)

Sources: the pool numbers are **2-year screen** (the generator's quick screen, rebuilt from the public bar packs; it reproduces pool.csv on 200 of 200 rules), 478 sessions 2024-10-01..2026-12-21, cost basis **LR8** unless it says "screen cost". Study numbers keep their own engine and cost and are never added together. No Live record is used (Live began 2026-10), so no Live rule change touches these figures. The locked block was never read.

## 1. The 200 pool rules (2-year screen)

| | With the week | Without it |
|---|---|---|
| Rules with a positive average per trade, LR8 | 160 of 200 | **77** |
| Same, on the screen's own (lighter) cost | 200 | 124 |
| Pool's mean average per trade, LR8 | +0.057R | −0.008R (about zero: 95% range −0.043 to +0.023) |
| Same, screen cost | +0.086R | +0.021R |
| Rules still passing the pool's own entry rule (first-period average above zero; screen cost) | 200 | **99** |

Labels (fixed in the plan; LR8, per-trade average):

| Label | Rules | Short / long |
|---|---|---|
| KEEPS (still positive, at least half the average) | 54 | 31 / 23 |
| SHRINKS (positive, under half) | 19 | 6 / 13 |
| FLIPS (zero or below) | 85 | 47 / 38 |
| Never positive on LR8, even with the week | 40 | 26 / 14 |
| No trades in the week | 2 | 1 / 1 |

- **Keep rate 34%** (54 of 158 affected positive rules); 43% on screen cost. Both are under the plan's 50% line. With the two other windows we fixed in advance: 42% (04-07..04-11 only) and 33% (all of April).
- **Where the R sits:** the 7 sessions hold +32,214R of the pool's +20,580R summed total (157%); the other 471 sessions sum to −11,634R. (A sum of rule sums; rules overlap, so this is not an account result.)
- **Two days do most of it.** 2025-04-08 made +10,952R for the shorts and 2025-04-09 made +11,271R for the longs. Each is more than the whole total of its side. 04-03, the first crash day, paid nothing (−83R).
- **104 of 200 rules have their single best day inside the week.**
- **No kind of rule is spared:** keep rates run from 19% (drift with the day) to 40% (snap-back, pullback); afternoon entries 13:00-15:00 keep least (14%).

![Day by day](charts/pool_by_day.png)

### Is April special, or would any week do?
- Dropping any other run of 7 sessions leaves 160 positive at the median, and never fewer than 135. April leaves 77. It is the worst of about 66 separate weeks.
- That is not a clean test: we picked the week because B5 had already seen it was huge. The fairer checks (skeptic, description only):

| What is taken out instead | Rules that flip (April: 85) |
|---|---|
| 7 random sessions (median of 5,000 draws; worst draw 45) | 3 |
| The 7 widest-range other sessions of the first period | 31 |
| The 7 best other sessions for the pool, hand-picked afterwards | 39 to 44 |

- So April does about twice the damage of the best 7 other days anyone could pick.

### What the skeptics changed in the reading
1. **It is big days in general, not April.** Outside the week, the 47 widest-range SPY sessions made +0.221R per trade; the other 424 sessions lost on average in every group (−0.10 to −0.18R). Only 131 of 478 sessions are positive for the pool as a whole.
2. **The typical day loses even with April in.** Giving each session one vote, 176 of 200 rules are below zero, and the pool's day-clustered t is −7.7. No rule has a day-clustered t of 2, with or without the week.
3. **The 54 "keepers" are not proven.** 44 of them are negative when each day counts once; 45 sit within one standard error of zero; only 23 stay positive if the other widest-range days also go. Equally, 76 of the 85 FLIPS were within noise of zero to begin with: April did not break good rules, it supplied thin rules' small average.
4. **The winners are a fat tail.** Capping every winner at +3R leaves the pool at −0.021R without the week; at +2R it is about zero even with April in.
5. **Some of April's R may not have been fillable.** About +1,500R comes from 391 entries on one bar at 13:20 on 04-09, right after the tariff-pause headline, filled at that bar's close. Shorts on 04-04..04-08 in stocks already down 10% may have been blocked by the uptick rule. Treat 04-08's short R as an upper bound. (Costs alone do not erase it: it would take 57 bp extra per trade.)
6. **The same stock is counted many times:** in the week each stock-day-side sits in 4.7 rules on average (1.9 elsewhere).

### Named rules (LR8; trades / days; average per trade with → without the week; w/o best day and day-clustered t without the week)

| Rule | Label | Trades / days | Avg R | W/o best day | W/o top 2 | Best-day share | Day t |
|---|---|---|---|---|---|---|---|
| POOL1222-001 long | KEEPS | 1,464 / 113 | +0.042 → +0.032 | +0.014 | −0.001 | 57% | 0.74 |
| -006 short (the pool's "standout") | KEEPS | 834 / 45 | +0.055 → +0.078 | +0.066 | −0.022 | 60% | −0.49 |
| -039 short | KEEPS | 1,506 / 260 | +0.052 → +0.053 | +0.029 | +0.011 | 47% | −0.82 |
| -064 short | KEEPS | 7,648 / 137 | +0.035 → +0.029 | +0.013 | 0.000 | 57% | −2.14 |
| -067 short | FLIPS | 762 / 72 | +0.062 → −0.006 | −0.058 | −0.115 | total negative | −1.09 |
| -081 long | KEEPS | 502 / 65 | +0.127 → +0.150 | +0.103 | +0.037 | 41% | 0.07 |
| -096 short | KEEPS | 743 / 200 | +0.057 → +0.038 | +0.023 | +0.010 | 41% | −1.40 |
| -107 short | FLIPS | 9,112 / 138 | +0.017 → −0.020 | −0.036 | −0.049 | total negative | −3.07 |
| -191 long | KEEPS | 3,133 / 274 | +0.044 → +0.027 | −0.016 | −0.028 | 155% | −0.94 |

- These nine were the pool's "robust core". 7 keep the label, but only 001, 039 and 081 also keep a positive first-period average without the week, and only 001 and 081 are positive when each day counts once.
- **The six "up-day shorts"** (006, 117, 128, 144, 166, 188): 1 keeps, 1 shrinks, 4 flip. Five of them have 2025-04-07 as their best day, worth more than their whole total. Rule 188's +0.50R is that one day; without it, −0.02R.

## 2. Older results with a dated record (each on its own engine and cost)

About 25 separate results could be re-scored from committed files (44 table rows; many share trades). **Keep rate 50% to 72% depending on how they are counted: mixed.** The list is mostly positive side-results of studies that had already failed, so this is not "most of what we believe holds".

**Hang on the week (FLIPS):**
| Result | Source | With → without |
|---|---|---|
| B5 finalists F1 / F2 (the result that started this topic) | event study, bp a day, 48 days | +21.2 → −10.4 / +20.9 → −11.7 |
| Index dip-bounce rows IDX1 (trail, hold), IDX2, IDX3 | 2-year backtest (one-off simulator), 5-8 trades each | +0.004 → −0.600; +0.148 → −0.140; +0.777 → −1.028; +0.468 → −0.666 R |
| L3-gap-slope-fromopen variants X1, X2 (wider stops) | 2-year backtest, 22,129 / 20,462 trades | +0.000 → −0.026; +0.004 → −0.015 R |
| Move Hunt SX4 V1.5 short | 2-year screen, 202 trades | +0.025 → −0.001 R |

**Lose more than half (SHRINKS):** B1's "S1 CLIMAX" trailing exit (+0.818 → +0.151R, 152 trades / 32 days, best day 87%); two Swarm-1017 afternoon shorts (+0.274 → +0.065R and +0.235 → +0.084R; 471 of 553 and 383 of 525 trades sit in the week); index dip IDX5 (+0.512 → +0.224R, 14 trades); Move Hunt SX1 and late-day LD2, LD3, LD4 (LD3: 519 of 537 trades in the week; on their full published record these three turn negative).

**Hold (KEEPS) and worth naming:**
| Result | Source | With → without | W/o best day | Day t (without) |
|---|---|---|---|---|
| ETF late dip (NM-ETF-late-dip), first period | 2-year backtest, 282 trades / 57 days, production cost | +0.257 → +0.229R | +0.205 | 5.1 |
| Close-latch rule (rule minus actual, per lot), first period | 2-year backtest, 54,380 lots / 234 days | +0.0596 → +0.0602R | +0.0576 | 7.0 |
| Move Hunt lead SX4 V2.5 short | 2-year screen, 66 trades / 44 days | +0.142 → +0.130R | +0.109 | 0.93 |
| ULT-R6 BOOK-EM | 2-year backtest, 881 trades / 357 days, LR8 | +0.090 → +0.056R | +0.075 (with) | 1.11 |

- The ETF late dip appears under two ids with 83% the same trades; it is one result. 58% of its first-period trades are in the week, yet the average holds on the other 118.
- Several "keepers" kept only because the week was a loss or a non-event for them (ST7-FD, three index-dip longs LD2/LD6/LD8, the premarket-dip rows). ST7-FD is negative on the period that holds the week either way.
- Two keepers are not after-cost trade results (B12's SPY reading is before costs and shrinks net of cost; Kestrel KH-04 is a rate).
- **Not reproduced:** the committed file for B6's s51 rebuild does not give the published +154 bp / 39 trades (closest cuts +140 to +159 bp). Its only trade in the week was a loser, so the week cannot have helped it.

## 3. Not checked (41 of 74 inventory rows)
No dated record is committed for these, and rebuilding each engine was outside this run: the top-10 benchmark and everything admitted on it (ULT variants, BEG-01 / BEG-03, ETF dispersion), the Workbench passes (22 of 116 and others), the GEN seats' own screens, B3's 925 random setups, B13's 2 survivors, the long-hold S6 pass. Full list: `INVENTORY.csv`, column `plan`. Two of their own write-ups already say the week matters: ETF dispersion (175 of 202 fit trades in April 2025) and the L3-rsi5hi parent (2025-04-07 = +163.9R). This is topic B84.

## 4. Counting and corrections
- **Configurations:** 3 windows × 200 pool rules and × 75 study rows, all reported; 1 pool-level test. Everything under "skeptics" is description and changed no label.
- **Rebuild:** a second, separate program working from the trade list matched every pool number (largest gap 0.000005R). A third matched all 72 study rows. No arithmetic bug found.
- **Plan gap:** two rules (088, 110) have no trades in the week and a non-positive average; the plan did not say which label comes first. No rate changes.
- **Wrong label in older files:** the pool's `all_day_t` and several studies' "day t" are a per-trade t with day clustering, not the t of the per-session mean. Example: B1's S1 CLIMAX reads 3.12 that way and −0.32 the way rule 38 asks.
- **Limits:** today's stock list applied to the past; the pool was chosen out of 66,000 tries on data that included the week, so part of the week's weight was built in by the choosing; LR8 for longs is slightly too strict (B1's short formula used on both sides); disk peaked at about 8.5 GB during the rebuild (over the 5 GB guide), scratch now deleted.
- **Disclosure:** an inventory reader's screen showed the first lines of two committed files holding earlier owner-authorised locked-block scores. No locked-block market data was read and those figures are used nowhere.
- **Rule 26:** nothing here is a reason to trade or not trade on big days. The day's range is not known at entry, and a day-type switch is on the stop list.

Files: PREREG.md (plan + addendum, pushed before scoring), INVENTORY.csv, PROPOSALS.md, code/ (b0-b2 rebuild; a1-a4 scoring; sk_* skeptics), results/ (pool_rescore.csv, pool_summary.json, placebo_*, studies_a3.csv, studies_a4.csv, sk_*), charts/.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B25 is done: FAIL (the pool's history results hang on 2025-04-03..04-11). No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has two reporting notes ("without best week" on history tables; the "day t" label) and one record-only backlog line.
- New topics B82 to B86 are in TOPICS.md. Commits: claim e939b397, plan fd37a97d, inventory frozen cebebfce, results 75d9196e.
