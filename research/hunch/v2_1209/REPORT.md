Educational only — not financial advice

# Hunch v2 swarm (owner 12-09: "be more efficient at guessing the next bar — make it happen")

Source for every number: **2-year cache replay** (SIP 1-min cache to 12-03 + Alpaca SIP market-data fetch
12-04..12-09; no orders). Target unchanged: M1 = does the next 3-min RTH bar close above this bar's close (a tie = no).
Hunch output still never drives orders. Locked block 2024-11-01..2025-02-28 never read.

## In plain English (5 lines)
1. Today's live Hunch is no better than always guessing "down": on the untouched last 20 sessions it scored 50.75% (pooled) and 51.33% (per-ticker) against a 51.60% always-down rate.
2. The new combined guesser (CMB2) scored **52.10%** on those same 20 sessions: **+0.50 points over always-down**, ahead of both live models (+1.34 and +0.82 points, paired t 3.2 and 3.4), with better log loss and good calibration.
3. When it only guesses its 40 most confident names each bar (20% of slots) it hits **54.6%, +1.26 points over that group's own always-down rate (day t 3.5)**; at 10% it hits 56.5%.
4. The gain is smaller than the development data showed (+1.08 → +0.50 at full coverage; 14 of 20 days positive; day t only 1.24), and much of it is bid-ask bounce in last-trade closes — it is accuracy on this label, not a trading edge.
5. What helped: inputs from inside the bar (last 1-minute move, close location, tick size), beta/peer-residual reversal and index last-minute lead-lag, plus batch refits with a per-ticker intercept; regime switches, calibration layers and drift-chasing did not help.

## Ship bar (pre-registered in SHIP_BAR.md before any holdout score) — **MET**
| test | needed | CMB2 HOLDOUT | pass |
|---|---|---|---|
| A. 100% edge > better live model | > max(−0.849, −0.276) | +0.499 pp | yes |
| B. edge > 0 at 100% (or top-40/bar) | > 0 | +0.499 pp (top-40: +1.262) | yes |
| C. log loss not worse than better live | ≤ 0.69592 | 0.69159 | yes |
| D. day-clustered t ≥ 1.0 | ≥ 1.0 | 1.24 | yes (thin) |

## HOLDOUT (2026-11-11..2026-12-09, 20 sessions, 472,352 guesses, 200 names; majority = DOWN, base 51.602%)
Scored once with pack/evaluate.py --ship. Edge = hit − the scored rows' own majority share.

| model | hit | base | edge pp | day-t | days >0 | log loss (const 0.69263) | ECE |
|---|---|---|---|---|---|---|---|
| **CMB2 (new)** | **52.101** | 51.602 | **+0.499** | 1.24 | 70% | **0.69159** (+0.150%) | 0.0071 |
| live p_pooled (current) | 50.753 | 51.602 | −0.849 | −1.16 | 40% | 0.70300 (−1.50%) | 0.046 |
| live p_own (current) | 51.326 | 51.602 | −0.276 | −0.56 | 60% | 0.69592 (−0.47%) | 0.032 |
| pooled GBT (replay only, never live) | 52.013 | 51.602 | +0.411 | 1.16 | 65% | 0.69217 | 0.009 |
| same_last (reference) | 48.630 | 51.602 | −2.972 | −5.39 | 5% | 0.69390 | 0.024 |
| diag: p13 alone | 52.091 | 51.602 | +0.489 | 1.21 | 65% | 0.69158 | 0.008 |
| diag: C5 alone | 51.693 | 51.602 | +0.091 | 0.38 | 65% | 0.69228 | 0.009 |

Paired daily differences (hit, pp): CMB2 − p_pooled +1.335 (t 3.15); CMB2 − p_own +0.822 (t 3.37);
CMB2 − replay GBT +0.114 (t 0.43); CMB2 − p13 +0.049 (t 0.26); CMB2 − C5 +0.371 (t 2.17).
The p13 / C5 component scores are diagnostics run in the same batch as the pre-registered CMB2 score (they decide
nothing); they show the holdout gain is carried mostly by the micro-feature half.

