Educational only — not financial advice

# KQ-01 ANALYST C — does the next-hour range matter for our Live trades? (descriptive only)

Written 2026-12-28. REPORT ONLY: no gate, no filter, no sizing tilt, no setup verdict (rule 26). PROT-27 untouched.
Sources: lots = **Live** (journal run kind 'paper', run 1, the 9 non-Graveyard branches pooled as one arena;
Graveyard shown separately); bars = **Live session bars** (`bars-2026-10/11/12` 1min packs, 57 sessions
2026-10-06..2026-12-24); ATR14 = the builder's `daily/<day>.parquet` (prior-day daily bars). R = R after LR8 costs
(`mcf.costs.with_cost_r`), raw R next to it. Nothing fitted. `panel_holdout.parquet` never opened.
Code `code/analyst_c.py` (sha256 `1303011b...e781`), tables `results/c_*.csv`, counts `results/c_summary.json`.

**In plain words (5 lines).**
1. For a typical Live trade the next hour is about as wide as the stop distance: median 0.93 x 1R (middle half
   0.64-1.36R). Mornings are wider (1.26R at 09:50-10:29), early afternoon narrower (0.77R at 13:00-14:29).
2. Knowing the next hour's range perfectly (not possible in practice) splits stop-outs strongly (10% to 60%) but that
   is mostly mechanical: a stop needs a 1R move. On R it is worth 0.11R per trade between the widest and narrowest
   fifth before 2026-12-02 and nothing after.
3. The honest pre-entry reading (how active the last hour was, in units of the stop) shows the same shape, weaker:
   active third -0.20R vs quiet third -0.09R per trade over the whole window.
4. That gap is there before 2026-12-02 (day t -2.8) and gone after it (+0.03R, t +0.5, 17 sessions), and it weakens
   when the clock or the entry fill is taken out. By the pre-registered test: **no follow-up suggested** yet.
5. One useful by-product: the system's ATR14 is reproduced exactly (99.9% of t1s1 lots), which settles that check.

## Failures first

1. **I computed three rank correlations I should not have, and removed them.** One run of the tables stage also
   printed how well the pre-entry Parkinson reading and ATR14 each rank the realised next-hour range on these lots.
   That is a look at forecast skill on holdout dates (Live starts inside the bar HOLDOUT), on a trade-selected
   sample. The code was removed, the numbers are in no file, and they are deliberately not repeated here. They must
   not inform the choice of finalists; the skeptic should treat the KQ-01 holdout as "seen by analyst C in this one
   narrow way" and decide whether that needs a note in the final report. The same run printed the median realised
   range per Parkinson tercile; that column was dropped too.
2. **Deviation from PREREG section 9.** The prereg wants quintiles of rho = finalist forecast / 1R from
   `panel_live_x`. This stage ran before any finalist exists, and Live lies inside the holdout, so per the task no
   forecast was used: an oracle split on the realised range (NOT tradable) and one no-fit pre-entry ratio instead.
   The prereg's rho / rho0 tables are still to do after stage 5, if wanted.
3. **The oracle split is mostly mechanical.** A stop-out needs a 1R adverse move, so a wide next hour nearly implies
   a stop or a target; stop rate by range says little by itself. Only the R columns carry information.
4. **The lot's own 1R moves with the entry fill.** `|entry - stop|` shrinks when the fill is worse than the signal
   price, which raises "range / 1R" and lowers R at the same time. With 0.25 x ATR14 as the denominator the
   Parkinson gap shrinks from -0.059R (t -1.9) to -0.048R (t -1.5).
5. **Rule regimes are mixed.** 40 sessions before 2026-12-02 and 17 from it; the pool's avg R is -0.17R before and
   -0.03R after. Every pooled figure mixes the two; the split is shown for each headline.
6. **Cut points are pooled over all lots** (in-sample, descriptive). Lots are not independent (twin setups take the
   same symbol at the same time; only identical strategy | symbol | date | signal-minute across accounts were
   de-duplicated: 24 lots). Day-clustered t is the only t shown.
7. **Coverage.** 31,828 arena lots (57 sessions). 1,222 have no 60-minute window (entry within the last hour, the
   two half-days, or the two short packs 2026-12-02 / 12-15 - 2026-12-15 contributes no range at all) -> 30,606
   lots / 56 sessions with a realised range. 31,530 have the pre-entry reading. 3 lots have no ATR14.
8. Best-day share is empty everywhere but one cell: every bucket's total R is negative, so the share is undefined.
9. Configurations (cuts) made: **29 reported** (`c_summary.json` `configs`) + the 3 removed correlations = 32.

## Definitions (fixed before any table was read)

