# FASTVAL round 3 / WALKFWD — does fast evaluation give correct live verdicts sooner?

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Locked
block never read. Nothing written in /home/user/MCF (read-only git show / archive). Costs (LR8) in every number.
Pre-registered in PREREG.md (+ Addenda A-C, all before any step-2 score). Frame store and code snapshot deleted.*

## Step 1 — walk-forward (Session replay, frozen VA -0.036R; Live outcome D+1..12-21)
291 setup-date rows (D = 11-26, 12-03, 12-10), 125 setups; 82 selection rows (GEN not in WIDE/OLD8), 209 scored.
| predictor (scored set) | Brier T1 | AUC T1 | Spearman | false PASS | AUC FOOTRACE keep | AUC BAR2 |
|---|---|---|---|---|---|---|
| (a) Live to D | 0.206 | 0.557 | 0.23 | 21.2% | 0.75 | 0.96 |
| (b) Session replay to D | 0.212 | 0.474 | 0.04 | 26.8% | 0.62 | 0.75 |
| (c1) pooled | 0.201 | 0.511 | 0.16 | 21.8% | 0.68 | 0.90 |
| (c2) pooled, non-live replay days only (chosen) | 0.198 | 0.622 | 0.29 | 20.7% | 0.75 | 0.95 |
c2 - a, day-clustered bootstrap (B=500): dBrier -0.002 [-0.013, +0.009]; dAUC +0.010 [-0.027, +0.087].
**Pass test FAILS** (CIs include 0). Noise ceiling: split-half reliability of the post-D live outcome itself is
Pearson 0.05 (sign 57%); live-before-D vs live-after-D Pearson 0.14; replay-before-D vs live-after-D -0.003.
Point-estimate "sessions saved" (c2 at m live sessions = a at m'): m=3 -> +9.3, m=5 -> +7.7, m=8 -> +5.5 — NOT
significant. Secondary VQ (NBBO) gives the same picture; D0 = 11-16 (livecal): all predictors negative (AUC 0.34-0.43).

## Step 2 — funnel on the generator stream (FASTSIG v1.1 frozen, P1, O2), judged on LATER live
84 of 95 setups first live 11-17..12-17 run (11 non-lab not run), 779 lone setup-sessions, 0 errors.
~90% of judged new setups are later losers (base rate). Screens do not discriminate:
| screen | judged | winners | AUC vs later winner | Spearman vs later avg R | kill <= -0.10: killed / precision / R freed / slot-sessions / winners killed | kill-everything R freed |
|---|---|---|---|---|---|---|
| FASTSIG PRE k=5 | 28 | 3 | 0.47 | 0.01 | 14 / 0.91 / +118R / 65 / 1 | +121R |
| FASTSIG PRE k=10 | 23 | 4 | 0.51 | 0.02 | 10 / 0.86 / +35R / 40 / 1 | +31R |
| FASTSIG PRE k=15 | 5 | 0 | – | -0.08 | 4 / 1.00 / -12R / 9 / 0 | -7R |
| FASTSIG EARLY k=5 (same sessions as live) | 22 | 2 | 0.58 | 0.31 | 13 / 0.92 / +365R / 175 / 1 | +448R |
| Live-only EARLY k=5 | 22 | 2 | 0.53 | 0.23 | 11 / 0.91 / +232R / 159 / 1 | +448R |
Precision ~= base loser rate (0.83-0.91). Fast track (screen >= +0.05..+0.15) false-PASS 83-100%.
Winner wrongly killed (PRE): GEN-261205-16 (later avg +0.245R, w/o best +0.303R, 27 lots / 5 days, best-day share
59%, day t 1.78). EARLY: NM-ETF-late-dip-di-long-WB4 (+0.131R, w/o best +0.088R, 15 days, share 49%, t 0.75).
Rule-26 guardrail item (early-kill / replay verdicts): needs the owner's yes.

Same-session fidelity, never-calibrated stream (FASTSIG vs Live, first 5 live sessions, 20 setups >= 10 lots):
match 89.6% / extra 12.8%; matched bias -0.011R [-0.025, +0.002]; level -0.016R setup / -0.024R trade-weighted
(pessimistic, 35% of setups optimistic); Pearson 0.990, Spearman 0.977, sign 95% (clean: 87.4% / 17.1%, 0.987, 89%).

Speed (lone setup, shared machine load ~15 on 4 cores): 43 s wall / 13.6 CPU-s mean per setup-session -> 60
sessions ~43 min wall (contended) / ~14 CPU-min; frame store ~100-220 s per session (contended), shared by all setups.

Configurations: step 1 = 4 predictors x 4 kappas (16, selection) + 1 scored + 7 m-curve points x 2 + VQ secondary
(16+1) + D0 secondary (3); step 2 = 54 screen rows (FASTSIG 3 modes x 3 k x 6 thresholds where data exist + live-only
comparator) — every row in step2_funnel.csv. Files: step1_results*.json, step1_rows*.csv, step1_d0.json,
step2_results.json, step2_funnel.csv, step2_screens.csv, step2_baselines.json, step2_fidelity_per_setup.csv,
population.csv, tasks in runs/.
