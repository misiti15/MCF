Educational only — not financial advice

# B22 Analyst 1 — event difference-in-differences (C01-C10)

Source of every number: **10-year bars event study** (5-minute bars, not a simulator, not Live). No trade was simulated here. News mornings dropped. Locked block 2024-11-01..2025-02-28 never read (guard in the loader).
Configurations scored: 10 pre-registered (once each) + 2 added after the fact (description only). Code: `code/a1_score.py`, `code/a1_charts.py`.

**Words.** *Slope* = the share of the 09:50-13:00 move that continues (+) or comes back (−) between 13:00 and 15:55, after scaling by the stock's usual daily range. *DiD* (difference-in-differences) = (treated after − treated before) − (control after − control before). The dealer-hedging story predicts DiD below zero. *SE* = standard error with each day counted as one cluster. *MDE* = the smallest effect the test could see 80% of the time.

## Failures first
1. **The primary test (C01) shows nothing.** DiD = −0.003 (SE 0.030, t −0.11, p 0.47 one-sided, Holm p 1.00). Without its one most influential day (2025-06-20) the sign flips to +0.002.
2. **The pull-back did grow in 2026, but in both groups.** The 8 treated stocks went from −0.026 to −0.085. The 30 controls, which never got weekday expiries, went from +0.007 to −0.049. Same size of change (−0.059 against −0.055). That is a market-wide change, not a weekday-option effect.
3. **None of the four primary events passes.** Holm-adjusted p: C01 1.00, C03 1.00, C07 0.92, C08 1.00.
4. **The second IWM event (C08) goes the wrong way**: +0.143 (SE 0.080, t +1.79, two-sided p 0.074). Not strong enough to call OPPOSITE; it comes from SPY and QQQ reversing more after 2024, not from IWM reversing less.
5. **The fade measurement (C02) also shows no difference**: −4.0 bp (SE 10.7), −0.03R (SE 0.12). It could only have seen an effect of about 103 bp / 1.0R, so it is close to no test at all.
6. **Not quite a firm "no".** The pre-registered bar for NOT SUPPORTED needs the 90% interval of C01 wholly above −0.05. It is −0.053 to +0.046. It misses by 0.003, and I do not move the bar.

## My label (Analyst 1's part of the PREREG verdict)
**Mechanism: UNDECIDED, not leaning.** C01 is not negative with p < 0.10, so "leaning" does not apply. It sits a hair from NOT SUPPORTED: an extra pull-back of a tenth of the morning move is ruled out (the interval stops at −0.053); a twentieth is not quite ruled out. The final word needs Analyst 2's C11, C19 and C20; nothing in C01-C10 could make it SUPPORTED.

## Results table (slope DiD; negative = what the story predicts)
| # | What | rows / days / names | DiD | SE | t | 90% interval | p day-clustered | p few-names | p used | Holm p | w/o 1 day | w/o 2 days | power |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C01 | PRIMARY: wave 1 (8) vs 30 controls, SPY-hedged | 14,553 / 404 / 38 | −0.003 | 0.030 | −0.11 | −0.053..+0.046 | 0.455 | 0.466 | 0.466 | 1.00 | +0.002 | +0.007 | MDE 0.089, not underpowered |
| C03 | Wave 2 (AMD, MU, INTC) vs controls | 7,105 / 228 / 33 | +0.028 | 0.066 | +0.42 | −0.081..+0.137 | 0.663 | 0.658 | 0.663 | 1.00 | −0.014 | −0.028 | MDE 0.159, UNDERPOWERED |
| C04 | Waves 1 + 2 stacked | 21,658 / 404 / 41 | −0.011 | 0.027 | −0.42 | −0.056..+0.033 | 0.337 | 0.564 | 0.564 | n/a | −0.007 | −0.003 | not computed |
| C05 | C01 without the SPY hedge | 14,553 / 404 / 38 | +0.024 | 0.034 | +0.71 | −0.032..+0.080 | 0.761 | 0.800 | 0.800 | n/a | +0.017 | +0.010 | not computed |
| C06 | C01 with matched controls (5 names) | 5,001 / 404 / 13 | −0.001 | 0.044 | −0.03 | −0.073..+0.070 | 0.487 | not run | 0.487 | n/a | +0.011 | +0.021 | not computed |
| C07 | E1: SPY + QQQ vs IWM, Tue / Thu, 2022-11-15 | 556 / 191 / 3 | −0.058 | 0.078 | −0.74 | −0.186..+0.070 | 0.229 | n/a | 0.229 | 0.92 | −0.039 | −0.022 | MDE 0.432, UNDERPOWERED |
| C08 | E2: IWM vs SPY + QQQ, Tue / Thu, 2024-04-23 | 853 / 296 / 3 | +0.143 | 0.080 | +1.79 | +0.011..+0.275 | 0.963 | n/a | 0.963 | 1.00 | +0.109 | +0.093 | MDE 0.444, UNDERPOWERED |
| C09 | E1 + E2 stacked | 1,409 / 379 / 3 | +0.080 | 0.093 | +0.86 | −0.073..+0.233 | 0.806 | n/a | 0.806 | n/a | +0.051 | +0.029 | not computed |
| C10 | Block W: (Friday − Mon..Thu), weeklies minus monthly-only | 43,572 / 521 / 118 | −0.021 | 0.027 | −0.77 | −0.065..+0.024 | 0.220 | n/a | 0.220 | n/a | −0.002 | +0.006 | MDE 0.097, not underpowered |