- `m_e` = the minute holding the entry. **1R** = the lot's `|entry - stop|`.
- **rr60** = (highest high - lowest low of the 1-min bars m_e+1 .. m_e+60) / 1R. Whole window inside the session only.
- **pk_rr** (pre-entry, no fitting) = 1.5958 x sqrt(mean per-bar Parkinson variance x 60) x entry / 1R over the
  L = min(60, m_e) one-minute bars before the entry minute (forward-filled grid; entries before 10:30 use the bars
  since the open, scaled to 60 minutes). Sensitivities: raw high-low of the same window; 0.25 x ATR14 as denominator.

## ATR14 reproduction (PREREG skeptic item 11) — PASS, with a correction to the test

Live, 3,142 arena lots of setups with `t1s1` in the name. `|target - stop| / 2` equals 0.25 x ATR14 (builder's
`atr14`) on 99.9% of lots within 3% (median difference 2e-15), same before / after 2026-12-02 and in every price
bucket. The test as written in the prereg (`|entry - stop| / 0.25`) gives a median gap of 8.5% and only 19% within
3%, because the stop is set from the signal price and the fill moves the entry. So: ATR14 is reproduced; the
booked 1R of a lot differs from 0.25 x ATR14 by the entry slip (all arena lots: risk / ATR14 5% / median / 95% =
0.17 / 0.26 / 0.51; 42% within 0.25 +/- 0.02).

## 1. How many R wide was the next hour? (Live lots, Live session bars; `c_01_rr60_distribution.csv`)

| cut | lots | sessions | 5% | 25% | median | 75% | 95% | share < 2R | stop-out rate | avg R after costs |
|---|---|---|---|---|---|---|---|---|---|---|
| all arena | 30,606 | 56 | 0.37 | 0.64 | 0.93 | 1.36 | 2.59 | 90% | 33.8% | -0.144 |
| before 2026-12-02 | 24,513 | 40 | 0.37 | 0.66 | 0.97 | 1.42 | 2.71 | 89% | 35.3% | -0.173 |
| from 2026-12-02 (ARENA-U2) | 6,093 | 16 | 0.36 | 0.57 | 0.81 | 1.13 | 1.99 | 95% | 27.8% | -0.027 |
| entry 09:50-10:29 | 6,397 | 55 | 0.45 | 0.87 | 1.26 | 1.84 | 3.44 | 79% | 39.1% | -0.180 |
| 10:30-11:29 | 9,106 | 56 | 0.38 | 0.69 | 0.96 | 1.36 | 2.69 | 90% | 39.5% | -0.137 |
| 11:30-12:59 | 7,188 | 54 | 0.34 | 0.58 | 0.83 | 1.23 | 2.15 | 94% | 36.9% | -0.198 |
| 13:00-14:29 | 6,440 | 52 | 0.35 | 0.55 | 0.77 | 1.08 | 1.76 | 97% | 21.5% | -0.081 |
| 14:30+ | 1,475 | 51 | 0.37 | 0.64 | 0.90 | 1.28 | 2.16 | 93% | 14.6% | -0.043 |
| price < $10 | 1,137 | 54 | 0.38 | 0.64 | 0.93 | 1.39 | 2.48 | 91% | 34.2% | -0.155 |
| $10-30 | 4,853 | 56 | 0.39 | 0.67 | 0.98 | 1.44 | 2.69 | 89% | 36.1% | -0.164 |
| $30-100 | 12,284 | 56 | 0.37 | 0.65 | 0.95 | 1.40 | 2.62 | 90% | 33.8% | -0.132 |
| $100+ | 12,332 | 56 | 0.36 | 0.62 | 0.90 | 1.30 | 2.52 | 91% | 32.9% | -0.148 |
| liquidity low (dv_med20 < $183M) | 10,206 | 56 | 0.35 | 0.62 | 0.91 | 1.34 | 2.46 | 91% | 34.0% | -0.177 |
| mid | 10,198 | 56 | 0.38 | 0.66 | 0.95 | 1.38 | 2.59 | 90% | 34.7% | -0.140 |
| high (> $498M) | 10,202 | 56 | 0.37 | 0.63 | 0.93 | 1.36 | 2.70 | 90% | 32.7% | -0.115 |
| long | 15,307 | 56 | 0.35 | 0.63 | 0.92 | 1.35 | 2.61 | 90% | 33.1% | -0.147 |
| short | 15,299 | 56 | 0.39 | 0.65 | 0.95 | 1.38 | 2.56 | 90% | 34.5% | -0.141 |
| stop = 0.25 x ATR14 (+/- 0.02) | 12,652 | 56 | 0.41 | 0.64 | 0.90 | 1.26 | 2.08 | 94% | 33.0% | -0.122 |

