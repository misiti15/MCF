# FASTVAL round 4 / CTRLVAR — variance reduction with the baseline panel + sequential stopping

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Nothing
written in /home/user/MCF. Locked block 2024-11-01..2025-02-28 never read (the factor fetch skipped it). LR8 costs in
every R number. Pre-registered in PREREG.md before any adjusted score was computed. Data labels (owner glossary): Live
= journal run 1, all 10 accounts incl. Graveyard, 10-06..12-21; Session replay = r1/livepath calibrated as-traded
(11-17..12-17), frozen VA r - 0.036R; FASTSIG = r3/walkfwd lone runs (P1). Factor data = Alpaca daily bars (800
most-traded live symbols + SPY/QQQ/IWM + 11 sector SPDRs) and SPY 5-minute bars, GET only.*

## Verdict: FAIL (pre-registered pass test fails on all three parts)

| pass-test part | needed | result (factor set MP, scored setups) |
|---|---|---|
| SE cut of a setup's avg R (Live, day-clustered bootstrap) | >= 30% | **16%** pooled, 14% median (143 setups) |
| dAUC (adjusted Live - raw Live) on later "avg R w/o best day > 0" | CI > 0 | **-0.026 [-0.158, +0.133]** (CI includes 0) |
| false-PASS of adjusted <= raw | yes | **no: 33.7% vs 20.1%** |

Plain words: the market day and the panel's same-day R explain only about a quarter of the day-to-day variance of a
setup's R (implied pooled R^2 ~0.28), so the noise shrinks by ~15%, not 30%+. Worse, "adjusting" a setup's avg R to a
long-run average day moves it by a median 0.11R and flips its sign on 25% of setups, because most setups only fire on
particular kinds of days (gap-down shorts on gap-down days). That day-selection is part of the setup, not noise, so the
adjusted score predicts later live results WORSE than the raw score.

## Step 2 — SE cut (B = 200 day-clustered bootstrap, betas refit per draw; setups with >= 10 active days)
lambda (setup-beta shrink) chosen on GEN selection setups, Live <= 12-03, by leave-one-day-out MSE: MP inf (= family
beta only), M inf, P 10, DT inf (out/step2_results.json `lambda_grid_LODO_wmse`; all 28 cells reported). LODO MSE
MP 0.339 vs 0.465 with no adjustment — the factors do carry real day information.

| source | factor set | setups | median SE cut | pooled SE cut | share >= 30% | share worse | sessions to match 15 / 20 | median abs shift adj-raw | sign flips |
|---|---|---|---|---|---|---|---|---|---|
| Live | MP | 177 | 14.3% | 15.2% | 19% | 28% | 11.0 / 14.7 | 0.107R | 25% |
| Live | M | 177 | 14.5% | 14.3% | 17% | 28% | 11.0 / 14.6 | 0.108R | 24% |
| Live | P (panel only) | 177 | 6.5% | 13.8% | 14% | 31% | 13.1 / 17.5 | 0.036R | 11% |
| Live | DT | 177 | 14.4% | 15.8% | 21% | 29% | 11.0 / 14.6 | 0.113R | 25% |
| Session replay | MP | 66 | 21.3% | 17.7% | 35% | 29% | 9.3 / 12.4 | 0.104R | 26% |
| Session replay | M / P / DT | 66 | 18.7 / 15.6 / 19.2% | 16.8 / 16.0 / 17.8% | | | | | |
| FASTSIG | all | 1 | n/a (only 1 setup has >= 10 FASTSIG days) | | | | | | |

Scored-only (non-selection) Live MP: 143 setups, pooled cut 16.1%, median 14.0%. GEN Live MP: 62 setups, pooled 12.7%.
By family (Live MP, pooled): L3 61% (8 setups), RW 26% (13), MF 12%, NM 13%, ST 13%, GEN 13%, CWT14 9%, NS 6%,
CWT09 6%, CWT05 4%. Session replay: L3 70%, RW 39%, NM 32%. So the cut is real only for the gap/market-driven L3 and RW
families. "Sessions to match" = G x (SE_adj/SE_raw)^2, median: 15 live sessions -> ~11, 20 -> ~15 (a ~25% saving in
SE terms), but only if the adjusted point estimate were unbiased, which step 3 shows it is not.

