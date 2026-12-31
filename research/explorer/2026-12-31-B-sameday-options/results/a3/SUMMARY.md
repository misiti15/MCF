Educational only — not financial advice

# B22 Analyst 3 — does the afternoon fade pay after costs? (C23-C40)

Source for every number here: **10-year bars event study** (Alpaca 5-minute SIP bars, LR8 costs from `mcf.costs` with measured quoted spreads). Nothing is Live. No Backtester run was made (no cell passed).
Words: **bp** = one hundredth of a percent. **R** = risk unit, 1R = 0.25 x ATR20. **Fade** = bet against the 09:50-13:00 move (short after a rise, long after a fall), entered at the 13:05 bar open. **Day t** = the average of the per-day averages divided by its standard error. **FIT / CONFIRM** = the early period that picks cells / the later period scored once.
Windows. Stocks: FIT 2026-02-02..2026-07-10 (8 wave-1 names), CONFIRM 2026-07-13..2026-12-30 (wave 1 + AMD, MU, INTC), on Monday / Wednesday / Friday expiry days. ETFs (SPY, QQQ, IWM): FIT 2022-11-17..2024-10-31, CONFIRM 2025-03-31..2026-12-30, every weekday. News days out. Locked block never read.

## Failures first

1. **All 18 cells FAIL. Label: FAIL.** No cell meets the pre-registered bars. No cell is PROMISING either (that needs: moved on from FIT, CONFIRM avg R > 0, > 0 without the best day, and Day t >= 1.5).
2. **The luck bar is not cleared by any cell with enough trades.** Bar for 18 cells: Day t 2.40 (2.72 for all 40). Among the 8 cells with at least 30 trades and 15 days in CONFIRM, the largest CONFIRM Day t is +1.15 (C29). The one number above the bar, C34 at +2.81, is 4 trades on 4 days and does not count (the bar needs 30 trades and 15 days).
3. **Index ETFs: the fade loses money even before costs.** Five of six ETF cells have a negative CONFIRM average before any cost (-1.1 to -10.0 bp). Largest sample: C35, 239 trades / 132 days, -2.2 bp before cost, -4.4 bp after, -0.086R (SE 0.117), Day t -0.50. C36 CONFIRM: -0.267R, 88 trades, Day t -1.04. C38 FIT: -0.186R, 228 trades, Day t -2.73 (the morning move carried on for the next hour).
4. **What looked good on FIT did not repeat.** The four high-threshold cells that moved on (C25, C31, C37, C40; FIT avg R +0.26 to +0.62, 8 to 28 trades) scored +0.29 (4 trades), -0.10 (4 trades), -0.13 and -0.20 on CONFIRM.
5. **10 of the 12 stock cells could never reach the trade count** (thresholds 0.75 and 1.0: 21 and 4 CONFIRM trades). Known from the counts before scoring.
6. **The stock fade is not special to the names with weekday expiries.** Before costs, the same rule on the 30 control names (no Monday / Wednesday expiries) on the same days made +14.4 bp (FIT, 230 trades, Day t +2.53) and +12.2 bp (CONFIRM, 182 trades, Day t +0.37), against +21.7 and +13.5 bp for the treated names. Treated minus control, before cost: +0.082R, SE 0.120 (CONFIRM, exploratory X1). So whatever small pull-back exists is a general 2026 stock effect, and it is weaker in the second half of 2026 in both groups.

## The closest cell (still FAIL): C29 — treated stocks, threshold 0.5, exit 15:55, no hedge

| period | trades | days | bp before cost | cost | bp after cost | avg R | SE | avg R per day | Day t | avg R w/o best day | avg R w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FIT 2026-02-04..07-08 | 49 | 30 | +21.8 | 2.4 | +19.4 | +0.192 | 0.218 | +0.193 | +1.03 | +0.089 | +0.028 | 56% |
| CONFIRM 2026-07-13..12-18 | 74 | 45 | +17.7 | 2.7 | +15.0 | +0.130 | 0.092 | +0.109 | +1.15 | +0.076 | +0.046 | 45% |
| both | 123 | 75 | +19.3 | 2.6 | +16.7 | +0.154 | 0.102 | +0.143 | +1.52 | +0.114 | +0.081 | 28% |

- It meets 9 of the 10 bars and misses the one that matters: Day t +1.15 against 2.40. It also misses the PROMISING line (1.5). Shrunk estimate (rule 23): -0.024R. An average of +0.13R with SE 0.09 on 45 days is what luck looks like in a grid of 18.
- It is the unhedged twin of C23 (same 74 trades). With the SPY hedge the CONFIRM number is +0.048R (Day t +0.37) and it is negative on SPY-up mornings (-0.065R, 38 trades). The two count as one finding, and the hedged one is the cleaner measure of a stock-specific pull-back.
- Per name it is uneven in CONFIRM: AAPL, NVDA, TSLA, AVGO, MU, MSFT positive; GOOGL -0.51R (7), META -0.25R (6), AMZN -0.19R (8), AMD -0.13R (6).
- Rule 26: this is a measurement. No setup idea is proposed from it.

## What cost level WOULD it pay at (measurement)

