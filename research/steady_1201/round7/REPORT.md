# STEADY_1201 ROUND 7 — "EVERYTHING STACK" (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (1-minute SIP bars). No secrets written. Locked block 2024-11-01..2025-02-28 never
requested, filtered at load, asserted absent in every script.

- **Pre-registration:** `PREREG.md` + `PREREG.sha256` (PREREG, configs, final / common / build / assemble / library /
  setup-signal code, `out/models.pkl`, `out/features.json`, `out/k6_stats.json`), pushed as commit **69b0c645c7**
  before any CHECK or T2 row was built. Hashes re-verified at the start of the single scoring run (`out/score_log.txt`).
- **Verdict: strict 0 / 5, SOLID 0 / 5. Every configuration loses after costs on both CHECK and T2** (−0.025 to −0.058R
  per trade, t −2.2 to −6.5). Deflated Sharpe 0.00 for all.
- **What the "everything" model learned:** nothing that carries out of sample. The frozen all-feature model has CHECK
  IC −0.008 and T2 IC −0.004. The one family with real, stable information is **short-term reversal** (the last 1-5
  minute candle: close location, body, 1-bar return, Hunch "pressure", RSI2): IC −0.010 to −0.016 with t −2.8 to −6.2
  on FIT, CHECK and T2 alike. It is far too small to pay the ~0.045R round trip.
- **Configurations:** 211 on FIT (50 walk-forward model/book cells, 160 book-variant cells, 1 sparse OOF) + 5 scored.
  Feature-selection evaluations: 5,159 (plus 65 in-fold selections). Cumulative: about 3,068,981 → **about 3,069,197**
  (3,074,356 if feature-selection evaluations are counted as trials).
- **Rule-change context:** bench simulation under today's cost rules over every window (LIVE-L primary; LR8 2026 fee
  rates + spread secondary, rates live since 2026-11-12, inside CHECK, applied uniformly). No live ledger change
  (sizing, stops, filters, timing fixes, moves) touches these rows.

## Design
- **Rows:** the round-4 rows (300 liquid stocks; 5 decision times 10:00 10:30 11:30 13:00 14:30; labels and book from
  `round4/build.py` / `round4/common.py`, imported unchanged). FIT 159 sessions (200,050 rows), CHECK 289 (408,630),
  T2 424 (519,045).
- **Features: 469 stock-level (cross-sectional percentile ranks, uint8) + 79 market context (unranked).** Raw bars were
  never stored; the whole store is about 0.5 GB.
  - **LIB (374):** 64 indicators (`r7lib.py`) on 1m, 5m, 15m, 60m and daily bars, plus session / level features and
    the round-4 stock features. The indicators include RSI 2/7/14, Stoch, StochRSI, MACD/PPO, ADX/DMI, Aroon, CCI,
    Williams %R, MFI, OBV, CMF, A/D, Keltner, Donchian 20/55, Bollinger %b/width, Ichimoku, SuperTrend, PSAR, KAMA,
    TRIX, Vortex, Ultimate Osc, Elder Ray, Choppiness, Hurst, entropy, z-scores, regression slope/R², CMO, ROC, DPO,
    AO, Fisher, skew/kurtosis/autocorrelation. The session features cover VWAP bands, opening ranges 5/15/30/60,
    pivots and prior-day / 2-day / 5-day levels.
  - **XA (37):** 60-day betas to SPY, QQQ, IWM, the sector ETF, VXX, TLT, GLD, HYG and UUP; beta × that ticker's move;
    the residual move; sector / peer relative strength; sector rank; SECDIR lead; SECPERSIST day-1 lead.
  - **MCF (58):** see the reconstruction table below.
  - **CTX (79):** index / sector / VXX / UVXY / TLT / GLD / HYG / UUP state, breadth, all Market Compass outputs,
    dispersion and SPY prior range.