- The clock is the large effect: the same stop is 1.26R of next-hour range at 09:50-10:29 and 0.77R at 13:00-14:29
  (ratio 1.6). Price, liquidity and side barely move the median (0.90-0.98R).
- Families (>= 200 lots; description, not a verdict): medians run from 0.47-0.48R (ULT, NS3V1: wide stops, 3.2% /
  4.9% of price) to 1.9R (MF2: stop 0.84% of price); most sit at 0.8-1.1R. Full list in the csv.
- Range from entry to exit: median 1.10R (middle half 0.82-1.39R), `c_01b_rr_exit.csv`.

## 2. ORACLE split — NOT TRADABLE (uses the future; an upper bound on what a perfect range forecast could sort)

Quintiles of the realised rr60, arena, Live, R after LR8 costs (`c_02_oracle_quintiles*.csv`).

| realised next hour | lots | sessions | range / 1R | stop-out | target | flatten / time | median hold min | avg R | raw R | avg R w/o best day | w/o top 2 days | day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 narrow | 6,124 | 56 | < 0.58 | 9.5% | 18.9% | 69.0% | 130 | -0.056 | -0.032 | -0.064 | -0.069 | -3.7 |
| Q2 | 6,119 | 56 | 0.58-0.81 | 21.5% | 26.3% | 51.5% | 135 | -0.087 | -0.053 | -0.092 | -0.098 | -4.5 |
| Q3 | 6,121 | 56 | 0.81-1.07 | 31.3% | 32.0% | 36.3% | 104 | -0.105 | -0.065 | -0.115 | -0.126 | -4.0 |
| Q4 | 6,121 | 56 | 1.07-1.51 | 47.3% | 34.0% | 18.5% | 54 | -0.187 | -0.138 | -0.196 | -0.202 | -4.1 |
| Q5 wide | 6,121 | 56 | > 1.51 | 59.6% | 34.0% | 6.1% | 23 | -0.285 | -0.203 | -0.297 | -0.305 | -4.3 |

Best-day share: undefined (all totals negative).
- Widest minus narrowest fifth, per-session difference in avg R: **-0.111R, day t -2.7** (56 sessions).
  Before 2026-12-02: -0.165R, t -3.9 (40 sessions). From 2026-12-02: **+0.023R, t +0.3** (16 sessions).
  Inside each time-of-day bucket: -0.111R, t -2.2. With 0.25 x ATR14 as 1R: -0.072R, t -1.9.
- Both sides show it (long -0.09 -> -0.23R, short -0.02 -> -0.34R). Graveyard, separate: -0.07 -> -0.25R.
- Reading: in a wide hour stops rise much faster than targets (60% vs 34%), and costs take a further 0.08R (0.02R
  in a narrow hour). Even with perfect foresight of the range, the spread between best and worst fifth is 0.23R
  before 2026-12-02 and nothing since. Every fifth is negative: knowing the range does not find winners.

## 3. NON-oracle cut: pre-entry Parkinson range / 1R, terciles (known at entry, nothing fitted)

Arena, Live, R after LR8 costs (`c_03_pk_terciles*.csv`). Cut points 0.83 and 1.43.

| pre-entry hour vs 1R | lots | active sessions | stop-out | target | avg R | raw R | avg R w/o best day | best-day share | avg R w/o top 2 days | day t |
|---|---|---|---|---|---|---|---|---|---|---|
| T1 quiet (< 0.83) | 10,510 | 57 | 17.1% | 19.2% | -0.090 | -0.061 | -0.099 | n/a (total < 0) | -0.105 | -4.8 |
| T2 | 10,510 | 57 | 35.2% | 27.9% | -0.145 | -0.104 | -0.153 | n/a | -0.159 | -4.3 |
| T3 active (> 1.43) | 10,510 | 57 | 48.0% | 38.5% | -0.196 | -0.129 | -0.208 | n/a | -0.215 | -5.2 |
| **before 2026-12-02** T1 | 7,487 | 40 | 17.3% | 21.8% | -0.107 | -0.077 | -0.121 | n/a | -0.131 | -4.6 |
| T2 | 8,241 | 40 | 36.3% | 29.3% | -0.179 | -0.137 | -0.192 | n/a | -0.200 | -5.5 |
| T3 | 9,133 | 40 | 48.2% | 40.0% | -0.220 | -0.150 | -0.235 | n/a | -0.243 | -6.3 |
| **from 2026-12-02 (ARENA-U2)** T1 | 3,023 | 17 | 16.7% | 12.8% | -0.049 | -0.023 | -0.066 | n/a | -0.076 | -1.6 |
| T2 | 2,269 | 17 | 31.2% | 22.7% | -0.018 | +0.015 | -0.032 | n/a | -0.046 | -0.4 |
| T3 | 1,377 | 17 | 46.6% | 28.8% | -0.035 | +0.009 | -0.059 | n/a | -0.076 | -0.4 |

