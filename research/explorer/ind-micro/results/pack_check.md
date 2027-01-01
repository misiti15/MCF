Educational only — not financial advice

# I12 data pack check (bar micro-structure), 2027-01-01

**Result: the pack is built and passes every check. No reading was compared with any label, return or R. 0 configurations scored. No amendment; `build.py` and `mslib.py` are as committed with the plan.**
Source of every number here: 2-year backtest bars (1-min SIP) and the pack built from them. Machine output: `pack_check.json`. Scripts: `../code/check_pack.py`, `../code/build.py --selftest`.

## The pack
- Path (scratch, not committed): `/tmp/claude-0/-home-user-MCF/0d22c29a-e3fb-5ecb-8826-e6cb0c477566/scratchpad/pack`, 2.6 GB (2.74 GB of arrays), 112 feature grids + 8 raw files + `meta.json` (121 files).
- **438 sessions, 2025-04-04 .. 2026-12-31**, 200 names, 121 bars (b = 6..126, closing 09:51..15:51). Built with 3 workers in about 11 minutes.
- Bars on disk: **200 of 200** symbols, none missing, 0 errors in the fetch log. 35,435,990 one-minute bars, earliest 2025-03-03 09:30, latest 2026-12-31 15:59. No file starts before 2025-03-03; 0 pack dates before 2025-03-03 and 0 in the locked block. One name starts late: CRWV, 2025-03-28 (its listing).
- SPY has 462 sessions; the pack's dates are exactly SPY's sessions after the 24 warm-up sessions.
- Rows: 10,542,600 bar rows exist; **10,495,293 are guessable** (a next bar that traded).
- **Row parity with I11 and I1:** guessable rows, bar rows, the 8,069,186 test rows and the 7,972,429 test rows on I1's 332 sessions (2025-09 .. 2026-12-24) are **the same counts as I11's pack** (the last one is also the count I1 reported). The FULL skill parity (+0.3136%) is the analysts' first step and was not run here.

