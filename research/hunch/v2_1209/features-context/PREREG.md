# Hunch swarm - track FEATURES-CONTEXT (cross-sectional / market context) - PRE-REGISTRATION

Written 2026-12-10 BEFORE any DEV scoring by this track. Educational only - not financial advice. Research only:
nothing here drives orders. Source label for every number: "2-year cache replay" (pack bars3 + load1m 1-min SIP).

## Target / scoring
M1 exactly as the pack (next 3-min bar close > bar b close; ties = 0), scored only with pack/evaluate.py on DEV.
No other horizon in this track. HOLDOUT never read.

## Context features (all from bars closing at or before bar b's close; no look-ahead)
Set A (3-min bar level, from pack/bars3.parquet + features_hunch.parquet):
1. ew_r1, ew_r3: equal-weight universe mean log return of bar b / last 3 bars (bp), non-filled names only
2. disp1: cross-sectional std of ret1 (ATR units)
3. breadth3: share of names up over the last 3 bars; ew_fo: x-s mean of %-from-open
4. xs_rank1, xs_rank3, xs_rank_fo, xs_rank_vol: cross-sectional percentile ranks of ret1, ret3, fo, vol20
5. beta_spy, corr_spy: rolling 20-session (prior sessions only) beta / correlation of 3-min log returns vs SPY
6. resid1, resid3, resid_fo: own return minus beta_spy x SPY return (bar / 3 bars / since open), in ATR units
7. xs_z_resid1: cross-sectional z-score of resid1
8. peer = the ETF (from SPY QQQ IWM SMH SOXX XLE XLF XLK XLV XLI XLP XLU XLY XLC IBIT GLD SLV TLT EWZ XBI KRE GDX IGV)
   with the highest rolling 20-session prior correlation (excluding the symbol itself): peer_corr, peer_r1 (bp),
   peer_fo (%), peer_resid1 (own minus peer beta x peer return, ATR units), peer_r1_lag (bar b-1)
9. Lead-lag lags: spy_r1_lag (SPY bar b-1 bp), ew_r1_lag, exp1 = beta_spy x SPY r1 / own ATR (expected move)
10. Leveraged-ETF flow proxies: lev_imb1, lev_imb3 = (bull - bear dollar volume) / total over TQQQ, SOXL (bull) and
    SQQQ, SOXS (bear), last bar / last 3 bars; lev_dv_rel = that total vs its prior 20-bar mean
Set B (1-min lead-lag inside bar b, via pack/load1m.py): spy_m1, qqq_m1, peer_m1 (return of the last 1-min of bar b,
bp), own_m1 (own last minute, ATR units), m1_resid = own_m1 - beta_spy x spy_m1 (ATR units)
Set P (price level, tie awareness - control only, belongs to another track): tick_atr = $0.01 / ATR$, log price, and
symbol id as a categorical.

## Model (fixed in advance, not tuned on DEV)
sklearn HistGradientBoostingClassifier, learning_rate 0.05, max_iter 250, max_leaf_nodes 31, min_samples_leaf 1000,
l2_regularization 1.0, max_bins 255, no early stopping, random_state 0. Walk-forward: refit at the first DEV session and
every 20 sessions after, on all prior TRAIN+DEV sessions (expanding, capped at the last 250 sessions; locked block absent),
uniform random subsample of at most 1.5M rows (seed 0); frozen between refits. Predict p_up for each DEV row.

## Configurations (pre-registered; every one is scored and reported)
- C0: HGB on the 26 current Hunch inputs (model-only control)
- C1: C0 + Set A
- C2: C1 + Set B
- C3: C2 + Set P
- C4: pooled logistic regression (offline refit on the same schedule; z-scored, clipped +-5, L2 C=1) on C2 inputs
Selection on DEV: highest hit edge with day-t; tie-break by log-loss skill. If a config other than C0-C4 is added later
it is counted and labelled post hoc.

## Amendment 1 (2026-12-10 05:50 ET, before any DEV score existed)
Compute: the shared box is overloaded (load ~12 on 4 cores). Training subsample cap lowered 1.5M -> 1.0M rows;
OMP threads = 2. Nothing else changed. No DEV result had been computed when this was written.
