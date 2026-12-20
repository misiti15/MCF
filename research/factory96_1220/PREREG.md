# F96 pre-registration — vetting accuracy (fixed 2026-12-20, before any approach is scored)

*Educational only — not financial advice.*

**Owner goal (12-20):** a vetting rule using backtests and replays (optionally <= 5 live sessions) that agrees >= 96% with
the setup's verdict after >= 40 live sessions.

## Target and panels
- Primary label: `w40_good` (avg R w/o best day > 0 over the first 40 active days). Only 6 setups have 40 sessions
  (2 in TEST), so the **scored primary panel is W30 TEST (9 setups, label `w30_good`)**, with W40 TEST (2) and
  W25 TEST (17, `w25_good`) reported beside it. Secondary: 3-class `wW_verdict`; regression target `wW_avg`.
- Inputs allowed: features.csv (point-in-time), early-live e1..e5 (counts as "k live sessions", k <= 5),
  live_lots_open / shadow_lots_open for TRAIN. features_concurrent.csv only in a clearly labelled "replay-as-substitute"
  variant (not point-in-time; overlap with the label window reported).
- Each approach: fit / tune on TRAIN only (any CV inside TRAIN), freeze, write one prediction per TEST setup
  (P(GOOD), hard call GOOD/BAD, predicted avg R) plus the number of configurations tried. The synthesis agent scores
  TEST once. Never open LOCKED/.

## Metrics (all reported, TEST only for the headline; TRAIN-CV beside it)
1. Binary accuracy vs the GOOD label (W30 primary; W40, W25 beside).
2. Balanced accuracy (mean of GOOD recall and BAD recall).
3. Accuracy minus the trivial "always BAD" baseline (W40 100%, W30 88.5% all / 88.9% TEST, W25 95.1% all / 100% TEST).
4. Precision of reject calls = share of predicted-BAD that are truly not GOOD.
5. Recall of GOOD = share of truly GOOD setups called GOOD (an approach that never says GOOD scores 0 here).
6. Spearman rank correlation of the score with the window avg R (`wW_avg`), bootstrap 95% CI over setups.
7. MAE of predicted avg R vs `wW_avg`.
Plus: 3-class accuracy vs `wW_verdict`; number of live sessions used (0..5); configurations tried.

## Pass rule for the 96% claim
**Judged on TEST only.** An approach "meets 96%" only if TEST accuracy >= 96% AND it beats the trivial baseline
(balanced accuracy > 0.5 with GOOD recall > 0) — because always-BAD alone reaches 89-100% on these panels. With 9
TEST setups, 96% requires 9/9; any claim carries the exact binomial 95% CI (9/9 -> lower bound 66%). If the TEST panel
cannot resolve 96% from the baseline, the report says so plainly instead of claiming it.
