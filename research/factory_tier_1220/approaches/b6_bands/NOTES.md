# b6_bands: simple decision bands for the call at session 15 / 20

*Educational only - not financial advice. This is research only. Nothing was changed in config, rules or setups. No orders were placed and no PR was opened. LOCKED/ was never opened.*

## What I tried
I tried readable rules an owner can apply by hand:
- REMOVE if the first-k live avg R without the best day is below X, and the backtest is below Y.
- LEVERAGE if the live day-t is above Z, the live avg R without the top 2 days is above 0, and the backtest agrees.
- CONTINUE otherwise.

The grid had 2,640 band configurations per k:
- 2 early-live measures (w/o best day, w/o top 2).
- 10 values of X, including "ignore live".
- 5 backtest sources (none, 2-year backtest rerun t, 2-year backtest rerun avg, 2-year replay sample w/o best day, bt1104 avg), with 4 values of Y each.
- 2 ways of treating a missing backtest.
- 4 values of Z.

I used 2 selection objectives: plain hit rate, and balanced recall (the average of "right when truly REMOVE / CONTINUE / LEVERAGE"). Total: 2,640 configurations x 2 k x 2 objectives = **10,560 configurations scored**. I also made one exploratory pass of 24 single features against the future avg R, and one revision after seeing TRAIN: a LEVERAGE band with fewer than 3 TRAIN setups borrows CONTINUE's predicted avg R.

**More training rows, still TRAIN only.** The 10-setup panel (>= 33 sessions) is too small to choose thresholds on. I rebuilt future labels from the TRAIN open lots for every TRAIN setup with at least 8 sessions after k. The future runs from session k+1 to min(its sessions, 33). My labels match labels_train exactly, checked on RW6-ns2-up3-short-FD. That gives 54 setups at k15 (44 REMOVE / 8 CONTINUE / 2 LEVERAGE) and 21 setups at k20 (16 / 4 / 1).

Settings were chosen by nested leave-one-family-out CV, with families = split groups. For each held-out family, the band was picked on the other families and then applied to the held-out one.

## Results (nested family-grouped CV inside TRAIN, honest)

| call at | rows | bands: how often the call was right | right when truly REMOVE / CONTINUE / LEVERAGE | avg R error | "call everything REMOVE" (B2) | "record so far" (B1) |
|---|---|---|---|---|---|---|
| 15, hit-rate objective | 54 | 80% | 43/44, 0/8, 0/2 | 0.146 | 81% | 72% |
| **15, balanced objective (shipped)** | 54 | **69%** | **31/44, 6/8, 0/2** | 0.146 | 81% | 72% |
| 20 (both objectives agree, shipped) | 21 | **62%** | 13/16, 0/4, 0/1 | 0.252 | 76% | 67% |
| 15, the 10 setups with >= 33 sessions | 10 | 60% | - | - | 70% | 60% |
| 20, the 10 setups with >= 33 sessions | 10 | 70% | - | - | 80% | 60% |

Plain words:
- **No band beat "call everything REMOVE" on how often the call was right.** When I chose the band for hit rate, the CV picked "call (almost) everything REMOVE". In other words, it rebuilt B2 and found no CONTINUE or LEVERAGE setup.
- When I chose the band to catch the keepers too, it caught **6 of 8 truly-CONTINUE** setups at session 15. Neither the record so far nor B2 catches any of them. The cost was wrongly removing 13 of 44 that truly were REMOVE, so overall accuracy fell to 69%.
- **The early live record did not earn a place in any band.** Every CV-chosen X was "ignore live". On these setups, sessions 1-15 rank sessions 16-33 slightly backwards: the Spearman of first-15 avg R w/o best day with the future avg R is -0.22 on 54 setups.
- The only inputs that leaned the right way were the **backtests**: 2-year backtest rerun t +0.42, 2-year replay sample w/o best day +0.36, bt1104 +0.35, each on 38-45 setups. Session replay and shadow cover too few of these setups at k to judge (14 setups, with negative correlations).

## The shipped bands (predict.py)

**At session 15:**
- Keep it (CONTINUE) only if its **2-year replay sample, without its best day, is -0.30R per trade or better**.
- Otherwise REMOVE. A setup with no 2-year replay counts as REMOVE.
- LEVERAGE if it also has live day-t above 1 over sessions 1-15 and a live avg R without its top 2 days above 0.

**At session 20:**
- Keep it (CONTINUE) only if its **2-year backtest rerun t-stat is -2 or better**.
- Otherwise REMOVE. A setup with no backtest rerun counts as REMOVE.
- LEVERAGE on the same live conditions as at session 15.

Predicted avg R is the TRAIN median future avg R of the band:
- k15: REMOVE -0.140, CONTINUE +0.001.
- k20: REMOVE -0.176, CONTINUE +0.195.

p_remove and p_leverage are each band's TRAIN tier shares with Laplace smoothing, measured in-sample.

On the panel with >= 33 sessions, k15, the shipped band (in-sample, so optimistic) was right 6/10:
- 4/7 truly-REMOVE setups.
- 2/3 truly-CONTINUE setups.
- Avg R error 0.101 (B2: 0.098).
- Rank correlation +0.45 (B1: -0.20).

## Honest limits
- **The 96% target is nowhere near reached.** Nested CV gives 62-69%, below "call everything REMOVE" at 76-81%. A 96% claim would need about 6/6 on TEST, and even then the exact 95% CI would be 54-100%.
- The augmented rows have shorter and right-truncated futures, ending 12-18. Most of those futures straddle ARENA-U2 (12-02). All setups share the same calendar.
- LEVERAGE is too rare to learn: 2 setups at k15 and 1 at k20. The bands never got one right in CV.
- Missing backtest = REMOVE is a design choice. It removes every setup without a 2-year replay (k15) or backtest rerun (k20).
- Replay and shadow could not be tested as early inputs, because they barely overlap sessions 1-15 of the setups that are old enough to label.

## Files
All files are in `/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/b6_bands/`:
- `augment.py`: builds `aug_train_labels.csv`.
- `search.py` and `search_bal.py`: the grid with nested CV, written to `cv_results.json` and `cv_results_balobj.json`.
- `predict.py`: the frozen bands, writing `predictions_k15.csv`, `predictions_k20.csv` and `preds_score.csv` (in score.py format, W = 28/33/35).
- `train_insample_scores.csv`: score.py on TRAIN, in-sample.