- **Models:** sklearn HistGradientBoosting (depth 3, learning rate 0.03, 200 trees, min leaf 2,000, L2 10, 30 %
  features per split), plus ridge, sign-sum, logistic and small-tree sparse models.
  - Feature selection ran **inside each walk-forward fold's training rows only**.
  - FIT walk-forward: test months 2025-05..09; train = every earlier FIT month.
- **Book:** balanced (K/2 long, K/2 short), market entry, LIVE-L cost, 0.05R cost gate, hold to ~15:55, stop 0.5 or
  1.0 × ATR20. Random control = 100 random balanced books with the same days, times, K, gate and fill rule.

### MCF-built signals
| Signal | Reconstructed? | How / why not |
|---|---|---|
| Market Compass (side, votes, W60, C30, GATE1, 30-min checkpoint, LEARN1 breadth extras) | **yes** | Vectorised copy of `compass_live.compute`. It matched the live function on 93-100 % of 30 sample marks (`out/compass_check.txt`); the differences come from the breadth universe (300 stocks here, universe200 live). Market-level, so it enters as context and as compass × beta. |
| Hunch | **yes (approximate)** | The 21 frozen inputs come from `mcf.hunch.data` itself. The guess is a pooled logistic for the next 3-minute bar, refit every 20 sessions on the prior 120 (a batch refit, not Hunch's online SGD). |
| turns_1130 | **yes** | Frozen clock-I logistic models (`model_I_DOWN/UP.pkl`) applied in a ≥1-ATR stretch state, plus stretch sizes. The "big-move" forecast was never frozen as a model; its inputs are in LIB/MCF, and MOVEHUNT K6 (the frozen big-mover logit) is included. |
| BDI outputs | **partly** | SECDIR / SECPERSIST sector leads and K6 are included. The Move-Hunt library is an after-the-fact catalogue that exists only for live dates, so it cannot be a point-in-time feature. |
| MCF setup signals | **yes** | All 181 enabled `type: lab` setups (125 ACTIVE, 24 GEN, 32 Graveyard-only) run through the live `heat_frame` + `extra_features` + module masks, with YAML window, min_adv, symbols, prefilter and context columns. Features: per-side counts (last 30 min / today), net and agreement. Non-lab setup types (one Graveyard heat setup) are not included. |
| C20 / TOP30 | **simulated only** | The live ranks are built from live lots, which exist only from 2026-10, so they cannot be rebuilt historically. C20sim / TOP30sim apply the same formula to each setup's simulated first-signal outcomes over the 60 prior sessions. |

### Self-checks
- **Lookahead:** for 6 (symbol, date, time) cells, every bar after the decision minute was replaced by a random walk
  and the whole per-stock pipeline re-run. **0 of 419 raw features changed** while labels did
  (`out/selfcheck_lookahead.txt`). This covers the library, Hunch inputs, turns, K6 and all 181 setup masks.
  - Ranks, betas, Hunch refits, C20sim and K6 standardisation use prior sessions / FIT only, by construction.
- **Overlap:** one position per symbol per day; t is day-clustered.
- **Survivorship:** the universe is today's liquid names, so T2 is survivor-biased (288 of 300 names have data). The
  bias would flatter results; they lose anyway.
- **Deflated Sharpe** over 3,069,197 trials: 0.00 everywhere (every daily Sharpe is negative).

## Results (scored once; full tables `out/tables.md`, trades `out/trades_*.csv.gz`)
| Config | Split | R/trade (LIVE-L) | t | Gross | Cost | LR8+spr | Green days | Green weeks | Pos months | Trades/day | Random mean / p95 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R7A HGB all 469 + context, 10/day | CHECK | −0.047 | −4.1 | −0.002 | 0.046 | −0.046 | 36 % | 28 % | 7 % | 9.1 | −0.044 / −0.030 |
| | T2 | −0.025 | −2.2 | +0.020 | 0.046 | −0.030 | 40 % | 39 % | 29 % | 7.3 | −0.043 / −0.027 |
| R7B HGB top-100 + context, 6/day at 3 times | CHECK | −0.058 | −4.4 | −0.013 | 0.045 | −0.056 | 39 % | 25 % | 14 % | 6.0 | −0.047 / −0.029 |
| | T2 | −0.030 | −2.4 | +0.015 | 0.045 | −0.035 | 42 % | 33 % | 38 % | 5.4 | −0.043 / −0.028 |
| R7C HGB library only, 6/day at 3 times | CHECK | −0.036 | −2.7 | +0.009 | 0.045 | −0.034 | 41 % | 36 % | 36 % | 6.0 | −0.047 / −0.029 |
| | T2 | −0.029 | −2.4 | +0.015 | 0.045 | −0.035 | 46 % | 43 % | 38 % | 5.4 | −0.043 / −0.028 |
| R7D HGB top-40 + context, 10 at 10:30, 1 ATR stop | CHECK | −0.045 | −6.0 | −0.009 | 0.036 | −0.034 | 36 % | 28 % | 0 % | 10.0 | −0.043 / −0.031 |
| | T2 | −0.037 | −6.5 | −0.001 | 0.037 | −0.032 | 37 % | 22 % | 10 % | 10.0 | −0.041 / −0.034 |
| **R7E sparse 5-feature logistic**, 10/day | CHECK | −0.026 | −2.2 | +0.020 | 0.046 | −0.025 | 43 % | 39 % | 14 % | 9.1 | −0.044 / −0.030 |
| | T2 | −0.047 | −4.1 | −0.001 | 0.046 | −0.052 | 40 % | 29 % | 19 % | 7.3 | −0.043 / −0.027 |

- **Long/short split:** 50/50 by construction.
- **Day types:**
  - All negative on every SPY up / down / flat bucket, with one exception: R7E CHECK is close to 0 on down days
    (−0.010).
  - "Avg R without best day" is within 0.003R of the average: no big-day dependence, because there is no positive
    total to depend on.
- **Beat the random p95:** only R7A on T2 (−0.025 vs −0.027) and R7E on CHECK (−0.026 vs −0.030).
- **Relative to random:** the models add −0.01 to +0.02R of gross over random books, whose gross is ≈ 0. The round
  trip costs 0.036-0.046R.

### Per-criterion misses (both splits; ✗ = missed)
Every configuration misses every strict criterion on both splits, except "beats random p95" (passed by R7A on T2 and R7E
on CHECK). Every configuration misses every SOLID criterion (R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks) on
both splits. The criterion closest to its bar: green days, 46 % (R7C T2) vs 55 % SOLID / 60 % strict. Full grid in
`out/tables.md`.

## Which family carries information (out-of-sample IC, Spearman per decision time, averaged per day)
| Frozen FIT model | CHECK IC (t) | T2 IC (t) |
|---|---|---|
| Everything (R7A) | −0.008 (−1.0) | −0.004 (−0.7) |
| Library only (LIB) | −0.006 (−0.8) | −0.004 (−0.7) |
| Cross-asset only (XA) | −0.007 (−0.9) | −0.007 (−1.2) |
| MCF-built only (MCF) | −0.005 (−0.7) | −0.005 (−0.9) |
| MCF: Hunch / turns / setups / C20-TOP30sim / K6 / compass×beta | −0.005 / **−0.014 (−2.6)** / 0.000 / +0.002 / +0.003 / +0.007 | −0.005 / **−0.009 (−2.4)** / −0.004 / −0.003 / +0.002 / +0.001 |
| **Sparse 5-feature reversal (R7E)** | **+0.011 (+3.2)** | **+0.014 (+6.0)** |

- **Single features:**
  - The mean |IC| is 0.006-0.011 in every group, with no difference between LIB, XA and MCF.
  - Same sign on FIT, CHECK and T2 with |t| ≥ 2 on both holdouts: LIB 104 of 374, MCF 10 of 58, XA 8 of 37. The LIB
    survivors are almost all one effect (short-term reversal) counted many times.
- **MCF signals as cross-sectional predictors:**
  - Setup-signal counts, C20sim/TOP30sim, K6 and Hunch's own guess are ≈ 0 out of sample.
  - The turns models carry a small, consistently *wrong-signed* signal (the FIT fit has the sign backwards out of
    sample).
  - Market Compass is market-level, so it cannot rank stocks; compass × beta is ≈ 0.

**Top 10 features** (smallest same-sign |t| across FIT, CHECK and T2; IC on FIT / CHECK / T2). All are negative, i.e.
reversal:

| Feature | FIT | CHECK | T2 |
|---|---|---|---|
| 5m close location | −0.014 | −0.013 | −0.016 |
| 1m close location | −0.013 | −0.009 | −0.010 |
| Hunch pressure | −0.014 | −0.010 | −0.012 |
| 1m RSI2 | −0.013 | −0.011 | −0.014 |
| 5m body | −0.012 | −0.012 | −0.015 |
| 5m 1-bar return | −0.011 | −0.012 | −0.014 |
| 1m 5-bar return | −0.011 | −0.011 | −0.013 |
| Hunch ret1 | −0.011 | −0.012 | −0.016 |
| 1m KAMA distance | −0.010 | −0.012 | −0.012 |
| 5m ROC10 | −0.017 | −0.010 | −0.015 |

## The sparse "3-10 indicator" rule (the form the owner pictures)
- **Feature choice:** the five features selected in ≥ 4 of the 5 FIT folds.
- **Rule:** score = −0.081·HunchPressure − 0.043·CLV1m − 0.051·Body5m + 0.064·CLV5m − 0.024·Ret1_5m (centred ranks).
  It goes long the names whose last candles closed weakest and short the strongest.
- **Signal vs. trades:**
  - It is the only score with a real out-of-sample IC (+0.011 CHECK, +0.014 T2).
  - Traded, it earns gross +0.020R (CHECK) / −0.001R (T2) against 0.046R of cost.
  - Net: −0.026R (t −2.2) and −0.047R (t −4.1); 43 % / 40 % green days.

## Closest candidates and honest reading
- **Least bad:** R7E on CHECK (−0.026R) and R7A on T2 (−0.025R). Both are still well below zero, and neither holds on
  the other split.
- **Round-4 comparison:** "everything" did not beat round 4's 76 features.
  - Gross is again ≈ 0 to +0.02R.
  - The large model overfits interactions; the library-only and sparse models are no better after costs.
- **Where to look next (backlog, not tested here):**
  - The reversal IC is real, stable over three years and found by every method. Its size is about a third of what a
    0.5-ATR round trip costs.
  - Making it tradable needs either a cheaper execution (maker entries that are not adversely selected, which round 4
    found hard) or a much larger per-trade move. One candidate: wider holds on the top 1 % of reversal scores rather
    than a 10/day book.
  - Both are new configurations and belong in `research/backlog.jsonl` with their own counts.

## Files
- **Pipeline:**
  - `build7.py`: rows. Uses `r7lib.py` (indicators), `setupsig.py` (lab-setup signals) and `assemble7.py` (ranks,
    cross-asset features, Hunch, K6, C20sim).
  - `fit7.py`: FIT IC scan, walk-forward zoo and group models.
  - `explore7.py`: FIT book variants.
  - `freeze7.py` + `fit7_configs.py`: registration.
  - `final7.py`: single scoring run.
  - `tables7.py`: tables.
- **Checks:** `selfcheck7.py` (lookahead), `check_compass.py` (compass parity).
- **Outputs (`out/`):**
  - IC: `ic_fit_features.csv`, `ic_fit_groups.csv`, `ic_all_splits.csv`.
  - FIT: `wf_fit.csv`, `explore_fit.txt`, `configs_fit.jsonl`, `fit_counts.json`, `fold_selections.json`.
  - Scoring: `results.json`, `tables.md`, `trades_CHECK.csv.gz`, `trades_T2.csv.gz`, `score_log.txt`.
  - Models: `models.pkl`, `configs.json`.
