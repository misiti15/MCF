# FAC1218 prelive: what predicts a NEW setup's live result before it trades?

*Educational only, not financial advice. Research only: no setup, exit, config or account change. No new simulator; source names per docs/GLOSSARY.md.*

**Data.** Live = closed live lots (journal run 1) in all 10 accounts, 2026-10-06..12-18, LR8 R after costs, identical signals counted once
(`../bt_vs_live/live_per_setup.csv`, built the c20.read_journals way; Graveyard lots stay in a setup's pooled record).
Universe: **202 setups with >= 30 live trades**. Targets: (1) live **avg R w/o best day** (mean −0.244, 10% > 0); (2) **P(live avg R > 0)**
(base rate 20.8%); also (3) live avg R (mean −0.127).
Rule-change context: the window covers the 12-02 ARENA rulebook (−2R per-setup closed-R stop everywhere, 0.125% R) and the
11-12 LR8 cost basis. All setups are pooled across that change, so part of the scatter is rule-change noise.

**Pre-live features** (`features.csv`, all knowable before the first live trade): family group, side, window start/length
(open = starts by 10:30, late = starts 13:00+), exit geometry (t1s1 / t05s1 / hold / holdtr / other), refire, min ADV, tape gates
(SPY / QQQ from-open, breadth, prefilter/gate), time stop, mechanism keyword flags (failed break, gap, VWAP, reversion, momentum, flow),
admission route (GEN / Workbench copy / -FD copy / lab / legacy), pre-live frequency (2-year backtest or 2-year screen trades/day),
**2-year backtest** (sibling rerun 12-18, dates cut at 10-05, 125 setups: avg R at 2x costs, cost per trade in R),
**2-year screen** GEN scores (avg, t, VALID, tier-1 score, overlap; 92 setups), **parent's live record before the copy's first day**
(39 copies). The `debatable` admission label had 0 setups with >= 30 trades (too new).

**Method.** Ridge (standardised) for avg R w/o best day and avg R; logistic for P(positive). Main CV = **leave-one-family-out**
(10 groups: GEN, CWT, RW, NM, NS, MF, ST, L3, ULT, other). Robustness CV = GEN split by generator run date + other families
(new setups from a KNOWN family). Baselines: M0 "everything = −0.10R" (C3-BAR2 prior) and M1 constant = training mean.
**Configurations tried:** 7 feature sets × 3 ridge strengths × 2 targets (LOFO) + 5 sets × 2 targets (alt folds)
+ 3 within-GEN models × 2 targets + constants = **64**. All rows in `cv_lofo*.csv`, `cv_altfolds*.csv`, `out_wo.txt`, `out_avg.txt`.

## Answer first

1. **The −0.10R prior is about right for avg R, but too kind for avg R w/o best day.** Live avg R of the 202 averages −0.127
   (−0.10 prior: MAE 0.155). For avg R w/o best day the typical setup sits at −0.24, so simply using "−0.24" beats "−0.10" by
   **30% lower squared error [CI +21%, +38%]**. **No feature model beats that constant** out of sample (best: small model 29%).
2. **Predicting the LEVEL of a brand-new family: no real skill yet.** On live avg R, the best model (design + frequency + 2-year
   backtest, ridge a=30) beats −0.10 by only **+5.5% MSE [−6%, +15%]** leave-one-family-out; P(positive) AUC **0.53-0.56** (coin flip).
3. **Ranking inside a KNOWN family: modest, useful skill.** Same model, new GEN runs / known families: Spearman **+0.27**,
   P(positive) AUC **0.69-0.71**, Brier skill **+10%** (small model). **Top quarter by prediction averaged −0.04R live
   (41% positive) vs bottom quarter −0.19R** (base −0.127, 21% positive). LOFO the same split is −0.05 vs −0.21 (35% positive).
   That is a triage tool (who gets seats first), not a substitute for live reps.
4. **Features that matter** (Spearman with live avg R w/o best day, bootstrap 95% CI):
   - **2-year backtest cost per trade in R: −0.30 [−0.48, −0.12]** (strongest). Cheapest third −0.10 live avg, dearest third −0.21.
   - **Parent's live record (copies): −0.29 [−0.60, +0.04], n=39.** Copies of hot parents (parent avg ≈ 0.00 before the copy)
     went −0.18 live, 15% positive: regression to the mean / winner's curse. A strong parent is NOT a reason to expect a strong copy.
   - **hold exits −0.20 [−0.34, −0.07]** (w/o best day −0.33 vs −0.23); **holdtr best** (avg −0.03).
   - **Prefilter / gate −0.20 [−0.32, −0.06]**; breadth gate −0.11 (ns); **QQQ gate +0.12** (ns); SPY gate 0.00.
   - **Late window (13:00+) +0.18 [+0.03, +0.30]** (avg −0.07 vs −0.14); **shorts +0.17 [0.00, +0.30]** (avg −0.10 vs −0.15).
   - 2-year backtest avg R at 2x costs +0.10 overall (+0.29 on avg R; sibling study: shorts only).
   - **No skill:** 2-year screen scores (scr_avg −0.09, scr_t +0.04, VALID +0.01, excess −0.04), trade frequency (+0.04),
     mechanism keywords (all |ρ| <= 0.08), route (GEN −0.11, WB −0.09, FD +0.04). Inside GEN, design features rank (ρ +0.37 w/o best
     day, +0.20 avg R) and screen scores add nothing (+0.39 / +0.21).
5. **Per family** (LOFO, small model): beats −0.10 in GEN, CWT, L3, MF, ST, NM; loses in RW, ULT, other (`per_family.csv`).

## What this means for the "setup factory"

- A pre-live scorecard can **order the queue**: cheap-to-trade, short or late-day, non-hold exits, with a positive 2-year backtest
  at 2x costs, go first; expect any new setup to start at about −0.13 avg R / −0.24 w/o best day, whatever its screen or parent says.
- It cannot **replace** live reps: out-of-family error is as big as the spread between setups (RMSE 0.21R vs live SE ±0.13R for
  30 trades). The fastest gain is more cheap reps per new setup (shadow / Session replay at >= 95% match), plus this triage.
- Suggested prior for the C3-BAR2 shrink: keep −0.10 for avg R (it is close); if a w/o-best-day bar is ever shrunk, use ≈ −0.24.

Files: `features.csv`, `features_with_oos_pred.csv`, `cv_lofo.csv` / `cv_lofoavg.csv`, `cv_altfolds.csv` / `cv_altfoldsavg.csv`,
`univariate.csv`, `coef_S.csv`, `coef_C.csv`, `per_family.csv`, `out_wo.txt`, `out_avg.txt` (GEN-only results; `gen_*.csv` = avg R run),
scripts `build.py`, `model.py`.
Caveats: 202 setups and ~10 families; overlapping rule regimes; parent effect n=39 (CI touches 0); no locked-block data read.
