Educational only — not financial advice

# I11 data pack check (market context), 2027-01-01

**Result: the pack is built and passes every check. No reading was compared with any label, return or R. 0 configurations scored. No amendment, `build.py` unchanged.**
Source of every number here: 2-year backtest bars (1-min SIP) and the pack built from them; the Compass comparison also uses the Live card's recorded marks. Machine output: `pack_check.json`, `pack_check_compass_live.json`. Scripts: `../code/check_pack.py`, `../code/check_compass_live.py`.

## The pack
- Path (scratch, not committed): `/tmp/claude-0/-home-user-MCF/4b8291b8-3901-5a39-8d3b-8bfe89a928bf/scratchpad/pack`, 2.7 GB (2.82 GB of arrays), 116 feature grids + 8 raw files + `mkt_minute.npz` + `meta.json`.
- **438 sessions, 2025-04-04 .. 2026-12-31**, 200 names, 121 bars (b = 6..126, closing 09:51..15:51). Built with 3 workers in about 10 minutes.
- Bars on disk: **200 of 200** symbols, none missing, 0 fetch errors in the log. 35,435,990 one-minute bars, earliest 2025-03-03 09:30, latest 2026-12-31 15:59. No file starts before 2025-03-03; 0 pack dates before 2025-03-03 and 0 in the locked block. One name starts late: CRWV, 2025-03-28 (its listing).
- SPY has 462 sessions; the pack's dates are exactly SPY's sessions after the 24 warm-up sessions.
- Rows: 10,542,600 bar rows exist; **10,495,293 are guessable** (a next bar that traded).
- **Row parity with I1:** the test rows on I1's 332 sessions (2025-09 .. 2026-12-24) number **7,972,429, the same count I1 reported**. The FULL skill parity (+0.3136%) is the analysts' first step and was not run here.

## Hunch inputs follow I1's conventions
- `meta.base` (102 inputs) equals I1's expression rebuilt from the live Hunch code; `micro` (43) and `ctx` (59) equal v2's lists; `g0` = 6; symbols equal `universe200.txt` in v2's order. All true.
- Every FULL input and every `mk_*` has its grid on disk: shape (438, 121, 200) float16; raw files (438, 130, 200) float32. 0 wrong shapes, 0 infinite values.
- `nomkt` (9) is all in the context half; `nomkt_wide` (23) is all in context or micro. `meta.vwap` is an empty list, as the plan says.
- `mkt_minute.npz`: 38 arrays. The 13 market-wide readings are (438, 390), the mark table is (438, 25), and its dates equal the pack's. 10,890 marks exist: 433 sessions with 25 marks and 5 half days with 13 (2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24).

## The 16 readings as built
Missing share on the 10,495,293 guessable rows. "First bucket" = bars closing 09:51..10:30.

