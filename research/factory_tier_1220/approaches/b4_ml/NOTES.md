# b4_ml: machine-learning early call (REMOVE / CONTINUE / LEVERAGE) at session 15 / 20

*Educational only - not financial advice.* Research only: no config, rule or setup change, no orders, no PRs. LOCKED/ was never opened.

## Short answer
The machine-learning models (a regularised multinomial logistic, shallow gradient boosting, and ridge-then-threshold)
**did not beat "call everything REMOVE"**. In honest nested cross-validation they never got a single truly CONTINUE or
LEVERAGE setup right (0 of 10 at session 15, 0 of 5 at session 20). The final frozen model calls **every TEST setup
REMOVE**, so on TEST it will score the same as B2 "most common tier". There is too little data for ML: 54 TRAIN setups
have at least 8 sessions after session 15, and only 10 of them are non-REMOVE. 96% is not reachable this way today.

## What was done
- **Training data.** I extended the 10 official TRAIN labels to every TRAIN setup that has at least 8 live sessions
  after session k. Each label uses the future window k+1..min(W, sessions available), with the same tier rule, and is
  built from `live_lots_open_k{k}.parquet` (TRAIN groups only). That gives 54 rows at k = 15 (44 REMOVE / 8 CONTINUE /
  2 LEVERAGE) and 21 rows at k = 20. On the official panel rows, the extended labels match `labels_train.csv` exactly
  (0 mismatches).
- **Features.** Three small sets:
  - F1: live wo_best, live avg, live day t, side.
  - F2: F1 plus the 2-year backtest avg, the 2-year replay avg, and has-flags.
  - F3: F2 plus last-5 avg, trades per session, cost R, share after 12-02, green %, and the replay avg (>= 10 lots).
- **Grid.** 51 configurations per (k, W):
  - logit: 3 feature sets x C {0.01, 0.03, 0.1, 0.3, 1} x class weight {none, balanced};
  - GBM: depth {1, 2} x {40, 120} trees, lr 0.05, subsample 0.8, leaf >= 5;
  - ridge-then-threshold: alpha {1, 10, 100}.
  - Avg R is a ridge regression on the future avg in every config.
- **Runs.** The grid was run for 6 (k, W) cells, which is 306 config-cell runs. An earlier aborted run used GBM {50, 150}
  trees, adding 12 more configurations. Its results were never completed and never used. **Configurations tried: 63
  distinct, 318 config-cell runs.**
- **Nested family-grouped CV.** The outer loop leaves one family group out. The inner loop uses grouped 5-fold CV on the
  rest to pick the configuration, by highest hit rate, with ties going to the smaller avg R error. The final model
  (`predict.py`) uses the same inner rule on all TRAIN data.

## Nested-CV results (TRAIN only; panel = the official TRAIN setups of that panel)
"Right" = how often the call was right. "Avg R error" = how far the predicted avg R per trade was from what happened.

| call at | window | ML right | record so far (B1) | call all REMOVE (B2) | shrunk score (B3) | ML avg R error | ML CONTINUE/LEVERAGE right |
|---|---|---|---|---|---|---|---|
| 15 | 16-33 (10 setups) | 70% | 60% | 70% | 60% | 0.123 | 0/3 |
| 20 | 21-33 (10) | 80% | 60% | 80% | 60% | 0.134 | 0/2 |
| 15 | 16-35 (7) | 71% | 57% | 71% | 57% | 0.137 | 0/2 |
| 20 | 21-35 (7) | 86% | 57% | 86% | 57% | 0.120 | 0/1 |
| 15 | 16-28 (21) | 76% | 71% | 81% | 71% | 0.188 | 0/4 |
| 20 | 21-28 (21) | 67% | 62% | 71% | 62% | 0.224 | 0/6 |
| 15 | extended (54) | 76% | 72% | 81% | 74% | 0.156 | 0/10 |
| 20 | extended (21) | 67% | 67% | 76% | 67% | 0.216 | 0/5 |

- **Against each bar:** ML beats "record so far" and the shrunk score by about 5-20 points, and has a smaller avg R
  error. It never beats "call all REMOVE", and is sometimes worse.
- **CV spread** across the 51 configurations (non-nested leave-one-group-out, optimistic):
  - k15 -> 33 panel: 30% to 90%, median 70%;
  - k20 -> 33 panel: 50% to 90%, median 80%.
  - The best single config looks better only because it was picked after the fact.
- **Rank correlation:** the predicted avg R barely ranks the future (rho about -0.1 to +0.1 at k15, and negative at k20).
- **Chosen final configs (`chosen_configs.json`):**
  - k15 -> 33/35: GBM depth 2, 40 trees, F1.
  - k20 -> 33/35: ridge-then-threshold on F1.
  - k15 -> 28: ridge F3. k20 -> 28: GBM depth 1, F1.
  - Every TEST setup is predicted REMOVE.

## Plain words for the owner
- With today's data, a learned formula behaves like "assume a new setup will be a REMOVE". That call is right about 3
  times in 4 on these panels, because most setups old enough to be judged really were REMOVE.
- It cannot yet tell the rare CONTINUE / LEVERAGE setups apart in advance.
- The early live record and the backtest numbers carry almost no signal about sessions 16-33 for those setups.
- What would help is more labelled setups, especially non-REMOVE ones. The 19+ setups that started with Session replay
  from 11-17 reach 33 sessions from mid-January, and replay inside the first 15 sessions can then be tested properly.

## Limits
- TRAIN is tiny: 10 official panel setups, and 54 extended rows with only 10 non-REMOVE. The extended labels use
  shorter windows (8-18 future sessions) for many rows.
- It is a survivor panel.
- ARENA-U2 (12-02, -2R per-setup stop) falls inside most future windows.
- The TEST set has 6 setups at 33 sessions. Even 6/6 has an exact 95% CI of 54-100%.

## Files
- `predict.py` (+ `common.py`): reads inputs_k15/k20, writes the outputs below. Run: `python predict.py`.
  - `predictions_k15.csv` / `predictions_k20.csv`: W = 33, columns setup, k, W, pred_tier, pred_avg_r, p_remove,
    p_leverage, split.
  - `preds_score.csv`: score.py format, all W.
  - `chosen_configs.json`.
- `cv.py <k> <W>`: nested CV.
  - `cv_log_k*_w*.txt`, `cv_summary_k*_w*.csv`: results.
  - `cv_configs_k*_w*.csv`: per-config spread.
