Educational only — not financial advice

# B22 — same-day options and the intraday reversal (Explorer-B, 2026-12-31) — verdict: **FAIL**

**Verdict: FAIL (mechanism UNDECIDED, not leaning; no trade pays).** Stocks that got Monday / Wednesday option expiries in February 2026 did **not** pull back more in the afternoon than similar stocks without them: extra pull-back **−0.003** of the morning move (standard error 0.030, t −0.11; the story predicts a clearly negative number). An extra pull-back of about 0.06 or more is ruled out; one of 0.03-0.05, the size of B4's sector drift, was too small for this study to see. Fading the morning move on expiry days failed in all 18 pre-registered trade cells after costs (best usable cell +0.130R, Day t +1.15, bar 2.40). 113 configurations were tried. No setup, no admission candidate.

Words: **slope** = the share of the 09:50-13:00 move that carries on (+) or comes back (−) between 13:00 and 15:55, moves net of SPY and scaled by each stock's usual daily range. **Treated** = got weekday expiries. **Control** = did not. **DiD** = change in treated minus change in control. **Day t** = t of the per-day average (day-clustered). **bp** = 0.01%. **1R** = 0.25 x the 20-day average range.

Source of every number: **10-year bars event study** (5-minute bars, returns from bars, no simulator). No Backtester run (nothing passed). **No Live figure is used, so no rule or config change falls inside these numbers.** Locked block 2024-11-01..2025-02-28 never requested or read (guards in every loader; both skeptics checked: 0 rows). The 9:30 open is never used.

## 1. Failures first
1. **The primary test shows nothing.** C01: −0.003 (SE 0.030). Without its most influential day the sign flips (+0.002). Random labels (8 of 38 names, 5,000 draws) give −0.05..+0.05 by chance alone.
2. **None of the four primary events passes** the multiple-test control (Holm p 0.92-1.00). Over all 18 mechanism tests looked at, the smallest p is 0.113; Holm p 1.00.
3. **The supporting tests do not agree with the story.** Expiry days against other days inside the treated names (C11): −0.049 (SE 0.067, p 0.23). Dose test (C18): **wrong sign**, +0.077 (SE 0.057). IWM after its Tuesday / Thursday listing (C08): **wrong sign**, +0.143 (+0.158, t +2.1, with a 5-minute gap between morning and afternoon); 3 names only, so description.
4. **The afternoon pull-back did grow after the listing, but in both groups.** Treated −0.026 → −0.085; controls +0.007 → −0.049. Same change (−0.059 against −0.055).
5. **No trade.** 0 of 18 cells pass, 0 are PROMISING. Index ETFs lose before any cost in 5 of 6 cells. The four cells picked on the first period did not repeat.
6. **The fade is not special to the treated names**, and it stopped: on the 30 control names it made +0.087R after costs in February-10 July 2026 and +0.007R from 13 July to December (328 trades / 95 days, Day t +0.54, w/o best day −0.019).

![Every difference test](charts/a1_did_all_configs.png)

