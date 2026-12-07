# SCAN2_1207 — owner's post-earnings dip scanner, v2 parameters

Educational only — not financial advice. Source: 2-year-backtest-type daily history (Alpaca SIP daily bars, split-adjusted; earnings_yf EPS surprise), 1,018 report names, 2019-01..2026-12-04. Locked block 2024-11-01..2025-02-28 never read. No live trading, config or rules touched. Configurations tried: 63 sweep + 10 regime/horizon + 7 variants = **80** (deflated bar ≈ t 3.0).

## Scanner as specified (BASE)
- Current report beat EPS; ≥ 3 of the prior 4 reports beat (real EPS surprise).
- At entry: 1-year return ≥ 4.8%, 3-month (60 sessions) ≥ 4.8%, 1-month (20 sessions) ≥ 3%, past week (5 sessions) ≤ −3.5%.
- Entry = close of the session after the first session trading on the news (≈ 1.5–2 sessions after the release).
- Liquidity: ADV ≥ $20M and price ≥ $10. **Market cap is not in our data** (no free source); the 1,018-name universe is mostly large/mid caps, ADV is the stand-in.
- Outcome: 5-session hold, stock, 0.10% round-trip cost; "vs SPY" = return minus SPY over the same days; t = day-clustered.

## Results
| Version | n | higher after 5d | avg 5d | vs SPY | t | avg w/o best day |
|---|---|---|---|---|---|---|
| BASE (as specified) | 154 | 48.1% | +0.45% | +0.02% | 0.24 | +0.19% |
| V1: drop measured from the pre-earnings close (≥ 3.5%) | 195 | 53.3% | +0.97% | +0.79% | 1.61 | +0.67% |
| V1 without the trend filters | 2,914 | 54.6% | +0.59% | +0.14% | 0.66 | +0.53% |
| V1 without the beat filters | 337 | 51.9% | +0.51% | +0.29% | 0.41 | +0.31% |
| Reference: any liquid post-earnings drop ≥ 3.5% | 5,537 | 55.0% | +0.64% | +0.26% | 1.69 | +0.57% |

V1 by window (n / vs SPY): 2019-20 45 / +0.32 · 2021-22 57 / −0.75 · 2023-24 28 / +1.10 · 2024-26 65 / +2.33.
BASE by year (n / avg 5d): 2020 26 / +0.55 · 2021 39 / −1.91 · 2022 8 / −1.36 · 2023 15 / +0.73 · 2024 13 / +1.16 · 2025 14 / −0.65 · 2026 39 / +3.15.

