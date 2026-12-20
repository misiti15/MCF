"""a8_regime_match predictions. Reads shared/features.csv, writes predictions.csv (main: regime-matched backtest
+ up to 5 live sessions) and predictions_live0.csv (backtest only). Educational only - not financial advice.
Inputs in this folder: params.json (frozen on TRAIN), bt_days.parquet (2-year backtest rerun 12-18, per setup-day),
daily_etf.csv (Alpaca daily bars, locked block removed)."""
import json, sys, numpy as np, pandas as pd
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_lib as S
FEATS = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared/features.csv")
P = json.load(open(S.HERE / "params.json"))
f = pd.read_csv(FEATS)
f["score"] = f.setup.map(S.scores(f))
cov = f.score.notna().to_numpy()
sm = np.array([P["side_mean"][s] for s in f.side])
k, n, a = S.live_k(f)
p_line = np.where(cov, [P["line"][s][0] + P["line"][s][1] * x for s, x in zip(f.side, f.score.fillna(0))], sm)
for live, fn in ((True, "predictions.csv"), (False, "predictions_live0.csv")):
    if live:
        pred = (P["k_live"] * p_line + n * a) / (P["k_live"] + n); thr = P["thr_live5"]; lg = P["thr_live5_logit"]; used = k
    else:
        pred = np.where(cov, f.score - P["haircut"], sm); thr = P["thr_live0"]; lg = P["thr_live0_logit"]; used = np.zeros(len(f), int)
    pg = 1 / (1 + np.exp(-(lg[0] + lg[1] * (pred - thr) * 10)))
    lab = np.where(cov & (pred >= thr), "GOOD", np.where(pred >= thr - 0.03, "MIXED", "BAD"))
    pg = np.where(cov, pg, np.minimum(pg, 0.05))  # uncovered setups are never called GOOD
    pd.DataFrame({"setup": f.setup, "p_good": pg.round(4), "pred_label": lab, "pred_avg_r": np.round(pred, 4),
                  "uses_live_sessions": used, "bt_covered": cov.astype(int),
                  "regime_score": f.score.round(4)}).to_csv(S.HERE / fn, index=False)
    print(fn, pd.Series(lab).value_counts().to_dict())
