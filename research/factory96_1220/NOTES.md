# FACTORY96-1220: can a pre-live check match the 40-session verdict 96% of the time?

*Educational only - not financial advice. Research only: no config, rule, setup or account change, no orders.*

**Owner goal (12-20):** "find something ... that can achieve above 96% accuracy in vetting a setup with backtesting and
replays before live testing. Or incorporating, at most 5 live tests. This would be 96% as the same setup running for at
least 40 sessions."

## The answer, numbers first

**Not today, and not honestly measurable yet.** Nine approaches and three ensembles were tried. Together they cover
**4,121 configurations**: 4,118 inside the approaches and 3 pre-registered ensembles. Every TEST setup was scored once.

1. **Plain accuracy.** On the 9-setup W30 TEST panel, 4 rules scored 9/9 (100%): a2, a9, E2 and E3. "Always say BAD"
   scores 8/9 (89%).
   - All four 9/9 results rest on one setup, `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD`. It is GOOD at 30 sessions
     and **NOT GOOD at 40**. Against the owner's actual 40-session target, the same four rules score 1/2, while
     always-BAD scores 2/2.
   - The exact 95% CI for 9/9 is 66-100%. The gain over always-BAD has a CI of 0 to +33 points, which includes zero.
   - Each TEST setup was then scored at its longest window (25, 30 or 40 sessions; 17 setups, **0 GOOD**). No approach
     beats always-BAD's 100% there. The best clean results are 100% for a1, a6 and a7, but only because they never say
     GOOD. a9 and E1 reach 94%.
2. **Rejecting only.** The only kind of call that reaches 96% is a reject. In TRAIN cross-validation, a9's rules dropped
   about 40% of setups early (backtest plus up to 5 live sessions) at 94-100% reject precision, losing 0-1 of the 2-9
   GOOD setups per panel. On TEST every reject was correct: 6/6 on W25 at 35% coverage, and 2/2 on W30.
   - TEST cannot confirm this: every W25 and W40 TEST setup was BAD anyway. Always-BAD already scores 89-100% on these
     panels, so this is a few points above the base rate, not a breakthrough.
3. **The noise ceiling (a1).** A 40-session record is itself a noisy measure.
   - Run the same setup twice for 40 sessions and the two GOOD / not-GOOD verdicts agree only **86-91%** of the time.
   - Even a perfect-knowledge oracle scores 90-95% at W40, about the same as always-BAD.
   - So 96% agreement with a single 40-session verdict is **not reachable by any method**, except by calling almost
     everything BAD.
   - The reachable version of "96%" is: **"of the setups we reject early, at least 96% would not have been GOOD at 40."**
4. **What we can do now.** Nothing changes in the rules. The a9 reject tiers can be shown as a report-only
   "early-reject watchlist", scored prospectively as setups reach 40 sessions. Any real use (skipping or benching
   setups) conflicts with standing owner rules (see below) and needs the owner's yes.
5. **What would raise it, and when.** The main limit is the size of the 40-session panel, not the scoring method.
   - Today only 6 setups have 40 sessions (0 GOOD).
   - 26 have 30 or more sessions, so they reach 40 in about 10 sessions (around early to mid January). 61 have 25 or
     more, so they reach 40 in about 15 sessions (late January).
   - To show 96% against a 90% base rate needs roughly **150-200 setups with a 40-session record**. With 97% observed
     accuracy, the exact lower CI bound is 91% at 100 setups and 93% at 150.
   - Replay is not the bottleneck: on the same sessions it agrees with live 93-96% and has rho of about 0.94. Fixing
     replay further will not raise prediction of *future* sessions.

## How it was tested (PREREG.md, fixed before scoring)

- **Data:** the 294 setups with live records 2026-10-06..12-18 (46,192 live lots, LR8 cost basis, identical signals
  counted once, live run_id 1).
- **Split:** 262 TRAIN and 32 TEST setups, split by family group so twins and copies stay together.
- **Label:** GOOD = avg R without the best day > 0 over the first W active days.
  - The target window was 40 sessions, but only 6 setups have one (2 in TEST, 0 GOOD).
  - The scored panel is therefore **W30 TEST (9 setups, 1 GOOD)**, with W40 (2 setups) and W25 (17 setups, 0 GOOD)
    reported beside it.
