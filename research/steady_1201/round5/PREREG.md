# STEADY_1201 ROUND 5 — meta-label gate on MCF's existing setups (pre-registration, 2026-12-02)

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only. No secrets written. The locked block 2024-11-01..2025-02-28 is never read
(frames via research/history2y/lib, which refuses it; T2 bars end 2024-09-14; asserted in every script).

Written after the FIT walk-forward diagnostics (`out/fit_wf.json`) and **before any CHECK or T2 outcome was computed or
printed** (assemble.py prints only FIT outcomes and CHECK/T2 row counts). Nothing below changes after this commit.

## Question
Can one pooled gate of 3-10+ point-in-time indicators, applied when an existing MCF setup signals, keep its winners and
drop its losers well enough that the union of gated trades (1R each) is green on most days after LIVE-L costs?

## Data (simulator, not journals)
- **Simulator:** the MCF 2-year lab bench (research/bdi/1104/bt_all.py logic) re-implemented in `bench.py`: module
  `mask(frame)` on the setup_lab 5-minute frames + lab context, YAML window / min_adv / prefilter / refire chain, entry at
  the signal bar close, 5-minute walk, stop first, flat 15:55. Added (applied alike to all setups): hold / holdtr
  geometries as LabStrategy.GEOMS / TRAIL. No position / slot limits inside a setup.
- **Setups:** every setup in `docs/live/assignments.json` (asof 2026-12-02). Active = every account except Graveyard:
  166 setups, 136 covered (not covered: 10 structural-exit "S" geom, 11 symbol allow-lists, 9 classic type). Graveyard:
  34, 31 covered. `out/inventory.csv`.
- **Splits:** FIT = 2024-10 + 2025-03..09 (170 sessions); CHECK = 2025-10-01..2026-11-04 (the 2-year frames end
  11-04; 11-05..11-27 are not in the bench data); T2 = 2023-01-03..2024-09-13 from 5-minute SIP bars (`t2fetch.py`,
  `t2build.py`, same builder; parity with the 2-year frames on 5 names in 2025-07: median relative differences < 1e-4,
  `out/parity.json`). T2 differences: adv20 from 5-minute dollar volume; one setup that computes its own universe breadth
  inside the frame (pod-thrasher-…-live) is dropped from T2; today's lab universe (survivorship).
- **Costs:** LIVE-L (`research/primshorts_1126/cells_live.json` via round4 `common.livel`): cost in R = a / stop-width-bps
  + b by price band; stop exits use the stop cell, every other exit the market cell. net R = gross R (stop units) − cost.

## Gate features (point in time)
Base set (`assemble.FEATS`, 11): ATR%, side × (5-day return rank − 0.5), opening-range width / ATR (range so far before
10:00), side × (gap rank − 0.5), side × sector-ETF 30-min return (FIT-derived sector map), side × SPY from-open,
side × SPY/QQQ VWAP side, side × VXX 30-min return, side × (breadth − 0.5), setup's prior-20-session mean net R and
count (prior days only); plus side, time of day, setup family one-hot (families with ≥ 200 FIT trades).
**Add-on set (owner direction relayed 2026-12-02, before this commit; `mcf_feats.XFEATS`, 10):** Market Compass W60
level × exposure and Compass Gate side × exposure (re-implemented on 5-minute frames), setup agreement (other active
setups signalling the same symbol same side / opposite side on the same bar), C20 rank of the setup over the prior 20
sessions (same formula as the TOP30 ranking, on bench trades), turns_1130 big-move inputs (speed, stretch, range,
relative volume), side × MCF heat score. Not computable point-in-time on this history and therefore not used: Hunch,
BDI live-session outputs other than heat, the live C20 leaderboard itself.

## Models and thresholds (frozen in `out/models.pkl`, `out/thresholds.json`)
- GBM: HistGradientBoostingRegressor on net R clipped [-1.5, 3] (300 iter, lr 0.04, 15 leaves, min leaf 400, l2 1).
  LR: impute + standardise + LogisticRegression(C 0.1) on net R > 0. Fit on all FIT active-setup trades (137,987).
- Threshold = the 70th / 90th percentile of the final model's FIT scores (keep top 30 % / 10 %).
- FIT walk-forward (2025-04..09, expanding; information only): out-of-fold AUC 0.485 (GBM), 0.521 (LR), 0.486 (GBMx),
  0.526 (LRx). **The gate shows little or no out-of-fold skill on FIT.** Registered anyway, as planned, and scored once.

## Book
Union of kept trades, 1R each, in time order; one open position per symbol (a signal is skipped while the symbol has a
kept trade whose exit bar ≥ the entry bar). Balanced variant: also skip a trade that would make |Σ side| of the day's
kept trades exceed 2 (causal).

## Configurations (8; scored once on CHECK and T2)
| ID | Model | Keep | Book |
|---|---|---|---|
| G1 | GBM | top 30 % | union |
| G2 | GBM | top 10 % | union |
| G3 | LR | top 30 % | union |
| G4 | GBM | top 30 % | balanced (cap 2) |
| G5 | LR | top 30 % | balanced (cap 2) |
| X1 | GBM + add-on | top 30 % | union |
| X2 | LR + add-on | top 30 % | union |
| X3 | GBM + add-on | top 30 % | balanced (cap 2) |

Controls (not configs): the ungated book (union and balanced); a random gate keeping the same fraction of trades,
200 draws, same book rules.
**Configuration count:** 8 this round (the FIT walk-forward evaluated the same 4 models × 2 thresholds × 2 books, all
within these families; counted as the 8 registered plus 8 FIT-only diagnostic cells = 16). Cumulative ≈ 3,068,981 →
**≈ 3,068,997**.

## Pass bars (each on CHECK and on T2, LIVE-L)
**Strict:** day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks; ≥ 75 % positive months; total R > 0 on SPY
up (> +0.25 % open-to-close), down (< −0.25 %) and flat days; best day < 20 % of total R; R/trade above the random gate's
95th percentile. **SOLID** (information only, never a pass): R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks.
Also reported: per-setup effect (setups with ≥ 10 ungated book trades: how many improve / worsen in R/trade and by
how much), per-criterion misses, deflated Sharpe (N = cumulative count), survivorship re-run on ALL setups (active +
Graveyard) with the same frozen models, rule-change context.
