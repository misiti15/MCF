# FT2 pre-registration — early call at session 15 / 20 (fixed 2026-12-20, before any approach is scored)

*Educational only — not financial advice.*

**Owner goal (12-20):** for ANY new setup, good or bad, use backtests, replays and its first 15-20 live sessions to call
whether it should be REMOVED, CONTINUED or LEVERAGED, judged against what it actually does over its next sessions up to
33 (check: 35). Target: >= 96% of calls right.

## Primary target and panel
- Primary: **k = 15, W = 33, future record (sessions 16..33)**, tier REMOVE / CONTINUE / LEVERAGE (README thresholds).
  Also reported: k = 20 (21..33); W = 35 (check, 9 setups); W = 28 (robustness, 36 setups); full record 1..W (secondary,
  contains the inputs, labelled as such).
- Inputs: only `inputs_k{k}.csv` and the `*_open_k{k}.parquet` lots for the same k; anything else must be point-in-time at
  the setup's k-th live session. Predict each TEST setup from its OWN input row plus TRAIN data (never from another TEST
  row — twins in the same group would leak). Never open LOCKED/.
- Each approach: fit / tune on TRAIN only (CV inside TRAIN; the 28 panel and the open lots of shorter setups may be
  used as extra training data), freeze, write one prediction per TEST setup per (k, W): `setup,k,W,tier,pred_avg`, plus
  the number of configurations tried. The synthesis agent scores TEST once with `scripts/score.py`.

## Metrics (all reported; headline on TEST; TRAIN-CV beside it)
1. **Tier hit rate** over all setups in the panel ("how often the call was right").
2. **Hit rate within each true tier** (right when it was truly REMOVE / CONTINUE / LEVERAGE; n beside each).
3. **Avg R error (MAE)**: |predicted avg R − future avg R per trade| ("how close the predicted avg R was").
4. **Rank correlation** (Spearman) of predicted avg R with future avg R.
5. Each of 1-4 next to **B1 record so far, B2 most common tier, B3 C3-BAR2 shrunk score**, with **bootstrap-by-setup
   95% CIs** (2,000 resamples, seed 20261220) and the exact (Clopper-Pearson) 95% CI on the hit rate.
Plus: configurations tried; live sessions used (15 or 20); sources used and their coverage on the panel.

## How the 96% target is judged
- **On TEST tier hit rate, k = 15, W = 33** (k = 20 and W = 35 beside it). With 6 TEST setups, 96% means 6 of 6; the
  exact 95% CI for 6/6 is 54%-100%, so even a perfect score cannot statistically confirm 96% on this panel. Say so.
- A method counts as useful only if it ALSO beats B2 "most common tier" — i.e. it gets at least one truly
  CONTINUE / LEVERAGE setup right without losing REMOVE calls — because calling everything REMOVE already scores
  70-80% on TRAIN. If no method beats B2 on TEST, report that plainly.
- LEVERAGE is empty at k15->33 / k15->35: hit rate within LEVERAGE is "n/a (no such setups)", never 0% or 100%.
- No tier threshold, panel or window changes after TEST is opened.
