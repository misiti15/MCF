# a1_ceiling: the noise ceiling for "96% vetting" (F96 swarm, 2026-12-20)

*Educational only - not financial advice. Research only: no config, rule or setup change, no orders, no commits.
Data: the F96 shared TRAIN data only (labels_train.csv, live_lots_open.parquet restricted to TRAIN setups, features.csv).
LOCKED/ was never opened, and the locked block 2024-11-01..2025-02-28 was never read. R is LR8 R after costs (Live, run 1,
identical signals counted once). Rule changes inside the windows: LR8 basis 11-12, BRAKE-BURST 11-23, ARENA-U2 12-02
(-2R per-setup daily stop everywhere), HALT-SCALE 12-03, account moves 12-15 and 12-17.*

## Plain answer
**96% agreement with a 40-session verdict cannot be reached by any vetting method on this population, unless "96%" just
means "call nearly everything BAD".** The limit does not come from the backtest or the replay. It comes from the label:
a 40-session record is itself a noisy measure of a setup's true edge.
- **Perfect-knowledge oracle.** Suppose a method knew each setup's true edge exactly. Its accuracy against the realised
  40-session GOOD label (avg R w/o best day > 0) would be **95.1% / 91.0% / 89.7%**, for a true spread between setups
  (tau) of 0.04 / 0.11 / 0.18 R per trade. Always-BAD scores **95.1% / 89.8% / 82.7%** on the same populations. So even
  the oracle beats always-BAD by only 0 to 7 points, and it gets there by calling almost everything BAD (GOOD recall
  0-64%).
- **The same setup run twice.** Two independent 40-session runs of the *same* setup agree on GOOD vs not-GOOD only
  **86-91%** of the time (kappa 0.11-0.51). A GOOD verdict repeats only **15-61%** of the time. On the 3-class verdict
  they agree 80-87%. So "the same setup running 40 sessions" does not agree with itself at 96%.
- **A balanced population (half GOOD).** If half of all setups were truly GOOD, an oracle would score **64% / 77% / 84%**
  (tau 0.04 / 0.11 / 0.18). Today's ~90% "accuracies" are mostly the base rate.
- **Where 96% is reachable: precision of reject calls.** Rejecting the bottom half by score is right (truly not GOOD)
  96-98% of the time for an oracle. A method that knows only a backtest with rho 0.47 reaches 94-96% with 0 live
  sessions, and 97-98% once it adds 5 live sessions (simulation; see the caveat on live days below). **The honest
  96% target is "of the setups we reject early, >= 96% would not have been GOOD at 40 sessions", not "96% of all calls
  right".**
- **How good the edge must be.** P(GOOD at 40 | true edge) rises from 10% at -0.10R to 35% at 0.00, 50% at +0.025, 75% at
  +0.10 and **96% only at about +0.25R per trade**. On the other side, P(GOOD) is <= 4% at about -0.175R or below.
  The population averages about -0.16R, so roughly half the setups are confident rejects even for an oracle. A
  confident GOOD call needs an edge that almost no setup has shown.

## 1. How much of a setup's live record is real edge (TRAIN live lots, side-demeaned avg R per trade)
| measure | setups | value |
|---|---|---|
| observed spread of avg R between setups (SD), pre-ARENA (<12-02) / post / all | 131 / 67 / 170 | 0.247 / 0.184 / 0.212 |
| average sampling noise (day-clustered SE) | same | 0.198 / 0.225 / 0.183 |
| true spread tau, method of moments | same | **0.147 / 0 (negative) / 0.106** |
| odd vs even active days, correlation (pre / post / all) | 71 / 17 / 123 | **-0.32** / +0.51 / -0.12 |
| first half vs second half of active days (pre / post / all) | 71 / 16 / 120 | **-0.30 / -0.54 / +0.07** |
| pre-ARENA avg vs post-ARENA avg, same setup | 69 | **+0.31** (persistent tau 0.136, 95% CI 0.07-0.18) |
| tau that makes the simulated GOOD rates match the real ones (W30 11.5%, W25 4.9%) | - | about 0.04-0.11 |

Read: inside an epoch, a setup's first half tells nothing about its second half. The correlation is negative, which is
regression to the mean, matching rookie_1219 and rank15_1220. The only positive persistence measured is pre-ARENA vs
post-ARENA (r +0.31). Taken together, the true persistent spread is small, about 0.04-0.13R, against a per-setup noise of
about 0.2R over a 25-40 session window. The pre-ARENA odd/even negative correlation is significant (tau CI entirely < 0),
which points to day-level or regime effects that the simple model below does not capture. That would make the real
ceiling *lower*, not higher.

## 2. Simulation method (ceiling.py, retest.py)
- **Templates.** 104 TRAIN setups with >= 15 active days. Each simulated setup takes one template's real day structure
  (trades per day and day-level residual R, so fat tails and big days are kept) plus a true edge mu = side mean + tau·z.
- **Windows.** 40, 30 or 25 sessions are drawn with replacement. The labels are built exactly as in the shared build:
  wo_best by best day total R, day t, and the 3 classes.
- **Information levels.** The oracle sees mu. A backtest signal s has corr(s, mu) = rho in {0, .2, .36, .47, .6, .8}.
  Some runs add k = 0/1/3/5 first live sessions from the same window. A logistic fit on half of each simulated
  population, scored on the other half, approximates the Bayes-optimal call. Each cell uses 15-20k simulated setups
  (30k at W40).
- **Caveats.** (1) Days are drawn iid, so the simulation has no regime or market clustering. Real data has some, so true
  ceilings are lower. (2) In the simulation the first k live days carry the same edge as the rest. Real data shows early
  live does NOT carry forward (rookie_1219, rank15_1220), so the "+k live days" gains below are optimistic. The share
  they do carry is mostly mechanical: those days are inside the label window.

