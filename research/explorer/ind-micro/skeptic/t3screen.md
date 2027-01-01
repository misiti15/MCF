# I12 T3, 2-year screen: skeptic's check

Educational only - not financial advice. Report only (rule 26): nothing here is a gate, filter or switch proposal.
**Source of every number here unless a line says "Live": 2-year screen, 200 Hunch names, screen costs (not LR8).** Never pooled with Live.

## Short answer
- **The analyst's numbers hold.** All 12 slopes, their intervals, t values, best days, "without best day" and "without top 2 days" figures and the 6 USES-minus-NOT differences come out the same from my own code (largest difference in any slope: under 0.00005).
- **The inputs hold.** The 6 readings rebuilt from the 1-minute bars with my own loops equal the analyst's on 75,584 of 75,584 signals for every reading. No reading is later than its entry. No signal lies in a left-out month. Costs are in.
- **Verdict under the PREREG rule: unchanged.** T3 is printed next to the verdict and cannot raise it; the "passes" wording belongs to the 4 Live slopes. Nothing I found would move it either way.
- **Two things the analyst's page does not say, both about its one near-signal (x1 = side x `clv0`, NOT group, +0.012):**
  1. It is the last bar's move, not the bar's shape. With the side-signed return of that same 3-minute bar added as a control [added], the slope falls from +0.012 to **+0.004 (t 0.51)**.
  2. Live does not repeat it. Live x1 NOT is **-0.008** (t -0.95), the opposite sign.

## Check by check

| What | Analyst | Mine | Result |
|---|---|---|---|
| Signals / sessions / setups | 75,584 / 92 / 285 | 75,584 / 92 / 285 | confirmed |
| USES / NOT signals and setups | 2,315 (14) / 73,269 (271) | 2,315 (14) / 73,269 (271) | confirmed |
| Signals in the locked block | 0 | 0 | confirmed |
| Signals in the holdouts Apr-Jun 2026 and 09-16..10-05 | left out | 0 and 0 (first 2026-01-02, last 2026-09-15) | confirmed |
| Signals in warm-up months 2025-12 / 2026-07 | 0 | 0 | confirmed |
| More than one signal per setup, stock and day | none | 0 duplicates | confirmed |
| Reading bar closes after the signal time | never | 0 of 75,584; the reading is 0 to 2 minutes old | confirmed |
| Frame row "hh:mm" really closes at hh:mm (entry price = close of the minute before) | 0 mismatches on 386,284 frame rows | 0 of 75,370 signals differ by over 1 cent (214 signals had no trade in that minute, so no 1-minute close to compare) | confirmed |
| Readings equal an independent rebuild | pack equals `mslib` on 13,358,400 cells | my own loops on 1-minute bars: 0 of 75,584 differ, all 6 readings (largest difference 0.0) | confirmed |
| Blind order | code before R | screen code committed 07:09:44, rules file 07:11:52, first signal file written 07:12:30; `t3_screen.py` not edited after | confirmed |
| Costs are in | screen costs | my own cost-free R (1-minute path) averages **0.051 R above** the screen R on the 70,245 signals I could rebuild; the screen R is never above mine by 0.05 R; correlation 0.997 | confirmed |

Costs by exit type (my cost-free R minus the screen R): hold 0.058, t05s05 0.041, t05s1 0.051, t1s05 0.057, t1s1 0.046. Not rebuilt: the 5,141 trailing-stop ("holdtr") signals and 198 with no trade in the entry minute; their costs come from the same code line (`generator/data.py` `sim`), read but not re-run.
Outcome bars: the exit path uses only bars after the entry row (`setup_lab._outcomes_asym`: strictly later rows; `sim`: from the next bar).

### The 12 planned slopes (R per within-setup sd, day-clustered, 92 days)

