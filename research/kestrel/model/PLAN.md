# Kestrel-M — trade-scoring model: plan and pre-registration (v0, 2026-12-26)

*Educational only — not financial advice.* Research only: report-only output, never read by the runner, never an
order, filter, gate, size or setup change. Any future use beyond a report column goes through the backlog, the
research rules and the owner.

## 1. What it estimates
For a trade a setup is about to take, **before entry**:
- `r_hat` — expected R per trade **after LR8 costs** (`mcf.costs.cost_r_lr8`, the one reporting basis, rule 32);
- `p_win` — P(R > 0 after costs).

It is a *ranker of trades*, not a new setup: it asks "of the trades MCF's setups take, which ones pay?". The Move Hunt
question ("which names will move, before they move") is lane H in KESTREL.md and may later become a second model.

## 2. Unit and sources (never blended in reporting)
| source | unit | weight | v0 |
|---|---|---|---|
| **Live** | every closed lot, run 1, all ten journals incl. Graveyard (as data, not as a verdict), identical signals once (DECAY-1222 convention) | 1.0 | **yes** (10-06..12-24) |
| **2-year backtest** | lab trades of the same setups on the 2-year history, locked block 2024-11-01..2025-02-28 excluded | ≤ 0.2, separate column | **no** — no bar cache in this container; v1 |

Reports show Live and 2-year numbers in separate columns, labelled by engine (rule 31). A 2-year-trained model is
scored on Live only.

## 3. Features (point in time only)
Every feature uses data stamped strictly before the entry minute (5-minute bars that closed at or before entry; daily
data through the prior close; today's open):
- **clock / side:** minutes from 09:30, side;
- **trade geometry:** stop % of price, stop in daily-ATR units, target in R, log price, quoted spread (bps), stop cost R
  (from the journal's decision-time quote);
- **stock state:** gap %, gap in ATR, ATR% (14-day, prior days), log ADV20 ($, prior days), 5-day return to the prior
  close, distance to VWAP-so-far in ATR (signed by side), move from the open in ATR (signed), position in the day's
  range, range-so-far in ATR, position vs the 09:30-09:45 opening range, relative volume so far (cumulative volume /
  20-day average daily volume);
- **market state:** SPY vs today's open and SPY vs its 09:50 bar close (signed by side; the latter only after 09:50 —
  direction anchored after the first 20 minutes, owner 2026-11-14);
- **setup form:** setup's prior lot count, running avg R, last-10 avg R and C3-BAR2 shrunk estimate, family's prior
  count and avg R — all from lots **closed before this lot's entry time**;
- **crowding:** lots already entered today by any setup / by this setup / in this symbol before this lot.
Account is NOT a feature (accounts changed rules on known dates; the model must score the trade, not the account).

## 4. Validation
- **Walk-forward by session date.** Expanding window; first test block after 20 training sessions; test blocks of 5
  sessions; **1-session purged gap** between the last training session and the first test session (a lot that closes
  the next day cannot leak; setup-form features already stop at entry time).
- Training target for the R model is clipped to [−3, +3] R (fat tails); all scoring uses the true, unclipped R.
- Hyper-parameters fixed in advance (below); **no tuning on test blocks**.

## 5. Baselines
1. **Setup running avg** — the setup's prior avg R (unknown → the training-period mean);
2. **Shrunk avg** — C3-BAR2 form n/(n+150)·avg + 150/(n+150)·(−0.10);
3. **Random** — random scores (expected rank corr 0; 20 seeds reported as a range).

## 6. Metrics (on out-of-sample test blocks only)
- **Rank correlation** (Spearman) of score vs R: pooled, and the **mean of per-session correlations with its
  day-clustered t**;
- **Top-decile gap:** within each session, top 10% of lots by score vs the rest; mean gap in R per lot, its
  day-clustered t, the gap without the best session, and the top decile's avg R, avg R w/o best day, best-day share;
- **Calibration:** Brier skill of `p_win` vs the training base rate; reliability by decile; for `r_hat`, mean predicted
  vs mean realised per decile;
- **vs baselines:** paired per-session difference in rank correlation (model − baseline), day-clustered t.

## 7. Pre-registered ship bar — "useful as a REPORT signal" (all must hold)
1. Mean per-session Spearman of `r_hat` > 0 with day-clustered **t ≥ 2.0**;
2. Per-session top-decile minus rest gap **≥ +0.10R per lot**, day-clustered **t ≥ 2.0**, and still > 0 without the
   best session;
3. Beats BOTH setup baselines on per-session Spearman, paired **t ≥ 1.5**;
4. `p_win` Brier skill **> 0** out of sample;
5. Top decile's best-session share of its R **< 50%** (when its R is positive).
Meeting the bar means only: "show the score as a report column and track it forward on new sessions, scored once".
Not meeting it means v0 has no usable lift; say so.

## 8. Configurations (counted)
v0 = **2 model fits** (HGB regressor on clipped R; HGB classifier on R > 0), fixed settings: learning_rate 0.05,
max_iter 200, max_leaf_nodes 15, min_samples_leaf 200, l2_regularization 1.0, early stopping off, family as a
native categorical (top 40 families, rest = "other"), random_state 0 — plus **1 diagnostic ablation** (the regressor
without the setup-form features) and the 3 baselines. **Total configs: 3 model fits + 3 baselines = 6.** The
diagnostic decides nothing.

## 9. Files
`build_dataset.py` (Live lots + Alpaca SIP GET bars → features), `train.py` (walk-forward, metrics, ship bar),
`V0_RESULTS.md`, `v0_results.json`. Data and bars stay out of git (scratch only).

## Addendum A (2026-12-26, after the first run, before the re-run) — look-ahead leak found and fixed
The first scored run gave per-session Spearman +0.61 (t 22.7) — far too good. A permutation audit traced it to
`spread_bps` taken from `trades.meta`: the journal **rewrites a lot's meta at some exits** (target fills keep only exit
info), so "spread missing" meant "hit its target" (missing: +0.58R avg, present: −0.48R). Fix: the decision-time quote
fields now come from the `signals` row of the same broker order (written at the decision). After the fix the same
audit finds no feature with a large effect. The settings, folds, metrics and ship bar are unchanged; the first run is
reported in V0_RESULTS.md as void (a bug, not a configuration). **Lesson for every study: never take entry-time
features from `trades.meta`; use `signals.info`.**
