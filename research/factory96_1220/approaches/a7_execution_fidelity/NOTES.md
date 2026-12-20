# a7_execution_fidelity: does the setup trade live the way it was backtested?

*Educational only - not financial advice. Research only: no config, rule or setup change, no orders, no commits.*
Sources: 2-year backtest rerun 12-18 (bt18), bt_lab1104, 2-year replay sample (rp2y), and the first 5 live sessions.
R is LR8 R after costs. Only TRAIN labels were used; LOCKED/ was never opened; the locked block was never read.

## The idea
Use up to 5 early live sessions, but only to check how the setup executes, never its P/L. Measure:
- how often it fires live compared with what the backtest expected (rate);
- slippage and cost compared with the backtest's cost model;
- whether the live trades are the same trades the backtest or replay takes.

The hypothesis: setups that execute like their backtest keep the backtest's edge, and setups that don't, fail.

## What the data allowed
- **Same trades, same days, live vs backtest: not possible.** The backtest data stops at 10-05 and live starts 10-06, so they share no sessions. Shadow is the only same-day comparison, and it runs inside the live runner: it matches 99.96% of live trades (median 100%). Its R gap to live (+0.05R/trade) only measures the conservative "fills B" model, not the backtest. Shadow also starts 11-17, after every setup in the 25+ session panels went live.
- **Borrow / shortability misses: not in the data.** Rejected orders never become closed lots.
- **What was usable:**
  - live rate ÷ backtest (or screen) trades/day;
  - live cost ÷ backtest cost;
  - slippage and spread in bps;
  - LR8 cost in R;
  - entry latency (always 0 minutes, so useless);
  - share of trades closed by the end-of-day flatten;
  - symbol spread and day-to-day rate stability.

Larger training panels were built from TRAIN lots only, with avg R over the first 10 / 15 / 20 sessions and over sessions 6..W. Grouped 6-fold CV (by family group) ran inside TRAIN.

## Results

**1. The core hypothesis did not hold.** I split the setups that have a backtest into high- and low-fidelity groups by rate (live rate within 1.5x, 2x or 3x of the backtest) and by cost (live cost minus backtest cost, below or above the median). The backtest did NOT rank later live results better in the high-fidelity group. Across windows it was often the reverse. Examples, shorts:
- rate within 2x, rank correlation with 20-session avg R: -0.34 (n=12) for high fidelity vs +0.55 (n=18) for low.
- at 25 sessions: +0.43 (n=7) vs +0.48 (n=15).

High-fidelity setups also did not have better average results. Fidelity as a "trust the backtest" switch does not work here.

**2. Backtest-based scores failed in grouped CV on these panels.** Backtest shorts-only, cost-corrected backtest, rate-gated and cost-gated backtests, and backtest with a replay fallback all came out at or below the leave-group-out noise floor. Within-side rank correlation with W25 avg R ran from -0.31 to +0.02. The noise floor itself is about -0.3, because leave-group-out means are anti-correlated with the held-out group.

**3. What did carry some signal: execution profile, shorts only.** This is a ridge regression on 5 non-P/L execution measures from the first 5 sessions:
- rate deviation from the backtest;
- median slippage;
- LR8 cost in R;
- flatten share;
- symbols per trade.

It is fit to 15-session avg R (48 TRAIN shorts with 15+ sessions). Higher flatten share and more distinct symbols per trade scored higher; higher cost in R scored lower.

Grouped-CV rank correlation, shorts:

| window | rank correlation | n |
|---|---|---|
| 15 sessions | +0.28 | 54 |
| 20 sessions | +0.48 | 34 |
| W25 | +0.46 | 24 (bootstrap 95% CI +0.03..+0.79) |
| W30 | +0.61 | 11 (CI 0.00..0.85) |

A 200-permutation null on the shorts gave p ≈ 0.005-0.01. But the 5 measures were picked after looking at the univariate table, so that p-value is too optimistic.

For longs, no input (backtest, replay sample, fidelity) held up across windows, so longs get the TRAIN long mean (-0.166R).

**4. Final model.** Shorts use the execution-profile ridge; a missing measure is set to the TRAIN mean. Longs use the TRAIN long mean. p_good comes from a 1-feature logistic on 15-session wo_best>0, shifted to the W30 TRAIN base rate of 11.8%. Labels: GOOD if p_good >= 0.5; else MIXED if p_good >= 0.2 or pred avg > -0.03R; else BAD.

Grouped CV on TRAIN:

| panel | accuracy | always-BAD | balanced acc. | GOOD recall | rank corr. vs window avg R | MAE | 3-class acc. |
|---|---|---|---|---|---|---|---|
| W25 (44) | 93.2% | 93.2% | 0.50 | 0/3 | +0.455 | 0.101R | 81.8% (always-BAD 84.1%) |
| W30 (17) | 88.2% | 88.2% | 0.50 | 0/2 | +0.626 | 0.099R | 88.2% (always-BAD 76.5%) |

Top 20% by score: 33% GOOD at W25 vs 6.8% base, and 25% at W30 vs 11.8% base. This is a ranking aid, not a pass/fail gate.

## Plain verdict on the 96% goal
- **Not met.** No variant ever made a correct GOOD call in CV. Its binary accuracy is exactly the "always BAD" baseline, so balanced accuracy is 0.50.
- The useful part is ranking. Measured in the first 5 sessions, a short's execution profile ranks its 20-30 session result with rank correlation about +0.45 to +0.6 in CV.
- The literal hypothesis, that matching the backtest means the backtest's edge holds, was not supported.
- On TEST, the model calls 28 BAD, 4 MIXED and 0 GOOD.

## Caveats
- The panels are tiny: W30 TRAIN has 17 setups with 2 GOOD, and W25 has 44 with 3 GOOD.
- The feature choice was data-informed, so the CV correlations are mildly optimistic.
- Flatten share depends on how exits happen. It is not P/L, but it sits next to it.
- Several young GEN setups with only 1 live session get extreme predictions; 2 are called GOOD. They are outside the training range and carry uses_live_sessions = 1.
- Rule changes inside the label windows: LR8 11-12, BRAKE-BURST 11-23, ARENA-U2 12-02, HALT-SCALE 12-03, account moves 12-15 and 12-17.

**Configurations tried: 19.**
- 12 CV model configs (C0-C11);
- 4 fidelity-split hypothesis tests;
- C12;
- the calibration and label rule;
- the missing-value imputation.

On top of those, about 30 univariate features were screened in 2 passes, plus a 200-permutation null (diagnostic only).

## Files
- predict.py (self-contained; `--cv` prints the CV table)
- predictions.csv
- work_fid.py, cv.py, perm.py (exploration)
- fid_ext.csv, cv_preds.csv (TRAIN-only derived tables)