| Reading | Group | Analyst slope (t) | My slope (t) | My 95% interval | Best day's share | Without best day | Without top 2 | Result |
|---|---|---|---|---|---|---|---|---|
| x1 `clv0` | USES | -0.013 (-0.47) | -0.013 (-0.47) | -0.068 to +0.042 | 114% | +0.003 | +0.014 | confirmed |
| x1 `clv0` | NOT | +0.012 (1.89) | +0.012 (1.89) | -0.001 to +0.025 | 28% | +0.009 | +0.007 | confirmed |
| x2 `ms_streak` | USES | -0.022 (-0.98) | -0.022 (-0.98) | -0.065 to +0.022 | 35% | -0.014 | -0.007 | confirmed |
| x2 `ms_streak` | NOT | +0.004 (0.57) | +0.004 (0.57) | -0.009 to +0.017 | 64% | +0.001 | -0.001 | confirmed |
| `ms_pos3` | USES | +0.012 (0.51) | +0.012 (0.51) | -0.034 to +0.058 | 53% | +0.005 | -0.002 | confirmed |
| `ms_pos3` | NOT | +0.009 (1.25) | +0.009 (1.25) | -0.005 to +0.023 | 46% | +0.004 | +0.003 | confirmed |
| `ms_body3` | USES | +0.006 (0.27) | +0.006 (0.27) | -0.039 to +0.051 | 124% | -0.002 | -0.011 | confirmed |
| `ms_body3` | NOT | +0.006 (0.81) | +0.006 (0.81) | -0.009 to +0.020 | 66% | +0.001 | -0.001 | confirmed |
| `ms_wick3` | USES | +0.030 (0.89) | +0.030 (0.89) | -0.037 to +0.097 | 76% | +0.007 | -0.004 | confirmed |
| `ms_wick3` | NOT | -0.003 (-0.37) | -0.003 (-0.37) | -0.019 to +0.013 | 78% | -0.001 | +0.002 | confirmed |
| `ms_hhll` | USES | -0.028 (-1.13) | -0.028 (-1.13) | -0.078 to +0.021 | 52% | -0.014 | -0.008 | confirmed |
| `ms_hhll` | NOT | +0.001 (0.23) | +0.001 (0.23) | -0.011 to +0.014 | 144% | -0.001 | -0.002 | confirmed |

- Using my own readings in place of the analyst's gives the same 12 slopes.
- "Without best day" also checked a second way (drop the day, then re-centre and re-scale inside each setup): x1 NOT +0.009, x2 NOT +0.001, x1 USES +0.003, x2 USES -0.014. Same.
- Thirds, x1 NOT: -0.038 / -0.015 / -0.007 R. Confirmed. x2 USES top third -0.162 R against -0.037 R. Confirmed.
- By month, x1 NOT: -0.003, 0.000, **+0.031 (t 2.38)**, +0.011, 0.000. Confirmed: 2026-03 carries it. Without 2026-03 the slope is **+0.003 (t 0.44)**.
- USES minus NOT: x1 -0.025 (t -0.91), x2 -0.025 (t -1.08), `ms_hhll` -0.030 (t -1.19). Confirmed.
- Detectable slope (80% power): 0.018 for x1 NOT from my standard error. Confirmed.
- Not rechecked: the AUC figures and the "day and ticker" t.

## What I added [added]: 17 configurations, all counted

| Check | Reading, group | Slope | 95% interval | Day t |
|---|---|---|---|---|
| One row per bet (same stock, side and bar) | x1 USES | -0.021 | -0.074 to +0.031 | -0.80 |
| | **x1 NOT** | **+0.015** | +0.003 to +0.027 | **2.49** |
| | x2 USES | -0.034 | -0.073 to +0.005 | -1.74 |
| | x2 NOT | +0.003 | -0.009 to +0.014 | 0.47 |
| Placebo: the same stock's reading at the same clock time on the previous session | x1 USES | +0.010 | -0.053 to +0.074 | 0.32 |
| | x1 NOT | +0.003 | -0.013 to +0.019 | 0.32 |
| | x2 USES | +0.014 | -0.034 to +0.061 | 0.57 |
| | x2 NOT | +0.009 | -0.006 to +0.023 | 1.21 |
| R clipped to -3..+3 | x1 NOT | +0.013 | -0.000 to +0.026 | 1.93 |
| Inside the same day (setup + date fixed effects) | x1 NOT | +0.010 | -0.002 to +0.022 | 1.65 |
| Without the 09:50 row | x1 NOT | +0.013 | -0.000 to +0.026 | 1.94 |
| Without bars that closed exactly at their high or low, or had no range | x1 NOT | +0.008 | -0.005 to +0.020 | 1.24 |
| **Control: side x return of the last 3-minute bar** | x1 NOT | **+0.004** | -0.011 to +0.018 | **0.51** |
| Control: side x return of the last 3 bars | x1 NOT | +0.012 | -0.002 to +0.025 | 1.71 |
| My own cost-free R in place of the screen R | x1 NOT | +0.011 | -0.002 to +0.025 | 1.65 |
| All setups in one row (USES + NOT) | x1 | +0.012 | -0.001 to +0.024 | 1.79 |
| | x2 | +0.003 | -0.010 to +0.015 | 0.47 |

