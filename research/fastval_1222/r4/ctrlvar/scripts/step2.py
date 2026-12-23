"""CTRLVAR step 2: lambda selection (GEN selection set, live <= 12-03) and SE cut (Live / Session replay / FASTSIG).
Educational only - not financial advice."""
import json, sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv
pop = json.load(open(cv.F + "/r2/verdict/populations.json"))
HOLD = set(pop["WIDE"]) | set(pop["OLD8"])
LAMS = [2, 5, 10, 20, 50, np.inf]
L = cv.load_live(); PT = cv.panel_tables(L)
SEL = sorted(s for s in L.setup.unique() if cv.fam(s) == "GEN" and s not in HOLD)
out = {"note": "Educational only - not financial advice. CTRLVAR step 2. Engine/data labels in keys.", "n_sel_setups": len(SEL)}

# ---------------- lambda selection (LODO weighted MSE), GEN selection setups, live <= 12-03
Ls = L[L.date <= "2026-12-03"]
dd = cv.daily(Ls); sel_rows = {}
grid = {}
for fset in ["MP", "M", "P", "DT"]:
    X = cv.design(dd, PT, "2026-12-03", fset)
    B = cv.Betas(dd, X)
    err = {str(l): [0.0, 0.0] for l in LAMS + ["none"]}
    for s in SEL:
        idx = dd.index[dd.setup == s].values
        if len(idx) < 8: continue
        sd, fm = dd.side.values[idx[0]], dd.fam.values[idx[0]]
        bf = B.bfam(s, sd, fm)
        y = dd.s.values[idx] / dd.n.values[idx]; n = dd.n.values[idx].astype(float); Xs = X[idx]
        for j in range(len(idx)):
            m = np.ones(len(idx), bool); m[j] = False
            A, b, sw, G = cv._stats(Xs[m], y[m], n[m])
            xm = (n[m, None] * Xs[m]).sum(0) / n[m].sum(); ym = (n[m] * y[m]).sum() / n[m].sum()
            nb = n[m].mean()
            for l in LAMS + ["none"]:
                if l == "none": bb = np.zeros(X.shape[1])
                elif l == np.inf: bb = bf
                else: bb = cv.ridge(A, b, l * nb, bf)
                e = y[j] - ym - bb @ (Xs[j] - xm)
                err[str(l)][0] += n[j] * e * e; err[str(l)][1] += n[j]
    grid[fset] = {k: v[0] / v[1] for k, v in err.items()}
out["lambda_grid_LODO_wmse"] = grid
lam_by = {f: min((k for k in grid[f] if k != "none"), key=lambda k: grid[f][k]) for f in grid}
out["lambda_chosen"] = lam_by
LAM = {f: (np.inf if lam_by[f] == "inf" else float(lam_by[f])) for f in lam_by}
print(json.dumps(grid, indent=1), lam_by, flush=True)
json.dump(LAM, open(cv.W + "/out/lambda.json", "w"), default=str)


# ---------------- SE cut, full window
def se_cut(lots, label, fset, Bn=200, seed=1):
    rng = np.random.default_rng(seed)
    dd = cv.daily(lots)
    X = cv.design(dd, PT, cv.END, fset)
    Bt = cv.Betas(dd, X)
    rows = []
    for s, idx in dd.groupby("setup").indices.items():
        if len(idx) < 10: continue
        sd, fm = dd.side.values[idx[0]], dd.fam.values[idx[0]]
        bf = Bt.bfam(s, sd, fm)
        y = dd.s.values[idx] / dd.n.values[idx]; n = dd.n.values[idx].astype(float); Xs = X[idx]
        lam = LAM[fset]
        def fit(mult):
            w = n * mult
            if lam == np.inf: return bf
            A, b, sw, G = cv._stats(Xs[w > 0], y[w > 0], w[w > 0])
            return cv.ridge(A, b, lam * w[w > 0].mean(), bf)
        b0 = fit(np.ones(len(idx)))
        raw, adj, se_r, se_a = cv.adjusted(y, n, Xs, b0)
        R, A_ = [], []
        G = len(idx)
        for _ in range(Bn):
            mult = np.bincount(rng.integers(0, G, G), minlength=G).astype(float)
            bb = fit(mult)
            r_, a_, _, _ = cv.adjusted(y, n, Xs, bb, mult)
            R.append(r_); A_.append(a_)
        rows.append(dict(source=label, fset=fset, setup=s, fam=fm, side=int(sd), G=G, n=int(n.sum()), raw=raw, adj=adj,
                         se_raw_an=se_r, se_adj_an=se_a, se_raw_bs=float(np.std(R, ddof=1)), se_adj_bs=float(np.std(A_, ddof=1)),
                         sel=s in SEL, hold8=s in set(pop["OLD8"]), b_norm=float(np.linalg.norm(b0))))
    return pd.DataFrame(rows)


def summarize(df):
    o = {}
    for nm, g in [("all", df), ("scored", df[~df.sel]), ("selection", df[df.sel]), ("GEN", df[df.fam == "GEN"]),
                  ("nonGEN", df[df.fam != "GEN"])]:
        if not len(g): continue
        cut = 1 - g.se_adj_bs / g.se_raw_bs
        o[nm] = dict(setups=int(len(g)), median_cut=float(cut.median()), pooled_cut=float(1 - np.sqrt((g.se_adj_bs ** 2).sum() / (g.se_raw_bs ** 2).sum())),
                     share_cut_ge30=float((cut >= 0.30).mean()), share_worse=float((cut < 0).mean()),
                     sessions_for_15=float(15 * ((g.se_adj_bs / g.se_raw_bs) ** 2).median()),
                     sessions_for_20=float(20 * ((g.se_adj_bs / g.se_raw_bs) ** 2).median()),
                     mean_adj_minus_raw=float((g.adj - g.raw).mean()))
    fams = {}
    for fm, g in df.groupby("fam"):
        if len(g) >= 3:
            cut = 1 - g.se_adj_bs / g.se_raw_bs
            fams[fm] = dict(setups=int(len(g)), median_cut=float(cut.median()),
                            pooled_cut=float(1 - np.sqrt((g.se_adj_bs ** 2).sum() / (g.se_raw_bs ** 2).sum())))
    o["by_family"] = fams
    return o


allrows = []
src = {"Live": L, "Session replay (VA)": cv.load_replay(), "FASTSIG (P1)": cv.load_fastsig()}
for label, lots in src.items():
    for fset in ["MP", "M", "P", "DT"]:
        df = se_cut(lots, label, fset)
        allrows.append(df)
        out[f"{label}|{fset}"] = summarize(df)
        print(label, fset, json.dumps({k: v for k, v in out[f'{label}|{fset}'].items() if k != 'by_family'}), flush=True)
pd.concat(allrows).to_csv(cv.W + "/out/step2_per_setup.csv", index=False)
json.dump(out, open(cv.W + "/out/step2_results.json", "w"), indent=1, default=float)