## Hunch inputs follow I1's conventions
- `meta.base` (102 inputs) equals I1's expression rebuilt from the live Hunch code; `micro` (43) and `ctx` (59) equal v2's lists; `g0` = 6; symbols equal `universe200.txt` in v2's order. All true.
- Every FULL input and every `ms_*` has its grid on disk: shape (438, 121, 200) float16; raw files (438, 130, 200) float32. 0 wrong shapes, 0 infinite values.
- `meta.json` lists: `ms` (the 10 new readings), `ms_b` / `ms_c` / `ms_d` (groups), `ms_cat` (the 6 categories), `ms_own` (v2's 6 own inputs among the 16), `ms16` (the 16 scored readings), `nomicro` (9: 8 in the micro half + `pressure` in the context half), `nomicro_wide` (13, all in the micro or context half). `meta.vwap` is an empty list, so I1's scripts load the pack.

## The 16 readings as built
On the 10,495,293 guessable rows. "At an end" = share of rows at the largest absolute value.

| Reading | Missing | Min | 1% | Median | 99% | Max | Exactly 0 | At an end |
|---|---|---|---|---|---|---|---|---|
| `clv0` (v2's own) | 0.00% | -1 | -1.000 | 0.000 | +1.000 | +1 | 1.3% | 15.5% |
| `body` (v2's own) | 0.00% | -1 | -1.000 | 0.000 | +1.000 | +1 | 2.9% | 3.2% |
| `uwick` (v2's own) | 0.00% | 0 | 0.000 | 0.206 | 0.857 | 1 | 17.1% | 0.2% |
| `lwick` (v2's own) | 0.00% | 0 | 0.000 | 0.209 | 0.857 | 1 | 17.1% | 0.2% |
| `clv1` (v2's own) | 0.00% | -1 | -1.000 | 0.000 | +1.000 | +1 | 1.4% | 15.5% |
| `m_last_clv` (v2's own) | 0.94% | -1 | -1.000 | 0.000 | +1.000 | +1 | 3.3% | 28.1% |
| `ms_clv3` | 0.00% | -1 | -0.831 | +0.001 | +0.833 | +1 | 0.3% | 0.2% |
| `ms_body3` | 0.00% | -1 | -0.959 | 0.000 | +0.961 | +1 | 1.5% | 1.0% |
| `ms_pos3` | 0.00% | -1 | -1.000 | 0.000 | +1.000 | +1 | 0.6% | 8.3% |
| `ms_wick3` | 0.00% | -1 | -0.482 | 0.000 | +0.484 | +1 | 0.9% | 0.0% |
| `ms_streak` | 0.00% | -8 | -6 | 0 | +6 | +8 | 2.6% | 0.6% |
| `ms_hhll` | 0.00% | -8 | -6 | 0 | +6 | +8 | 18.2% | 0.8% |
| `ms_updn5` | 0.00% | -5 | -5 | 0 | +5 | +5 | 3.9% | 5.1% |
| `ms_inout` | 0.00% | -2 | -2 | 0 | +2 | +2 | 76.2% | 9.0% |
| `ms_engulf` | 0.00% | -1 | -1 | 0 | +1 | +1 | 87.9% | 12.1% |
| `ms_pin` | 0.00% | -1 | -1 | 0 | +1 | +1 | 89.6% | 10.4% |

- Nothing is missing except `m_last_clv` (0.94%: the last minute of the bar had no trade; v2 leaves it blank). Every reading has a value from the first guessable bar (b = 6). All ranges are inside their definitions.
- Share of rows in each category (input shares only):
  - `ms_streak`: -8 0.3%, -7 0.3%, -6 0.6%, -5 1.3%, -4 2.7%, -3 5.8%, -2 12.1%, -1 25.4%, 0 2.6%, +1 25.5%, +2 12.2%, +3 5.8%, +4 2.8%, +5 1.3%, +6 0.7%, +7 0.3%, +8 0.3%.
  - `ms_hhll`: -8 0.4%, -7 0.4%, -6 0.7%, -5 1.4%, -4 2.8%, -3 5.5%, -2 11.0%, -1 18.3%, 0 18.2%, +1 18.4%, +2 11.1%, +3 5.6%, +4 2.9%, +5 1.5%, +6 0.8%, +7 0.4%, +8 0.4%.
  - `ms_updn5`: -5 2.5%, -4 0.5%, -3 13.6%, -2 2.4%, -1 28.6%, 0 3.9%, +1 28.8%, +2 2.5%, +3 13.9%, +4 0.6%, +5 2.6%. Even values need an unchanged close among the 5, so they are thin cells.
  - `ms_inout`: outside-down 4.6%, inside-down 7.3%, neither 76.2%, inside-up 7.4%, outside-up 4.5%.
  - `ms_engulf`: bearish 6.0%, none 87.9%, bullish 6.0%. `ms_pin`: shooting star 5.1%, none 89.6%, hammer 5.3%.
  - The smallest cells (`ms_updn5` = -4: about 57,000 rows overall) are still far above `Bin1`'s shrinkage weight of 2,000 rows.

## Identities between the readings (input against input, all guessable rows)
- |body| + upper wick + lower wick = 1 (or all three 0 on a bar with no range): 100.00% of rows. clv0 - body = lwick - uwick: 100.00%. So the four own readings of the last bar are three numbers (as the plan says).
- Bars with no range (a trade, but high = low): 0.29% of rows.
- `clv1` equals `clv0` of the bar before: 100.00% of 10,455,000 compared cells. `ms_clv3` equals the mean of three `clv0`: 100.00%.
- Sign of `ms_streak` equals the sign of Hunch's `ret1` and of `z0`: 100.00%. A streak of 5 or more always has `ms_updn5` = +-5. Inside / outside colour equals the sign of `body`. A pin always has its wick share >= 2/3. A bullish engulfing bar always has body > 0 and a bearish one body < 0. All 100.00%.
- `at_hi` = 1 exactly when stored `clv0` = 1 or the bar has no range: 99.993% (the rest is float16 rounding of a close location just under 1).
- **For the analysts: how much of each new reading is already a straight-line mix of v2's six own readings plus `z0`** (R-squared, 2% row sample; nothing about outcomes): `ms_pos3` 0.78, `ms_clv3` 0.66, `ms_streak` 0.56, `ms_body3` 0.48, `ms_hhll` 0.46, `ms_pin` 0.38, `ms_wick3` 0.38, `ms_updn5` 0.24, `ms_inout` 0.21, `ms_engulf` 0.20. The three-bar location readings overlap v2 most; the pattern flags least (linearly; the GBT half can rebuild more).

## Point-in-time audit (seed 12: 3 random days x 5 random bars)
Days and bars: 2025-09-11 (b 27, 28, 29, 48, 75), 2026-04-29 (b 19, 25, 44, 83, 113), 2026-12-15 (b 18, 37, 61, 69, 92).
- **Audit A, separate code.** For every name, that day's 1-min bars were cut after the bar's last minute, turned into 3-min bars with plain pandas (not Hunch's function), and the 10 new readings plus `clv0`, `body`, `uwick`, `lwick`, `clv1` were recomputed with plain loops. **44,850 of 44,850 comparisons equal the pack** (15 readings x every name that traded at the 15 bars). The ATR used by `ms_pin`'s size rule is the pack's own (Hunch's) value.
- **Audit B, the builder on cut input.** For one bar per day, every 1-min bar after that bar's close (that day and all later days) was dropped and the builder re-run on a 25-session window.
  - Cut against not cut, same window: **0 cells differ at the bar** (112 features x 199 or 200 names: 22,288 / 22,400 / 22,400 cells) and 0 differ over every earlier bar of the day (0.54 to 1.25 million cells per day). Raw files: 0 differ. This is the clean look-ahead test, and it covers Hunch's own inputs too.
  - Cut against the pack: the 10 new readings are identical on every bar up to the cut. Among Hunch's own inputs 1, 1 and 0 cells differ, each by exactly one float16 step (`beta_spy`, `peer_corr`). The not-cut short window shows the same cells, so the cause is where the warm-up window starts (v2's rolling 20-session sums are float32 running totals from the first session loaded), not later bars. It is the live code's behaviour, the same as in I1's and I11's packs, and is not changed.
- The builder's own self-test on all 200 names (last 5 sessions, including the half day 2026-12-24): plain loops equal `mslib` on every bar; cutting after minutes 23, 62, 200 and 332 leaves every earlier traded bar unchanged on all 78 own-name features.

## `ielib.Pack` and the folds
`ielib.Pack(pack)` loads. `.folds()` gives **16 test months, 336 test sessions, 8,069,186 test rows**; every fold's training sessions end before its test month starts.

| Test month | Fit sessions | Fit window | Fit rows | Test sessions | Test rows |
|---|---|---|---|---|---|
| 2025-09 | 102 | 2025-04-04 .. 2025-08-29 | 2,426,107 | 21 | 502,218 |
| 2025-10 | 123 | 2025-04-04 .. 2025-09-30 | 2,928,325 | 23 | 551,832 |
| 2025-11 | 146 | 2025-04-04 .. 2025-10-31 | 3,480,157 | 19 | 447,814 |
| 2025-12 | 165 | 2025-04-04 .. 2025-11-28 | 3,927,971 | 22 | 519,588 |
| 2026-01 | 187 | 2025-04-04 .. 2025-12-31 | 4,447,559 | 20 | 483,667 |
| 2026-02 | 207 | 2025-04-04 .. 2026-01-30 | 4,931,226 | 19 | 459,462 |
| 2026-03 | 226 | 2025-04-04 .. 2026-02-27 | 5,390,688 | 22 | 532,039 |
| 2026-04 | 240 | 2025-04-16 .. 2026-03-31 | 5,730,211 | 21 | 507,669 |
| 2026-05 | 240 | 2025-05-16 .. 2026-04-30 | 5,735,104 | 20 | 483,545 |
| 2026-06 | 240 | 2025-06-16 .. 2026-05-29 | 5,741,904 | 21 | 507,901 |
| 2026-07 | 240 | 2025-07-17 .. 2026-06-30 | 5,759,709 | 22 | 532,275 |
| 2026-08 | 240 | 2025-08-18 .. 2026-07-31 | 5,766,332 | 21 | 507,812 |
| 2026-09 | 240 | 2025-09-17 .. 2026-08-31 | 5,772,896 | 21 | 507,970 |
| 2026-10 | 240 | 2025-10-16 .. 2026-09-30 | 5,777,704 | 22 | 532,315 |
| 2026-11 | 240 | 2025-11-17 .. 2026-10-30 | 5,780,263 | 20 | 472,376 |
| 2026-12 | 240 | 2025-12-16 .. 2026-11-30 | 5,780,875 | 22 | 520,703 |

The first seven folds have fewer than 240 fit sessions because the pack starts 2025-04-04 (as in I1).

## What the analysts must know
- **Read the lists from `meta.json`**: `ms16` (T1 / T4 family), `ms_cat` (`Bin1(cat=True)`; none of v2's own six is a category), `ms` (PLUS = FULL + these 10 in both halves), `nomicro` (NOMICRO = FULL minus these 9; `pressure` is the only one in the context half), `nomicro_wide`.
- **T3 uses `mslib.ms_feats(date, o, h, l, c, atr)`** on the traded stock's own 3-min bars (`mcf.hunch.data.bars3(m1, close_min)`; ATR = Hunch's Wilder ATR(14) of those bars, `build_panel`'s "atr"), so the entry readings come from the same code as the pack. `clv0` for T3 = `((c - l) - (h - c)) / (h - l)`, 0 on a bar with no range.
- A 3-min bar with no trade carries the last close: it counts as an unchanged close (streak back to 0), a zero range and an inside bar for the bars after it. Such a bar is never itself a guessable row.
- Live-code quirk, not changed: bars before a name's first trade of a session are back-filled with that first close. A guessable row always comes at or after that first trade, so no stored reading sees anything later than its own bar (the audits confirm it).
- On low-priced names the range is often 1-3 cents, so shares are lumpy: 15.5% of rows have `clv0` at exactly +-1 and 17% have no upper (or no lower) wick. The plan's tick-size split and tie check are there for this.
- Even values of `ms_updn5` and the 0 cell of `ms_streak` mean "a close did not change"; they pick out tick-constrained names more than a pattern.

## Not done, and limits
- No skill, label, return or R was computed. The FULL parity fit is left to T2, as the plan says.
- The audit days are a random draw of 3 (one in the first test month, two later); no half day was drawn, half days are covered by the self-test (2026-12-24).
- Nothing here is a gate, switch or filter proposal (rule 26).

## How to re-run
```
MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python code/build.py BARS1_DIR PACK_DIR 3                                             # about 11 minutes
MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python code/build.py --selftest BARS1_DIR 5                                            # SYMS=... for all 200
MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python code/check_pack.py BARS1_DIR PACK_DIR SCRATCH_DIR results/pack_check.json      # about 9 minutes
```
