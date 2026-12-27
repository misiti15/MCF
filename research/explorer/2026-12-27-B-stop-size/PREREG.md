Educational only — not financial advice

# PREREG — B17: does a wider stop keep the move while cost per R falls? (Explorer-B, 2026-12-27)

Written before any stop result of this study was computed. Three critics (statistics, prior work and rules, code) attacked the draft (commit fc8b519e); their fixes are in this version.

**Question.** For NEW entries only: take the same entry and the same exit rule, and move the stop from the house 0.25 daily ATR to 0.5 or 1.0. Does each trade capture more of the move, or does it only look better because the position is smaller?

**Why it needs a test.** Average R after costs = (move captured − cost) / stop size. A wider stop divides both by a bigger number, so a losing entry loses less R and a winning entry earns less R with no change in quality. A wide stop is *better* only if the move captured per share, in basis points (bp, 100 = 1%), goes up. Only that can turn a loser into a winner.

**Mechanism if true:** a 0.25-ATR stop sits inside ordinary noise; trades are sold at a local extreme and the price then comes back. B16 found an average give-back of about 2 bp after entry events.
**Mechanism if false:** nothing happens on average after a stop-out, and the only saving is the extra cost of a stop fill.

## Prior work: this extends a mostly closed question, and a pass is unlikely
- **STOPLAB B** (119 setups, 2-year lab, stop x0.75 to x1.5): x1.5 looked +0.025R better, but +0.003 to +0.006R after removing the size effect, and about 0 on SPY-down days.
- **STOPW** (Guild 11-09/11-10): about 85% of the gain was the smaller size; stop effect +0.0019 to +0.0034R.
- **SIZESTOP** (Guild 11-17, 1,243,214 trades): 1.5x gave +0.0067R net, of which +0.0015R was price (t 0.98) and the rest saved stop cost. This is the closest study, and the same split as here.
- **STOPX-1127:** 44% of Live stop-outs closed back inside the stop in the same minute, yet all 3 looser stops failed.
- **p1_1029** (x1.5 to x3.5), **swarm15_1029** (to x3), **pdl1030** (3x): average R rises toward zero and does not cross it.
- **STOPFLOOR-1127:** 0 of 18; widening tight stops helped no more than widening random ones. **pdh1022, top5_1019/1021:** gains equal on random entries. **steady_1201 COSTMAP:** random entries at five stop widths.
- **B14 (flat days)** compared 0.25 and 0.5 ATR on 3 generic entries in the same years as this study: all 12 versions lost. **B13:** the pool shorts made 0.000R before costs on 2021-24 at their own stops. **B16:** 74 of 112 event cells move less than one round trip.
- **New here:** 4x width, untuned event entries at scale in 2021-24, and the price part in bp with one luck line over all families. **It would change the earlier conclusion** if the price part beat luck and exceeded 2 bp.
- **Rule 26:** no live setup is tuned; no gate, cap, day switch or size tilt. Failed breaks (CWT14) and coils (CWT12) stay out: 34 of the 200 pool rules that use `orb_fail_*` or `compress6_atr` are dropped.

## Data
Alpaca SIP 5-minute bars, split-adjusted. Easy-to-borrow ordinary shares, raw price ≥ $5, ATR 1.5-12% of price, overnight jump ≤ 40%; events and the control need $50M+ a day, pool rules their own floor. Label: **one-off 5-minute simulator (E4, B17)**; weight 0 toward any minimum.
**Rule 31 deviation, to be flagged to the coordinating session:** STOPLAB's bt_width.py and the Guild's sizestop.py do run several stops, but on lab setup caches that hold neither these events nor 2021-24. The path code here must match B13's path() stop for stop on made-up bars before scoring (done: 2,869 of 2,869; the one difference is that a 15:55 open beyond the stop counts as a stop here).
- **MAIN** 2021-04-01..2024-09-30. **RECENT** 2025-05-28..2026-12-23. The locked block 2024-11-01..2025-02-28 is never requested.
- Already seen: B16 read these events' plain moves at 15-120 minutes in both periods, B12/B13 the pool on 2021-24, B14 the comparison above.
- **Tilt:** today's symbol list; dead names are missing.