### Ceiling table, W40 (accuracy is at the accuracy-maximising threshold, so it never falls below always-BAD)
| tau | always-BAD | oracle acc | oracle best balanced acc | oracle AUC | bt rho .47, 0 live: AUC / bal | rho .47 + 5 live: AUC / bal | reject precision, bottom 50%: rho .47 0 live / +5 live / oracle |
|---|---|---|---|---|---|---|---|
| 0.04 | 95.1% | 95.1% | 0.60 | 0.63 | 0.56 / 0.54 | 0.78 / 0.72 | 95.8% / 98.7% / 96.9% |
| 0.11 | 89.8% | 91.0% | 0.76 | 0.84 | 0.68 / 0.63 | 0.80 / 0.73 | 94.4% / 97.2% / 98.0% |
| 0.18 | 82.7% | 89.7% | 0.84 | 0.92 | 0.70 / 0.65 | 0.84 / 0.76 | 90.7% / 96.2% / 98.3% |

W30 and W25 look the same, slightly worse (ceiling.json). Even with a backtest of rho 0.8 plus 5 live sessions, raw
accuracy never exceeds always-BAD by more than about 4 points (W40, tau 0.18: 87.1% vs 82.7%).

### Test-retest (same true edge, two independent windows)
| tau | W | GOOD rate | binary agreement | kappa | GOOD repeats | 3-class agreement |
|---|---|---|---|---|---|---|
| 0.04 | 40 | 5.4% | 91.1% | 0.11 | 15% | 86.7% |
| 0.11 | 40 | 9.8% | 86.9% | 0.28 | 36% | 81.8% |
| 0.18 | 40 | 17.4% | 85.8% | 0.51 | 61% | 80.2% |
| 0.11 | 30 | 10.9% | 85.6% | 0.25 | 33% | 78.9% |

## 3. Contender predictor (predict.py): side prior + short backtest + light live shrink
- **Rule.** Expected avg R = side mean (long -0.160, short -0.172). For a short with a 2-year backtest, use instead
  -0.136 + 0.93 × bt avg (bt clipped to ±0.5), capped at +0.05. Then shrink toward the first <= 5 live sessions' avg R
  with weight n/(n + 500), which is about 5-10% for a typical setup. p_good = P(GOOD at 40 | edge) from the simulated
  curve, averaged over an edge uncertainty of 0.08R. Label: GOOD if p >= 0.5, MIXED if p >= 0.15, else BAD (the 0.15
  cut was set by hand and not tuned). All parameters are frozen from the TRAIN fit, and the script reads only
  features.csv.
- **Configurations tried for the predictor: 12** = {side only, + short bt, + bt & live K=500, + bt & live K=2000} × edge
  SD {0.04, 0.08, 0.13}, plus 1 untuned MIXED cut, so **13** in all. The pick rule was lowest Brier (W25 + W30), with
  rank correlation as the tie-break. Brier was tied within 0.002 across nearly all configs.
- **Grouped 5-fold CV inside TRAIN (folds by group; chosen config bt + K500 + SD 0.08):**

| panel | setups (GOOD) | accuracy | always-BAD | AUC | Spearman with window avg R | MAE avg R | Brier (constant-rate Brier) | reject precision, bottom 50% |
|---|---|---|---|---|---|---|---|---|
| W25 | 44 (3) | 93.2% | 93.2% | 0.63 | +0.19 | 0.121 | 0.063 (0.064) | 95.5% |
| W30 | 17 (2) | 88.2% | 88.2% | 0.47 | +0.26 | 0.102 | 0.107 (0.104) | 87.5% |

  It never beats always-BAD on accuracy, which is what the ceiling predicts. Its value is in ordering (rho +0.19/+0.26)
  and in reject precision, and those gains sit inside the noise with 2-3 GOOD setups. Side-only gave rho -0.14/+0.08;
  adding the short backtest raised it to +0.05/+0.23. On 294 setups the rule calls 273 BAD, 18 MIXED and 3 GOOD.
  The 3 GOOD calls are NM-PM-gapdn-above-pdh-rvol-short and NM-RWN5-ns3-mon-weakrs-short and -WB3, all young shorts
  with a strong backtest.
- uses_live_sessions = the k (<= 5) of e_k used: 5 for most setups, fewer for setups with fewer live days.

## 4. What this means for the owner's question
1. The 96% target at 40 sessions is above what a 40-session record can confirm about itself. Better equations will not
   lift raw agreement far above the always-BAD base rate (89-95%).
2. A target that is reachable and useful: **reject precision >= 96%.** "Setups the vetting rejects before live are not
   GOOD at 40 sessions 96%+ of the time." That holds for the bottom half by a backtest-prior score (simulation 94-98%;
   TRAIN CV 95.5% at W25). Adding <= 5 live sessions helps the reject side most.
3. For GOOD calls: P(GOOD) reaches 96% only for a true edge of about +0.25R/trade. No vetting source here measures edge
   that precisely (tau about 0.04-0.13 against noise of about 0.2). Promising setups need live reps, not a better
   formula.
4. Re-measure when more setups reach 40 sessions (about 6 more weeks). The tau estimate and the pre/post-ARENA
   persistence (r +0.31) are the numbers that would move this ceiling.

Files: ceiling.py / ceiling.json (variance decomposition and 375 simulation cells: 5 tau × 3 W × (oracle + 24 info cells),
plus 3 balanced-world cells), retest.py / retest.json (10 test-retest cells, P(GOOD|mu) curve, chronological halves),
cv.py / cv_results.csv (12 predictor configs), predict.py, predictions.csv.
