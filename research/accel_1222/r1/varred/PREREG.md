# PREREG — accel r1 / varred (control variates, CUPED-style) — 2026-12-22

Educational only — not financial advice. Written BEFORE any adjusted number was computed. Only data looked at so far:
the truth README/PREREG, column headers and the r / r_gross summary of trades.csv (mean -0.141, sd 0.885).

## Question
Can per-trade control variates (market luck that is not the setup's own skill) cut the variance of a setup's avg R
enough that fewer live sessions give the same precision, WITHOUT biasing the estimate of the setup's future raw R?

## Data
truth/trades.csv (Live, run 1, LR8 R after costs), split.json (by-setup fit/test; OOT cutoff 2026-12-02),
verdicts.csv (eventual verdict, used only in the by-setup test part). What-if rows (run 2, NO costs) are used only to
build a market factor (CV-E), never as a setup's own R. No Shadow rows. SPY 1-min bars from Alpaca (small, SPY only).

## Control variates (configurations; every one is reported)
- CV-A (PRIMARY): day x side factor = trade-weighted mean Live r of all OTHER-FAMILY same-side trades on the same date.
- CV-B: same, but same date x side x 30-min entry bucket (falls back to CV-A when the bucket has < 10 other-family trades).
- CV-C: SPY over the hold = side sign x (SPY close at exit minute / SPY close at entry minute - 1) x 100.
- CV-D: CV-A + CV-C together (two-variable regression).
- CV-E: CV-A built from other-family Live + What-if rows (what-if gross r; constant cost gap absorbed by centering).
- Not built (stated, not hidden): same-symbol random-entry R (needs per-symbol bars for thousands of names: disk ~2 GB
  free); SPY day-type labels (docs/live/spy_daytypes.json not on the code branch; CV-A is a richer day measure anyway).

## Estimator
r_adj = r - beta_side . (X - mu_side). beta (OLS, per side) and mu (trade-weighted mean of X, per side) are fit ONLY on
by-setup FIT setups' trades (for the out-of-time test: only fit setups' trades before 12-02). Applied unchanged to
held-out setups. Adjusted avg R = mean r_adj.

## Metrics (on by-setup TEST setups; secondary on all setups, labelled)
M1 effective-sample multiplier: per setup with >= 10 active days, day-clustered variance of avg R
   V = D/(D-1) * sum_d (S_d - m*n_d)^2 / N^2, raw vs adjusted; multiplier = V_raw / V_adj. Report the median per-setup
   ratio and the pooled ratio sum V_raw / sum V_adj, 95% bootstrap CI over setups (2,000 resamples, seed 1222).
M2 bias (same time): mean over test setups of (adj avg R - raw avg R), 95% bootstrap CI.
M3 forward check (what matters): predict a setup's LATER raw avg R from an EARLY estimate, raw vs adjusted:
   (a) within-setup time split, test setups with >= 10 active days: estimate from the first 5 active days (and first 8),
       target = raw avg R of all later days; report MSE, mean error (bias), Spearman, calibration slope.
   (b) out-of-time: setups with >= 5 active days before 12-02 and >= 5 on/after; beta/mu from fit setups before 12-02;
       estimate from pre-12-02 days -> target raw avg R from 12-02 on. (12-02 is also the ARENA rule change.)
M4 early BAD call on test setups with an eventual verdict (BAD vs not-BAD): at k = 5 and 8 active days,
   rule R1 "est <= 0 and est w/o best day <= 0" and rule R2 "day-clustered t <= -1.5", raw vs adjusted.

## Firm bar (decided now)
FIRM only if, for the same config: M1 pooled multiplier lower 95% bound >= 1.10 on test setups, AND M2 |bias| < 0.02R
or its CI includes 0, AND M3a MSE (k=5) adjusted <= raw (no worse) with bias not larger. Otherwise NOT FIRM, reported as is.
Primary config = CV-A. Configs CV-B..E are secondary; with 5 configs tried a pass in a secondary config alone is
labelled "secondary, multiple-comparison risk".
