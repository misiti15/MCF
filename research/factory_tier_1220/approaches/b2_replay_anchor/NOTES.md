# b2_replay_anchor — does adding Session replay to the first 15 / 20 live sessions sharpen the early call?

*Educational only - not financial advice.* Research only: no config / rule / setup change, no orders, no PRs.
LR8 costs; R per trade; session = active live day; locked block (2024-11..2025-02) and ft2/shared/LOCKED never opened.

## The idea
At live session k (15 or 20), mix the setup's live record with its **Session replay on or before day k**. Replay R gets a
0.05R haircut (measured replay optimism of about +0.03R plus the standard +0.02R) and counts as half a trade. Then pull the
estimate toward the typical future of TRAIN setups (shrink strength 400 trades) and call REMOVE / CONTINUE / LEVERAGE.
The hope was that replay adds reps and steadies the estimate.

## What actually happened (plain words)
1. **Replay adds no extra sessions.** Across every TRAIN setup, the Session replay up to day k covered only days the setup
   *already traded live*: 0 extra days at k = 15 and at k = 20 (122 and 68 shared days). Replay is run "as traded per
   account", so it re-plays the same sessions with slightly different fills. It does not add independent reps.
2. **Replay is a bit optimistic.** On the same days, replay beat live by +0.03R per trade at k15 and +0.04R at k20 (pooled).
   The trade count matched closely (median 1.0-1.02 replay trades per live trade).
3. **The early record (live, replay, or both) points slightly the wrong way.** On TRAIN, the rank correlation between the
   first-k avg R and the next sessions' avg R was negative: live -0.15, replay -0.19 (24 setups, k15). Adding replay made
   the ranking marginally worse, not better.
4. **Best setting = almost no trust in the early record.** Family-grouped CV picked heavy shrinkage. The result calls nearly
   everything REMOVE, which is the same as the "call everything REMOVE" bar (B2).

## CV scores inside TRAIN (leave-one-family-out; chosen setting kappa 400, replay weight 0.5, haircut 0.05)
| panel | call at | how often right | right on truly CONTINUE / LEVERAGE | avg R error | record so far (B1) | call all REMOVE (B2) |
|---|---|---|---|---|---|---|
| >= 33 sessions (10) | 15 | 70% | 0 of 3 | 0.125 | 60% | 70% |
| >= 33 sessions (10) | 20 | 80% | 0 of 2 | 0.168 | 60% | 80% |
| all TRAIN with >= k+5 sessions (65), future = up to session 33 | 15 | 80% | 0 of 13 | 0.167 | — | 80% (constant) |
| same, only setups that HAVE replay by day k (24) | 15 | 67% | 0 of 8 | 0.215 | — | 67% |

In plain words: the method is right as often as "call everything REMOVE" and never better. It gets none of the setups
that turned out CONTINUE or LEVERAGE. Its avg R error is a little *worse* than B2's TRAIN median (0.125 vs 0.098 at k15).
**It does not reach 96%, and it does not beat B2.**

## Predictions written
- `predictions_k15.csv` / `predictions_k20.csv` (setup, pred_tier, pred_avg_r, p_remove, p_leverage) for every input row.
  At k15, 128 of 129 rows are called REMOVE (1 CONTINUE); at k20 all 84 are REMOVE. All 6 >= 33 TEST setups are REMOVE.
- `predictions_long.csv` (setup, k, W, tier, pred_avg) for `scripts/score.py` (W = 28 / 33 / 35).
- In-sample TRAIN score on the official labels: `score_train_insample.csv` (same hit rates as B2).

## Configurations tried
180 grid configs (90 per k: shrink 0/50/150/400/1000/none x replay weight 0/0.5/1 x haircut 0/0.05 x REMOVE cut
-0.05/-0.10/-0.15), plus 2 side checks (replay-minus-live gap as a signal: rank corr -0.05 at k15 and +0.27 at k20 on
24 / 11 setups, i.e. noise). Total **182**.

## Honest limits
- Only 1 of the 6 >= 33 TEST setups (and 0 of 10 TRAIN) has any replay by session 15, so on the official panel this
  approach is the live-only shrunk estimate. The replay part was judged only on pseudo-labels: TRAIN setups whose future
  runs up to session 33 or to 12-18 (median 11 future sessions at k15).
- Future windows straddle ARENA-U2 (12-02, the -2R per-setup stop). LEVERAGE is empty at k15 -> 33.
- **What would make replay useful:** replay on days the setup did NOT trade live. That means replaying benched days,
  and the days before admission, over the same calendar window. Only that kind of replay adds independent reps. Today's
  as-live cache does not do it.

Files: pseudo.py (pseudo-label builder), cv.py (grid + CV, cv_grid.csv), predict.py.