- "w/o 1 day / 2 days" = the DiD again without the day (then the two days) whose removal moves it most toward zero. For C03, whose estimate is positive, these are the days that pull it down.
- Windows: C01, C05, C06 BEFORE 2025-05-01..2026-01-15, AFTER 2026-02-02..2026-12-30. C03 BEFORE 2026-02-02..2026-07-10, AFTER 2026-07-13..2026-12-30 (INTC to 2026-10-26). C07 2021-11-01..2024-04-22. C08 2022-11-15..2026-12-30. C10 2024-01-16..2026-12-30.
- Holm covers the family {C01, C03, C07, C08} only, one-sided 5%, as pre-registered. The other rows are description with unadjusted p.
- The measured SE of C01 (0.030) matches the SE printed before scoring (0.029).

## The four cell slopes (so the reader sees where each DiD comes from)
| # | treated before | treated after | control before | control after |
|---|---|---|---|---|
| C01 | −0.026 (SE 0.021, n 1,346) | −0.085 (0.018, n 1,736) | +0.007 (0.014, n 4,978) | −0.049 (0.015, n 6,493) |
| C03 | −0.082 (0.057, n 315) | −0.035 (0.044, n 297) | −0.057 (0.021, n 3,141) | −0.038 (0.022, n 3,352) |
| C05 | −0.007 (0.035) | −0.027 (0.030) | +0.006 (0.023) | −0.039 (0.021) |
| C07 | +0.125 (0.077, n 164) | +0.078 (0.075, n 208) | +0.026 (0.075, n 80) | +0.037 (0.065, n 104) |
| C08 | +0.037 (0.065, n 104) | +0.010 (0.046, n 184) | +0.078 (0.075, n 208) | −0.093 (0.062, n 357) |
| C10 (Mon-Thu / Friday) | −0.015 (0.008, n 18,261) | +0.008 (0.022, n 3,488) | −0.029 (0.009, n 18,344) | +0.016 (0.036, n 3,479) |

Full table: `a1_cell_slopes.csv`.

## C02 — the same as a fade return (before costs; a measurement, not a trade)
Days with a morning move of at least half a usual daily range. Fade = the afternoon move taken against the morning move. 1R = 0.25 x ATR20. 1,821 rows on 376 days.
| cell | n | days | avg bp | avg R | avg R w/o best day | best-day share | day-clustered t | avg R w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| treated before | 132 | 85 | +5.7 | +0.042 | +0.023 | 45% | 1.09 | +0.007 |
| treated after | 189 | 121 | +15.0 | +0.163 | +0.141 | 15% | 1.33 | +0.123 |
| control before | 730 | 161 | +1.6 | −0.007 | −0.025 | n/a (total below zero) | 0.79 | −0.036 |
| control after | 770 | 197 | +14.9 | +0.147 | +0.121 | 20% | 3.37 | +0.106 |

