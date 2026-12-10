# Move Hunt LATE-DAY family (14:00-15:55) - pre-registration

*Educational only - not financial advice.* Written 2026-12-10 BEFORE any rule below was scored (no R, precision or
capture number for any LD rule had been computed when this file was written; only the data table was being built).
Research-only: no setup, config, account or ledger change. Owner request 12-09: "catching the day's biggest moves".

## Data and engine (labelled per docs/GLOSSARY.md)
- **Source: 2-year screen data** = E2 lab frames (5-min bars to 15:00) + the CWT test_b `headtail.parquet` 5-min bars
  15:05..15:55 (the same tail source EODREV1 / swing1118-L15 used). The pack's frames stop at 15:00, so this extends
  decisions to 15:30 and exits / move labels to 15:55. Locked block 2024-11-01..2025-02-28 never read.
- Table builder: `build_late.py` (decision bars 14:00..15:30 for every pack-`liquid` symbol-day).
- **Exits.** Primary exit for a big-move hunter is **EOD-s1**: stop 1R (R = 0.25 x daily ATR) checked on later 5-min
  lows/highs, else the 15:55 bar close; **EOD-s2** = stop 2R. No target (the point is to stay in the big move).
  This is the EODREV1 tail-engine pattern (research/bdi/1118/eodrev_bt.py) with the harness's production cost function
  (`mcf.research.gates` constants: 1c + 1 bp per side, entry side x `tod_cost_mult`, +2c on stop fills). It is not a new
  simulator family: the lab geometries (t1s1 etc.) are the frame-precomputed ones through `gates.prod_r`, and the finalist
  of each setup is also run through the pack harness `score_rule.py` (window 14:00-15:00, t1s1) as the official
  2-year-screen cross-check.
- One entry per symbol-day (first qualifying bar). Shorts only `shortable_etb` (optimistic, not point-in-time).
- Universe for all setups: pack `tradable` (liquid adv20 >= $95M, price >= $5, ATR >= 1% of price; outside the earnings
  +-4-day window; not leveraged / inverse / vol funds), unless stated.

## Splits
FIT = sessions < 2025-09-01 (2024-10 + 2025-03..08); VALIDATE = 2025-09-01..2026-10-31; LIVE_OOS = 2026-11-02..12-03.
Each setup's finalist is chosen on FIT avg R (EOD exit) among configs with FIT n >= 100; VALIDATE / LIVE_OOS are read once
for that finalist. All configs are also listed with VALIDATE for transparency (never used to choose).
T1-equivalent splits for the top-10 standard: T1 fit = dates < 2025-10-01, T1 check = 2025-10-01..2026-11-04.

## Setups (mechanism, rule, grid)

### LD1 LATE-LOSER-TURN-LONG
Mechanism: an intraday loser whose selling stopped a while ago (stock-level low of day set >= G minutes earlier and a
higher-low lift) has a crowd of same-day shorts and trapped dip-buyers; into the close the shorts cover (day-trade
flattening, short-covering into the close; EODREV1 found the end-of-day loser reversal real but small at 15:30 with no
turn condition) and liquidity providers lean the other way. Stock-level precursors only (LOD age, lift off LOD, 30-min
turn) - not the index turn that failed in PMTURN-LAGGARD-LONG. Knowable at decision: all inputs are past bars.
Rule: long; decision 14:00..15:30; fo_atr <= -A; lod_age >= G min; dlod >= L ATR; ret30_atr > 0; tradable.
Grid: A {1.0, 1.5} x G {30, 60} x L {0.25, 0.5} x exit {EOD-s1, EOD-s2} = **16 configs**.

### LD2 POWER-HOUR-CONTINUATION (long and short)
Mechanism: intraday momentum - the day's move continues into the close because of hedging flows that trade WITH the day's
move late (option-dealer gamma hedging, leveraged-ETF rebalancing, MOC imbalances from institutions finishing orders;
Gao-Han-Li-Zhou 2018, Baltussen-Da-Lammers-Martens 2021). Stock-level: the name must be at its day extreme, on the right
side of VWAP and leading its own sector (rel_sec), so it is the name, not the index, that is trending.
Rule (long; short mirrored): fo_atr >= A; dhod <= 0.15 ATR; vwd_atr >= V; rel_sec >= 1.0% (short: <= -1.0%).
Grid: side {long, short} x A {1.0, 1.5} x V {0, 0.5} x window {14:00-14:55, 15:00-15:30}, exit EOD-s1 = 16 configs;
plus EOD-s2 on the FIT-best long and short = **18 configs**.

