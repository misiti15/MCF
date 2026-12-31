Educational only — not financial advice

# B22 Analyst 2 — expiry-day tests inside the treated names, dose, placebos (C11-C22)

Source for every number: **10-year bars event study** (5-minute bars; no simulator; nothing here is Live). No trade is described, so no costs apply.
Windows carry the 2026 single-stock weekday listings (2026-02-02, 2026-07-13) and the ETF listing dates named per row. Locked block 2024-11-01..2025-02-28 never read (guard in every loader).

**What is measured.** Slope = how much of the 09:50-13:00 move (in daily ranges, SPY-hedged for stocks) is followed by a 13:00-15:55 move in the same direction. Negative = the morning move partly comes back. Each row below is a *change* in that slope. The same-day-option story predicts every one of them to be **negative**. SE = standard error, clustered by day. p = one-sided, in the predicted direction, not adjusted for many tests.

## Failures first
1. **No test is significant.** 0 of 8 mechanism tests reaches one-sided p < 0.10. Best is C13 at 0.11, and it rests on two days.
2. **The dose test points the wrong way.** On days after heavy same-day option trading the slope is *less* negative, not more (C18 +0.077).
3. **The key within-name test (C11) does not corroborate.** −0.049 with SE 0.067 (p 0.23). The PREREG bar for a corroboration is same sign AND p < 0.10. Not met.
4. **All of it is underpowered.** The smallest effect these tests could see (2.49 x SE) is 0.14 to 0.40 of the morning move; the PREREG bar for "can see it" is 0.10. So these results cannot rule the story out either.
5. **The real tests look like the placebos.** Fake-date and fake-group tests give −0.003, −0.023, +0.098. The real ones sit inside the same spread.

## Results (each scored once)
| # | What | Rows / days / names | Window | Estimate | SE | t | p (pred. side) | Without 1 day / 2 days |
|---|---|---|---|---|---|---|---|---|
| C11 | Wave-1 stocks: (Mon/Wed expiry days − Tue/Thu) after listing minus the same before | 2,449 / 323 / 8 | 2025-05-01..2026-12-30 | −0.049 | 0.067 | −0.74 | 0.229 | −0.038 / −0.027 |
| C12 | C11 minus the same in the 30-name pool | 11,643 / 324 / 38 | same | −0.083 | 0.072 | −1.15 | 0.126 (random-label 0.138, used) | −0.070 / −0.059 |
| C13 | C11 for wave 2 (AMD, MU, INTC) | 488 / 182 / 3 | 2026-02-02..2026-12-30 | −0.173 | 0.143 | −1.21 | 0.113 | −0.076 / −0.038 |
| C14 | IWM: (Tue/Thu − Mon/Wed/Fri) after minus before 2024-04-23 | 713 / 713 / 1 | 2022-11-15..2026-12-29 | −0.088 | 0.116 | −0.75 | 0.225 | −0.043 / −0.008 |
| C15 | SPY + QQQ: the same around 2022-11-15 | 952 / 484 / 2 | 2021-11-01..2024-04-22 | +0.135 | 0.159 | +0.85 | 0.803 | +0.077 / +0.044 |
| C16 | GLD SLV TLT USO UNG: (Wed − Tue/Thu) after minus before 2023-11-29 | 2,951 / 649 / 5 | 2021-01-05..2026-08-19 | +0.001 | 0.080 | +0.01 | 0.503 | −0.018 / −0.034 |
| C17 | GLD Tue/Thu after minus before 2026-08-20, against SLV TLT USO UNG | 1,010 / 221 / 5 (GLD after: 26 days) | 2023-12-05..2026-12-29 | −0.103 | 0.138 | −0.75 | 0.228 | −0.047 / −0.007 |
| C18 | Dose: treated stocks on Mon/Wed expiry days, high-dose minus low-dose days | 803 / 92 / 11 | 2026-02-04..2026-12-30 | **+0.077** | 0.057 | +1.35 | 0.911 (two-sided 0.18) | +0.055 / +0.034 |
| C19 | PLACEBO date: wave 1 against pool, fake event 2025-09-08 | 6,324 / 176 / 38 | 2025-05-01..2026-01-15 | −0.003 | 0.044 | −0.07 | 0.470 (random-label 0.475) | +0.008 / +0.018 |
| C20 | PLACEBO group: 8 most liquid pool names (PLTR ORCL NFLX MSTR TSM HOOD LLY CRWV) against the other 22, real dates | 11,471 / 404 / 30 | 2025-05-01..2026-12-30 | −0.023 | 0.033 | −0.70 | 0.242 (random-label 0.241) | −0.016 / −0.010 |
| C21 | PLACEBO date: IWM against SPY + QQQ, Tue/Thu, fake event 2023-08-01 | 312 / 108 / 3 | 2022-11-15..2024-04-18 | +0.098 | 0.115 | +0.85 | 0.804 | +0.069 / +0.043 |

