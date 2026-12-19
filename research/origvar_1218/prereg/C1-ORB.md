# C1-ORB pre-registration (F1218 swarm) - written 2026-12-18 BEFORE any scoring
Educational only - not financial advice.

Cluster: opening-range breakout on stocks in play (20-min ORB at/after 09:50), gap-and-go.
Sources re-read: docs/RESEARCH.md #1/#2/#7 (Zarattini ORB stocks-in-play SSRN 4729284: relative volume is the edge;
QQQ ORB 4416622: edge dies with 2c/4c slippage), research/SETUP_SCREEN.md (orb20_a the only pass, +0.021R thin;
5-min ORB -0.33R, pre-09:50 entries -0.59R; gap_and_go after 09:50 +0.22R on 27 trades), research/oct7/autopsy
(orb20_a lost on news names; OR-width filters failed train/valid - NOT reused), beginner_setups BEG-ORB / BEG-GNG.
Parents: none promising (orb20_a live -0.143 / w/o best -0.237; BEG-ORB -0.080; BEG-GNG -0.073) -> every variant
below is a FRESH angle with parent = null, admissible ONLY on TIER A. No clone of orb20_a-WB3 or the 5-min ORB.

## Engine / data
2-year backtest (top-10 benchmark engine, LR8 + 1.2 bp borrow, testing book) via the shared driver run_bench.py,
unchanged. T1 = 2024-10 + 2025-03..2026-10 (FIT = 2024-10 + 2025-03..09, CHECK = 2025-10..2026-10); T2 = 2023-01-03..
2024-09-13 (472 names). Locked block 2024-11-01..2025-02-28 never read.

## Common definitions (all point-in-time, from the 5-minute lab frame)
- OR20 = the 09:30-09:49 range, read at the 09:50 bar-close row (tod 950): ORH = close + dist_hod_atr*atr_d,
  ORL = close - dist_lod_atr*atr_d, W = ORH - ORL. Session must have a tod-950 row.
- In play = volumeSurge at the 09:50 row >= S (opening 4 bars' volume vs the prior session's late volume; per-symbol,
  so it works in T2 too). S grid {5, 7.5} (~top 6% / ~top 2% of liquid names on 2025-07; 7.5 ~ the paper's top-20).
- Intake: price >= $10, daily ATR >= $0.50, ADV20 >= $20M (MIN_ADV), |gap| < 25%.
- OR candle direction: long only when fromOpen(09:50) > 0; short only when < 0 (paper: direction from the opening candle).
- One trade per symbol-session (first hit). Entries >= 09:55 bar close, flat by 15:55 (engine). Shorts ETB (book).
- Geometries: "orb" = stop entry -/+ 0.5W, target entry +/- 0.75W (orb20_a's screen geometry), time stop 120 min;
  "t1s1" = 1R/1R with R = 0.25 daily ATR, time stop 60 min.

## Variants and grid (18 configs)
- C1A ORB20-inplay-long: first 5-min close > ORH, bar close 09:55-11:30. Grid S{5,7.5} x geom{orb,t1s1} = 4.
  Mechanism: in-play name (abnormal opening volume) keeps going the way its opening range resolved.
- C1B ORB20-inplay-spyup-long: C1A + SPY above its 09:50 level at the signal bar (spy_fo > spy_fo at tod 950;
  the 09:50 anchor rule). Grid S{5,7.5} x geom{orb,t1s1} = 4. Mechanism: up-day coverage - in-play breakout with tape tailwind.
- C1C GNG20-vwap-long: gap >= G%, fromOpen(09:50) > 0, first close > ORH while above VWAP, bar close 09:55-11:00,
  GEOM hold (0.5 ATR catastrophic stop), time stop H. Grid G{3,5} x H{45,90} = 4. No surge filter (gap = in play).
  Mechanism: gap-and-go continuation of a news-driven gap that holds the open and VWAP after the first 20 minutes.
- C1D ORB20-inplay-short: mirror of C1A (first close < ORL, candle down). Grid S{5,7.5} x geom{orb,t1s1} = 4.
  Mechanism: same as C1A, down side.
- C1E ORB20-retest-long: C1A breakout happened earlier today; first later bar with low <= ORH + 0.1W and close > ORH
  (buyers defend the broken level), bar close 10:00-13:00, geom t1s1 hold 60. Grid S{5,7.5} = 2.
  Mechanism: breakout retest - in-play name's broken OR high turns into support.
Total configs tried = 18 (<= 24). Random controls (not configs): for EVERY config, a twin that fires on the SAME
symbol-sessions at a deterministic pseudo-random bar inside the same window, same side/geometry/hold.

## Selection and pass bar (fixed)
- Per variant the finalist config = best T1 FIT avg R (testing book) among its configs with >= 20 fit trades. CHECK and
  T2 are NOT used for selection.
- Verdict = run_bench PLAN.md tiers unchanged (TIER A / REALLY BAD / debatable-no-parent). No parent -> only TIER A admits.
- Extra bar for admission: finalist T1 combined avg R > its random control's T1 combined avg R (and reported diff).
- Report every config (18) and every random control, pass or fail, with avg R, w/o best day, best-day share, day t,
  SPY up/flat/down.

## Deviation note 1 (2026-12-19 ~01:45 ET, after the T1 walk, BEFORE T2 and before any RND2 scoring)
The pre-registered random control (random bar anywhere in the window on the SAME symbol-sessions) has LOOK-AHEAD: it
only picks sessions where a breakout happens later, and may enter before it (T1 preview: every RND twin +0.03..+0.13R,
day t 2-4.5 - not a usable baseline). It is kept and reported, but flagged as biased. Added corrected control RND2:
same symbol-sessions, a deterministic pseudo-random bar AT OR AFTER the real signal bar inside the same window (only
information known at that time), same side/geometry/hold. The admission "beats random" bar uses RND2. No change to the
18 configs, the selection rule or the PLAN.md tiers.
- RND2 run on the 5 pre-registered finalists only (fit-selected before RND2 scoring): C1A-S5-orb, C1B-S7p5-orb, C1C-G3-H45, C1D-S7p5-t1s1, C1E-S5-t1s1 (compute limits).
