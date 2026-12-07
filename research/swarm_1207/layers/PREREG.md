# SWARM_1207 lane "layers" - multi-condition stacks: pre-registration

Educational only - not financial advice. Research only: no orders, no config / ledger / assignment changes, no live
filter (STOP2: anything found here is a report, never applied). Written and pushed BEFORE any stack is scored.
Standard: research/swarm_1207/harness/STANDARD.md (mine / fit on T3, confirm on T2, check on X = 2024-26 minus the
locked block). Data source label: "2-year backtest"-type history panels (harness) and the lane-F bench signal replay;
LIVE paper trades only as lane F's extra column, never mixed into a window number.

## Question (owner)
"If all of these pieces fall into place, then X is very likely." Does the hit rate RISE as more single conditions
line up, does it stay calibrated out of sample, and what does it cost in events (fewer, rarer setups)?

## Inputs (single conditions from the lanes; thresholds frozen from the lanes, all point-in-time)
Stock-level (s) / market-level (m). 10:00 decision unless stated.
- BIGOPEN (s): |r_open_atr| >= 1 (lane A F03 / F22 SIZE pass)
- RVOL15 (s): rvol_t >= 1.5 (lane A F22 rvol layer)
- GAPBIG (s): |gap_atr| >= 0.84 (lane F gap_a D10)
- RNGWIDE (s): rng_atr >= 1.5 (lane F rng_atr D10)
- SPYRNG_HI (m): SPY 09:30-10:00 range >= 0.386 ATR (lane D D23)
- DISPHI (m): 10:00 cross-sectional sd of r_open_atr (non-ETF default-universe stocks, lane D definition) >= 0.395 (D23)
- quiet side: SPYRNG_LO (m) <= 0.268; DISPLO (m) <= 0.252; RNGQUIET (s) rng_atr < 0.47; RVOLLO (s) rvol_t < 0.63
- 11:00 decision: SHOCKHR (s) |r60_atr| >= 1 (lane A F02); EXT (s) |r_pc_atr| >= 2 (lane A F20); RVOL15 (s) at 11:00;
  SPYRNG_HI10 (m) and DISPHI10 (m) = the 10:00 readings (known at 11:00).
- Direction votes (10:00, the strongest T3 directional readings of lanes A / D, all T3 near-misses or noise on their own):
  short votes S1 gap down >= 1% and below the open (A F08); S2 gap up >= 1% fully filled (A F08); S3 SPY down >= 0.3 ATR
  from open and stock up >= 0.5 ATR (D20, fade); S4 SPY up >= 0.3 ATR and stock down >= 0.5 ATR (D20, continuation);
  S5 stock up >= 1 ATR from the open (A F03, fade). Long vote L1 gap up >= 1% and above the open (A F08).

## Families and configs (N counted; deflated bar = sqrt(2 ln N))
- L1 SIZE at 10:00, outcomes (a) touch either +-0.5 ATR by 15:55, (b) touch either +-1 ATR, (c) rest-of-day range
  (mfe - mae, ATR) above the T3 10:00 median:
  - busy set {BIGOPEN, RVOL15, GAPBIG, RNGWIDE, SPYRNG_HI, DISPHI}: 6 singles + 15 pairs + 20 triples = 41 x 3 = 123
  - quiet set {SPYRNG_LO, DISPLO, RNGQUIET, RVOLLO}, outcomes mirrored (stays inside): 4 + 6 + 4 = 14 x 3 = 42
  - scorecards: busy count 0 / 1 / 2 / 3 / 4+ (5 x 3 = 15); quiet count 0 / 1 / 2 / 3+ (4 x 3 = 12)
  - logistic SIZE score (fit on T3 only; features below): top decile / bottom decile x 3 outcomes = 6
- L1b SIZE at 11:00, outcome (a): 5 singles + 10 pairs + 10 triples = 25; count 0 / 1 / 2 / 3+ = 4
- L2 DIRECTION at 10:00, outcomes dir at rod and 60 (side = the vote's side): 6 singles x 2 = 12; short-vote pairs
  10 x 2 = 20; net vote score buckets (<= -2, -1, 0, +1) x 2 = 8 (side: short for negative, long for +1, 0 scored
  long); logistic and gradient-boosting direction scores (fit on T3 only): top decile long / bottom decile short x 2
  horizons x 2 models = 8 -> 48
- L4 cross-lane: lane-F MCF signals (k >= 30 min, so the 10:00 market reading is known) x market context, outcomes
  hit1R and win (lane-F definitions, setup-matched base): 4 market singles + 10 cell x market pairs (hi market with
  rng_atr D10 / rvol D10 / mom30_a D1; lo market with rng_atr D1 / rvol D1) + 5 count buckets (0 / 1 / 2 / 3 / 4+ of
  the 3 positive F cells + 2 hi market cells) = 19 x 2 = 38
- **N = 123 + 42 + 15 + 12 + 6 + 25 + 4 + 48 + 38 = 313 -> deflated bar 3.39.** Any later addition is counted and N raised.

## Scoring choices (fixed now)
- Universe = harness default_universe (non-ETF for SIZE stacks with market conditions, as lane D 'stk').
- z: stacks of stock-level conditions only -> harness day-matched z_dm (vs same date + slot). Stacks containing a
  market-level condition -> z_slot = day-clustered t of (hit - window slot base) (lane D 'stk' mode; day-matching is
  degenerate when the whole day shares the condition). Both are reported where defined.
- Layer value: every pair / triple also reports hit(stack) - max hit(its components) per window ("does stacking add").
- Logistic features (10:00, point-in-time): |r_open_atr|, |gap_atr|, rng_atr, log rvol_t, |r30_atr|, |vwap_atr|, pos,
  pd_range_atr, |pd_ret_atr|, atr_pct, spy_rng_atr, disp, |spy_r_open_atr|, br_open distance from 0.5 (size);
  signed versions for direction (r_open_atr, gap_atr, vwap_atr, r30_atr, pos, pd_ret_atr, r5_pct, r20_pct, streak,
  spy_r_open_atr, br_open, rs vs SPY, orh_atr, orl_atr, log rvol_t, rng_atr). Winsorised at T3 1/99 pct, standardised
  on T3. Deciles cut on T3 scores.
- Payoff shown for every pattern (harness stock_r, LR8, 1 ATR stop) for direction; SIZE stacks: mean |rest-of-day move|
  vs base and a rough same-day 0.50-delta straddle from the chooser cube (lane A diag_straddle method; optimistic,
  no IV repricing). Green-day % never used for selection.
- Verdict = harness classify() with N = 313 (+ mechanism). Headline hit = X.