**Coverage–accuracy on HOLDOUT** (hit %, edge vs the covered subset's own majority in brackets, ranked by |p−0.5|):

| model | 100% | 50% | 20% | 10% |
|---|---|---|---|---|
| CMB2 global rank | 52.10 (+0.50) | 53.43 (+0.85) | 54.96 (+1.06) | 56.47 (+1.04) |
| **CMB2 top-K per bar** | | | **K=40: 54.59 (+1.26, t 3.5)** | **K=20: 55.48 (+1.15, t 3.2)** |
| live p_pooled global | 50.75 (−0.85) | 50.88 (−1.02) | 50.15 (−1.38) | 49.67 (−1.23) |
| live p_pooled top-40/bar | | | 51.49 (−0.38) | |
| live p_own global | 51.33 (−0.28) | 51.98 (+0.20) | 52.71 (+0.97) | 52.90 (+1.37) |
| live p_own top-40/bar | | | 52.88 (+0.71, t 1.5) | |

Time of day (CMB2 edge pp): 09:51-10:30 −2.54, 10:33-12:00 +1.33, 12:03-14:00 +1.12, 14:03-15:00 −0.78,
15:03-15:51 +1.60. Worst run: 11-16..11-20 (four of five days negative, worst −3.0 pp).

## Tracks (DEV = 2025-09-02..2026-11-10, 301 sessions, 7,245,499 guesses, base 51.094%)
| track | configs | best | DEV edge pp (day-t) | DEV log-loss skill | DEV 50 / 20 / 10% hit (edge vs own base) | HOLDOUT edge | skeptic |
|---|---|---|---|---|---|---|---|
| baseline (current Hunch re-walked) | 6 | live p_own | +0.31 (3.64) | −0.19% | 52.31 (+0.77) / 53.43 (+1.10) / 54.40 (+1.25) | p_own −0.28, p_pooled −0.85 | — |
| features-micro | 3 screens + 12 | p13 (post hoc; pre-reg v7 +0.73) | +0.87 (8.64) | +0.21% | 53.29 (+1.50) / 55.24 (+2.03) / 56.83 (+1.96) | +0.49 (diag) | survives |
| features-context | 10 | C5 (post hoc; pre-reg C4 +0.77) | +0.87 (9.54) | +0.17% | 53.19 (+1.45) / 54.68 (+1.68) / 55.94 (+1.58) | +0.09 (diag) | survives |
| models | 24 + 1 ref | E6 (LightGBM + batch + online logistic) | +0.69 (7.89) | +0.15% | 52.93 (+0.94) / 54.29 (+0.70) / 55.61 (+0.53) | not scored | protocol lesson only |
| abstain-target | 3 TRAIN + 7 DEV + 6 policies (23 points) + ref + 8 diag | C2 DECOMP + top-K/bar | +0.57 (5.96) | +0.12% | top-40/bar 53.02 (+2.28, t 14.9) | not scored | partial (keep top-K/bar idea) |
| regime-calib | 21 (8 TRAIN + 13 DEV) | R0 plain batch logistic | +0.51 (6.25) | +0.10% | 52.62 (+0.67) / 53.87 (+0.49) / 55.02 (+0.35) | not scored | survives (null result) |
| skeptic combo | 10 | **CMB2 = mean logit(p13, C5)** | **+1.08 (11.53)** | **+0.24%** | 53.58 (+1.72) / 55.44 (+1.93) / 56.96 (+1.67); top-40/bar 55.38 (+2.06) | **+0.50 (t 1.24)** | recommended |

About 120 configurations were tried on TRAIN/DEV in all; 11 prediction files were scored on the HOLDOUT
(CMB2 full / top-40 / top-20; live p_pooled, p_own and replay GBT full; p_pooled / p_own top-40; same_last; p13; C5).

Other horizons (abstain-target): 1-min is the most predictable (+0.65 pp at 100%, +2.88 at top-K) but is not usable
because live guesses are written 35 s after the bar close; 5-min and 6-min were worse. Hunch keeps the 3-min bar.

## What made guesses better
- **Inputs from inside and around the bar** (features-micro): last 1-minute return / close location / volume share,
  close vs the bar's own VWAP, tick size in sigma units, trailing tie rate, panel same-bar return and residual.
- **Residual reversal + lead-lag** (features-context): a name's move net of beta×SPY or its peer ETF reverses about
  twice as strongly as its raw move; the index's and peer's last-minute moves lead.
- **Batch refits with a per-ticker intercept** instead of online SGD: same 26 inputs, edge +0.14 → +0.58 pp on DEV
  and calibrated probabilities (models / regime-calib).
- **Averaging different models** (+0.1 to +0.2 pp) and **top-K per bar abstention** (keeps the confident subset from
  drifting into cheap tie-heavy names).

## What did not help
- Regime / day-type / volatility-specific slopes, calibration layers before ranking, chasing intraday base-rate drift
  (hurt: bars mean-revert across the universe), cost-sized-move targets, 5/6-min horizons, short training windows
  (60-120 sessions), unregularised trees, leveraged-ETF flow proxies.

## Caveats
- Holdout is only 20 sessions: day t 1.24 at full coverage; the abstaining top-40 view (t 3.5) is firmer.
- Combining (CMB2) and both components were chosen after seeing DEV; the holdout is the only clean test.
- Much of the signal is bid-ask bounce in last-trade closes (mean signed next move ~0.3 bp per guess): not tradable.
- Survivorship: the universe is today's liquid names. 12-04..12-09 bars use today's split adjustment.
- C5 holdout context features were rebuilt from 290 pre-holdout sessions; 1.7% of rows pick a different peer ETF than
  the full-history build (near-tie correlations, float accumulation); other columns match to 1e-4.
- Live guesses are written ≥ 35 s after the bar close, so live results may come in below the replay.

## Files
SHIP_BAR.md (pre-registration), VERIFY.md (skeptic), CURRENT_HUNCH.md, PACK_README.md, each track's RESULTS.md /
PREREG.md, holdout_eval/ (evaluate.py outputs), scripts/ (ship-agent scripts + combined_track.py).