- **Stocks, 0.5 threshold:** cost is not the binding problem. Break-even round-trip cost on CONFIRM is 13.5 bp hedged (actual 6.0) and 17.7 bp unhedged (actual 2.7); for the 60-minute exit 7.0 bp (actual 5.8) and 12.2 bp (actual 2.6). The averages are above cost already; they fail on reliability. Even at ZERO cost the Day t is +1.15 (C23), +1.48 (C29), +0.48 (C26), +0.89 (C32), all below 1.5 and far below 2.40.
- **ETFs:** no cost level pays for C35, C36, C37, C39, C40 (negative before cost). C38 breaks even at 2.1 bp against 2.2 bp actual on CONFIRM, but lost 4.4 bp before cost on FIT. The opposite bet (ride the move) would gross +2.2 bp (C35) to +10.0 bp (C36) on CONFIRM against 2.2 bp of cost, with Day t no better than about 1.0; it was not pre-registered and is not scored as a trade here.

## Exploratory, after the fact (4 cells, counted, not part of any verdict)

| cell | what | period | n / days | result |
|---|---|---|---|---|
| X1 | C23 rule: treated minus control, before cost | CONFIRM | 74 / 45 vs 182 / 55 | +0.082R, SE 0.120, t +0.68; same-day paired +0.092R on 37 days, t +0.66 |
| X1 | same | FIT | 49 / 30 vs 230 / 59 | +0.076R, SE 0.181, t +0.42 |
| X2 | C29 rule: treated minus control, before cost | CONFIRM | same | +0.115R, SE 0.129, t +0.89; paired +0.078R, t +0.54 |
| X2 | same | FIT | same | +0.052R, SE 0.234, t +0.22 |
| X3 | C23 rule on the 30 control names, after LR8 cost (7.3 bp) | FIT / CONFIRM | 230 / 59, 182 / 55 | +0.059R (Day t +1.42, w/o best day +0.011, w/o top 2 -0.005, best-day share 83%) / -0.049R (Day t -0.60, w/o best -0.077, w/o top 2 -0.104) |
| X4 | C29 rule on the 30 control names, after LR8 cost (4.8 bp) | FIT / CONFIRM | same | +0.120R (Day t +2.36, w/o best +0.056, w/o top 2 +0.041, best-day share 57%) / -0.012R (Day t -0.03, w/o best -0.048, w/o top 2 -0.073) |

Reading: a general fade in liquid stocks looked alive in February-July 2026 and was gone after costs in July-December 2026. It does not depend on weekday expiries.

## Every cell, every period

See `a3_tables.md` (same folder) for the full table: all 18 cells x FIT / CONFIRM / both, with trades, days, bp before and after cost, avg R per trade and per day, SE, Day t, avg R w/o best day, w/o top 2 days, best-day share; and the CONFIRM check table (SPY-up and SPY-down mornings, later entry, baselines, break-even cost, shrunk estimate). Raw: `a3_grid.csv`, `a3_verdict.csv`, `a3_trades.csv`, `a3_explore.csv`.

CONFIRM, one line per cell (after cost; best-day share "n/a" when the total is not positive):

| # | cell | trades / days | bp before / after cost | avg R (SE) | Day t | w/o best day | w/o top 2 | best-day share | moved on | label |
|---|---|---|---|---|---|---|---|---|---|---|
| C23 | stocks 0.5, 15:55, hedged | 74 / 45 | +13.5 / +7.6 | +0.048 (0.081) | +0.37 | +0.022 | -0.004 | 55% | no | FAIL |
| C24 | stocks 0.75, 15:55, hedged | 21 / 19 | +9.2 / +3.3 | -0.023 (0.149) | -0.69 | -0.130 | -0.222 | n/a | no | FAIL |
| C25 | stocks 1.0, 15:55, hedged | 4 / 4 | +54.3 / +47.5 | +0.292 (0.416) | +0.70 | -0.093 | -0.238 | 124% | yes | FAIL |
| C26 | stocks 0.5, 60 min, hedged | 74 / 45 | +7.0 / +1.2 | -0.001 (0.058) | -0.80 | -0.048 | -0.062 | n/a | no | FAIL |
| C27 | stocks 0.75, 60 min, hedged | 21 / 19 | +8.0 / +2.2 | +0.022 (0.097) | -0.60 | -0.072 | -0.104 | 381% | no | FAIL |
| C28 | stocks 1.0, 60 min, hedged | 4 / 4 | +5.8 / -0.8 | +0.008 (0.091) | +0.09 | -0.070 | -0.134 | 760% | no | FAIL |
| C29 | stocks 0.5, 15:55, no hedge | 74 / 45 | +17.7 / +15.0 | +0.130 (0.092) | +1.15 | +0.076 | +0.046 | 45% | yes | FAIL |
| C30 | stocks 0.75, 15:55, no hedge | 21 / 19 | +2.2 / -0.5 | -0.034 (0.172) | -0.57 | -0.121 | -0.240 | n/a | no | FAIL |
| C31 | stocks 1.0, 15:55, no hedge | 4 / 4 | -7.5 / -10.4 | -0.104 (0.142) | -0.73 | -0.218 | -0.337 | n/a | yes | FAIL |
| C32 | stocks 0.5, 60 min, no hedge | 74 / 45 | +12.2 / +9.6 | +0.069 (0.062) | +0.47 | +0.040 | +0.008 | 47% | no | FAIL |
| C33 | stocks 0.75, 60 min, no hedge | 21 / 19 | +14.9 / +12.3 | +0.102 (0.101) | +0.64 | +0.034 | -0.026 | 72% | no | FAIL |
| C34 | stocks 1.0, 60 min, no hedge | 4 / 4 | +9.9 / +7.2 | +0.091 (0.032) | +2.81 | +0.070 | +0.038 | 42% | no | FAIL |
| C35 | ETFs 0.5, 15:55 | 239 / 132 | -2.2 / -4.4 | -0.086 (0.117) | -0.50 | -0.130 | -0.159 | n/a | no | FAIL |
| C36 | ETFs 0.75, 15:55 | 88 / 53 | -10.0 / -12.3 | -0.267 (0.220) | -1.04 | -0.353 | -0.432 | n/a | no | FAIL |
| C37 | ETFs 1.0, 15:55 | 25 / 17 | -6.0 / -8.2 | -0.132 (0.569) | -0.19 | -0.400 | -0.600 | n/a | yes | FAIL |
| C38 | ETFs 0.5, 60 min | 239 / 132 | +2.1 / -0.1 | -0.030 (0.069) | -0.30 | -0.049 | -0.064 | n/a | no | FAIL |
| C39 | ETFs 0.75, 60 min | 88 / 53 | -1.1 / -3.3 | -0.128 (0.113) | -0.70 | -0.167 | -0.191 | n/a | no | FAIL |
| C40 | ETFs 1.0, 60 min | 25 / 17 | -6.3 / -8.5 | -0.203 (0.258) | -0.78 | -0.306 | -0.394 | n/a | yes | FAIL |

