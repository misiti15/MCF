Educational only — not financial advice

# Kestrel-M v1 — results (2026-12-28): **no lift. FAIL (primary test t 1.24 vs 2.22 needed; bridge 0 of 5).**

v1 = v0 with one change: the target is the stock's signed move after entry (30 / 60 minutes, prior-day ATR units)
instead of R. Source: **Live** only — 47,822 closed lots (paper fills), all ten journals incl. Graveyard (as data),
LR8 R after costs, identical signals once; 306 setups, 57 sessions 2026-10-06..12-24; cached Alpaca SIP 5-minute
bars. Labels are returns measured on bars, not a simulator. Pre-registration:
`research/kestrel/runs/2026-12-28-KM-move-target/PREREG.md` (commit 6a5593e; pointer in `PLAN_V1.md`).
**Configurations: 11 registered, 11 run** (6 fits + 5 baselines; 20 random seeds as a range); 34 further post-hoc
fits by the replication and the skeptics, labelled, deciding nothing. Report only; nothing reads it at run time.
Rule-change context: ARENA from session 2026-12-02 sits inside the out-of-sample window; LR8 basis on every row.

## In plain English
1. Out of sample (36 sessions, 11-04..12-24, 34,811 lots) the 60-minute move model ranks that move at **+0.027
   per-session rank correlation, day t 1.24** (95% interval −0.02..+0.07). The bar was t ≥ 2.22.
2. It ranks realised R no better than v0: +0.013 (t 0.53) vs v0's +0.015 (t 0.59); paired difference −0.003
   (t −0.12). Its top 10% of lots each day earned −0.067R per lot (−0.095R w/o best day).
3. It does rank how BIG the move is (|score| vs |move| +0.068, t 4.46) — the known size result (KQ-01) — but not
   which way.
4. The move itself would be worth having: ranking by the TRUE 60-minute move books +0.76R per lot in the top
   decile after costs (an upper bound that uses the future). R follows the move closely (rank correlation +0.64).
5. The small positive is fragile: blanking one mis-scaled feature on 195 lots gives +0.016 (t 0.71), and part of
   it is a forecast of the entry slip that LR8 already charges.

## v1 vs v0 vs baselines (Live, OOS 36 sessions, 34,811 lots; OOS avg −0.128R per lot)
| score | vs 60-min move: per-session Spearman (t) | vs LR8 R: per-session Spearman (t) | top-decile avg R | w/o best day | w/o top 2 days | best-day share | day-clustered t | gap vs rest, R (t) |
|---|---|---|---|---|---|---|---|---|
| **v1 `mhat60` (60-min move, ATR) — primary** | **+0.027 (1.24)** | +0.013 (0.53) | −0.067 | −0.095 | −0.126 | n/a (total −236R) | −1.57 | +0.040 (0.81) |
| v1 `mhat30` (30-min move) | +0.028 (1.48); own target +0.031 (1.66) | +0.025 (1.29) | −0.098 | −0.143 | −0.160 | n/a | −1.56 | +0.038 (0.81) |
| v1 `mhat60r` (60-min move, R units) | +0.025 (1.18); own target +0.021 (0.96) | +0.009 (0.43) | −0.137 | −0.154 | −0.174 | n/a | −2.33 | +0.004 (0.11) |
| v1 without setup-form features (diagnostic) | −0.005 (−0.25) | +0.008 (0.33) | −0.150 | −0.176 | −0.194 | n/a | −2.89 | −0.014 (−0.37) |
| **v0 `r_hat` (re-fit; reproduces v0 +0.0153)** | +0.002 (0.08) | +0.015 (0.59) | −0.068 | −0.101 | −0.126 | n/a | −1.99 | +0.003 (0.05) |
| setup's prior mean move (baseline) | −0.017 (−0.91) | +0.001 (0.03) | −0.162 | −0.171 | −0.182 | n/a | −3.53 | −0.016 (−0.48) |
| setup running avg R (baseline) | −0.032 (−2.02) | +0.002 (0.12) | −0.150 | −0.197 | −0.221 | n/a | −3.11 | −0.048 (−1.01) |
| shrunk avg R, C3-BAR2 form (baseline) | −0.035 (−1.99) | +0.001 (0.06) | −0.124 | −0.179 | −0.200 | n/a | −2.11 | −0.017 (−0.28) |
| random, 20 seeds (range) | −0.011..+0.013 | −0.012..+0.009 | −0.143..−0.098 | −0.157..−0.110 | | | −4.90..−2.46 | −0.018..+0.033 |

Best-day share is n/a wherever the top decile's total R is negative (every row).

## Pass bar (PREREG §8)
| test | needed | v1 | pass |
|---|---|---|---|
| P1 `mhat60` vs move60_atr | day t ≥ 2.22 (Bonferroni, 36 sessions) | +0.027, t 1.24, p 0.112 | no |
| P2 / P3 (Holm) | | +0.031, t 1.66 / +0.021, t 0.96 | no |
| R1 vs SPY-adjusted move | t ≥ 2.0 | +0.008, t 0.51 | no |
| Bridge 1: Spearman vs R | t ≥ 2.0 | +0.013, t 0.53 | no |
| Bridge 2: top-decile gap | ≥ +0.10R, t ≥ 2, > 0 w/o best | +0.040R, t 0.81, +0.018 | no |
| Bridge 3: beats both setup baselines | paired t ≥ 1.5 | t 0.33 / 0.35 | no |
| Bridge 5: top decile total R > 0, best-day share < 50% | | total −236R | no |
| Bridge 6: beats v0 `r_hat` on R | paired t ≥ 1.5 | −0.003, t −0.12 | no |

## Checks that held
- Blind replication (analyst B) and a skeptic re-fit reproduce the scores; every label rebuilt from bars matches.
- No leak (largest permutation drop 0.010); features point in time on every lot; no missingness pattern.
- Not from overlapping lots, late entries, truncated labels, the Graveyard, one half of the window or the split
  repair (195 lots; literal labels give +0.028, t 1.27).
- Session clustering is required: the same slope has t 4.63 with lots independent and 0.94 clustered by session.

## Corrections for anyone building v2
- The label starts at the paper fill and holds an entry slip of 0.010 ATR (about 0.04R) that is given back by the
  next 5-minute bar open. Start a move label at the first bar open after entry or at the signal's ref price.
- `spread_bps` and `stop_atr` are mechanically tied to that slip; a move model that includes them is partly a
  cost model.
- `dist_vwap_atr` is wrong on the 195 split-basis lots (v0 and v1); put it on the bar basis.
- `prep()` should take its top-40 families from the training window only.
- One shuffled-label fit is not a null (−0.028 in one run, +0.012 in another): use 30 or more seeds (sd 0.011).
- The cached bars are split-adjusted as of the pull date; journal prices are not. Check the basis on every lot.

## What v2 should try (lane M, REGISTRY rows)
1. KM-11: score the frozen v1 once on sessions from 12-28 (with KM-09), including the three post-hoc cells.
2. KM-12: a stock-only move label (market taken out, starts after the fill), cost-tied features removed.
3. KM-13: one shared null / clustering helper for any fitted score.
4. KM-14: new information rather than a new model on the same 30 columns (these hold size, not direction):
   what the best and worst true moves share at entry beyond them.

Files: `PLAN_V1.md`, `v1_build_dataset.py`, `v1_train.py`, `v1_results.json` (all metrics, calibration, checks);
run folder `research/kestrel/runs/2026-12-28-KM-move-target/` (NOTES.md first).