What these say, in plain words:
- **One row per bet makes x1 NOT a little stronger, not weaker: +0.015, t 2.49 (p 0.014, uncorrected).** The 75,584 signals are 47,480 different bets (35% of bets carry two or more setups), so the analyst's sentence "day clustering covers this" is right for the standard error, but the per-bet row is the only one on this screen above t 2. It is 1 of 4 per-bet rows and 1 of 29 screen rows in all (12 planned + 17 added); about one such row is expected by chance.
- **It is the bar's move, not its shape.** x1 and the side-signed return of the same bar are correlated 0.57 inside setups. With that return as a control the slope is +0.004 (t 0.51). A bar that closes near its high is mostly a bar that went up; I1 already measured that (`ret1`).
- **It leans on one kind of bar and one month.** Without the bars that closed exactly at their high or low, +0.008 (t 1.24). Without 2026-03, +0.003 (t 0.44). Days with a positive contribution: 52 of 92 (sign test p 0.25). Day-block bootstrap, 4,000 draws: +0.0003 to +0.025.
- **It is not an outlier or cost artefact.** Clipping R, dropping the 09:50 row, or using my cost-free R leaves it at +0.011 to +0.013.
- **The placebo is flat**, as it should be: previous-session readings give +0.003 (x1 NOT) and +0.009 (x2 NOT, t 1.21). The x2 placebo is larger than the real x2 slope (+0.004), which says x2 NOT is noise.

## Screen next to Live (never pooled)
Live figures are the Live analyst's (`results/t3_live_main.csv`: closed trades 2026-10-06..12-31, LR8 costs). I did not recompute them. Rule changes inside the Live window (ARENA 2026-12-02 and the rest) are listed in `results/t3_live_rule_changes.csv`; the screen is one code version, so none applies to it.

| Slope | 2-year screen, 200 Hunch names | Live | Same sign? |
|---|---|---|---|
| x1 `clv0`, USES | -0.013 (t -0.47) | +0.003 (t 0.09) | no |
| x1 `clv0`, NOT | +0.012 (t 1.89) | -0.008 (t -0.95) | no |
| x2 `ms_streak`, USES | -0.022 (t -0.98) | +0.021 (t 0.68) | no |
| x2 `ms_streak`, NOT | +0.004 (t 0.57) | +0.011 (t 1.39) | yes |

- 1 of 4 agree in sign. Every slope on both sides is 0.02 R per sd or less in the big group and none is told apart from 0.
- x1 NOT: screen +0.012 against Live -0.008. From the two published standard errors the gap of 0.020 is about 1.9 standard errors (arithmetic on two reported numbers, not a new fit).
- Live's only row above t 2 is `ms_hhll` NOT (+0.016, t 2.02). On the screen that row is **+0.001 (t 0.23)**. Neither source's best row shows up in the other.
- One-per-bet x1 NOT: screen +0.015 (t 2.49), Live -0.005 (t -0.60). Not repeated.

## Could any finding change the verdict?
No.
- PREREG: T3 "is printed next to the verdict and cannot raise it", and "passes" needs a Live Holm p under 0.05 plus a one-per-bet t of 2. The screen has no pass test.
- The analyst's headline "no separation shown" stands. I would add two sentences to the x1 NOT paragraph: the per-bet row (+0.015, t 2.49, uncorrected, 1 of 29), and that the slope is the last bar's return (+0.004, t 0.51 once it is controlled) and has the opposite sign in Live.

## Small points on the analyst's page
- The table's 2,308 USES signals are the 13 setups with 20+ signals; the group has 2,315 signals in 14 setups. Both numbers are on the page; not an error.
- These screen months were used by I1, I5 and I11, and many generator setups were chosen on them. That moves group averages, and the page says so. Not testable here.
- The screen rests on 200 liquid names, so setups built for thin names are barely represented. The page says so.

## Configurations
Mine: **17 [added]**, all listed above, counted apart from the analyst's 12. Not counted (same fits): month and side splits, leave-one-month-out, exit-type splits, bootstrap, sign test, the recomputation of the 12 planned slopes and of USES minus NOT, the second "without best day" form.

## Files
- Code: `../code/skeptic_t3screen_inputs.py` (rebuild from 1-minute bars), `../code/skeptic_t3screen.py` (statistics). Both committed at 70681acc9 before their scores were run; afterwards one print-format fix and the USES-minus-NOT block were added.
- Tables: `t3screen_inputs.csv`, `t3screen_costs.csv`, `t3screen_recompute.csv`, `t3screen_added.csv`, `t3screen_months.csv`, `t3screen_diffs.csv`.
