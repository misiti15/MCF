# b5_peer: calling a setup from its "peers" (FT2 swarm, 2026-12-20)

*Educational only - not financial advice. This is research only: no config, rule or setup was changed, no orders were placed and no PR was opened. LOCKED/ was never opened, and the locked 2024-11..2025-02 block was not touched.*

## The idea in plain words
When a setup reaches its 15th (or 20th) live session, look at its "card":
- avg R
- avg R without its best day
- day t
- avg R over its last 5 sessions
- trades per session
- its backtest (the 2-year backtest rerun, or the scaled 2-year replay when the rerun is missing)
- optionally its side and family group

Then find the 3 TRAIN setups whose cards at the same point looked most like it, and look at what those peers did over their next sessions. Their outcome is the call: a vote on REMOVE / CONTINUE / LEVERAGE, and an average of their future avg R per trade (blended 30% with the setup's own record so far).

Peers come only from TRAIN, and never from the setup's own group, so twins and copies cannot leak into the call.

The peer pool includes the TRAIN setups that have at least 8 future sessions, not only the 10 that reached 33 sessions. That gives 54 peers at k = 15 and 21 at k = 20. A peer with a shorter future counts a bit less.

## Result (TRAIN, leave-one-family-out CV; the TEST score is for the synthesis agent)
How often the call was right, and how close the predicted avg R was (MAE, R per trade):

| call at | window | b5_peer (CV-best config) | **b5_peer, honest (nested)** | B1 record so far | B2 call everything REMOVE | B3 shrunk score |
|---|---|---|---|---|---|---|
| 15 | 16..33 (10 setups) | 8/10 = 80%, MAE 0.130 | **6/10 = 60%**, MAE 0.167 | 60%, 0.200 | 70%, 0.098 | 60%, 0.134 |
| 20 | 21..33 (10) | 80%, 0.139 | **80%**, 0.138 | 60%, 0.245 | 80%, 0.111 | 60%, 0.170 |
| 15 | 16..35 (7) | 86%, 0.127 | 57%, 0.192 | 57% | 71% | 57% |
| 15 | 16..28 (21) | 81%, 0.214 | 81%, 0.239 | 71% | 81% | 71% |
| 20 | 21..28 (21) | 67%, 0.250 | 67%, 0.248 | 62% | 71% | 62% |

What the table shows:
- **The peer method is "call everything REMOVE" in disguise.** Across all 768 configurations, 99% of its calls are REMOVE. That is because about 80% of the peers really did end up as REMOVE, so almost every neighbourhood votes REMOVE.
- The CV-best config beats B2 at k15->33 by exactly one setup. It calls RW6-ns2-up3-short-FD CONTINUE, which was right. But when the config is chosen without seeing RW6's family (nested CV, the honest number), that call goes away and the hit rate drops to 60%. That is **below** B2's 70%.
- At k = 20, and on the 28-session panel, it only ties or trails B2.
- **It never got a truly LEVERAGE setup right**, and it got only 0-1 of the truly CONTINUE setups. The future winners in TRAIN (MF1-945, RW6, RW7, NS4, ST1, CWT14-orl) all looked like losers at session 15 or 20. Their nearest peers were losers that kept losing.
- The predicted avg R is no closer than B2's "everyone gets the median" (MAE 0.13-0.17 against 0.10-0.11). The rank correlation with the future is weak and unstable: +0.15 to +0.31 on the 33/35 panels, and -0.66 to -0.20 on the 28 panel.
- **96% is not reached, and nothing here suggests it can be reached from early-live peers.** With 6 TEST setups, even 6 of 6 has an exact 95% CI of 54-100%.

## Frozen config (predict.py)
K = 3 nearest peers, uniform weights. Features: the five live-card items plus the backtest, robust-scaled on TRAIN. There is no side or family penalty: those were tried, and they did not help. Tier = peer vote with a light prior from the pool's base rates. Predicted avg R = 0.7 × the peers' future avg + 0.3 × the setup's own avg so far. The config is cfg 75 in cv_grid.csv.

**Configurations tried: 768.** The grid was:
- K: 3, 5, 8, 12
- features: record / + backtest / + date
- side penalty: 0 / 1
- family penalty: 0 / 1
- peer pool: full window only / >= 8 future sessions
- weights: uniform / distance
- tier rule: mean / vote
- own-record blend: 0 / 0.3

Choosing the best of 768 configs on 10-21 setups is very optimistic. That is why the nested number is the one to trust.

## Files
- predict.py writes predictions_k15.csv and predictions_k20.csv. Each row is one setup and one window W (28 / 33 / 35), with these columns:
  - setup, k, W, pred_tier, pred_avg_r, p_remove, p_leverage
  - p_continue and pred_wo_best
  - tier and pred_avg (copies of pred_tier and pred_avg_r for scripts/score.py)
  - split and peers

  TRAIN rows are out-of-family predictions. TEST rows use only TRAIN peers.
- peerlib.py: the method. cv.py: the grid and the CV.
- cv_grid.csv: every config with its scores. cv_preds.parquet and cv_nested.parquet: the CV predictions. cv_summary.json. train_cv_score.csv: scripts/score.py run on the TRAIN-CV predictions.
- Label check: my future records rebuilt from the TRAIN lots match labels_train.csv exactly (76 cells, max difference 2e-16).

## Caveats
- The panel is tiny: 10 setups at >= 33 sessions, and LEVERAGE is empty at k15->33.
- It is a survivor panel: only setups that reached 33 sessions are in it.
- ARENA-U2 (the -2R per-setup stop from 12-02) falls inside most future windows but in few input windows. Peers' futures and the target's future share the same calendar.
- Session replay and shadow are not in the peer card. They could not be: 1 of 16 panel setups has any by session 15.
- B2's MAE uses the TRAIN median in-sample, which flatters B2 slightly.
- The useful finding is negative. At sessions 15-20, setups that later recover look just like setups that keep losing, both on their own record and next to their nearest peers. An early "remove" call from peers is about as good as the base rate, no better.