| Reading | Missing | Missing, first bucket | Missing, later | Min | 1% | Median | 99% | Max | First bar with a value |
|---|---|---|---|---|---|---|---|---|---|
| `mk_w60v` | 0.00% | 0.0% | 0.00% | -5 | -5 | +1 | +5 | +5 | 6 |
| `mk_w60c` | 0.00% | 0.0% | 0.00% | -2 | -2 | 0 | +2 | +2 | 6 |
| `mk_c30` | 2.50% | 21.4% | 0.00% | -2 | -2 | +1 | +2 | +2 | 9 (10:00) |
| `mk_gate1` | 2.50% | 21.4% | 0.00% | -1 | -1 | 0 | +1 | +1 | 9 (10:00) |
| `mk_chk` | 10.83% | 92.9% | 0.00% | -1 | -1 | 0 | +1 | +1 | 19 (10:30) |
| `mk_spy950` | 0.00% | 0.0% | 0.00% | -5.602 | -2.062 | +0.034 | +1.281 | +9.320 | 6 |
| `mk_bkt` | 0.00% | 0.0% | 0.00% | -1 | -1 | 0 | +1 | +1 | 6 |
| `mk_rngpos` | 0.00% | 0.0% | 0.00% | -5.000 | -4.918 | +0.148 | +3.619 | +5.000 | 6 |
| `mk_bkt_held` | 0.00% | 0.0% | 0.00% | -354 | -272 | 0 | +279 | +359 | 6 |
| `mk_qqq950` | 0.00% | 0.0% | 0.00% | -6.031 | -2.625 | +0.055 | +1.555 | +10.930 | 6 |
| `mk_qqq_sign` | 0.00% | 0.0% | 0.00% | -1 | -1 | +1 | +1 | +1 | 6 |
| `mk_qmS950` | 0.00% | 0.0% | 0.00% | -2.078 | -0.870 | +0.012 | +0.594 | +1.631 | 6 |
| `mk_agree950` | 0.00% | 0.0% | 0.00% | -1 | -1 | 0 | +1 | +1 | 6 |
| `mk_spy950_bs` | 0.00% | 0.0% | 0.00% | -9.320 | -2.006 | +0.030 | +1.318 | +9.320 | 6 |
| `spy_fo` (v2's own) | 0.00% | 0.0% | 0.00% | -6.047 | -2.072 | +0.037 | +1.504 | +10.477 | 6 |
| `qqq_ret1` (v2's own) | 0.00% | 0.0% | 0.00% | -2.996 | -0.250 | +0.001 | +0.241 | +2.570 | 6 |

- Missing values are only where the plan says: `mk_c30` and `mk_gate1` before 10:00, `mk_chk` before 10:30. Nothing is missing after the first bucket.
- All ranges are inside their definitions (votes within +-5, levels within +-2, `mk_rngpos` clipped at +-5, `mk_bkt_held` at most 359 minutes).
- Share of rows in each category (input shares only):
  - `mk_w60v`: -5 23.2%, -4 8.1%, -3 7.1%, -2 4.6%, -1 2.9%, 0 2.6%, +1 2.6%, +2 5.6%, +3 6.3%, +4 11.3%, +5 25.9%.
  - `mk_w60c`: -2 27.8%, -1 15.1%, 0 8.0%, +1 15.5%, +2 33.6%.
  - `mk_c30`: -2 25.4%, -1 18.0%, 0 6.6%, +1 19.2%, +2 30.9%.
  - `mk_gate1`: -1 28.4%, 0 37.5%, +1 34.1%. `mk_chk`: -1 24.1%, 0 47.1%, +1 28.8%.
  - `mk_bkt`: -1 20.1%, 0 56.8%, +1 23.1%. `mk_agree950`: -1 32.9%, 0 28.7%, +1 38.4%.
  - `mk_qqq_sign`: -1 45.3%, 0 0.09%, +1 54.6%. The 0 cell is almost empty, so it will sit at the base rate in `Bin1`.
- **For the analysts:** 6.7% of guessable rows have a negative `beta_spy`, so `mk_spy950_bs` flips more than the inverse ETFs. On the 3 audit days the flipped names included PSQ, RWM, SOXS, SQQQ, UVXY, TLT, GLD, USO and also defensive stocks (JNJ, KO, PG, PEP, WMT, VZ, XOM and others). This is what the plan fixed ("anything else with a negative beta"); it is noted, not changed.

## One value per bar for all names
- For each of the 13 market-wide readings, on every day x bar with a value (52,713; 51,399 for `mk_c30` / `mk_gate1`; 47,019 for `mk_chk`): **spread across names = 0**, and no bar has a value for some names and a gap for others.
- Every grid row equals `mkt_minute.npz` at the bar's last minute (minute 3b + 2): 0 rows differ, all 13 readings.
- `mk_spy950_bs` = sign(`beta_spy`) x `mk_spy950` on all 10,495,293 guessable rows: 0 differ.

## Point-in-time audit (seed 11: 3 random days x 5 random bars)
Days and bars: 2025-06-26 (b 9, 23, 64, 76, 90), 2025-06-30 (b 21, 69, 95, 119, 124), 2026-08-26 (b 39, 58, 65, 84, 125).
- **Audit A, separate code.** The 1-min bars were cut after the bar's last minute. The day-type and QQQ readings were recomputed in plain pandas, the Compass with the live `compass_live.compute`. **195 of 195 comparisons equal the pack** (13 readings x 15 bars, largest difference 0). The per-name form equals the pack on 3,000 of 3,000 name-bars.
- **Audit B, the builder on cut input.** For one bar per day, every 1-min bar after that bar's close (that day and all later days) was dropped and the builder re-run on a 25-session window.
  - Cut against not cut, same window: **0 of 23,200 cells differ at the bar** (116 features x 200 names) on each of the 3 days, and 0 differ over every earlier bar of the day (1.37 to 2.09 million cells per day). Raw files: 0 differ. This is the clean look-ahead test, and it covers Hunch's own inputs too.
  - Cut against the pack: the 14 new readings and the minute series are identical on every bar up to the cut. Among Hunch's own inputs, 4, 5 and 6 of 23,200 cells differ, each by exactly one float16 step, all in the beta / residual family (`beta_spy`, `resid1`, `resid3`, `resid_fo`, `xs_z_resid1`, `peer_resid1`, `m1_resid`). The not-cut short window shows the same 4, 5 and 6 cells, so the cause is where the warm-up window starts (v2's rolling 20-session sums are float32 running totals from the first session loaded), not later bars. It is the live code's behaviour, the same as in I1's pack, and is not changed.
- The builder's own self-test, re-run on the full 200 names (last 10 sessions): the rebuilt Compass is identical to the live function on all 238 marks; cutting after minutes 22, 61, 200 and 331 leaves every earlier reading unchanged.

## Against the Live card's recorded marks [added check, input against input]
- The Compass card recorded 838 marks on 37 sessions, 2026-11-06 .. 2026-12-31 (branch `mcf-data-compass`; 731 of them were written more than 10 minutes late).
- **All 838 equal the pack** on the vote count, the W60 level, the 30-min level, the GATE1 state, the checkpoint state and each of the 5 votes. SPY's price differs by at most 0.000004%; breadth by at most 0.005 (one name, on one mark, no vote changed).
- The pack has 901 marks on those sessions; the card did not record the other 63.
- So the pack's Compass is the Compass the owner saw, at least for these 37 sessions. Before 2026-11-06 there is no recorded card to compare with.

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

## Not done, and limits
- No skill, label, return or R was computed. The FULL parity fit is left to T2, as the plan says.
- The audit days are a random draw of 3; two fall before the first test month and one inside it. No half day was drawn; half days are covered by the self-test (2026-12-24) and by the Live-card comparison.
- The Live-card comparison was not in the plan: it is marked [added]. It scores nothing and adds no configuration.
- Nothing here is a gate, switch or filter proposal (rule 26).

## How to re-run
```
MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python code/build.py BARS1_DIR PACK_DIR 3
MCF_ROOT=/home/user/mcf-code OMP_NUM_THREADS=1 python code/check_pack.py BARS1_DIR PACK_DIR SCRATCH_DIR results/pack_check.json      # about 9 minutes
python code/check_compass_live.py PACK_DIR COMPASS_CSV_DIR results/pack_check_compass_live.json   # CSVs: git archive origin/mcf-data-compass compass
```