## Threshold answers (owner's questions)
- **1-year ≥ 5.5–6% (or 10/20/30/50%) instead of 4.8%:** no consistent benefit. Stricter levels only improve 2024-26 and make 2019-20 / 2021-22 worse; they also cut the count. Keep 4.8%.
- **3-month ≥ 5/6/8/10/15/20%:** same — better only in 2024-26, not in older windows. Keep 4.8%.
- **1-month ≥ 3%:** dropping it or tightening it does not help consistently.
- **Week drop deeper (5/7/10%):** bigger average moves but only in 2024-26; very few cases earlier.
- **4 of 4 prior beats vs 3 of 4:** 4 of 4 is worse in 3 of 4 windows. Current beat required: slightly better.
- **Entry day+2 vs day+1:** mixed. **Measuring the drop from the pre-earnings close: better in all 4 windows** (the one structural improvement; matches the owner's intent "mostly dependent on post-earnings movement").
- **Market regime (SPY above 200-day):** 146 of 154 BASE events already happen in uptrends; it doesn't explain the 2021 loss.
- **Hold length:** 2/3/5/10 days all ≈ flat for BASE.

## Verdict
- BASE: no edge (≈ SPY). V1: promising, not proven (t 1.6 < 3.0 bar; negative in 2021-22; chosen after looking). Forward-track V1 journal-only; re-score monthly.
- The trend + beat filters together lift V1 over the plain "any post-earnings dip" reference (+0.79 vs +0.26 vs SPY) — weak support for the owner's thesis that quality matters.
- Typical path: average worst dip during the 5 days ≈ −4.3%, best ≈ +5.5%. Options: the ~1% average move is small vs option decay over 5 sessions; per the expiry chooser a 4-night hold points to 21-45 DTE, ≥ 0.70Δ, and even then expected value is thin.

## Files
events.py, score.py, regime.py, v2.py; results.json, regime.json, v2.json; events_base_all.csv; events_2426.csv.

## Full sweep (n / vs SPY %, 5-day hold)
| Setting | 2019-20 (n / vs SPY %) | 2021-22 (n / vs SPY %) | 2023-24 (n / vs SPY %) | 2024-26 (n / vs SPY %) |
|---|---|---|---|---|
| y1 = 0.048 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| y1 = 0.06 | 26 / -0.08 | 45 / -2.31 | 27 / 0.82 | 54 / 1.67 |
| y1 = 0.08 | 25 / -0.13 | 45 / -2.31 | 26 / 0.76 | 54 / 1.67 |
| y1 = 0.1 | 25 / -0.13 | 44 / -2.3 | 25 / 0.82 | 53 / 1.74 |
| y1 = 0.15 | 22 / -0.57 | 43 / -2.4 | 20 / 0.91 | 51 / 1.6 |
| y1 = 0.2 | 19 / -0.77 | 43 / -2.4 | 18 / 0.54 | 49 / 1.59 |
| y1 = 0.3 | 18 / -0.81 | 38 / -2.42 | 12 / 1.63 | 42 / 2.08 |
| y1 = 0.5 | 15 / -0.83 | 30 / -2.53 | 8 / 2.32 | 35 / 3.47 |
| m3 = -9 | 46 / -0.71 | 80 / -1.36 | 44 / 0.03 | 80 / 1.25 |
| m3 = 0.048 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| m3 = 0.06 | 24 / -0.08 | 44 / -2.27 | 24 / 0.85 | 50 / 1.73 |
| m3 = 0.08 | 22 / -0.25 | 38 / -2.08 | 20 / 0.72 | 47 / 1.88 |
| m3 = 0.1 | 19 / -0.07 | 35 / -2.51 | 18 / 0.99 | 43 / 2.19 |
| m3 = 0.15 | 15 / -0.79 | 27 / -2.55 | 12 / 0.18 | 40 / 2.48 |
| m3 = 0.2 | 12 / -0.89 | 23 / -2.64 | 10 / -0.19 | 32 / 3.13 |
| m1 = -9 | 56 / -0.35 | 166 / -1.25 | 134 / 0.09 | 178 / 0.47 |
| m1 = 0 | 34 / -0.18 | 72 / -1.34 | 50 / 1.15 | 75 / 1.09 |
| m1 = 0.03 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| m1 = 0.05 | 20 / -0.12 | 31 / -2.82 | 18 / -0.21 | 39 / 2.52 |
| m1 = 0.08 | 14 / -0.41 | 18 / -3.55 | 8 / 0.21 | 26 / 2.85 |
| wk = 0.035 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| wk = 0.05 | 12 / -0.33 | 23 / -2.12 | 15 / 0.13 | 32 / 0.54 |
| wk = 0.07 | 7 / -0.32 | 9 / -1.15 | 5 / 1.03 | 16 / 3.74 |
| wk = 0.1 | 4 / – | 3 / – | 0 / – | 8 / 4.88 |
| wk = 0.15 | 1 / – | 1 / – | 0 / – | 1 / – |
| prior = none | 36 / -0.13 | 55 / -2.13 | 40 / 0.51 | 69 / 1.18 |
| prior = 3of4 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| prior = 4of4 | 18 / -0.02 | 31 / -2.09 | 17 / -0.45 | 29 / -0.19 |
| beat = False | 31 / -0.02 | 60 / -1.83 | 40 / 0.21 | 72 / 1.13 |
| beat = True | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| off = 0 | 28 / -1.21 | 42 / -0.3 | 22 / 0.81 | 50 / 1.71 |
| off = 1 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| off = 2 | 30 / 1.5 | 54 / -1.93 | 26 / 1.78 | 37 / 1.22 |
| drop = r5 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| drop = since_pre | 45 / 0.32 | 57 / -0.75 | 28 / 1.1 | 65 / 2.33 |
| adv = 0 | 26 / -0.08 | 49 / -2.22 | 27 / 0.82 | 54 / 1.67 |
| adv = 20000000.0 | 26 / -0.08 | 47 / -2.29 | 27 / 0.82 | 54 / 1.67 |
| adv = 50000000.0 | 22 / 0.52 | 41 / -2.01 | 25 / 0.9 | 54 / 1.67 |
| adv = 100000000.0 | 17 / 0.25 | 32 / -1.89 | 15 / -0.31 | 48 / 1.86 |
## Sliding scales (SCAN3, owner follow-up 2026-12-07)
- Pool: every liquid (ADV ≥ $20M, price ≥ $10) report stock down ≥ 2% from the pre-earnings close, entry the day after the reaction; 2019-06..2022 = FIT (3,592), 2023..2026 = TEST (4,484). Each slider cut in FIT quintiles; same cuts on TEST. +10 sliders × 5 outcomes, 2 scores.
- 5-day vs SPY by quintile stays within ±1.2% for every slider; slopes mostly flip sign between FIT and TEST. Only the deepest 1-week drop and the highest-ATR names lean positive in both (+0.4..+0.8%).
- FIT-built swing score: top quintile +0.94% vs SPY in FIT, +0.10% in TEST (t −0.44) → fails.
- FIT-built quick-pop score (high within 2 sessions ≥ +1 ATR): 24% → 32% on TEST, but down-spikes rise too and raw % moves fall (mfe2 4.2% → 2.0%) → yardstick / size effect, not upward edge.
- Verdict: the sliders don't tilt the odds on their own; the owner's exact combination (V1) remains the only lead (forward-track).
