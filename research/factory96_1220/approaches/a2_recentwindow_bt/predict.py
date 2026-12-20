"""a2_recentwindow_bt - RECENT-WINDOW BACKTEST vetting score. Educational only - not financial advice.
Reads shared/features.csv (+ this folder's bt_trades.parquet = 2-year backtest rerun 12-18 trade list, locked block
excluded, and params.json frozen on TRAIN), writes predictions.csv (main: 120-session backtest window w/o best day,
blended with up to 5 live sessions) and predictions_live0.csv (backtest only, 0 live sessions).
Usage: python predict.py [features.csv] [out_dir]"""
import sys, json, numpy as np, pandas as pd
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rwlib import rw_features

FEAT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/f96/shared/features.csv")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE
f = pd.read_csv(FEAT)
P = json.load(open(HERE / "params.json"))
rw = rw_features(pd.read_parquet(HERE / "bt_trades.parquet"), f)
df = f.merge(rw, on="setup", how="left")


def early(row, kmax):
    """Largest k <= kmax with an early-live record (k live sessions)."""
    for k in range(kmax, 0, -1):
        n = row.get(f"e{k}_n")
        if pd.notna(n) and n > 0 and pd.notna(row.get(f"e{k}_avg")):
            return k, float(n), float(row[f"e{k}_avg"])
    return 0, 0.0, 0.0


for name, fn, kmax in (("live5", "predictions.csv", 5), ("live0", "predictions_live0.csv", 0)):
    p = P[name]; rows = []
    for _, r in df.iterrows():
        s = r["side"]; x = r.get(p["x"])
        prior = p["par"][s][0] + p["par"][s][1] * x if pd.notna(x) else p["side_prior"][s]  # no backtest -> side prior
        k, n, avg = early(r, kmax) if p["k"] else (0, 0.0, 0.0)
        pred = (n * avg + p["k"] * prior) / (n + p["k"]) if p["k"] else prior
        pg = 1 / (1 + np.exp(-(p["logit"][0] + p["logit"][1] * pred * 10)))
        if pd.isna(x):
            pg = min(pg, 0.05)  # not covered by the backtest: no evidence for GOOD
        if pd.notna(x):
            lab = "GOOD" if pred > p["thr"] else ("MIXED" if pred > p["thr"] - 0.03 else "BAD")
        else:  # no backtest coverage: never GOOD
            lab = "MIXED" if pred > p["thr"] else "BAD"
        rows.append(dict(setup=r["setup"], p_good=round(float(pg), 4), pred_label=lab, pred_avg_r=round(float(pred), 4),
                         uses_live_sessions=k, bt_covered=int(pd.notna(x))))
    pd.DataFrame(rows).to_csv(OUT / fn, index=False)
    print(fn, pd.DataFrame(rows).pred_label.value_counts().to_dict())