## 2. Mechanism tests (negative = what the dealer story predicts; p one-sided, unadjusted unless said)
| # | What | rows / days / names | Estimate | SE | t | p | w/o 2 worst days |
|---|---|---|---|---|---|---|---|
| **C01** | **PRIMARY: 8 stocks against 30 controls, around 2026-02-02** | 14,553 / 404 / 38 | **−0.003** | 0.030 | −0.11 | 0.47 (Holm 1.00) | +0.007 |
| C03 | 3 later stocks (AMD, MU, INTC), 2026-07-13 | 7,105 / 228 / 33 | +0.028 | 0.066 | +0.42 | 0.66 | −0.028 |
| C04 | both waves stacked | 21,658 / 404 / 41 | −0.011 | 0.027 | −0.42 | 0.56 | −0.003 |
| C05 | C01 without the SPY hedge | 14,553 / 404 / 38 | +0.024 | 0.034 | +0.71 | 0.80 | +0.010 |
| C06 | C01, nearest-match controls only | 5,001 / 404 / 13 | −0.001 | 0.044 | −0.03 | 0.49 | +0.021 |
| C07 | SPY + QQQ against IWM, Tue / Thu, 2022 | 556 / 191 / 3 | −0.058 | 0.078 | −0.74 | 0.23 | −0.022 |
| C08 | IWM against SPY + QQQ, Tue / Thu, 2024 | 853 / 296 / 3 | +0.143 | 0.080 | +1.79 | 0.96 | +0.093 |
| C10 | Friday-weeklies stocks against monthly-only, Fridays | 43,572 / 521 / 118 | −0.021 | 0.027 | −0.77 | 0.22 | +0.006 |
| C11 | treated stocks: expiry days minus Tue / Thu, after minus before | 2,449 / 323 / 8 | −0.049 | 0.067 | −0.74 | 0.23 | −0.027 |
| C12 | C11 minus the same in controls | 11,643 / 324 / 38 | −0.083 | 0.072 | −1.15 | 0.14 | −0.059 |
| C13 | C11 for the 3 later stocks | 488 / 182 / 3 | −0.173 | 0.143 | −1.21 | 0.11 | −0.038 |
| C14 / C15 | IWM / SPY + QQQ, new expiry weekdays against the others | 713 / 952 rows | −0.088 / +0.135 | 0.116 / 0.159 | −0.75 / +0.85 | 0.23 / 0.80 | −0.008 / +0.044 |
| C16 / C17 | gold, silver, bond, oil, gas ETFs Wednesdays / GLD Tue-Thu | 2,951 / 1,010 rows | +0.001 / −0.103 | 0.080 / 0.138 | +0.01 / −0.75 | 0.50 / 0.23 | −0.034 / −0.007 |
| C18 | dose: high minus low option volume | 803 / 92 / 11 | +0.077 | 0.057 | +1.35 | 0.91 | +0.034 |
| C19 / C20 / C21 | placebos (fake date, fake group, fake IWM date) | — | −0.003 / −0.023 / +0.098 | 0.044 / 0.033 / 0.115 | −0.07 / −0.70 / +0.85 | 0.48 / 0.24 / 0.80 | clean |

C09 (ETF events stacked) +0.080 (SE 0.093). C02 (C01 as a fade, before costs): DiD −4.0 bp, −0.034R (SE 0.122); close to no test (smallest visible effect about 1.0R).

**What the mechanism test says: UNDECIDED, not leaning.** By the pre-registered letter the 90% interval of C01 (−0.053..+0.046) had to lie wholly above −0.05 for NOT SUPPORTED. It starts at −0.053, so the label stays UNDECIDED; the bar was not moved. Other ways to build the interval give −0.045 to −0.056, so this is a coin-flip at the bar, not a near-refutation. In plain words:
- **Smallest effect the primary could see:** 0.089 (80% power at the Holm level; 0.072 unadjusted). The primary was not underpowered by the PREREG line (0.10).
- **Ruled out:** an extra pull-back of about 0.06 or more in the treated names.
- **Not testable here:** 0.03-0.05. A true 0.05 would have been called "leaning" only 64% of the time.
- **The side tests (C03, C07-C18) are underpowered:** smallest visible effect 0.14-0.40.
- The design sees only an EXTRA effect in treated names. If hedging in the eight largest stocks spilled into the whole market, both groups would move and the DiD would be zero. That is not ruled out.

## 3. The 2026 pull-back (exploratory, found after looking)
![Slope by period](charts/a1_blockS_slope_by_period.png)

- In **February-September 2026** liquid stocks and sector ETFs, measured against SPY, pulled back more in the afternoon. All 38 names: −0.057 (SE 0.019, t −3.0; −0.045 without 2 days). 30 controls: −0.055 (22 of 30 names). 11 sector ETFs on the same windows: −0.070 (SE 0.031).
- **It was gone by October-December 2026** (all 38 names against before: −0.005, SE 0.032), though the weekday expiries stayed. That speaks against a lasting option effect.
- Not visible in SPY (−0.019, SE 0.111) or QQQ + IWM (−0.042, SE 0.057). SPY mornings were also bigger (31.5 → 39.8 bp), so a volatility change is mixed in.
- The shift is largest at the listing month, but 6 of 14 possible monthly cut dates have t below −2: the timing is not sharp. **Cause not identified; coincidence and spill-over cannot be told apart.**
- Hint, not a finding: in the first two months after listing the treated names reversed more (gap −0.087 against before; random-label p 0.039 alone, 0.163 after the four windows searched).