"Without 1 day / 2 days" = the estimate again after removing the day, then the two days, that pull it most toward zero. Cell slopes, dropped-row counts and the influential dates are in `a2_results.csv`.

**Cell slopes worth reading (C11 / C12).** Wave-1 names, Mon/Wed: −0.009 before, −0.100 after. Tue/Thu: −0.023 before, −0.065 after. Pool, Mon/Wed: +0.009 before, −0.045 after. Pool, Tue/Thu: +0.017 before, −0.070 after. In plain words: in 2026 the afternoon pull-back got stronger **everywhere** — on expiry days and other days, in names with the new options and names without. The extra on expiry days in treated names is small and inside the noise.

**C18 detail.** Dose = contracts traded in the options expiring on the previous Monday/Wednesday expiry, on that day, divided by that day's share volume; split at each name's own median. Median dose 0.010 contracts per share (about 1 share of option exposure per share traded). Slope on high-dose days −0.054 (399 rows, 80 days); low-dose days −0.131 (404 rows, 85 days). The option pull took 24 seconds (854 name-days, 1,856 GET calls, 02:40 ET), after a first attempt of 6 min 45 s that crashed on an adjusted contract symbol and saved nothing; total under the 20-minute limit, so C18 was run.

## How large a difference arises by chance (what the placebos say)
- Giving the "treated" label to 8 random pool names, real dates, 5,000 draws: the difference-in-differences has a spread (standard deviation) of **0.032**; 90% of draws fall between −0.052 and +0.051 (C20 design, 404 days).
- Same on a half-length window (C19 design, 176 days, 38 names): spread **0.055**; 90% between −0.092 and +0.087.
- For the triple difference (C12 design): spread **0.074**; 90% between −0.122 and +0.122.
- Single-ETF designs are far noisier: the IWM fake date gives +0.098 with SE 0.115.
- So a stock difference-in-differences must be beyond about −0.05 to −0.06 before it stands out from chance on the full window. Both stock placebos are clean (not significant in the predicted direction), which is one of the PREREG conditions for SUPPORTED — but the other conditions are not met.

## C22 — the B4 bridge (description, never a pass)
Yearly slope, news days out. Chart: `a2_c22_bridge.png`. Table: `a2_c22_bridge_by_year.csv` (all 14 ETFs).
| Year | 11 sector ETFs pooled (hedged with SPY) | SE | SPY, QQQ, IWM pooled | SE |
|---|---|---|---|---|
| 2016 (Apr-Dec) | +0.009 | 0.022 | +0.028 | 0.049 |
| 2017 | +0.028 | 0.021 | +0.029 | 0.052 |
| 2018 | −0.012 | 0.022 | +0.069 | 0.058 |
| 2019 | +0.029 | 0.023 | −0.107 | 0.054 |
| 2020 | +0.040 | 0.023 | +0.108 | 0.044 |
| 2021 | −0.027 | 0.017 | −0.027 | 0.035 |
| 2022 | −0.023 | 0.019 | +0.133 | 0.051 |
| 2023 | −0.034 | 0.018 | +0.000 | 0.041 |
| 2024 (Jan-Oct) | +0.003 | 0.018 | −0.035 | 0.054 |
| 2025 (Apr-Dec) | −0.000 | 0.022 | +0.093 | 0.069 |
| 2026 | −0.042 | 0.023 | +0.007 | 0.037 |
- Sector ETFs: a small drift from slightly positive (2016-20) to slightly negative (2021-23, 2026). It starts in 2021, before SPY had Tuesday/Thursday expiries (2022-11) and long before sector ETFs had any weekday expiry. 2024 and 2025 are flat.
- Index ETFs: no trend; they swing by ±0.1 from year to year (2022 and 2025 are the most *trending* years, not the most reversing).
- **X1 (exploratory, after the fact; counted):** sector ETFs pooled, slope 2022-26 minus 2016-21 = −0.031 (SE 0.013, t −2.4, two-sided p 0.018; 27,154 rows, 2,581 days; −0.022 against +0.009). B4's shift is visible in this measure too, but it is about 3% of the morning move, the split is B4's own post-hoc split, and the timing does not line up with any option listing.

