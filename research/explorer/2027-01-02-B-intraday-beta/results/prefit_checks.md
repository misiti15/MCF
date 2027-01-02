Educational only — not financial advice

# B27 pre-fit checks (plan critic, 2027-01-02)

Source: **2-year history bars** (event-study returns on 5-minute bars). Run before any DEV fit. The real, unshuffled Δ was **not** computed on DEV or on 2026; no G or K either. Locked block never read. Scripts: `code/features.py` (tables), `code/crit.py` (criterion), `code/prefit.py` (both checks), `code/check_features.py`, `code/feature_summary.py`. Open choices fixed before the run: `ADDENDUM.md` A1-A8.

## Verdict
- **Planted check: PASS.** **Shuffled placebo: PASS** (placebo Δ below 0 in both periods, in all 200 shuffles).
- **Power: the test can see the 0.010 pass line.** Smallest visible effect on 2026 = **0.0054** (2.8 x 0.0019); with 5-session blocks 0.0063. On DEV 0.0068. PREREG's guess was 0.003-0.006. So a miss on 2026 reads "no", not "cannot tell" (subject to the standard error printed beside the real Δ).
- The criterion is not broken. No code repair was needed after the first run.

## Sample sizes (`results/drops.csv`, `results/feature_summary.csv`)
| | DEV | 2026 (score once) | before the common sample |
|---|---|---|---|
| Full sessions | **191** (2024-09-30..10-31: 24; 2025-04-30..12-31: 167) | **247** | 30 (2024-09-16..09-27, 2025-04-01..04-29) |
| Common stock-days in the panel | 303,994 | 454,123 | 44,552 |
| **Kept (common sample)** | **288,100** | **436,104** | 0 |
| Stocks per day, median (lowest) | 1,528 (1,240) | 1,774 (1,604) | |
| Kept but no bar-19 print (out of Q4 only) | 3,249 | 4,109 | |
Total: 438 sessions, 724,204 stock-days. ETFs (172,965 symbol-days) and names unknown to the lists (44,145) are outside; ETFs stay in the files, flagged, for the one described row.
Dropped common stock-days, first reason that applies (DEV / 2026): no 09:30 print 181 / 306 (added reason, ADDENDUM A1); open ÷ previous close outside 0.6-1.6: 25 / 36; no 09:50 price 1,711 / 1,353; fewer than 10 of bars 4..17 printed 3,612 / 2,838; no print in bar 17 or 18: 533 / 766; H1 with fewer than 10 earlier sessions 9,408 / 12,192; H3 missing 423 / 528; H4 missing 1 / 0; H2 or M1 missing 0 / 0.

## Check 1 — planted (`results/prefit_planted.csv`)
Afternoon steps **simulated** as (H1 + 0.3 x s) x SPY's real step + noise of the stock's ATR size; no real stock afternoon return used. Must return 0.09 x the SPY-weighted mean of s² within 20%.
| Period | Row | Δ returned | Target 0.09 x mean s² | Ratio | Within 20%? |
|---|---|---|---|---|---|
| DEV | as scored (forecasts clipped 0.2-3) | 0.0697 | 0.0793 | 0.88 | yes |
| DEV | no forecast clip (code check) | 0.0779 | 0.0793 | 0.98 | yes |
| 2026 | as scored | 0.0684 | 0.0825 | 0.83 | yes |
| 2026 | no forecast clip | 0.0808 | 0.0825 | 0.98 | yes |
| Both | as scored | 0.0672 | 0.0812 | 0.83 | yes |
| Both | no forecast clip | 0.0770 | 0.0812 | 0.95 | yes |
Reading: the code recovers a planted beta shift. The "as scored" rows sit 12-17% under the target because the 0.2-3 clip on every scored forecast removes part of the planted shift (14% of DEV and 27% of 2026 stock-days have a clipped forecast in this check); against what the clip leaves, the returned Δ is 0.99-1.03 of expected. The pass is inside the 20% band but not by a wide margin on 2026 (0.83). The simulated noise moves each number by about ±0.004-0.006 (day-redraw SE), which covers the 0.95 in the last row.

## Check 2 — shuffled-surprise placebo and noise (`results/prefit_placebo.csv`)
κ = 12, H1 in place of HIST, s shuffled between stocks of the same day and H1 fifth, 200 shuffles, real afternoon returns.
| | DEV | 2026 |
|---|---|---|
| Sessions / stock-days | 191 / 288,100 | 247 / 436,104 |
| **Placebo Δ** (mean of 200; must be <= 0) | **−0.0259** | **−0.0161** |
| Spread across the 200 shuffles (sd) | 0.0004 | 0.0004 |
| Shuffles with Δ above 0 | 0 of 200 | 0 of 200 |
| **Day-redraw SE, one shuffle (median) = the power figure** | **0.0024** | **0.0019** |
| Day-redraw SE of the 200-shuffle mean | 0.0024 | 0.0019 |
| Same, 5-session blocks | 0.0025 | 0.0023 |
| **Smallest visible effect (2.8 x SE)** | **0.0068** | **0.0054** (blocks: 0.0063) |
| Pass line | 0.010 | 0.010 |
Reading: a noise surprise hurts, as it must. It hurts a lot at κ = 12: the noise let in costs 0.016-0.026, more than the whole 0.010 pass line (mean weight w is 0.14 and s has a spread of about 1.7; a typical morning beta has an error near 0.93). So a real blend needs a much higher κ than 12 to have a chance, and the DEV fit should be expected to land near the top of the grid. That is information about κ, not about whether the morning helps.

## What these checks do not show
- Nothing about the real Δ. The placebo keeps each day's average surprise (shuffling is inside the day), so it is a noise check for the stock-level part only.
- The real Δ's standard error will not be exactly the placebo's: it gets smaller as κ rises. 2.8 x the real SE is printed beside every Δ, as PREREG says.
- 2026 afternoon returns were read for the placebo only (shuffled s); 2026 remains unscored.

## Feature checks (no outcome involved)
`code/check_features.py`: H1 and its session counts against a verbatim copy of B5's `lib.Hist` on 80 sessions, every stock: counts identical, largest beta difference 0.0015 (64-bit here, 32-bit there). M1, q, M2, H4, p0 and the afternoon steps rebuilt by hand (numpy.polyfit, plain loops) on 15 random stock-days in each of those sessions: all equal. `crit.py` self-test (synthetic): the fast Δ equals E(f) − E(g) from the definition; a planted error is recovered exactly without noise; the redraw matches a brute-force loop.