- DiD: −4.0 bp (SE 10.7, t −0.37) and −0.034R (SE 0.122, t −0.27); p used 0.64 (bp) and 0.62 (R). No difference.
- What can be salvaged: the fade itself got larger in 2026 in BOTH groups (about +15 bp, +0.15R before costs; stock cost is about 0.06R). The control cell is the better measured one (t 3.37, best day 20%). This is one 11-month period seen once, before costs, in a window where the whole market behaved this way. It is not evidence for the option story. Whether it pays is Analyst 3's question.

## When did it start? (added after the fact, description only; X1 and X2)
- **X1, Block S by calendar period** (`a1_x1_blockS_by_quarter.csv`, chart `charts/a1_blockS_slope_by_period.png`). Treated / control slope: May-Jun 2025 −0.016 / −0.026; Jul-Sep 2025 −0.026 / +0.011; Oct 2025-15 Jan 2026 −0.030 / +0.019; **Feb-Mar 2026 −0.151 / −0.032**; Apr-Jun 2026 −0.088 / −0.072; Jul-Sep 2026 −0.092 / −0.070; Oct-Dec 2026 −0.027 / +0.002.
  - The one hint for the story: in the first two months after listing the treated names reversed much more than the controls (SE 0.040 and 0.031, 41 days). From April the two lines move together, and by the last quarter both are back near zero. One short window picked out after looking is not a finding.
  - Wave 2 (AMD, MU, INTC) shows no step at its own date (Apr-Jun 2026 −0.137, Jul-Sep 2026 −0.042, Oct-Dec 2026 +0.017; SE 0.06-0.07).
- **X2, index ETFs by year, Tuesdays / Thursdays** (`a1_x2_blockE_by_year.csv`). SPY: 2022 +0.127, 2023 +0.137, 2024 −0.084, 2025 +0.050, 2026 −0.083. QQQ: +0.098, +0.138, −0.018, +0.000, −0.237. IWM: −0.012, +0.086, −0.061, +0.139, −0.043. SE 0.06-0.13 each (about 60-80 days a year). No step at 2022-11-15 or at 2024-04-23. The clearest reading is QQQ in 2026 (SE 0.095), again a 2026 story.

## Sanity check of my own code (run before any real number was read)
`python code/a1_score.py selftest`: my estimator equals the data agent's `power.did` to 1e-10 on afternoons moved to other days; a hand-built four-cell example with true DiD −0.5 returns −0.5000; a planted −0.10 on moved afternoons comes back as −0.1000; the weighted and stacked paths agree with the plain path; the fade table matches a hand-computed example.

## Caveats in my own work
1. **C04 and C09 "stacked"** was not spelled out in PREREG. My reading: one slope per cell across both events, one intercept per event and cell, a calendar day as one cluster. Control rows appear in both stacks. The C04 few-names check gives "wave 1" to 8 random names and "wave 2" to 3 others out of all 41.
2. **C06** weights each control by how often it was matched (PLTR 8, NFLX 6, ORCL 5, TSM 4, HOOD 1). It is "8 names against 5". No few-names check was run for it.
3. **C02 direction.** A larger fade is what the story predicts, so its one-sided p counts the upper tail.
4. **The first run crashed** inside C04 (a column-name bug) after C01 and C03 had been computed but before anything was printed or saved. I fixed the bug and ran again; no definition changed.
5. **C10** has no "before"; it is a weekday contrast. Its Friday cells rest on 83 Fridays.
6. **C07 / C08** have one or two names per side. Their day-clustered p treats 3 ETFs as if they were many; read them as description.
7. **C08 and C01 "after" windows both sit in 2026**, when reversal rose market-wide. A single market-wide shift can move several of these rows at once; they are not independent.
8. The SPY hedge removes part of anything the 8 mega-caps share with the index. Without the hedge (C05) the answer is the same: +0.024 (SE 0.034).
9. Nothing here is an untouched holdout: B4 and KQ-05 already looked at 2022-26.

## Files
- `results/a1/a1_did.csv` (all DiD rows), `a1_cell_slopes.csv`, `a1_c02_fade_cells.csv`, `a1_c02_fade_did.json`, `a1_x1_blockS_by_quarter.csv`, `a1_x2_blockE_by_year.csv`, `a1_meta.json`
- `charts/a1_did_all_configs.png`, `charts/a1_blockS_slope_by_period.png`
