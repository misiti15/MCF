# STEADY_1201 ROUND 7 — "EVERYTHING STACK": pre-registration (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (1-minute SIP bars). No secrets written. Locked block 2024-11-01..2025-02-28 never
requested, filtered at load and asserted absent in every script.

Written and pushed **before CHECK (2025-10-01..2026-11-27) or T2 (2023-01-03..2024-09-13) rows are built**. Everything
below was decided on FIT (2024-10 + 2025-03..09) only.

## Question
Owner: "The setup(s) will come from using all indicators available and what we have built now." Can one model fed by
every indicator we can compute plus every MCF-built signal rank 300 liquid stocks well enough that a balanced daily
long/short book is green most days after costs?

## Rows, book, costs (round-4 machinery, imported unchanged)
- 300 round-4 stocks (`round4/out/universe.json`), every session, 5 decision times (10:00 10:30 11:30 13:00 14:30).
- Book: `round4/common.py book()` — K/2 longs (highest score) and K/2 shorts (lowest score) per day, split over the
  chosen decision times, one position per symbol per day, 0.05R predicted-cost gate, hold to ~15:55, stop = 0.5 or
  1.0 × prior ATR20. Entry mode **M** (market: next minute's open) for every registered config, so the primary cost is
  **LIVE-L** as specified; LR8 + quoted spread is reported as the secondary.
- Target for training: the decision-close → 15:55 return in ATR units, cross-sectionally demeaned (clipped ±3).

## Features (`build7.py`, `assemble7.py`; stock-level features stored as cross-sectional percentile ranks)
| Group | n | What |
|---|---|---|
| LIB | 374 | 64 indicators (`r7lib.py`: RSI 2/7/14, Stoch, StochRSI, MACD, PPO, ADX/DMI, Aroon, CCI, Williams %R, MFI, OBV, CMF, A/D, Keltner, Donchian 20/55, Bollinger %b / width, Ichimoku, SuperTrend, PSAR, KAMA, TRIX, Vortex, Ultimate Osc, Elder Ray, Choppiness, Hurst (variance ratio), entropy, z-scores, linear-regression slope / R², CMO, ROC, DPO, AO, Fisher, skew / kurtosis / autocorrelation, ATR ratios) on **1m, 5m, 15m, 60m and daily** bars; VWAP bands, opening ranges 5/15/30/60, pivots, prior-day / 2-day / 5-day levels, day high / low distance and age; the round-4 stock features |
| XA | 37 | stock-level cross-asset: 60-day betas to SPY QQQ IWM, sector ETF, VXX TLT GLD HYG UUP, beta × that ticker's move, residual move, sector / peer relative strength, sector rank, SECDIR lead, SECPERSIST day-1 lead |
| MCF | 58 | Hunch 21 inputs + pooled-logistic guess (refit every 20 sessions on the prior 120); turns_1130 frozen clock-I models (P(turn) in a stretch state, stretch sizes); MOVEHUNT K6 big-mover logit; MCF lab-setup signals (181 enabled lab setups: ACTIVE / GEN / Graveyard counts by side, last 30 min and today, net, agreement); C20sim / TOP30sim (C20 board rebuilt from simulated first-signal outcomes of the 60 prior sessions); Market Compass × beta |
| CTX | 79 | unranked market context (index / sector / VXX / UVXY / TLT / GLD / HYG / UUP state, breadth, Market Compass votes / W60 / C30 / GATE1 / checkpoint / LEARN1 extras, dispersion, SPY prior range) — interactions only |

**Reconstructed:** Market Compass (vectorised `compass_live.compute`; 93-100 % agreement with the live function on 30
sample marks, `out/compass_check.txt`; breadth over these 300 stocks, not universe200), Hunch inputs (`mcf.hunch.data`
itself) and a batch-refit version of its pooled logistic, turns_1130 frozen models, K6, all lab setups via the live
`heat_frame` + `extra_features` + module masks (window, min_adv, symbols, prefilter, context columns), C20 / TOP30 as a
simulation. **Not reconstructable historically:** live C20 / TOP30 ranks (built from live lots, which exist only from
2026-10), BDI Move-Hunt library outputs (after-the-fact catalogue, live dates only), Hunch's exact online-SGD state,
non-lab setup types (rule / heat; none enabled outside the Graveyard). The turns "big-move" forecast was never frozen as
a model; its inputs (speed, stretch, volume vs time-of-day) are in LIB / MCF and K6 is the frozen big-mover ranker.

**Lookahead self-check (FIT):** future bars replaced by a random walk for 6 (symbol, date, time) cells → 0 of 419 raw
features change (`selfcheck7.py`, `out/selfcheck_lookahead.txt`).

## FIT results that led here (walk-forward inside FIT: test months 2025-05..09, train = earlier FIT months)
- Single features: max |t| 3.47 of 469 (≈ the √(2 ln 469) = 3.5 a noise search reaches); 5 with |t| ≥ 3; the top ones are
  short-term reversal / candle pressure (1m/5m close location, Hunch pressure, 5m ROC/MFI/MACD hist, all negative IC).
  `out/ic_fit_features.csv`, `out/ic_fit_groups.csv`.
- Models: OOF IC 0.000-0.018 (best HGB_fs40_ctx 0.018, t 2.2); every passive-entry / 1.0 ATR book loses (−0.02 to
  −0.07R). Market entry with a 0.5 ATR stop has the best gross (+0.04-0.08R) but costs 0.044-0.046R.
  `out/wf_fit.csv`, `out/explore_fit.txt`.
- Configurations this round on FIT: **211** (50 walk-forward model/book cells, 160 book-variant cells, 1 sparse OOF);
  feature-selection evaluations **5,159** (469 single-feature scans + 2 × 469 per fold × 5 folds) and 65 in-fold
  selections. Cumulative before: about 3,068,981 → with this round's 211 + 5 scored: **about 3,069,197**
  (3,074,356 if feature-selection evaluations are counted as trials).

## Registered configurations (scored once on CHECK and T2; `fit7_configs.py`, `out/models.pkl`, `out/configs.json`)
All: entry M (LIVE-L primary), 0.05R cost gate, hold to ~15:55. Models refit on the whole of FIT with the same rules.

| Config | Model | K/day, times | Stop | FIT OOF (2025-05..09): R / t / gross / cost / green days |
|---|---|---|---|---|
| R7A_HGB_all_ctx | HGB on all 469 ranked features + 79 context | 10, all 5 times | 0.5 ATR | −0.0015 / −0.07 / +0.043 / 0.045 / 49 % |
| R7B_HGB_fs100_ctx_3t | HGB on top-100 by FIT IC \|t\| + context | 6, 10:00 11:30 14:30 | 0.5 ATR | +0.0063 / +0.27 / +0.050 / 0.044 / 48 % |
| R7C_HGB_LIB_3t | HGB on the 374 library features only | 6, 10:00 11:30 14:30 | 0.5 ATR | +0.0336 / +1.35 / +0.078 / 0.044 / 56 % |
| R7D_HGB_fs40_ctx_1030 | HGB on top-40 by FIT IC \|t\| + context | 10, 10:30 only | 1.0 ATR | +0.0039 / +0.32 / +0.039 / 0.035 / 55 % |
| R7E_SPARSE5_logit (sparse) | logistic (C 0.1) on 5 fold-stable features: Hunch `pressure`, 1m close-location, 5m body, 5m close-location, 5m 1-bar return | 10, all 5 times | 0.5 ATR | −0.061 / −3.30 / −0.016 / 0.045 / 39 % |

HGB = sklearn HistGradientBoosting, depth 3, learning rate 0.03, 200 trees, min leaf 2,000, L2 10, 30 % features per
split, 64 bins. Sparse rule (FIT coefficients on centred ranks): score = −0.081·pressure −0.043·clv1m −0.051·body5m
+0.064·clv5m −0.024·ret1_5m (+0.006): long the weakest-closing names, short the strongest (short-term reversal).
These FIT numbers are the best of 211 cells and are expected to shrink; R7E is registered because the owner asked for
the sparse form, not because it did well.

## Bars (each split separately; a pass needs both CHECK and T2)
- **Strict:** R > 0 with day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks; ≥ 75 % positive months;
  positive on SPY up, down and flat days (±0.3 % open→close); best-day share < 20 %; R above the 95th percentile of
  100 random balanced books (same days, times, K, gate, fill rule).
- **SOLID (information only):** R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks.
- Also reported: deflated Sharpe over the cumulative trial count, LR8 + spread R, long / short split, one-big-day check
  (avg R without the best day), per-criterion misses.
- Diagnostics (no pass / fail): CHECK / T2 IC of the frozen group models (LIB / XA / MCF and MCF sub-families) and of
  every single feature.

## Rule-change context
Bench simulation under today's cost rules over every window; no live ledger change (sizing, stops, filters, timing,
moves) applies to these rows. The LR8 rates went live 2026-11-12 (inside CHECK) and are applied uniformly.

## Files hashed (`PREREG.sha256`)
PREREG.md, fit7_configs.py, final7.py, common7.py, build7.py, assemble7.py, r7lib.py, setupsig.py, out/models.pkl,
out/features.json, out/k6_stats.json.