- **Isolation:** approaches never saw TEST labels or the TEST live record beyond day 5. The locked block
  2024-11-01..2025-02-28 was never read.
- **Pass rule:** TEST accuracy >= 96% AND balanced accuracy > 0.5 AND GOOD recall > 0.

## Every approach

TEST = scored once by the synthesis lead. "Longest" = each TEST setup at its longest window: 17 setups, 0 GOOD, and
always-BAD scores 100%. Reject precision is the share of BAD calls that were truly not GOOD, shown with the share of
setups called BAD.

| approach | idea | configs | live sessions | TRAIN CV (approach's own) | TEST W30 acc (always-BAD 89%) | TEST W40 (2) | TEST W25 (17; always-BAD 100%) | longest | TEST W30 reject prec @ coverage | verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| a1 noise ceiling | side prior + backtest, P(GOOD\|edge) curve | 13 | 5 | W25 93.2% = trivial, AUC 0.63 | 89% | 2/2 | 100% | 100% | 89% @ 100% | ties always-BAD (never says GOOD); proves the 96% ceiling |
| a2 recent-window backtest | last 120 backtest sessions w/o best day + 5 live | 150 | 5 | W25 75.7% vs 91.9%, rho 0.47, reject 96% | **100%** | 1/2 | 88% | 88% | 100% @ 44% | 9/9 hangs on RW5-FD, which fails at 40 |
| a3 replay extended | Session replay as stand-in for live | 72 | 0 | W30 88.2% = trivial | 89% | 2/2 | 100% | 100% | 89% @ 100% | **leaky** (replay overlaps the label window); ties always-BAD |
| a4 hierarchical Bayes | family/mechanism shrinkage + 4 sources | 358 | 0 | W30 82% vs 88%, AUC 0.93 | 89% | 2/2 | 88% | 88% | 89% @ 100% | **leaky** (time leak); ranked the one GOOD setup last |
| a5 ML classifier | L2 logistic / trees / kNN, nested CV | 93 | 3 | 82.7% vs 93.3%, AUC 0.80 | 89% | 2/2 | 88% | 88% | 89% @ 100% | ties W30; 2 wrong GOOD calls on W25 |
| a6 robust backtest shape | w/o top days, bootstrap low bound, sibling plateau | 16 | 0 | W30 88.2% = trivial; shorts rho 0.48 | 89% | 2/2 | 100% | 100% | 89% @ 100% | ties always-BAD (never says GOOD) |
| a7 execution fidelity | does live trade like the backtest? first-5 execution profile | 19 | 5 | W25 93.2% = trivial, shorts rho 0.46 | 89% | 2/2 | 100% | 100% | 88% @ 89% | ties always-BAD; core idea did not hold |
| a8 regime match | backtest days weighted by SPY/VIX regime + decay | 70 | 5 | W25 54% vs 92%, rho 0.44 | 67% | 1/2 | 59% | 59% | 100% @ 33% | worse than always-BAD |
| a9 reject rules | REJECT_0 (long + bt w/o best <= 0), REJECT_5 (first-5 day t <= -1), ACCEPT_5 | 3,327 | 5 | W25 88.6% vs 93.2%; reject prec 94-100% at ~40% coverage | **100%** | 1/2 | 94% | 94% | 100% @ 22% | reject tier works on TRAIN; accept call fails at 40 |
| E1 rank-mean | mean percentile of a1, a2, a5, a6, a7, a8 | 1 | 5 | in-sample W25 88.6% | 89% | 2/2 | 94% | 94% | 100% @ 44% | ties W30; 1 wrong GOOD on W25 |
| E2 a9 reject + a2 pick | | 1 | 5 | in-sample W25 86.4% | **100%** | 1/2 | 88% | 88% | 100% @ 22% | same RW5-FD story |
| E3 strict agreement | a9 or E1-bottom-half reject; GOOD only if a2 AND a8 agree | 1 | 5 | in-sample W25 86.4% | **100%** | 1/2 | 88% | 88% | 100% @ 44% | same RW5-FD story |

**Configurations tried:** 4,118 across the 9 approaches plus 3 ensembles = **4,121**. The 7 verifiers added about 90
scoring slices (no new models). The full metrics, including CIs, balanced accuracy, GOOD recall and rank correlation, are
in `RESULTS.csv` and `ensembles/scores_all.csv`. Per-setup TEST calls are in `ensembles/test_calls.csv`.

**Ensembles.** The ensembles are parameter-free and their thresholds were fixed from base rates before scoring (see
`ensembles/ENSEMBLE_PREREG.md`). A full leave-family-out re-run of seven predict.py files was not done, because of the
memory and disk budget. Their TRAIN numbers are therefore in-sample diagnostics only.

## What held up and what did not

- **Held (weakly):**
  - For **shorts**, the shape of the 2-year backtest ranks later live results somewhat. In TRAIN CV, rho was 0.4-0.5
    for the last 120 sessions without the best day (a2), and 0.48 for the robust shape score (a6).
  - **Reject tiers** (a9) drop the clearest losers early. On TRAIN, 39% were dropped at W15 with 0 of 9 GOOD lost;
    TEST shows no failures, but it could not have shown any.
- **Did not hold:**
  - Nothing predicts longs.
  - The first 5 live sessions add almost nothing about later sessions (rho of about 0.01 on days 6-30). Their apparent
    value is overlap with the label window.
  - Regime weighting is beaten by a plain recent window.
  - ML adds nothing beyond simple rules.
  - Execution fidelity ("trades like its backtest") does not predict keeping the edge.
  - On TEST, ranking skill mostly vanished (W30 rho -0.23 to +0.84 across approaches, all CIs wide).
- **The -FD caveat.** The only TEST GOOD setup, and every correct GOOD call, is an -FD copy. Its design came from the
  same 2-year history that the backtest scores, so the backtest may be in-sample for it. With -FD setups removed,
  nothing is left to test.

## Which owner rules a real rule would touch (owner's yes needed; conflict check per CLAUDE.md 2026-11-19)

- **Rule 26 guardrail "early-kill verdicts (< 15 active days / 30 trades)":** REJECT_5 is a 5-session early kill. It
  conflicts directly, so it must be raised before any use.
- **FOOTRACE-EXIT and C3-ROT (no arena verdict before 15 active days and 30 trades):** same conflict.
- **SRCV1 (non-live sources weight 0, comparison only) and testing admission (2026-11-19, "backtests are not the final
  word"):** using REJECT_0 (backtest) to keep a setup out of live testing would make a non-live source decisive.
- **C3-BAR2 (promotion bar):** not touched. No approach can certify GOOD, so no part of the promotion standard should
  lean on these scores.
- **Playing time (2026-11-03):** if used at all, this is best as queue *priority* (who plays first when room binds), not
  benching.

## Recommended next steps (research only)

1. Add an "early-reject watchlist" (a9 tiers plus the E1 score) as a report-only column, and log its calls now.
2. Re-score once at about 40 sessions for the 26 setups now at 30 or more (around mid-January), then again in late
   January. Pre-register the reframed target: reject precision >= 96% at >= 30% coverage, on setups not used here.
3. Stop chasing replay fidelity for this goal. It is already high on the same sessions and cannot predict future
   sessions.

## Rule and config changes inside the label windows

LR8 re-costed basis 11-12, BRAKE-BURST 11-23, ARENA-U2 (-2R per-setup daily stop everywhere) 12-02, HALT-SCALE 12-03,
account moves 12-15 and 12-17. Labels mix results before and after these changes.

## Files

- `PREREG.md`: the pre-registration.
- `RESULTS.csv`: one row per approach.
- `chart1_test_accuracy.png`: TEST accuracy vs always-BAD and the 96% line, with exact CIs.
- `chart2_reject_curve.png`: reject precision vs coverage.
- `approaches/<key>/`: each approach's NOTES.md, predict.py and small parameter files. Large data such as
  bt_trades.parquet is not committed; the shared tables were built by shared/scripts (scratch).
- `ensembles/`: the ensemble pre-registration, scoring scripts, all scores and per-setup TEST calls.

*Educational only - not financial advice.*
