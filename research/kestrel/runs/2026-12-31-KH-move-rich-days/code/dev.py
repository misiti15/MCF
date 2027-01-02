# Educational only — not financial advice
"""KH-08 DEV pass (analysts A, B, C on DEV-score only). HOLDOUT targets are NaN in load(). Writes results/dev.json."""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load_kh08 import load, model_inputs
import kh08_score as S
from scipy.stats import spearmanr

d = load()
assert d.loc[d.split == "HOLDOUT", ["y1", "y2", "y3", "y4", "y1_l1"]].isna().all().all()
sc = (d.block8 == "DEV-score").to_numpy(); rows = np.where(sc)[0]
R = {"n_dev_score": int(sc.sum()), "targets": {}}
for T in ("T1", "T2", "T3", "T4"):
    k = S.K[T]; y = d[f"y{k}"].to_numpy(float); N = d[f"N{k}"].to_numpy(float)
    B = S.baselines(d, T); o = {"baselines": {b: S.row_stats(B[b][sc], y[sc], N[sc]) for b in B}}
    order = ["B0", "B1", "B2", "B3", "B4"]; best = min(order, key=lambda b: o["baselines"][b]["mae"])
    nstar = next(b for b in order if o["baselines"][b]["mae"] <= 1.01 * o["baselines"][best]["mae"])
    o["N_star"] = nstar
    X = model_inputs(T); M = {}
    for a in (1, 10, 100):
        M[f"ridge{a}"] = S.walk_forward(d, T, "ridge", X, alpha=a)
    M["poisson"] = S.walk_forward(d, T, "poisson", X)
    M["tree"] = S.walk_forward(d, T, "tree", X)
    o["models"] = {m: S.row_stats(M[m][sc], y[sc], N[sc]) for m in M}
    ba = min((1, 10, 100), key=lambda a: o["models"][f"ridge{a}"]["mae"]); o["best_alpha"] = ba
    ns = S.walk_forward(d, T, "ridge", X, alpha=ba, drop_shock=True)
    o["shock_check"] = S.row_stats(ns[sc], y[sc], N[sc])
    drop = o["shock_check"]["mae"] < 0.98 * o["models"][f"ridge{ba}"]["mae"]; o["drop_shock"] = bool(drop)
    cand = {"ridge": o["models"][f"ridge{ba}"]["mae"], "poisson": o["models"]["poisson"]["mae"],
            "tree": o["models"]["tree"]["mae"]}
    bm = min(cand, key=cand.get); fk = "ridge" if cand["ridge"] <= 1.01 * cand[bm] else bm
    o["F"] = {"kind": fk, "alpha": ba if fk == "ridge" else None, "drop_shock": bool(drop)}
    F = S.walk_forward(d, T, fk, X, alpha=ba if fk == "ridge" else None, drop_shock=drop)
    o["F_dev"] = S.row_stats(F[sc], y[sc], N[sc])
    o["F_vs_Nstar"] = S.paired(y[sc] - B[nstar][sc], y[sc] - F[sc]); o["F_spearman"] = S.spear(F[sc], y[sc])
    o["C4_F_vs_B5"] = S.paired(y[sc] - B["B5"][sc], y[sc] - F[sc])
    hf = S.tercile_hits(F, y, rows); hn = S.tercile_hits(B[nstar], y, rows)
    o["C1_tercile"] = dict(hit_F=float(hf.mean()), hit_Nstar=float(hn.mean()), paired_t_nw5=float(S.nw_t(hf - hn)))
    o["C2_top_fifth"] = dict(F=S.top_fifth(F, y, rows), Nstar=S.top_fifth(B[nstar], y, rows))
    Z = [d[c].to_numpy(float)[sc] for c in ("spy_or20", "spy_tr_prev", "spy_atr_pct")]
    o["C3_partial_rho"] = S.partial_spear(F[sc], y[sc], Z)
    sl = np.polyfit(F[sc], y[sc], 1); o["calib_slope"] = float(sl[0])
    if T in ("T1", "T2"):   # A6 single facts (12 x 2 = 24 configurations), description
        c = "_c" if T == "T2" else ""
        facts = ["a20" + c, "or20_med" + c, "rvol20_med" + c, "fo20_sd" + c, "gap_n3", "gap_sd", "spy_or20",
                 "spy_atr_pct", "spy_tr_prev", "spy_ret_prev", "br_oneside", "vixy_absgap"]
        a6 = {}
        for f in facts:
            x = d[f].to_numpy(float)[sc]; z = [d[f"y{k}_m5"].to_numpy(float)[sc]]
            a6[f] = dict(rho=float(spearmanr(x, y[sc])[0]), partial_given_m5=S.partial_spear(x, y[sc], z))
            if f == "spy_ret_prev":
                a6[f]["abs_rho"] = float(spearmanr(np.abs(x), y[sc])[0])
                a6[f]["abs_partial"] = S.partial_spear(np.abs(x), y[sc], z)
        o["A6"] = a6; o["A6_bar_abs_rho"] = round(3.1 / np.sqrt(sc.sum() - 3), 3)
        # ridge standardised coefficients at the last DEV refit (description)
        from sklearn.linear_model import Ridge
        tr = ((d.session >= S.FIT_START) & (d.block8.isin(["DEV-fit", "DEV-innerpurge", "DEV-score"]))).to_numpy()
        Xa = d[X].to_numpy(float)[tr]; Xa = (Xa - Xa.mean(0)) / np.where(Xa.std(0) == 0, 1, Xa.std(0))
        co = Ridge(alpha=ba).fit(Xa, y[tr]).coef_
        o["ridge_coef_top8"] = sorted(((X[i], round(float(co[i]), 4)) for i in range(len(X))), key=lambda t: -abs(t[1]))[:8]
    R["targets"][T] = o
os.makedirs(os.path.join(os.path.dirname(__file__), "..", "results"), exist_ok=True)
json.dump(R, open(os.path.join(os.path.dirname(__file__), "..", "results", "dev.json"), "w"), indent=1)
for T, o in R["targets"].items():
    print(T, "N*", o["N_star"], {b: round(v["mae"], 4) for b, v in o["baselines"].items()})
    print("   models", {m: round(v["mae"], 4) for m, v in o["models"].items()}, "shock", round(o["shock_check"]["mae"], 4), "F", o["F"])
    print("   F vs N*", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in o["F_vs_Nstar"].items()}, o["F_spearman"])
