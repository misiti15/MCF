# B22 configurations tried (running count)

## Scout 1 (expiry dates, facts only)
- Configurations scored: 0. No bars pulled. 19 Alpaca GET calls to the option-contracts list (dates only).

## Pre-registration (PREREG.md, 2026-12-31)
- Configurations listed: 40 (Analyst 1: C01-C10, Analyst 2: C11-C22, Analyst 3: C23-C40). Scored: 0. No bars pulled, no Alpaca calls.

## Data build (2026-12-31)
- Configurations scored: 0. Bars, daily bars, contract dates and a quote sample were pulled; the panel was built; power numbers and the planted-effect check were run on afternoons moved to other dates (not real outcomes). Running total: 40 listed, 0 scored.

## a3 — Analyst 3, trade grid (2026-12-31)
- Pre-registered, scored once: 18 (C23-C40; each on FIT and CONFIRM; baselines, SPY-up / SPY-down split and later entry are part of each cell and not counted again). Result: 18 FAIL, 0 PROMISING, 0 PASS.
- Exploratory, after the fact: 4 (X1, X2 = treated minus control before cost for the C23 and C29 rules; X3, X4 = the C23 and C29 rules on the 30 control names after LR8 cost).
- Analyst 3 total: 22. No Backtester run (no cell passed). No Alpaca calls.

## a1 — Analyst 1, event difference-in-differences (2026-12-31)
- Pre-registered, scored once: 10 (C01-C10; cell slopes, influence days and the few-names check are part of each and not counted again). Result: none of the four primary events passes Holm (C01 DiD -0.003, SE 0.030); mechanism label from this part = UNDECIDED, not leaning.
- Exploratory, after the fact: 2 (X1 = Block S slope by calendar period for wave 1 / wave 2 / pool; X2 = SPY, QQQ, IWM Tuesday / Thursday slope by year). Description only.
- Analyst 1 total: 12. No trade simulated, no Backtester run, no Alpaca calls. One crashed first run (code bug in C04, nothing printed or saved) before the single scoring run.

## a2 — Analyst 2, within-name expiry days, dose, placebos (2026-12-31)
- Pre-registered, scored once: 12 (C11-C22; cell slopes, influence days and the few-names check are part of each and not counted again). C18 was run (option pull 24 s after one crashed 6 min 45 s attempt that saved nothing). Result: no mechanism test reaches one-sided p < 0.10 (C11 -0.049, SE 0.067); dose test has the wrong sign (+0.077, SE 0.057); placebos C19 / C20 / C21 clean. Label from this part = UNDECIDED (underpowered), not leaning.
- Exploratory, after the fact: 1 (X1 = 11 sector ETFs pooled, slope 2022-26 minus 2016-21). Description only.
- Analyst 2 total: 13. No trade simulated, no Backtester run. Alpaca: 1,856 GET calls (option contract lists and daily option bars, 2026 dates only), plus about 1,900 in the crashed attempt and 2 test calls; all outside market hours.

## k1 — skeptic, identification and statistics (2026-12-31)
- Extra statistics, all after the fact and exploratory: 33 (other standard errors for C01: 3; leave-one-name / one-control / one-month-out sets: 3; pre-trend checks: 2; Feb-Mar 2026 window with and without the search over 4 windows: 2; random-label spread of C01: 1; the common 2026 shift (control change, name-level, 3 sub-periods, monthly cut-date scan, sector ETFs, SPY, QQQ + IWM on the same windows): 9; other outcome measures and control subsets for C01: 7; sector-ETF break (other break years, drop one year, per ETF, years as unit, year shuffle): 5; Holm over all 18 mechanism tests: 1).
- Reproductions, not new: C01 (−0.0034, SE 0.0302) and Analyst 3's Day t for all 18 CONFIRM cells.
- Result: no analyst label changes (mechanism UNDECIDED, not leaning; trade grid FAIL). Wording downgrades in results/k1/REVIEW.md. No trade simulated, no Backtester run, no Alpaca calls.

## k2 — skeptic, code and data lens (2026-12-31)
- Extra statistics computed: 33 (K01-K31, with K27 and K28 each before and after cost). 20 are re-derivations of the analysts' numbers with separate code (C01, C03, C07, C08, C10, C11, C12, C19, C20, C23, C29, C35, the two C02 after-cells, the few-names check) or the same with a 5-minute gap between morning and afternoon; 13 are new cuts after the fact (by-name view, no-clip, pooled 2026 change and its two variants, fade entered at 13:05 before / after cost, control fade in the second half by weekday set). All exploratory; none can pass a bar.
- One buggy first run of K27-K31 (my own merge error) was discarded and re-run; no definition changed.
- No Alpaca calls. No Backtester run. Source: 10-year bars event study.

## Integrator (2026-12-31)
- New configurations: 0. The two skeptics' rebuilt numbers agreed with the analysts' except the hedge-leg cost (C23: +0.044R used, analyst +0.048R), so no extra check was run.
- **Run total: 113** = 40 pre-registered (each scored once) + 7 exploratory by the analysts (a1 2, a2 1, a3 4) + 66 by the skeptics (k1 33, k2 33). Verdict: FAIL (mechanism UNDECIDED, not leaning). No Backtester run, no Alpaca calls by the integrator.
