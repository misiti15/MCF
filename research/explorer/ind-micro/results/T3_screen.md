# I12 Test 3, 2-year screen part: bar micro-structure at entry, inside our setups

Educational only - not financial advice. Report only (rule 26): nothing here is a gate, filter or switch proposal, for any setup or group.
Plan: `../PREREG.md` "T3. In setups". **Source of every number on this page: 2-year screen, 200 Hunch names, screen costs (not LR8).** Never pooled with Live or Live Graveyard (those are the Live analyst's tables).

## The short answer
**No separation shown.** On 75,584 screen signals over 92 sessions, whether the last 3-minute bars leaned the trade's way made no measurable difference to R inside a setup. All 12 planned slopes have a 95% interval that includes 0; the largest is about one hundredth of an R per standard deviation.

| Reading (side-signed) | Group | Signals | Setups (20+) | Slope, R per sd | 95% interval | Day t | p | Best day's share of slope | Slope w/o best day | w/o top 2 days | Top third minus bottom third, R (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **x1 = side x `clv0`** (close location of the last bar) | USES | 2,308 | 13 | -0.013 | -0.068 to +0.042 | -0.47 | 0.64 | 114% | +0.003 | +0.014 | -0.034 (-0.49) |
| **x1 = side x `clv0`** | NOT | 72,930 | 239 | **+0.012** | -0.001 to +0.025 | 1.89 | 0.062 | 28% | +0.009 | +0.007 | +0.031 (1.75) |
| **x2 = side x `ms_streak`** (closes in a row) | USES | 2,308 | 13 | -0.022 | -0.065 to +0.022 | -0.98 | 0.33 | 35% | -0.014 | -0.007 | -0.125 (-1.89) |
| **x2 = side x `ms_streak`** | NOT | 72,930 | 239 | +0.004 | -0.009 to +0.017 | 0.57 | 0.57 | 64% | +0.001 | -0.001 | +0.002 (0.16) |
| side x `ms_pos3` (close inside the 3-bar range) | USES | 2,308 | 13 | +0.012 | -0.034 to +0.058 | 0.51 | 0.61 | 53% | +0.005 | -0.002 | +0.046 (0.84) |
| side x `ms_pos3` | NOT | 72,930 | 239 | +0.009 | -0.005 to +0.023 | 1.25 | 0.21 | 46% | +0.004 | +0.003 | +0.025 (1.36) |
| side x `ms_body3` (3-bar body share) | USES | 2,308 | 13 | +0.006 | -0.039 to +0.051 | 0.27 | 0.79 | 124% | -0.002 | -0.011 | -0.062 (-1.14) |
| side x `ms_body3` | NOT | 72,930 | 239 | +0.006 | -0.009 to +0.020 | 0.81 | 0.42 | 66% | +0.001 | -0.001 | +0.013 (0.68) |
| side x `ms_wick3` (net lower-wick share) | USES | 2,308 | 13 | +0.030 | -0.037 to +0.097 | 0.89 | 0.38 | 76% | +0.007 | -0.005 | +0.065 (1.01) |
| side x `ms_wick3` | NOT | 72,930 | 239 | -0.003 | -0.019 to +0.013 | -0.37 | 0.71 | 78% | -0.001 | +0.002 | -0.009 (-0.49) |
| side x `ms_hhll` (higher highs minus lower lows) | USES | 2,308 | 13 | -0.029 | -0.078 to +0.021 | -1.13 | 0.26 | 52% | -0.014 | -0.008 | -0.075 (-1.20) |
| side x `ms_hhll` | NOT | 72,930 | 239 | +0.001 | -0.011 to +0.014 | 0.23 | 0.82 | 144% | -0.001 | -0.002 | +0.006 (0.36) |

How to read it: x = side x reading, so a higher x means the last bars leaned the trade's way. Slope = extra R for one within-setup standard deviation of x, both centred inside each setup; standard errors clustered by day (92 days); the t clustered by day and ticker is within 0.1 of the day t on every row (`t3_screen_main.csv`).

## What stands out
1. **The closest thing to a signal is x1 in the NOT group: +0.012 R per sd, p 0.062 before any correction for 12 looks.** Trades entered after a bar that closed near its end on the trade's side did a shade better: bottom third -0.038 R, middle -0.015 R, top third -0.007 R (all three are negative: see "Screen averages" under Cautions). Without the best day it is +0.009, without the top two +0.007. By month it is carried by 2026-03 (+0.031, t 2.4); the other four months are -0.003, 0.000, +0.011, 0.000. Long +0.013, short +0.012. AUC 0.511 (0.502 to 0.519); 136 setups lean positive, 103 negative.
2. **x2 (closes in a row) is flat in the NOT group:** +0.004 (t 0.57), thirds -0.024 / -0.016 / -0.021 R; 118 setups positive, 121 negative.
3. **USES group (14 setups whose own rule reads a wick, a close location or a run of bars; 13 with 20+ signals): nothing, and the sign leans the other way.** x1 -0.013, x2 -0.022; for x2 the top third did worst (-0.162 R against -0.037 R, t -1.89), mostly longs (long slope -0.037, t -1.71; short -0.001). With 2,308 signals the group could only have shown a slope of about 0.06 to 0.10 R per sd (80% power), so it is a wide "don't know", not evidence of harm. These setups already cut on a bar shape, so their x has a narrow range and a flat slope there does not judge their rule (PREREG wording rule).
4. **USES minus NOT:** x1 -0.025 (t -0.91), x2 -0.025 (t -1.08); largest of the six is `ms_hhll` -0.030 (t -1.19). No difference shown (`t3_screen_diffs.csv`).
5. **Detectable size:** the NOT group could have shown a slope of about 0.018 to 0.023 R per sd (80% power). Anything bigger than that is unlikely to be there on this screen.

## What was run
- **Method:** A14's recipe as I1 / I5 / I11: every Live lab setup run with its own module on the screen frames, first qualifying bar per stock-day per setup, its own exit geometry, screen costs. Months 2026-01, 02, 03, 08 and 09-01..15 (2025-12 and 2026-07 are warm-up only); the setup holdouts Apr-Jun 2026 and 09-16..10-05 are left out; the locked block 2024-11-01..2025-02-28 is never read.
- **Universe: the 200 Hunch names (the fallback form fixed in PREREG), not the full lab universe.** "Breadth" inside setup rules is therefore the breadth of these 200 names.
- **Coverage:** 75,584 signals, 92 sessions, 200 symbols; 46,685 long and 28,899 short. 285 of the 316 Live setups fired (26 have no lab module, 5 gave no signal); 252 have 20 or more signals. USES 14 setups / 2,315 signals (WICK 10 / 1,341, BAR_RUN 2 / 647, CLOSE_LOCATION 2 / 327); NOT 271 setups / 73,269 signals (of them PREV_BAR 9 / 2,454). The CANDLE_COLOUR subgroup (3 setups) has no screen signal, so it has no row. The 2 "unknown" setups have no screen signal either. Groups come from `t3_live_rules.csv` (the Live analyst's file, commit a9ef5d971, written before any R).
- **The signal set is the same as I11's screen** (75,584 signals, 285 setups, 92 sessions, 2,321 at the 09:50 row): same frames code, same bars.
- **Reading at entry:** `mslib.ms_feats` (the pack's own function) on the traded stock's Hunch 3-minute bars, at the last 3-minute bar that closed at or before the signal row's clock time (the 09:50 row reads the bar that closed 09:48; 3% of NOT signals and 0.7% of USES signals sit on that row). No signal was dropped: every one has all 6 readings, and every name had traded by its signal bar.
- **Input checks before any R** (`t3_screen_align.csv`): on 386,284 frame rows that sit on a 15-minute mark the frame's close equals the 3-minute close the reading is taken from (0 mismatches over 1 cent); the recomputed readings equal the pack's stored columns on 13,358,400 of 13,358,400 cells.
- **Statistics:** I11's Live functions imported unchanged (`prep`, `row`, `diff` in `../../ind-market/code/t3_live.py`; I12's own Live file has the same maths).

## Cautions
- **Screen averages are not a performance record.** Group average R here is -0.072 (USES) and -0.020 (NOT), win rates 45.6% and 56.4%: one signal per stock-day on 200 liquid names with screen costs, on months many setups were chosen on. Only the within-setup separation means anything, and it is not comparable in level with Live.
- `clv0` is exactly +1 or -1 on 13.5% of signals (tick lumpiness); `ms_streak` and `ms_hhll` are whole numbers (middle half of signals between -1 and +2), so their "thirds" are coarse.
- Several setups can fire on the same stock and bar: 75,584 signals sit in 47,480 stock x bar x side cells. Day clustering covers this; the one-trade-per-bet check is part of the Live table, not repeated here.
- These months were used by earlier Explorer runs (I1, I5, I11 screens), so this is not a fresh holdout.
- No rule or config change applies inside a screen (it is one code version run over history); the Live part carries the rule-change list.

## Configurations
**12 scored, all planned** (6 readings x USES / NOT on the 2-year screen: the screen's share of the 44 planned for T3). None added, none dropped. Not counted, as the plan says: splits by side and month, thirds, per-setup slopes, USES minus NOT (same fits).

## Files
`t3_screen_main.csv` (the 12 slopes), `t3_screen_thirds.csv`, `t3_screen_splits.csv` (side, month), `t3_screen_per_setup.csv` (x1, x2 per setup), `t3_screen_diffs.csv` (USES minus NOT), `t3_screen_coverage.csv`, `t3_screen_align.csv`.
Code: `../code/t3_screen_env.py`, `t3_screen_build_frames.py`, `t3_screen_build_context.py`, `t3_screen_build_signals.py`, `t3_screen_ms.py`, `t3_screen_align.py`, `t3_screen.py` (committed at a36346d85 before any screen R existed).