Active minus quiet third, per-session difference in avg R (day-clustered t):

| version | all 57 sessions | before 2026-12-02 (40) | from 2026-12-02 (17) |
|---|---|---|---|
| as defined (lot's own 1R) | -0.059R, t -1.9 | -0.098R, t -2.8 | +0.033R, t +0.5 |
| terciles inside each time-of-day bucket | -0.049R, t -1.6 | -0.088R, t -2.5 | +0.043R, t +0.8 |
| 0.25 x ATR14 as 1R | -0.048R, t -1.5 | -0.063R, t -1.9 | -0.013R, t -0.2 |

- Per-session rank correlation of pk_rr with R after costs: mean -0.053 (day t -2.9); with the stop-out flag +0.26
  (t 17; mechanical, as in section 2).
- Sensitivity, raw high-low of the pre-entry window instead of Parkinson: -0.055 / -0.153 / -0.223R (same shape).
- Stop = 0.25 x ATR14 lots only: -0.081 / -0.148 / -0.141R (not monotone). Sides: long -0.12 / -0.13 / -0.19R,
  short -0.06 / -0.15 / -0.21R. Graveyard, separate: -0.089 / -0.112 / -0.203R.
- About 0.04R of the 0.11R pooled gap is cost (active third pays 0.067R, quiet third 0.029R: more stop exits).

## Rule changes inside the window (from research/ledger.jsonl effective dates)

2026-10-23 ST-A per-setup stop off in testing accounts; 2026-10-29 -2R per-setup latch (Primary only); 2026-10-30 CF
cost filter 0.15R (testing); 2026-11-04..11-12 UNI1 top-500 pool in Testing A; 2026-11-12 LR8 costs, LR1 flatten
time, LR3, caps / halts REPV; 2026-11-17 TSZ1 testing half-size lots; 2026-11-20 stop-price rounding away from
price; 2026-11-23 burst brake; 2026-11-30 ETF-STOP50 (one setup); **2026-12-02 ARENA-U2** (1R = 0.125% of equity
everywhere: sizing, not stop distance; -2R per-setup stop on closed R after costs in every account; -20R halt;
SHOCK-V; cost filter 0.15R; TOP30 priority; ARENA-MAP moved 26 setups); 2026-12-03 HALT-SCALE-1202. All R on one
LR8 basis. Setups also entered and left throughout (rotation, FOOTRACE-EXIT), so the before / after lot mix differs
(the active third is 37% of lots before and 21% after).

## Is a follow-up study worth registering?

**By the pre-registered flag (stop-out rate monotone AND |day t| >= 2 for top-minus-bottom on both sides of
2026-12-02): no follow-up suggested.** Stop-outs are monotone; the R gap is t -2.8 before and t +0.5 after.

What can be kept:
- The effect has the expected sign and is steady across sides, the Graveyard and the pre-12-02 sessions, so it is
  not noise so much as possibly absorbed by the ARENA rulebook (-2R per-setup stop, cost filter everywhere). The
  post-12-02 sample is only 17 sessions (6,669 lots): re-run this exact script unchanged once ARENA has about
  40 sessions (roughly early February 2027). No new configuration.
- The clock is the clear fact (section 1): the same ATR stop faces 1.6x more next-hour range at 09:50-10:29 than
  after 13:00. That is the B0 -> B0T step of the main study, and the piece of a "better range forecast" most likely
  to matter for trades. It is a description, not a proposal: any stop change stays behind the PROT-27 guard.
- Even the oracle bounds the prize at about 0.1-0.2R per trade between extreme fifths, with every bucket negative,
  so range forecasting can at best sort losses by size here; it does not by itself create positive buckets.

## Files

- `code/analyst_c.py` (stages `lots`, `bars`, `tables`; about 3 minutes in all).
- `results/c_00_*.csv` pool record; `c_01_rr60_distribution.csv`, `c_01b_rr_exit.csv`; `c_02_oracle_quintiles*.csv`
  (all, by period, by side, within time of day, stop = 0.25 ATR, ATR denominator); `c_03_pk_terciles*.csv` (same
  set + `c_03_prerange_terciles_sensitivity.csv`); `c_04_graveyard_*.csv`; `c_summary.json`.
- Scratch (not in git): `/home/user/kq01-scratch/c/` (lots.parquet, meas.parquet, lots_measured.parquet,
  bars_log.csv), `/home/user/kq01-scratch/journals_c/` (read-only copies of the 10 journal.db files, 255 MB).
  `/home/user/kq01-scratch/raw_c/` is empty (packs deleted after use). Nothing committed.
