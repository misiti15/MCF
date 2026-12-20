# a9_reject_rules — asymmetric vetting (F96 swarm, 2026-12-20)

*Educational only - not financial advice. Research only: no config / rule / setup change, no orders, no commits. LOCKED/ never opened; locked block never read.*

## The idea in plain words
Most setups end up BAD after 25-40 live sessions, so "always say BAD" is already right 88-100% of the time.
A 96% figure only means something if it comes with a useful job done. This approach therefore splits vetting into two calls:
- a **REJECT** call that has to be right at least 96% of the time ("we said BAD and it really is not GOOD"), while throwing out as few of the real GOOD setups as possible,
- an **ACCEPT** call that should be as precise as possible,
- and everything else is **undecided -> goes to live testing** (pred_label MIXED).

## Data used (TRAIN only)
- shared/features.csv (pre-live + early-live e1..e5) and shared/labels_train.csv. Nothing from LOCKED/, nothing from features_concurrent.csv.
- Because only 3 TRAIN setups are GOOD at 25 sessions and 2 at 30, I rebuilt the same label (avg R w/o best day > 0, LR8, same code path as build.py, verified 100% identical at W25/30/40) at **15 and 20 sessions** from live_lots_open (TRAIN setups only) to have more cases: W15 104 setups / 9 GOOD, W20 63 / 5, W25 44 / 3, W30 17 / 2, W40 4 / 0. Note: the first 5 sessions are inside every window, so the e5 rules partly "see" the label, most at W15.
- Selection: leave-one-group-out CV (groups = twins/copies/GEN batches from split.csv) of the whole selection procedure.

## Frozen rules (predict.py / rules.py)
| tier | rule | live sessions | label |
|---|---|---|---|
| REJECT_0 | long AND 2-year backtest avg R w/o best day <= 0 | 0 | BAD |
| REJECT_5 | day-clustered t of the first 5 live sessions <= -1.0 | 5 | BAD |
| ACCEPT_5 | short AND first-5 avg R > 0.2 AND first-5 avg w/o best day > 0.1 | 5 | GOOD (low trust, failed CV) |
| UNDECIDED | everything else | - | MIXED -> live testing |

## CV results (out-of-fold, TRAIN, grouped)
Selection rule that worked: among candidate rules, pick the widest one that loses **zero** GOOD setups on the training folds at W15/20/25. (Allowing 96% precision on the training folds instead overfit badly: out of fold it lost 6 of 9 GOOD at W15 and its precision fell to the always-BAD level.)

| reject rule (OOF) | W15 cov / prec / GOOD lost | W20 | W25 | W30 |
|---|---|---|---|---|
| REJECT_0 (pre-live) | 20% / 100% / 0 of 9 | 29% / 100% / 0 of 5 | 27% / 100% / 0 of 3 | 18% / 100% / 0 of 2 |
| REJECT_5 (5 live) | 29% / 100% / 0 of 9 | 30% / 95% / 1 of 5 | 32% / 93% / 1 of 3 | 24% / 100% / 0 of 2 |
| union | **39% / 100% / 0 of 9** | **43% / 96% / 1 of 5** | **39% / 94% / 1 of 3** | 29% / 100% / 0 of 2 |
| always-BAD precision | 91.3% | 92.1% | 93.2% | 88.2% |

- Chance of a random rejection of the same size losing no GOOD setup: W15 union 1.1%, W20 6%, W25 23%, W30 50%. So the signal is real at 15 sessions but the 25-30 session panels are too small to prove it.
- In-sample trade-off for the 5-session day-t threshold (all TRAIN): t <= -1.0 rejects 37-41% with 0 GOOD lost; t <= -0.5 rejects 61-65% and loses 1 GOOD (precision 96-98%); t <= 0 rejects ~70% and loses 2-4 (91-94%, no better than always-BAD).
- ACCEPT: best in-sample accept rule had 2 GOOD of 4 at W15, but out of fold the selected accept rule caught 0 GOOD in 5 calls. **No accept rule survived CV**; ACCEPT_5 is kept only so the output contains GOOD calls (p_good 0.17, not 0.5+).
- Pre-live alone cannot accept anything: every pre-live GOOD-side cut was no better than chance. The only pre-live signal is on the reject side, and it is really "long setups rarely finish GOOD" (0 of 29 longs GOOD at W20+ in TRAIN) sharpened by the backtest.

## What this means for the owner's 96%
- A 96%+ **reject** precision is reachable now with backtest + 5 live sessions, deciding about 40% of setups with ~0-1 GOOD setups lost in TRAIN CV. That is a time saver (fewer slots spent on clear losers), not a way to pick winners.
- **Picking GOOD setups at 96% is not reachable** with this data: no accept rule held up out of fold. Undecided setups (about 60%) still need the full live run.
- None of this is judged at 40 sessions: TRAIN has 4 such setups (0 GOOD). TEST scoring by the synthesis agent is the real check; the W30 TEST panel (9 setups) cannot statistically separate 96% from the always-BAD baseline.

## Predictions (all 294 setups)
REJECT_0 30, REJECT_5 67, ACCEPT_5 10, UNDECIDED 187 (TEST 32: 5 / 7 / 1 / 19). p_good per tier: rejects 0.027 (OOF, smoothed), undecided 0.124, accept 0.17. pred_avg_r = TRAIN mean window avg R of the tier (rejects -0.16 / -0.26, undecided -0.11, accept +0.04). uses_live_sessions = 0 for REJECT_0, otherwise the number of early-live sessions available (5 for almost all).

## Configurations tried
1,764 reject rules (single cuts + pairwise AND/OR on side, e3/e5 avg, wo_best, gross, day t, green, total, 2-year backtest, 2-year replay, bt_lab1104, parent record) + 1,561 accept rules (1-3 way ANDs) + 2 selection criteria (96% vs zero-loss) = **3,327**. Final choice made once, by the CV above.

## Caveats
- Tiny GOOD counts (9/5/3/2): every precision figure has a wide interval. The W15/W20 labels are proxies for the 40-session label; e5 overlaps them.
- Rule changes inside the label windows (LR8 11-12, BRAKE-BURST 11-23, ARENA-U2 -2R daily stop 12-02, HALT-SCALE 12-03, account moves 12-15/12-17) affect labels.
- Longs: rejection leans on "long" itself; the 2-year backtest was shown earlier (factory_1218) not to rank longs, so REJECT_0 is mostly a side prior.
- Files: rules.py, predict.py, params.json, predictions.csv, cv.py, final_cv.py, cv_results.json, scan.py, scan_train.csv, accept.py, build_ext.py, labels_ext_train.csv (TRAIN only).
