Educational only — not financial advice

# PREREG — B8: do the current top-30 setups work for the reason we would give? (Explorer-B, 2026-12-25)

Written before any score of this study was computed. Two critics (statistics; meaning, data and code) attacked the draft; their fixes are in this version.

**Question.** Each setup in today's top 30 (docs/live/c20.json `top_c20`, data to 2026-12-24) can be told as a story: who is
forced or tempted to trade, and why price should then move our way. If the story is right, something else must also be true.
We write one such prediction per setup (code/setups.py, frozen with this file) and test it.

**Known before writing.** 23 of the 30 are random Setup Generator rules, picked because the 2-year screen was positive; the story was
written afterwards, by us, from the rule. The 30 were then ranked on Live R, so their Live averages are flattered and are NOT tested
here. DECAY-1222: past Live R barely predicts later Live R. B1 / B3: random rules make about zero before costs. Seen: the Live
trade counts, averages and day t of the 30. Not seen: any prediction of this study.

## Data
- **2-year screen** (main): the generator panel rebuilt from the release bar packs, 5-minute bars 09:50-15:00, first qualifying bar per
  symbol-day, 1R = 0.25 x daily ATR. **Main window 2024-10-01..2026-10-05**, so it shares no day with Live. 2026-10-06..12-23 is shown apart, never in the verdict.
  Locked 2024-11-01..2025-02-28 never read. Excluded as in B3: 2026-12-02, 12-03, 12-15, 12-16, half days, 2025-03-03..03-21; also symbol-days whose bars stop before 15:55.
- **Live:** closed trades of the 30, all testing accounts + Graveyard, identical signals once, 2026-10-06..12-23
  (`../2026-12-24-A-seat-use/data/trades.csv.gz`), features from the panel row of the decision bar. Never pooled with the screen. These setups were ranked on this same Live R.
- Trade lists come from each setup's own module `mask`. GEN and hand-built parity is checked. HV1X gets its real exit (45-minute time stop).
  **CWT09 (rank 21) is NOT TESTABLE** in advance: its stop and its 09:35-09:45 bars are not in the panel. One-bar crosses at 09:50 are missed.

## Outcome
y = R before costs with the setup's own stop and exit (5-minute path, stop first), clipped to +/-3R, minus c, the mean of the same side and exit
over all panel stocks above the setup's liquidity floor at the same date and minute (HV1X: its own ETF list's non-firing members where at least 3 exist, else all). Unclipped shown beside it.
After-cost results (production cost + LR8 top-up, as B3) with avg w/o best day, best-day share and day-clustered t are shown for every setup.

## Tests
**T1 dose (primary, 29 tests; the false-discovery count stays 30).** Regression inside one setup's trades: y ~ rank(dose) + rank(atr_d_pct) + rank(minute) + rank(adv20) + c + rank(atr_d_pct) x c.
Ranks run −0.5..+0.5, so the dose coefficient reads "R gained from the weakest to the strongest case". The controls stop volatility, clock or market
sensitivity from posing as the story. Doses in % are divided by daily ATR %. p-values: one random sign per DATE, shared by all setups (wild bootstrap, 5,000 draws, null imposed), one-sided.
Beside it: slope without controls; within-day slope; without the most helpful date; entry one bar later.
**T1b.** Where the dose is itself a condition of the rule (TRUNC in setups.py) that one cut is dropped and the slope re-run on the wider trade set ("extended trades, not the setup").
**T2 knock-out.** y of the trade minus mean y of other stocks at the same date and minute that meet every other condition, have a finite but failing K, and have not fired the setup
earlier that day. NOT TESTABLE below 50% of trades or 20 days with a comparator. K for hand-built setups (prev = previous 5-minute row): vwap_cross1 = above VWAP now, not before;
sma50_cross likewise; rsi5_cross = RSI5 over 20 now, not before; rsi5_pop = RSI5 > 80; HV1X ret3 >= 0.75.
The screen helped pick 23 rules, so T2 is tilted in their favour: a miss is informative, a hit is weak. RWN5's Monday rule: Mondays vs other days, by day, descriptive.
**T3 Live.** The T1 regression on Live R (cost added back, minus c). Per setup only with >= 30 matched trades on >= 10 days, else "no reading". Pooled: setups weighted equally, clustered by date across setups.
**T4 comparators.** (a) every panel indicator run through T1 on the same trades, both signs: is the story's dose in the top 20%?
(b) T2 (K = first trigger) on the 200 POOL1222 setups and on those of 2,000 fresh random specs (seeds 2026122801..02) that pass the same screen filter
(positive average after costs to 2025-12 and after, 1-40 trades a day): are the top 30 different from random rules that passed the same filter?
**T5 families (6, descriptive).** T1 and T2 pooled inside BOUNCE, TRAPPED, SELLOFF, SPIKE, DIP, FLUSH.
**T6 map (descriptive).** Per setup: R before costs, cost, how much is just the market (c), and the rest.

## Verdict per setup (under 100 trades or 30 days in the main window = NOT TESTABLE)
- **SUPPORTED:** T1 passes 10% false-discovery control over 30 on bootstrap p; slope still > 0 within day, without the best date and one bar later; T1b > 0 where it applies;
  dose in the top 20% of T4a; T2 above the median of the same-side random rules in T4b; and the Live slope not < 0 with t <= −1.
- **CONTRADICTED:** T1 or T2 passes the same 10% control in the wrong direction.
- **UNPROVEN:** everything else, with the smallest slope the test could have seen (2.8 x SE).
## Verdict of the study
- **PASS:** >= 3 SUPPORTED, the count of right T1 signs at or above the bootstrap 95th percentile (and >= 20), pooled T1 slope > 0 with bootstrap p < 0.05, pooled Live slope > 0.
- **PROMISING:** >= 1 SUPPORTED and pooled T1 slope > 0 with bootstrap p < 0.05.
- **UNDERPOWERED:** neither, and the pooled slope's 95% range still includes +0.10R.
- **FAIL:** neither, and that range lies below +0.10R.
A table of trades, days, spread of y and SE per setup is printed first, before any slope or sign is looked at.

## Rules
No setup, filter, exit or seat change follows from this study (rule 26: no per-setup filters from short samples, no gates on proven setups); a supported dose is a reason to look further, never a filter.
Configs counted: 30 T1 + 18 T1b + 30 T2 + 30 T3 + 1 Monday check = 109. Comparators are null distributions. Changes after the push go to ADDENDUM.md, labelled post hoc. Skeptics rebuild before anything is concluded.