## 4. The B4 question
![Slope by year](results/a2/a2_c22_bridge.png)

- Sector ETFs drift from about +0.02 (2016-20) to about −0.03 (2021-23 and 2026); 2024-25 are flat. Pooled, 2022-26 minus 2016-21 = −0.031 (SE 0.013, t −2.4 on B4's own after-the-fact split; **t −1.75 without 2026**; with years as the unit t −2.1).
- The break fits best at 2021 (t −3.2, the best of 8 years searched), before any relevant listing: weekday index options came in 2022, weekday sector-ETF expiries only in mid-2026. So the option story does not fit the timing, but that rests on a searched break year.
- This study could not test sector ETFs directly, and an effect of 0.03 is below what it can see. **B4's "why" stays open.** Index ETFs swing ±0.1 a year with no trend.

## 5. Trade grid (fade the 09:50-13:00 move at the 13:05 open; LR8 costs with measured spreads; CONFIRM period)
Stocks: treated names on expiry days, 2026-07-13..2026-12-30. ETFs: 2025-03-31..2026-12-30. Luck bar: Day t 2.40 for 18 cells.

| # | Cell | trades / days | bp before / after cost | avg R | Day t | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| C23 | stocks, move ≥ 0.5, exit 15:55, SPY hedge | 74 / 45 | +13.5 / +7.2 | +0.044 | +0.33 | +0.019 | −0.007 | 59% |
| **C29** | **same, no hedge (closest cell)** | 74 / 45 | +17.7 / +15.0 | +0.130 | +1.15 | +0.076 | +0.046 | 45% |
| C26 / C32 | exit after 60 min, hedged / not | 74 / 45 | +7.0 / +1.2; +12.2 / +9.6 | −0.001 / +0.069 | −0.80 / +0.47 | −0.048 / +0.040 | −0.062 / +0.008 | n/a / 47% |
| C24 / C30 | move ≥ 0.75, exit 15:55, hedged / not | 21 / 19 | +9.2 / +3.3; +2.2 / −0.5 | −0.023 / −0.034 | −0.69 / −0.57 | −0.130 / −0.121 | −0.222 / −0.240 | n/a |
| C35 | ETFs, move ≥ 0.5, exit 15:55 | 239 / 132 | −2.2 / −4.4 | −0.086 | −0.50 | −0.130 | −0.159 | n/a |
| C36 | ETFs, move ≥ 0.75, exit 15:55 | 88 / 53 | −10.0 / −12.3 | −0.267 | −1.04 | −0.353 | −0.432 | n/a |
| C38 | ETFs, move ≥ 0.5, exit 60 min | 239 / 132 | +2.1 / −0.1 | −0.030 | −0.30 | −0.049 | −0.064 | n/a |

- C23 uses the skeptic's full hedge cost (the analyst had +7.6 bp, +0.048R, Day t +0.37, share 55%). "n/a" = total not positive.
- The other 11 cells are in `results/a3/a3_tables.md`: the 1.0 threshold has 4 stock trades, and every ETF cell is negative after cost.
- **C29, the closest:** misses Day t (1.15 against 2.40, and below the 1.5 PROMISING line). First period +0.192R (49 trades / 30 days, Day t +1.03, w/o best day +0.089, w/o top 2 +0.028, share 56%). Shrunk estimate −0.024R. It carries market exposure; the hedged twin loses on SPY-up mornings (−0.065R, 38 trades). The same rule on control names made −0.012R in the same period.
- Cost is not the problem for stocks: at zero cost the Day t is still +1.15 to +1.48. There is no dependable move to pay for.

## 6. Configurations and multiple-testing control
- **113 in all:** 40 pre-registered (each scored once) + 7 exploratory by the analysts (2 + 1 + 4) + 66 by the skeptics (33 + 33; reproductions and after-the-fact cuts). The integrator added none. Count file: `results/configs_tried.md`.
- Control: Holm over the four primary events; Day t 2.40 for the 18 trade cells (2.72 for 40); random-label p for 8-name groups. Everything else is description. About 2 of 40 would look significant by luck; none did.

## 7. Deviations from PREREG
- Data-build deviations 1-16 are listed at the end of `PREREG.md` (none chosen after seeing an outcome).
- Reading choices fixed before scoring: "stacked" = one slope per cell, one intercept per event and cell (C04, C09); Tuesdays / Thursdays that are themselves expiry days dropped from the comparison side (C11-C13); month-end and holiday weeks dropped (C14-C15); later entry = 13:10 (14:10 for the 60-minute exit).
- ETF CONFIRM starts 2025-03-31, not 03-03 (range warm-up after the locked gap).
- The hedge leg was charged 2.0 bp x beta, not the full line with fees (3.25 against 3.59 bp); corrected above for C23. The SEC fee was charged before 2026-04-04 (slightly strict).
- Two first runs crashed on code bugs before anything was printed or saved (C04, C18 option pull); no definition changed.
- Expiry list: two Tuesdays after Monday holidays (2026-02-17, 2026-09-08) show no expiry; at most 16 of 675 comparison rows in C11.

## 8. What the skeptics changed
Both lenses reported; neither broke a label. Every headline number was rebuilt from raw bars with separate code and matches.
- "A 2026 fact, not an options fact" → "no extra reversal in treated names; a common shift in February-September 2026, gone by the last quarter; cause not identified" (section 3).
- "A hair from NOT SUPPORTED" dropped → "about 0.06 or more ruled out; 0.03-0.05 not testable".
- "6 of 8 estimates negative" removed as support: the tests share days and names. C08 is the wrong sign and Block E is not mild support.
- The morning ends and the afternoon starts on the same 13:00 price, which adds a little false reversal. With a 5-minute gap: C01 +0.003, C12 −0.070, and before-cost fades lose about 2 bp of 15.
- Analyst 1's salvage ("+0.15R before costs in 2026") → after full costs from the 13:05 entry: controls +0.053R (770 trades / 197 days, +5.5 bp, w/o best day +0.027, w/o top 2 +0.012, share 51%, Day t +1.58); treated +0.058R (189 / 121, +6.9 bp, +0.034, +0.019, 43%, Day t −0.04). **No trade idea from the 2026 fade.**
- Controls are not twins: treated names already pulled back a little more before listing (gap −0.033, SE 0.022), and controls are more volatile (3.6% against 2.9% daily range) with a fifth of the dollar volume.
- **Unverified:** neither skeptic rebuilt C13-C18, C21, C22, the C18 option-volume pull, 15 of the 18 trade cells (their Day t was re-derived from the trade file) or the measured spreads. The listing dates of seven wave-1 names were checked against Alpaca's contract list by the data agent only.

## 9. What can be salvaged, and the next step
- **A clean negative that saves time:** adding weekday expiries to a stock does not, by itself, create an afternoon fade worth trading. Do not build setups on "this name has same-day options".
- **More events are coming.** Wave 2 reaches a full year in mid-2027. XLF and XLE got Monday / Wednesday expiries in mid-2026: the first event on B4's own instruments (topic B77).
- **The "first weeks after listing" hint** can be frozen now and scored once on those events (B77).
- **The spill-over reading is testable:** if megacap hedging moved everyone, stocks tied closely to the eight should have shifted most (B78).
- **A real, dated pattern to explain:** the February-September 2026 pull-back and its end (B79).
- **A method fix for all reversal studies:** leave a gap between the signal window and the outcome window (B80).

## 10. How new this is
- **KQ-05** (FAIL) asked whether dealer gamma computed from SPY option positions foretells afternoon continuation, in SPY only. It never compared names with and without short-dated options.
- **outsider r03** (FAIL) used a price stand-in for dealer gamma in a late-day momentum rule.
- **B4** found the sector-gap sign change and guessed at the cause.
- **B22 is the first listing-date test:** same names before and after, against names without the options, with placebos and a dose check. All three earlier studies and this one point the same way: no tradable dealer-hedging effect has been shown after 09:50.
