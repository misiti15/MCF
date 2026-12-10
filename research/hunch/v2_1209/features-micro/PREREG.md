# Hunch swarm - track MICROSTRUCTURE / BAR FEATURES - pre-registration

Written 2026-12-10 BEFORE any DEV scoring. Educational only - not financial advice. Source: 2-year cache replay
(pack bars3 + 1-min via load1m; HOLDOUT never read).

Target: unchanged M1 (next 3-min bar close > this close, ties = 0). Scorer: pack/evaluate.py --split DEV.

## Feature groups (all at bar b's close, bars <= b only; prior days allowed)
- AC  (autocorrelation): 3-min log returns lag 0..3 in bp and in units of sigma (EWMA intraday 3-min return sd,
  span 60 bars, continuous across days, overnight excluded); return over last 10 bars / since open in sigma units;
  cross-sectional mean return of the 200-name panel at bar b and b-1; own residual (r1 - panel mean).
- SHAPE: close location value (CLV) of bar b and b-1, body/range, upper wick, lower wick, range/sigma, close vs the
  bar's own VWAP (pv/v) in bp and in sigma units, close at bar high / at bar low flags.
- VOL: log volume surprise vs same bar b over prior 10 sessions, vs EWMA of last 20 bars, log dollar volume,
  signed-volume flow over last 5 bars (sign(c-o)*v / sum v), CLV-weighted volume flow over last 5 bars.
- VWAP: (close - session VWAP) in sigma units.
- TICK: tick size in bp (1 cent / close), tick / sigma, trailing tie rate of the symbol (prior 10 sessions),
  cents-digit features (distance to the nearest 0.05 / 0.10 / 1.00 level in ticks, on-round flag).
- SEAS: bar index b (minute of day), day-of-week.
- RV: sigma (bp), session range so far / sigma, last-10-bar realized vol / sigma.
- M1MIN (1-min inside the bar): last 1-min return in sigma units, last 1-min CLV, last-minute volume share,
  minutes with trades in the bar.
- H26: the 26 current Hunch inputs (features_hunch.parquet).

## Models
- LR: pooled batch logistic (numpy/sklearn), standardized + clipped features, tod dummies.
- GBT: gradient-boosted trees (sklearn HistGradientBoostingClassifier for research), walk-forward refit every 40
  sessions on the trailing window (<= 240 sessions, TRAIN + earlier DEV only), row subsample.

## DEV configurations (each counts; all reported)
1. LR  micro (AC+SHAPE+VOL+VWAP+TICK+SEAS+RV)
2. GBT H26 only (same GBT engine; isolates engine vs features)
3. GBT micro (no 1-min)
4. GBT micro + H26
5. GBT micro + M1MIN
6. GBT micro + M1MIN + H26
7-9. Up to 3 hyperparameter variants of the best of 3-6 (window 120 vs 240 sessions; leaves 31 vs 63; learning rate)
   selected on DEV-a (2025-09-01..2026-03-31) only; DEV-b (2026-04-01..2026-11-10) reported as confirmation.
10. Optional: best config with a trailing (online) per-symbol calibration / tie-aware abstain rule.

Feature-group ablations are run on TRAIN only (inner split: first ~120 TRAIN sessions fit, last ~38 validate) and
counted separately as "TRAIN screens".

Selection rule: pick the config with the best DEV-a hit edge and log-loss skill > 0; report full DEV, DEV-a, DEV-b,
coverage curve (100/50/20/10%) with subset base rates, day-t. The holdout is not touched by this track.