## Entries (entry = open of the next 5-minute bar; no print there = no trade, counted)
1. **Events:** B16's 14 events, up and down, first of its kind per stock and day, decisions 09:55 to 13:50. Each traded both ways, *follow* and *fade*: 56 cells.
2. **Pool:** the 166 remaining GEN-POOL-1222 rules in 14 groups (mechanism class x side). MAIN only, because they were picked on the recent years.
3. **Random control:** one random bar (closing 09:50 to 15:00) for half of all eligible stock-days, long and short. Compared with matched weights for side, time of day (9 bins) and daily range (3 bins). Not a test.

## Stops, exits, cost
Stops 0.25 (base), 0.5, 1.0 daily ATR; "no stop" as a reference only.
- **H (primary):** hold to 15:55. **T (secondary):** target at a fixed 0.5 ATR for every stop, else 15:55. If stop and target fall in one bar, the stop counts first; target-first is shown as a bound.
- A stop opened through fills at that open. No print from 15:55 on: next session's first open, flagged, and the answer is repeated without such trades.
- **Cost that decides (stricter than LR8):** backtest entry (1 raw cent + 1 bp, x1.4 before 10:30) + LR8 exits (market max(1 cent, 1 bp); stop max(2 cents, 4 bp); target 0) + 1.4 bp; x3 on overnight gaps ≥ 20%. Side runs: plain LR8 (entry 1 bp, fees 0.4 bp), B13's strict model, and a stop fill with no extra cost.

## Numbers
- **Price part** = move captured at the wide stop minus at 0.25 ATR, same trade, bp before costs. **Stop effect** = the same after costs. Both compare equal share counts, which is the size-only control in bp.
- **dR** = net R at the wide stop minus net R at 0.25: equal dollars at risk.
- Each trade counts once. Errors and luck lines redraw blocks of 10 sessions, all cells together, 2,000 draws, each cell's error recomputed per draw. A cell needs 300 trades on 150 days in MAIN to be tested.

## 1. The answer to the question (MAIN, exit H, price part, each stop)
Rows inside one luck line: events (56 cells, equal weight), follow minus fade, events minus random, random minutes, pool, pool minus random. The margin that matters is **2 bp** (B16's give-back). First label that fits:
- **BETTER** if the whole 95% range is above 0 and the price part is also > 0 with SPY's move removed, on SPY-up days and on SPY-down days (09:50 to 15:55). "Too small to matter" is added if the range stays under 2 bp.
- **WORSE** if the whole range is below 0. **NO MATERIAL DIFFERENCE** if it lies inside ±2 bp. Otherwise **UNCLEAR**.
Each stop and each of events / pool gets its own label. If random minutes gain as much, it is a general effect of wide stops, not something about the entry. `counts` prints the smallest visible effect first; if it is above 2 bp, that row can only be BETTER, WORSE or UNCLEAR. A print-based 5-minute path is triggered by bid/ask bounce, which flatters the wide stop a little everywhere.

## 2. Does any entry make money at a wide stop? (70 cells x 2 stops x 2 exits = 280 tests)
A cell **survives MAIN** if all hold: net R beats the one-sided max-t line; stop effect beats the two-sided max-|t| line; dR > 0; each-day-equal net R > 0 (days with 3+ trades, 100+ such days); w/o best day > 0; best-day share < 50%; net R > 0 on SPY-up and on SPY-down days; better than the matched random control (one-sided 95%). The list is frozen and pushed.
**RECENT, opened once:** event survivors get **PASS** if the same signs hold, net R has Holm one-sided p < 0.05 over all event survivors and the stop effect p < 0.05; **PROMISING** if all signs hold; else DID NOT REPEAT. Pool survivors: PROMISING at most. The events row of part 1 is repeated on RECENT in every case; the rest of RECENT is description.

## Verdict
**PASS** if a cell passes; **PROMISING** if a cell is promising, or if part 1 says BETTER for events at both stops without "too small" and RECENT has the same sign; otherwise **FAIL**. The part 1 labels are printed beside it.

## Description only
Share stopped, holding time, money tied up per R, by year, w/o top 2 days, side-run costs, no stop.

## Counting
70 cells x 3 stops x 2 exits = 420 numbers, 280 tested, plus 12 answer rows. Everything else is post hoc and counted. The stop-width lineage already holds several hundred tries, so a t near the line is weak evidence. Three skeptics (rebuild, statistics, meaning) attack the results before the verdict is written.