### LD3 LATE-SQUEEZE-LONG (crowded-short reclaim)
Mechanism (leads L15 / L20: short lots in names well down late were better closed - shorts cover late): in a name that is a
crowded short today (gap-down day or a heavy 5-day loser), a late reclaim of VWAP puts the day's average short underwater;
covering into the close (overnight risk avoidance) fuels a squeeze.
Rule: long; decision 14:00..15:30; crowd proxy C; vwd_atr >= V; ret30_atr >= M; fo < 0 not required; tradable.
Grid: C {gap <= -2%, ret_5d <= -8%} x V {0, -0.25} x M {0.25, 0.5} x exit {EOD-s1, EOD-s2} = **16 configs**.

### LD4 MOC-IMBALANCE-PROXY (long and short)
Mechanism: MOC imbalances (published 15:50) are usually in the direction of the day's institutional flow; a name closing
in on its day extreme after a big day move at 15:20-15:30 should keep leaning that way into the 15:55-16:00 auction.
Rule: long: fo_atr >= A and dhod <= 0.10 ATR; short mirrored (dlod <= 0.10, fo_atr <= -A).
Grid: side 2 x A {1.5, 2.0} x window {15:20-15:30, 15:00-15:30} x exit {EOD-s1, EOD-s2} = **16 configs**.

**Total configurations pre-registered: 66** (+ 4 harness cross-checks of finalists, not fitted).

## Measures (every config)
n, sessions, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t (t of per-session mean R),
per split; RANDOM baseline = the same symbol-days, a uniformly random decision bar in the same window, same side and exit.
Move Hunt measures (FIT, then VALIDATE): **precision** = share of fired symbol-days whose right-side move from the fire bar
(h90, capped 15:55) is a late top-25 move (rank among that session's liquid names by best late move, decisions 14:00-15:30)
vs the base rate (25 / names); and **day-top precision** = share whose move >= the session's 25th-largest h90 move of the
whole day (pack big_moves, h90 decisions 09:50-14:35). **Capture** = share of the session's late top-25 moves (right
side) the rule is in (fired that symbol-day, same side, and the fire bar's own forward move >= 50% of the best late move).
Live capture lift: LIVE_OOS frames matched to the Live Move Hunt catalogue (moves.csv top-25, 10-29..12-03 covered by bars);
12-04..12-09 have no bars, so the 12-09 cluster is checked only on the catalogue's decision-time features.

## Pass bars (binding)
- **Research pass (per setup finalist):** VALIDATE avg R > 0 AND avg R w/o best day > 0 AND best-day share < 50% AND day t
  >= 2.0 AND beats RANDOM by >= +0.03R on VALIDATE; FIT avg R > 0. (Try-count bar sqrt(2 ln 66) = 2.89 is reported
  next to it; a pass below 2.89 is labelled "below try-count bar".)
- **Move Hunt pass:** FIT and VALIDATE precision >= 2x base rate.
- **Admission class** (research/ultimate_1119/top10/PLAN.md): Tier A needs T1 combined avg R >= -0.0383, T1 check >= -0.0464,
  w/o best day >= -0.0674 / -0.0781, total R / session >= -0.4862 / -0.5218 and T2 >= -0.1048 with >= 20 trades. T2
  (data/cache_fresh, 2023-24) is NOT in this container -> Tier A is "not scorable", best possible = DEBATABLE (Tier B).
  REALLY BAD = T1 combined avg R <= -0.05 with day t <= -2.0, or avg R < -0.03 on T1 fit and T1 check (no T2).

## ADDENDUM 1 (written after LD1-LD4 were scored, BEFORE LD5 was scored): LD5 FOMC-AFTERNOON (exploratory)
Why: the Live 12-09 late cluster is the FOMC day (statement 14:00, press conference 14:30): 9 of the 18 late long movers
were gold / gold-miner names decided 14:25, plus rate-sensitive DHI / AEP / CNP / SBAC. A descriptive check (catalogue
labels only, no R): on the 14 FOMC sessions in the open 2-year data, ~19 long and ~27 short late moves per session beat the
session's 25th whole-day h90 move, vs ~2.4-2.7 on other sessions. So WHO moves late is knowable from the calendar.
Mechanism: scheduled macro news at 14:00 / 14:30 reprices rate- and dollar-sensitive names; the first 30 min of reaction
(14:00-14:30) carries the information, and the press conference either extends it (drift) or reverses it.
Rule: FOMC sessions only (2025-03-19, 05-07, 06-18, 07-30, 09-17, 10-29, 12-10, 2026-01-28, 03-18, 04-29, 06-17, 07-29,
09-16, 10-28); decision = 14:30 bar close; tradable; |ret30_atr| >= 0.5 (the 14:00->14:30 move);
LD5a CONTINUATION (side = sign of the move), LD5b FADE (opposite side); exit EOD-s1. **2 configs** (cumulative 68 + 2 = 70).
Only 14 sessions (4 FIT / 10 VALIDATE): below the 15-active-day minimum, so NO verdict is possible; reported as a lead only.