Note on two averages: "avg R" weights every trade equally; "avg R per day" (in `a3_tables.md`) weights every day equally and is what Day t tests. They can differ in sign when a few busy days dominate (C27: +0.022 per trade, -0.037 per day).

## How it was computed

- Decision at 13:00 from the 09:50 and 13:00 bar opens. For stocks the signal is the SPY-hedged morning move divided by the usual daily range (m*); the unhedged cells use the same signal and simply drop the hedge leg. Entry 13:05 bar open; exit 15:55 or 14:05 bar open; no stop.
- Cost per round trip: LR8 stock leg (entry 1 bp, market exit max(1 cent, 1 bp), fees; measured half-spread where larger) plus beta x 2 bp for the hedge leg. Average: 5.0-6.7 bp hedged stocks, 2.3-2.9 bp unhedged stocks, 2.2 bp ETFs (about 0.03-0.07R).
- Baselines (before cost, not counted again): stocks = same rule on the 30 control names on the same days, and on the treated names' Tuesdays / Thursdays; ETFs = same rule before they had Tuesday / Thursday expiries (SPY, QQQ 2021-11-01..2022-11-14; IWM 2021-11-01..2024-04-22).
- Later entry = 13:10 bar open; the 60-minute exit then moves to 14:10.
- Self-test (`python code/a3_trades.py selftest`), all passed: (1) the cost line equals `mcf.costs.lot_costs` at $25, $140, $600; (2) one trade by hand from the raw bars (AAPL 2026-07-13, long, +34.229 bp before cost, 3.688 bp cost, +0.4641R) equals the code; (3) with afternoons moved to other days and +10 bp planted, the code recovers +10.01 bp.

## Caveats in my own work

1. **ETF CONFIRM starts 2025-03-31, not 2025-03-03.** The panel drops the 20 sessions of ATR warm-up after the locked gap. Not a choice of mine; no window was moved.
2. **Small samples.** Stocks: 74 CONFIRM trades on 45 days from 10 names in one half-year. A real edge of +0.1R could hide here (SE 0.08-0.09); a FAIL means "not shown", not "ruled out".
3. **Stock FIT and CONFIRM differ in names** (CONFIRM adds AMD, MU, INTC), as pre-registered.
4. **Unhedged stock cells are market bets in part.** The eight mega-caps move with SPY; C29's result includes any market-wide afternoon pull-back.
5. **Spreads are medians of 10 sampled days per name**, not the spread on each trade day. Costs on stressed days are likely higher.
6. **The ETF "before" baseline is 2021-11..2022-11, a bear market**, and for IWM runs to April 2024. It is a weak yardstick.
7. **Periods are not untouched** (B4 and KQ-05 saw 2022-26). "Scored once in this study."
8. **The 15:55 bar open is not the official close.**
9. The mechanism verdict (SUPPORTED / NOT SUPPORTED / UNDECIDED) is Analysts 1 and 2's; I did not read their work. On the trade side the word is FAIL whatever the mechanism word is.

## Count

18 pre-registered cells scored once (C23-C40), each on FIT and CONFIRM. 4 exploratory cells after the fact (X1-X4). Total for Analyst 3: 22. Expected by luck at 5% among 18: about 1.
