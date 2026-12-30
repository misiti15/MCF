# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 4: compare the own rebuild (skeptic_leak_universe.parquet) with the builder's
universe.parquet row by row, then re-score the three frozen cells (A1, A5, B1) and A6 / A4 with own code on DEV
and on the HOLDOUT (already scored once by the freeze stage; this is a re-computation, not a second selection).
Bar study on 2-year history bars + Live session bars; not Live trades.  Rankers: own logistic fits (L2, C = 1).
"""
import os, json, math
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
S = "/home/user/kh04-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
U = pd.read_parquet(f"{S}/skeptic_leak_universe.parquet")
BASE9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]

def stat(name, v, n=None, block=""):
    v = pd.Series(v).dropna().sort_values(ascending=False).to_numpy()
    m = v.mean(); sd = v.std(ddof=1); t = m / (sd / math.sqrt(len(v))) if sd > 0 else 0.0
    tot = v.sum()
    return dict(row=name, block=block, n=n, sessions=len(v), avg=m, wo_best=v[1:].mean(), wo_top2=v[2:].mean(),
                best_share=(v[0] / tot if tot > 0 else np.nan), day_t=t)

# ---------------------------------------------------------------- 1. compare with the builder's table
cmpcols = ["session", "symbol", "y", "y_pct", "CNT5", "lag_last", "last_side", "atr14", "adv20", "beta", "adj90", "e90", "valid90"] + \
          BASE9 + [f + "_pr" for f in BASE9] + [f"mem_{k}" for k in range(1, 6)] + ["rr5_q5", "or20_q5", "atr_t3", "ctrl_n90"]
B = pd.read_parquet(f"{S}/universe.parquet", columns=cmpcols)
M = U.merge(B, on=["session", "symbol"], how="outer", suffixes=("", "_b"), indicator=True)
rep = {"rows_mine": len(U), "rows_builder": len(B), "only_mine": int((M._merge == "left_only").sum()), "only_builder": int((M._merge == "right_only").sum())}
J = M[M._merge == "both"]
for c in ["y", "y_pct", "CNT5", "lag_last", "last_side", "valid90"] + [f"mem_{k}" for k in range(1, 6)]:
    rep[f"mismatch_{c}"] = int((J[c].astype(float) != J[c + "_b"].astype(float)).sum())
rep["mismatch_bins"] = int(((J.q_rr5 != J.rr5_q5) | (J.q_or != J.or20_q5) | (J.t_atr != J.atr_t3)).sum())
for c in ["atr14", "adv20", "beta", "adj90", "e90"] + BASE9 + [f + "_pr" for f in BASE9]:
    a, b = J[c].to_numpy(float), J[c + "_b"].to_numpy(float)
    both = np.isfinite(a) & np.isfinite(b)
    rep[f"maxrel_{c}"] = float(np.max(np.abs(a[both] - b[both]) / np.maximum(1e-12, np.abs(b[both])))) if both.any() else None
    rep[f"nanmismatch_{c}"] = int((np.isfinite(a) != np.isfinite(b)).sum())
    if c in ("e90", "beta", "adj90"):
        rep[f"n_absdiff_gt1e-6_{c}"] = int((np.abs(a[both] - b[both]) > 1e-6).sum())
        rep[f"max_absdiff_{c}"] = float(np.max(np.abs(a[both] - b[both])))
print(json.dumps(rep, indent=1))
json.dump(rep, open(f"{OUT}/rebuild_vs_builder.json", "w"), indent=1)

# ---------------------------------------------------------------- 2. cells
rows = []
def a5(d):
    g = d.groupby("session")
    base = g.y.mean() * 100; r = d[d.REP5].groupby("session").y.mean() * 100
    return r - base, r, base
def a6(d, ycol="y"):
    out = {}
    for s, x in d.groupby("session"):
        num = den = 0.0
        for _, c in x.groupby(["q_rr5", "q_or", "t_atr"]):
            r = c[c.CNT5 > 0]; o = c[c.CNT5 == 0]
            if len(r) >= 1 and len(o) >= 3:
                num += len(r) * (r[ycol].mean() - o[ycol].mean()); den += len(r)
        out[s] = 100 * num / den if den else np.nan
    return pd.Series(out)
def recall50(d, score, ycol="y", k=50):
    t = d[["session", "symbol", ycol]].assign(s=score).sort_values(["session", "s", "symbol"], ascending=[True, False, True])
    t["r"] = t.groupby("session").cumcount()
    return 100 * t[t.r < k].groupby("session")[ycol].sum() / t.groupby("session")[ycol].sum()
def feats(d, kind):
    X = [d[f + "_pr"].to_numpy(float) for f in BASE9]
    if "R" in kind:
        X += [d[f"mem_{k}"].to_numpy(float) for k in range(1, 6)] + [d.CNT5.to_numpy(float) / 5]
    return np.column_stack(X)
def fit(d, kind, ycol="y"):
    return LogisticRegression(C=1.0, max_iter=5000, tol=1e-9).fit(feats(d, kind), d[ycol].astype(int))
dev = U[U.split == "dev"]; hold = U[U.split == "holdout"]
coefs = {}
for blockname, train, test in (("DEV", dev[dev.dev_part == "fit"], dev[dev.dev_part == "score"]), ("HOLDOUT", dev, hold)):
    for ycol, nm in (("y", "A1 recall@50 B+R - B"), ("y_pct", "A4 pct label B+R - B")):
        mb, mr = fit(train, "B", ycol), fit(train, "BR", ycol)
        rb = recall50(test, mb.decision_function(feats(test, "B")), ycol); rr = recall50(test, mr.decision_function(feats(test, "BR")), ycol)
        rows.append(stat(nm, rr - rb, n=len(test), block=blockname) | {"lvl_a": rr.mean(), "lvl_b": rb.mean()})
        if blockname == "HOLDOUT":
            for tr in ("2y", "live"):
                ses = set(test[test.tier == tr].session)
                dd = (rr - rb); rows.append(stat(nm, dd[dd.index.isin(ses)], block=f"HOLDOUT {tr}"))
            coefs[ycol] = {"B": [float(x) for x in mb.coef_[0]], "BR": [float(x) for x in mr.coef_[0]]}
    full = dev if blockname == "DEV" else hold
    d5, r5, b5 = a5(full)
    rows.append(stat("A5 P(y|REP5) - P(y|E)", d5, n=int(full.REP5.sum()), block=blockname) | {"lvl_a": r5.mean(), "lvl_b": b5.mean()})
    rows.append(stat("A6 matched rate", a6(full), n=int(full.REP5.sum()), block=blockname))
    ev = full[full.REP5 & full.e90.notna()]
    rows.append(stat("B1 e90 (ATR)", ev.groupby("session").e90.mean(), n=len(ev), block=blockname))
    own = ev.assign(o=ev.last_side * ev.adj90, r=ev.last_side * ev.raw90)
    rows.append(stat("DB3 own hedged signed (ATR)", own.groupby("session").o.mean(), n=len(ev), block=blockname))
    rows.append(stat("DB3 own raw signed (ATR)", own.groupby("session").r.mean(), n=len(ev), block=blockname))
    if blockname == "HOLDOUT":
        for tr in ("2y", "live"):
            x = full[full.tier == tr]; d5, r5, b5 = a5(x)
            rows.append(stat("A5 P(y|REP5) - P(y|E)", d5, n=int(x.REP5.sum()), block=f"HOLDOUT {tr}") | {"lvl_a": r5.mean(), "lvl_b": b5.mean()})
            e2 = ev[ev.tier == tr]
            rows.append(stat("B1 e90 (ATR)", e2.groupby("session").e90.mean(), n=len(e2), block=f"HOLDOUT {tr}"))
R = pd.DataFrame(rows)
R.to_csv(f"{OUT}/rebuild_cells.csv", index=False)
json.dump(coefs, open(f"{OUT}/own_ranker_coefs.json", "w"), indent=1)
pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda v: f"{v:.4f}")
print(R.to_string())
names = BASE9 + [f"mem_{k}" for k in range(1, 6)] + ["CNT5/5"]
print("own B+R coefficients (fit on all DEV, target y):", dict(zip(names, np.round(coefs["y"]["BR"], 3))))
print("own B coefficients:", dict(zip(BASE9, np.round(coefs["y"]["B"], 3))))
