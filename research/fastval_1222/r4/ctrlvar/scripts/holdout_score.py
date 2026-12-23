"""Shared-scorer rows (baseline/score_method.score_setup_level) for the 8 hold-out setups. Educational only."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv
sys.path.insert(0, cv.F + "/baseline")
import score_method as SM
LAM = json.load(open(cv.W + "/out/lambda.json"))["MP"]; LAM = np.inf if str(LAM) in ("inf", "Infinity") else float(LAM)
L = cv.load_live(); PT = cv.panel_tables(L)
out = {"note": "Educational only - not financial advice. Live (raw vs adjusted, MP) scored with score_setup_level."}
for nm, cut, win in (("same_window_full", cv.END, None), ("forward_pre1203_vs_live_after", "2026-12-03", ("2026-12-04", cv.END))):
    dd = cv.daily(L[L.date <= cut]).reset_index(drop=True); X = cv.design(dd, PT, cut, "MP"); Bt = cv.Betas(dd, X)
    rows = []
    for s, idx in dd.groupby("setup").indices.items():
        y = dd.s.values[idx] / dd.n.values[idx]; n = dd.n.values[idx].astype(float)
        b = Bt.bsetup(s, LAM, dd.side.values[idx[0]], dd.fam.values[idx[0]])
        raw, adj, _, _ = cv.adjusted(y, n, X[idx], b)
        rows.append(dict(setup=s, raw=raw, adj=adj))
    P = pd.DataFrame(rows)
    for which in ("holdout", "calibration"):
        for col in ("raw", "adj"):
            r = SM.score_setup_level(P.rename(columns={col: "avg_r"})[["setup", "avg_r"]], which=which, live_window=win)
            r.pop("per_setup", None); out[f"{nm}|{which}|{col}"] = r
print(json.dumps(out, indent=1))
json.dump(out, open(cv.W + "/out/holdout_scorer.json", "w"), indent=1)