## Step 3 — forward test (D = 11-26, 12-03, 12-10; Live after D to 12-21)
335 setup-date rows (98 GEN selection rows, 237 scored rows from 98 setups). kappa 0.25 for every predictor (chosen on
selection rows). Day-clustered bootstrap B = 500 (sessions resampled, all betas refit).

| predictor (scored, MP) | Brier | AUC T1 | false PASS | Spearman | sign | AUC FOOTRACE keep | AUC BAR2 |
|---|---|---|---|---|---|---|---|
| (a) raw Live <= D | 0.210 | 0.529 | 20.1% | 0.19 | 65% | 0.73 | 0.96 |
| (a*) adjusted Live <= D | 0.236 | 0.496 | 33.7% | 0.01 | 53% | 0.63 | 0.85 |
| (c) Live + raw Session replay (walkfwd c2) | 0.203 | 0.583 | 19.6% | 0.25 | 66% | 0.73 | 0.95 |
| (c*) Live + adjusted Session replay | 0.232 | 0.535 | 33.2% | 0.06 | 54% | 0.63 | 0.85 |

Bootstrap, adjusted minus raw Live (MP): dAUC -0.026 [-0.158, +0.133], dBrier +0.015 [-0.030, +0.055], dfalse-PASS +0.041
[-0.077, +0.151], dSpearman -0.082 [-0.273, +0.137]. Adjusted replay pooling vs raw replay pooling (C - c): dAUC -0.029
[-0.156, +0.127]. (In the point-estimate (B=2) check of the same code the CI looked tight and negative; with B = 500 day
resampling it is wide. The direction is consistently worse, never better.)

Other rows (out/step3_results_*.json): GEN scored (75 rows) a 0.583 vs a* 0.411 AUC; OLD8 hold-out (20 rows) a 0.253 vs
a* 0.110 (both below chance — live itself does not forecast these 8). Secondary target = ADJUSTED later live: a* AUC
0.724 vs a 0.546 — but that target is adjusted with the same family betas, so part of this is mechanical coupling, not
foresight; it does not change any decision that uses raw R. Factor sets M / P / DT: same picture. AUC a* / a: M 0.515 / 0.529, P 0.457 / 0.529, DT 0.489 / 0.529; false PASS a* 31.7% / 27.1% / 36.2% vs
20.1%; every dAUC CI includes 0 (M [-0.155, +0.138], P [-0.112, +0.044], DT [-0.154, +0.120]).

## Step 4 — sequential stopping on real Live session paths (rule-24/26 guardrail item: needs the owner's yes)
Selection (GEN selection setups, paths and truth cut at 12-03, utility = correct - 2 x false PASS - 2 x winners lost)
chose adj_prior (n_min 3, p_kill 0.20, p_adv 0.80), raw_prior (3, 0.05, 0.80), adj_flat (5, 0.10, 0.90); 81 grid
cells reported. Scored once on 171 non-selection setups to 12-21. Truth = later live avg R w/o best day > 0 (>= 3 later
sessions, >= 10 later lots).

| rule (171 scored setups) | verdicts | judged | accuracy | kills / advances | false PASS (rate) | winners lost | median sessions to verdict | slot-sessions per correct | R freed (later live R of killed, sign flipped) |
|---|---|---|---|---|---|---|---|---|---|
| KILL-EVERYTHING (base rate) | 171 | 158 | **91.1%** | 171 / 0 | 0 | 14 | 1 | 1.2 | +5,651R |
| FOOTRACE-EXIT | 67 | 44 | 84.1% | 67 / 0 | 0 | 7 | 15 | 81.8 | +1,160R |
| C3-BAR2 advance | 2 | 2 | 0% | 0 / 2 | 2 (100%) | 0 | 18.5 | – | 0 |
| CURRENT (FOOTRACE + BAR2) | 69 | 46 | 80.4% | 67 / 2 | 2 (100%) | 7 | 15 | 80.3 | +1,160R |
| FIXED 15 days / 30 trades | 126 | 99 | 83.8% | 114 / 12 | 8 (100% of judged advances) | 8 | 15 | 27.8 | +2,110R |
| SPRT adjusted + family prior (PRIMARY) | 166 | 143 | 69.2% | 128 / 38 | 32 (91%) | 12 | 3 | 6.7 | +3,202R |
| SPRT raw + family prior | 162 | 142 | 84.5% | 143 / 19 | 12 (80%) | 10 | 3 | 6.2 | +4,089R |
| SPRT adjusted, flat prior | 132 | 114 | 72.8% | 98 / 34 | 24 (100%) | 7 | 6 | 17.7 | +2,657R |

