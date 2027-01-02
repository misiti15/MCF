Educational only — not financial advice

# I16 Test 3, 2-year screen part: prior-day high / low and round prices at entry, inside our setups

Report only (rule 26): nothing here is a gate, filter or switch proposal, for any setup or group.
Plan: `../PREREG.md` "T3. In setups". **Source of every number on this page: 2-year screen, 200 Hunch names, screen costs (not LR8).** Never pooled with Live or Live Graveyard (those are the Live analyst's tables).

## The short answer
**No separation shown.** On 75,584 screen signals over 92 sessions, where the entry sat against yesterday's high and low made no measurable difference to R inside a setup. None of the 4 primary slopes passes Holm; the closest (room ahead, USES group, p 0.051 before correction, 0.205 after) disappears when trades are compared only with same-side signals in the same 5-minute bar.

| Reading (turned to the trade's side) | Group | Signals | Setups (20+) | Slope, R per sd | 95% interval | Day t | p | Holm p (4) | Best day's share of slope | Slope w/o best day | w/o top 2 days | Top third minus bottom third, R (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Room to the prior-day level ahead** (long: PDH - close; short: close - PDL; daily ATRs) | USES | 17,735 | 26 | -0.026 | -0.051 to +0.000 | -1.98 | 0.051 | 0.205 | 19% | -0.022 | -0.018 | -0.063 (-2.02) |
| **Room ahead** | NOT | 57,503 | 226 | +0.002 | -0.028 to +0.032 | 0.15 | 0.88 | 1.00 | 344% | -0.006 | -0.013 | +0.010 (0.29) |
| **Side-signed `pd_pos`** = side x (position in yesterday's range - 0.5) | USES | 17,735 | 26 | +0.005 | -0.015 to +0.024 | 0.45 | 0.65 | 1.00 | 54% | +0.002 | -0.000 | +0.019 (0.87) |
| **Side-signed `pd_pos`** | NOT | 57,503 | 226 | -0.005 | -0.033 to +0.023 | -0.33 | 0.74 | 1.00 | 145% | +0.003 | +0.009 | -0.012 (-0.33) |
| `dist_round_atr` (described; unsigned) | USES | 17,735 | 26 | -0.030 | -0.053 to -0.007 | -2.54 | 0.013 | not in the family | 18% | -0.025 | -0.021 | -0.078 (-2.62) |
| `dist_round_atr` (described) | NOT | 57,503 | 226 | -0.010 | -0.023 to +0.002 | -1.66 | 0.10 | not in the family | 21% | -0.008 | -0.007 | -0.015 (-1.12) |

How to read it: slope = extra R for one within-setup standard deviation of the reading, both centred inside each setup; standard errors clustered by day (92 days); the t clustered by day and ticker is within 0.15 of the day t on every row (`t3_screen_main.csv`). All six rows carry the wording "no separation shown" where a wording applies.

## What stands out
1. **Room ahead, USES group: -0.026 R per sd (t -1.98), not significant after Holm.** The sign says entries with MORE room to the level ahead did slightly worse: bottom third -0.004 R, middle -0.029 R, top third -0.067 R. 22 of 26 setups lean negative. Long -0.024, short -0.028. By month: -0.048, -0.025, +0.007, +0.022, -0.070 (Jan, Feb, Mar, Aug, Sep 1-15), so three of five months negative.
2. **It is a day / time effect, not a stock effect.** Against same-side signals in the same 5-minute bar (setup + date x bar x side fixed effects) the USES room slope is -0.000 (t -0.01; 92% of signals share a bar). One signal per bet (same stock, side, bar): -0.022 (t -1.91).
3. **The USES group is mostly one family.** 15,726 of its 17,771 signals are the 10 CWT14 failed-break setups, which enter at the prior-day level by construction: 86% of USES signals sit in the "far half" zone and their side-signed `pd_pos` has almost no spread (bottom third -0.49, top third -0.39). A flat slope there does not judge their rule. [added] by subgroup, room: FAILBRK_PD -0.019 (t -1.31, 15,726 signals); PD_DIST (16 generator setups with a prior-day distance condition, 1,880 signals) -0.081 (t -1.92; -0.057 without the best day, -0.032 without the top two); ST_PD -0.112 (t -1.34, 129 signals); SWEEP_PD no row (7 signals). `pd_pos` in the same subgroups: +0.001, +0.029, +0.034, all |t| < 0.7.
4. **NOT group (226 setups): nothing.** Room +0.002 (t 0.15), `pd_pos` -0.005 (t -0.33); thirds -0.020 / -0.023 / -0.010 R and -0.010 / -0.022 / -0.022 R. 124 setups lean positive on room, 102 negative. Months flip sign (room: 2026-03 +0.084, t 2.5; 2026-09 -0.067, t -2.9; `pd_pos` the mirror image), which is why the best day's "share" of a near-zero slope is above 100%.
5. **Round-number distance (described only): further from a round price did slightly worse in USES**, -0.030 R per sd (t -2.54; thirds +0.003 / -0.029 / -0.075 R; 23 of 26 setups negative), and -0.010 (t -1.66) in NOT. It is outside the Holm family, 1 of 6 looks, no Live setup reads `dist_round_atr`, and it has no same-bar control on this page; treat it as a description, not a finding.
6. **Zones (described), R against the setup's own mean:** NOT: beyond the level ahead -0.008 (t -0.25, 27% of signals), near half -0.004 (t -0.10, 22%), far half +0.005 (t 0.18, 23%), beyond the level behind +0.007 (t 0.28, 28%). USES: +0.018 (t 0.11, 0.7%), -0.011 (t -0.13, 5%), +0.002 (t 0.09, 86%), -0.013 (t -0.17, 9%). No zone differs from its setup's average.
7. **USES minus NOT:** room -0.028 (t -1.38), `pd_pos` +0.009 (t 0.58), round -0.019 (t -1.44). No difference shown (`t3_screen_diffs.csv`).
8. **Detectable size (80% power):** room 0.037 (USES) / 0.043 (NOT) R per sd; `pd_pos` 0.028 / 0.040. Anything bigger is unlikely to be there on this screen.

## What was run
- **Method:** A14's recipe as I1 / I5 / I11 / I12 / I14: every Live lab setup run with its own module on the screen frames, first qualifying bar per stock-day per setup, its own exit geometry, screen costs. Months 2026-01, 02, 03, 08 and 09-01..15 (2025-12 and 2026-07 are warm-up only); nothing before 2025-12-01 is read; the locked block 2024-11-01..2025-02-28 is never read.
- **Universe: the 200 Hunch names (the fallback fixed in PREREG), not the full lab universe.** Decided at the start: the full universe needs 1-minute bars for about 2,800 more names, roughly 20,000 requests = over 4 hours at the 70 requests / minute limit, against a 2-hour budget. "Breadth" inside setup rules is therefore the breadth of these 200 names.
- **Coverage:** 75,584 signals, 92 sessions, 200 symbols; 46,685 long and 28,899 short; 47,480 stock x bar x side cells. 285 of the 316 Live setups fired (26 have no lab module, 5 gave no signal); 252 have 20 or more signals. USES 29 setups / 17,771 signals (FAILBRK_PD 10 / 15,726, PD_DIST 16 / 1,909, ST_PD 2 / 129, SWEEP_PD 1 / 7); NOT 256 setups / 57,813 signals (of them PD_RANGE 15 / 1,059). USES is not thin (17,771 signals, 92 sessions), so the Holm family is all 4 primaries.
- **The signal set is the same as I11's and I12's screens** (75,584 signals, 285 setups, 92 sessions, 2,321 at the 09:50 row): same frame code, same bars.
- **Groups:** `t3_live_rules.csv` (the Live analyst's file, commit cb94b64a1, written before any R; it existed before the first screen R was read). My own blind list `t3_screen_rules.csv` (commit 3068ede80, written first) gives the same USES / NOT group for every setup that has a screen signal; the one difference is `intraday_momentum` (NOT there, unknown in mine; no lab module, so not in the screen).
- **Reading at entry: the frame's own columns at the decision row** (`dist_pdh_atr`, `dist_pdl_atr`, `dist_round_atr` of `mcf/research/setup_lab.py`), i.e. exactly what the setups' conditions read on the screen: prior session's high / low and the row's 5-minute close from the screen's own regular-hours bars, daily ATR = the frame's `atr_d`. **This is the plan's "RTH 1-min levels" form, not the vendor daily bar the live code reads** (the Live part uses the daily bar); one form only, no second form run. `pd_pos` capped at -5 / +6 (140 signals at a cap), round distance capped at 5 (none at the cap). No signal lacks a reading. 15,667 signals are already beyond the level ahead, 17,847 beyond the level behind.
- **Input check before any R** (`t3_screen_align.csv`): on 1,158,855 frame rows (09:50..15:00) the level implied by the frame (close +- distance x ATR) equals the prior session's high / low in the screen's daily table: 0 mismatches over 1 cent for either level, 0 missing values.
- **Statistics:** I11's Live functions imported unchanged (`prep`, `row`, `diff`, `bets`, `holm` in `../../ind-market/code/t3_live.py`).

## Cautions
- **Screen averages are not a performance record.** Group average R is -0.033 (USES) and -0.017 (NOT), win rates 60.7% and 54.7%: one signal per stock-day on 200 liquid names with screen costs, on months many setups were chosen on. Only the within-setup separation means anything, and it is not comparable in level with Live.
- A prior-day level is fixed all session, so these readings partly mark "what kind of day this is" for a name; the same-bar control in point 2 is the guard, and it removes the one near-result.
- Round-number distance is on split-adjusted prices (PREREG limit); not repaired here.
- Several setups fire on the same stock and bar (42% of USES bets and 33% of NOT bets hold 2 or more signals); day clustering and the one-per-bet check cover it.
- These months were used by earlier Explorer screens (I1, I5, I11, I12, I14), so this is not a fresh holdout.
- No rule or config change applies inside a screen (one code version run over history); the Live part carries the rule-change list.

## Configurations
**8 planned, all scored** (the screen's share of PREREG's 24 for T3: 4 readings x USES / NOT; the zone reading is a table, not a slope). **8 [added]** (described only): the two primary readings inside each of the 4 USES subgroups; 6 gave a row, 2 (SWEEP_PD, 7 signals) could not be fitted and are still counted. Not counted, as in the template: the two companion checks of each primary slope (one per bet, same bar), splits by side and month, thirds, per-setup slopes, USES minus NOT (same fits).

## Files
`t3_screen_main.csv` (6 slopes), `t3_screen_zones.csv`, `t3_screen_controls.csv`, `t3_screen_thirds.csv`, `t3_screen_splits.csv` (side, month), `t3_screen_per_setup.csv` (the two primaries per setup), `t3_screen_subgroups.csv` ([added]), `t3_screen_diffs.csv`, `t3_screen_groups.csv`, `t3_screen_coverage.csv`, `t3_screen_align.csv`, `t3_screen_rules.csv` (my blind list), `t3_screen_log.txt` (the scoring run's printout).
Code: `../code/t3_screen_env.py`, `t3_screen_build_frames.py`, `t3_screen_build_context.py`, `t3_screen_rules.py`, `t3_screen_build_signals.py`, `t3_screen.py` (committed at 3068ede80 before any screen R existed).