## Label for this part (PREREG section 7)
**UNDECIDED (underpowered) — not "leaning".**
- C11 (a named corroboration): right sign, p 0.23. Fails the p < 0.10 bar.
- C13 (wave 2): right sign, p 0.11, shrinks from −0.17 to −0.04 without two days.
- Placebos C19 and C20: clean.
- Dose (C18): wrong sign.
- Plain reading: no extra reversal where and when the expiries were added, within what this sample can see (which is not much).

## What can be salvaged
- Six of eight mechanism estimates are negative. That is not evidence by itself (they share data and none is significant), but it says the story is not dead; it is unmeasurable at this sample size. Wave 2 will have a full year by mid-2027, and XLF / XLE (weekday expiries from mid-2026) are a new, direct sector-ETF event that no configuration here used.
- The firm finding is the market-wide one: in 2026 liquid stocks reverse more in the afternoon whether or not they have weekday options (pool slope about +0.01 before, −0.05 to −0.07 after). That is a fact about 2026, not about same-day options.

## Reading choices fixed before scoring (not in the PREREG text)
1. C11-C13: Tuesdays/Thursdays that are themselves an expiry day (holiday shifts, e.g. 2026-05-26) are left out of the comparison side (31 treated rows in C11; 119 rows in C12; 9 in C13). Monday/Wednesday with no expiry after listing: 14 rows out (C11), 3 (C13), as the PREREG says.
2. C14-C15: month-end sessions and holiday weeks dropped, as for the other Block E tests (169 and 230 rows).
3. C17 "before" = 2023-11-29..2026-08-19 (Block C rows with Wednesday expiries already listed).
4. C18: days whose previous expiry has no option volume in the pull (5 name-days) or no previous expiry (first one per name) have no dose: 15 rows out. The median uses each name's full sample.
5. One-sided p uses the normal curve. The random-label check is applied where a treated/control split exists (C12, C19, C20).

## Sanity checks on the code (`python code/a2_score.py selftest`, run before scoring)
- Made-up data with known slopes: contrast recovered exactly (0.25).
- Same estimate and SE as the data build's `power.did`, and as a full regression with day-clustered errors (0.0723 both).
- Planted effect, afternoons moved to other dates as whole days, 200 draws: C11 flags 5.5% with nothing added and 82.5% with −2.49 x SE planted; C12 5.0% and 84.0%. Bars were ≤ 10% and ≥ 70%.
- My random-label routine gives the same p as `power.label_p` on the 2x2 case.

## Caveats
- 8 + 3 treated stocks, one or two ETFs per event. The label "expiry day" is a stand-in for dealer positions, which are not seen.
- C11-C13 compare weekdays. Any ordinary Monday/Wednesday-versus-Tuesday/Thursday pattern that changed in 2026 for other reasons would show up; C12 (minus the pool) guards against that and is no stronger.
- C14 and C15 are single-ETF or two-ETF calendar contrasts; SPX had daily expiries from 2022-05, so C15 is not a clean switch.
- C17 has 26 GLD days after the listing.
- C18 uses total volume in the expiring contracts as "dose". It does not know who sold. High volume may mean customers *bought* options (dealers short gamma), which predicts the opposite sign — one reading of the wrong-sign result, not a tested one.
- C22 "index" pools SPY (not hedged) with QQQ and IWM (hedged with SPY).
- Periods are not untouched: B4 and KQ-05 already looked at 2022-26.

## Count
Pre-registered: 12 (C11-C22), each scored once. Exploratory, after the fact: 1 (X1). Total 13.

## Files
- `code/a2_score.py` (scoring + selftest), `code/a2_options.py` (C18 option-volume pull), `code/a2_charts.py` (charts + X1)
- `results/a2/a2_results.csv`, `a2_c22_bridge_by_year.csv`, `a2_exploratory.csv`, `a2_forest.png`, `a2_c22_bridge.png`