GEN scored (28): kill-everything 92.9%, SPRT raw 88.5%, SPRT adjusted 85.2%. OLD8 hold-out (8): kill-everything 87.5%,
SPRT raw 100% (8 kills), SPRT adjusted 50%. The adjusted score makes the stopping rule worse: it advances 38 setups,
32 of them later losers. Every rule's advances are mostly later losers (80-100%); no rule beats kill-everything on
accuracy, because ~91% of setups are later losers in this window. Winners lost by every rule are listed with best-day
share and day t in out/step4_results.json (e.g. SPRT adjusted kills NM-RWR4-ns2-up3-qqqup-slopedn-short: later w/o
best +0.43R, best-day share 48%, day t 2.11; NM-RWN3-ns3-spyup-early-short +0.29R, 54%, 2.36). The +5,651R
kill-everything figure is mostly Graveyard and testing losers' later R; it is the base-rate row, not a proposal.

## Shared scorer (baseline/score_method.score_setup_level), 8 hold-out setups
Same window: adjusted Live vs raw Live Pearson 0.61, sign 75%, level +0.063R (the adjustment itself, not an error of
a fast engine). Forward (Live <= 12-03 vs Live 12-04..12-21, 6 scorable): raw Pearson -0.45 / sign 33%; adjusted -0.56
/ 0%. Calibration 16 forward: raw 0.17 / 75%, adjusted -0.15 / 38%.

## Bars restated (forward-verdict accuracy and sessions-to-verdict)
- B1 (forward verdict agreement vs raw live): FAIL — adjusted AUC 0.496 vs raw 0.529, dAUC -0.026 [-0.158, +0.133].
- B2 (level): adjusted estimates shift by a median 0.11R per setup; level vs later live -0.033R (raw -0.095R; both
  pessimistic vs later live in this window). Not a pass: the shift is setup-specific and flips signs.
- B3 (forward rank / sign): FAIL — Spearman 0.01 (raw 0.19), sign 53% (raw 65%).
- B4 (speed / sessions-to-verdict): the computation is seconds per setup (step 3, 335 rows x 4 predictors in ~4 s;
  bootstrap B=500 ~25 min for all). SPRT reaches verdicts after a median 3 sessions vs 15, but its accuracy (69-85%) is
  below the kill-everything base rate (91%). Not a usable speed-up.

## Configurations tried (all reported)
Step 2: lambda 6 + none x 4 factor sets = 28 selection cells; SE cut 3 sources x 4 factor sets = 12. Step 3: 4 factor
sets x 4 predictors x 4 kappas = 64 selection cells; scored rows per factor set (overall, adjusted target, per D, GEN,
OLD8, replay subset). Step 4: 27 grid x 3 scores = 81 selection cells + 3 chosen SPRTs + 5 fixed rules, on 3
populations. Shared scorer: 8 rows. Total ~200 evaluated configurations.

## What this teaches (for the next round)
1. The noise is mostly idiosyncratic. Market + panel factors explain ~25-30% of daily variance for Live and Session
   replay alike; only L3 (61%) and RW (26%) are strongly market-driven.
2. Control variates need the setup's OWN expected factor exposure. Centring at the long-run average day is wrong for
   selective setups. The fix would be to centre each setup at the factor mean of its own trigger days over the 2-year
   history (factors only, from the 2-year screen's trigger calendar) — untested here.
3. Sequential stopping cannot beat the base rate when ~90% of candidates lose: a family prior helps kills (raw+prior
   kill precision 92%), but every "advance" rule is mostly false PASS. Speed of verdicts is limited by the scarcity of
   winners, not by the SE of the estimate.

Files: PREREG.md, scripts/ (fetch.py, factors.py, cv.py, step2.py, step3.py, step4.py, holdout_score.py),
data/ (factors.parquet, fastsig_lots.parquet; raw bar caches deleted), out/ (step2_results.json,
step2_per_setup.csv, step3_results_{MP,M,P,DT}.json, step3_rows_*.csv, step4_results.json, step4_verdicts.csv,
holdout_scorer.json, lambda.json).
