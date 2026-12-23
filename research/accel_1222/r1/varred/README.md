# accel r1 / varred — control variates (CUPED-style) for setup R — 2026-12-22

Educational only — not financial advice. Source: Live (run 1) LR8 R after costs, 2026-10-06..12-21. CV-E's market
factor also uses What-if (run 2, gross, no costs) rows of OTHER families; no What-if row is ever a setup's own R.
Rule change inside the window: 2026-12-02 ARENA (the OOT cutoff). Pre-registration: PREREG.md (written before scoring).
Configs tried: 5 (CV-A primary, B-E secondary). beta/mu fit on by-setup FIT setups only; scored on TEST setups.

## Verdict: NOT FIRM (fails the pre-registered forward-MSE bar in every config)

| config | M1 pooled multiplier (95% CI), 56 test setups >=10 active | M2 bias adj-raw (CI) | M3a fwd MSE adj-raw, k=5 (CI) | k=8 | M3b OOT test-part Spearman raw->adj (n=37) |
|---|---|---|---|---|---|
| A day x side, other families (PRIMARY) | 1.29 (1.15-1.47) | -0.012 (-0.043..0.025) | +0.003 (-0.026..0.032) | -0.007 | 0.31 -> 0.09 |
| B day x side x 30-min bucket | 1.32 (1.18-1.53) | -0.015 (-0.041..0.009) | +0.007 | -0.017 | 0.31 -> 0.14 |
| C SPY move over the hold | 1.54 (1.33-1.83) | -0.015 (-0.048..0.016) | +0.003 | +0.004 | 0.31 -> 0.10 |
| D A + C | 1.56 (1.33-1.88) | -0.015 (-0.052..0.020) | +0.003 | +0.001 | 0.31 -> 0.09 |
| E A with What-if rows | 1.25 (1.12-1.41) | -0.019 (-0.050..0.016) | +0.005 | -0.008 | 0.31 -> 0.15 |

- M1 PASSES: market luck is real and removable. Held-out per-setup variance of avg R falls 1.29x (day factor) to
  1.54x (SPY over the hold) -> in pure sampling terms ~22-35% fewer sessions for the same standard error. Same-window
  bias is small and its CI includes 0 (M2 passes).
- M3 FAILS: the adjusted EARLY estimate does not predict a setup's LATER raw avg R any better than the raw one
  (k=5 MSE slightly worse in all 5 configs; k=8 mixed, all CIs span 0). Out-of-time on held-out setups the rank
  correlation with the post-12-02 record DROPS (0.31 raw -> 0.09-0.15 adjusted); on all setups (n=104, mixes in fit
  setups) MSE improves 0.102 -> 0.084-0.093 but rank correlation still falls.
- M4 (early BAD call, 35 BAD / 8 non-BAD test setups): rule "avg<=0 & w/o best<=0" at k=5 catches 27/35 BAD raw with
  5/8 non-BAD wrongly flagged; adjusted 27-29/35 with 6/8 flagged. t<=-1.5 at k=8: raw 11/35 (1/8), adjusted 11-13/35
  (1-3/8). No config buys catches without extra wrong flags. 8 non-BAD setups = very wide uncertainty.

## Why (decomp.json, diagnostic)
Forward error at k=5 (raw, CV-A): MSE 0.203 = bias^2 0.021 + early sampling var 0.057 + late sampling var 0.047 +
residual drift 0.079. Early sampling noise is only ~28% of the error; the setup's own drift / non-stationarity
(~39%) and the noise in the target dominate. Over a 5-day window the adjustment removes only ~10% of early sampling
variance (0.057 -> 0.051), less than the full-record 1.29x, because short windows contain few distinct market days.
So: control variates make the number more precise, but precision is not the bottleneck for calling a setup early —
drift is (consistent with research/decay_1222: past avg R barely predicts the next 15 sessions pre-ARENA).

## Usable bits (proposals only, nothing applied)
- As a DISPLAY column, "market-adjusted avg R" (CV-C, SPY over the hold, beta ~0.77 long / 0.83 short per 1% SPY move)
  narrows day-clustered CIs ~1.5x on full records with no measurable bias; it does NOT shorten the reps gate.
- Not tried: same-symbol random-entry controls (needs per-symbol bars; disk), day-type labels (file not on code branch).

## Files
PREREG.md, fetch_spy.py (SPY 1-min, Alpaca GET), spy_1m.csv, build_cv.py (rebuilds trades_cv.csv, deleted to save
disk), analyze.py -> results.json (all metrics, all configs), decomp.py -> decomp.json.
