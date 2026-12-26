"""B14 skeptic 2 (statistics), Part 1: is 1a real or volatility clustering? All rows here are POST HOC except the plain 1a rebuild. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, warnings
from scipy.optimize import minimize
from scipy.stats import rankdata
warnings.filterwarnings("ignore"); rng = np.random.default_rng(77)
def med(x, W=60): return np.array([np.nanmedian(x[t - W:t], 0) if t >= W else np.full(x.shape[1:], np.nan) for t in range(len(x))])
def load(rg):
    z = np.load(lib.D / f"sig_{rg}.npz", allow_pickle=True); q = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); U = z["U"]; o, h, l, c = (np.array(np.load(lib.D / f"cube_{rg}_{n}.npy", mmap_mode="r")[0, U], float) for n in "ohlc")
    T = len(U); days = z["days"]; assert not ((days >= "2024-11-01") & (days <= "2025-02-28")).any(); y = q["r55"][0].astype(float); tape = z["tape"].astype(int)
    dr = (np.nanmax(h, 1) - np.nanmin(l, 1)) / o[:, 0]; yv = np.r_[np.nan, dr[:-1]]; s = pd.Series(dr); v5 = s.shift(1).rolling(5).mean().to_numpy(); v20 = s.shift(1).rolling(20).mean().to_numpy(); op = (np.nanmax(h[:, :4], 1) - np.nanmin(l[:, :4], 1)) / o[:, 0]
    # absolute rest-of-day move of the SAME slot, trailing 60-session median = a flat line scaled to recent volatility
    ay = np.abs(y); my = med(ay); r = lambda x: np.repeat(x[:, None], 9, 1); lag = lambda a, n: np.vstack([np.full((n, 9), np.nan), a[:-n]])
    d = dict(tape=tape, y=y, ay=ay, my=my, mv=z["spy_mv"], sr=z["spy_rng"], yv=r(yv), v5=r(v5), v20=r(v20), op=r(op), qy=r((yv <= med(yv)).astype(float)), q5=r((v5 <= med(v5)).astype(float)), qop=r((op <= med(op)).astype(float)), k=np.tile(np.arange(9), (T, 1)), lag1=lag(tape.astype(float), 1), lag5=lag(tape.astype(float), 5), lag20=lag(tape.astype(float), 20), prevay=lag(ay, 1))
    f = pd.DataFrame({n: np.asarray(v, float).ravel() for n, v in d.items()}); f["date"] = np.repeat(days, 9); f["per"] = lib.period(f.date); return f[(f.per != "") & (f.tape >= 0) & f.y.notna()]
d = pd.concat([load("old"), load("new")], ignore_index=True); d["flat"] = (d.ay <= .003).astype(float); d["flatrel"] = (d.ay <= d.my).astype(float); d["q"] = (d.tape == 0).astype(float); d["k"] = d.k.astype(int)
P = {"FIT": ["FIT"], "CHECK": ["CHECK"], "FIT+CHECK": ["FIT", "CHECK"], "RECENT": ["RECENT"]}
def cube(x, c): return x.pivot(index="date", columns="k", values=c).sort_index().to_numpy(float)
def draws(T, L, B=3000):
    g = np.random.default_rng(L); i = (g.integers(0, T, (B, -(-T // L)))[:, :, None] + np.arange(L)).reshape(B, -1)[:, :T] % T; return np.stack([np.bincount(x, minlength=T) for x in i]).astype(float)
def gap(x, lab, out="flat", L=10, strata=None, B=3000):
    """P(out | lab=1) - P(out | lab=0) inside each c (and stratum), averaged equally over c; strata weighted by the number of label=1 slots x label=0 slots / sum"""
    y, a = cube(x, out), cube(x, lab); ok = np.isfinite(y) & np.isfinite(a); T = len(y); W = np.vstack([np.ones(T), draws(T, L, B)]); S = [np.ones_like(y, bool)] if strata is None else [cube(x, strata) == s for s in (0, 1)]; num = den = 0
    for s in S:
        m1, m0 = ok & (a == 1) & s, ok & (a == 0) & s; n1, n0 = W @ m1, W @ m0; D = np.nan_to_num((W @ np.where(m1, y, 0)) / n1 - (W @ np.where(m0, y, 0)) / n0); w = np.nan_to_num(n1 * n0 / (n1 + n0)) if strata else np.ones_like(n1); num = num + D * w; den = den + w
    v = (num / den).mean(1) * 100; return dict(diff=v[0], lo=np.percentile(v[1:], 2.5), hi=np.percentile(v[1:], 97.5), t=v[0] / v[1:].std())
R = []
def add(p, test, r): R.append(dict(period=p, test=test) | r)
for p, s in P.items():
    x = d[d.per.isin(s)].copy()
    for L in (1, 5, 10, 20, 40): add(p, f"1a quiet - not quiet, block {L}", gap(x, "q", L=L))
    add(p, "yesterday SPY range <= its 60d median", gap(x, "qy")); add(p, "prior 5d range <= its 60d median", gap(x, "q5")); add(p, "09:30-09:50 range <= its 60d median", gap(x, "qop"))
    add(p, "1a inside yesterday-vol halves", gap(x, "q", strata="qy")); add(p, "1a inside prior-5d-vol halves", gap(x, "q", strata="q5")); add(p, "1a inside 09:30-09:50-range halves", gap(x, "q", strata="qop")); add(p, "yesterday vol inside quiet / not quiet", gap(x, "qy", strata="q"))
    add(p, "1a, flat line = own 60d median of the slot", gap(x, "q", "flatrel")); add(p, "yesterday vol, same scaled flat line", gap(x, "qy", "flatrel"))
    for n in (1, 5, 20): x[f"l{n}"] = np.where(x[f"lag{n}"] >= 0, (x[f"lag{n}"] == 0) * 1., np.nan); add(p, f"PLACEBO quiet label from {n} sessions earlier", gap(x, f"l{n}"))
    # level confounder: residualise on the trailing 20d range by 5 quantile bins x c
    x["b"] = pd.qcut(x.v20, 5, labels=False); m = x.groupby(["b", "k"]); a = x.groupby(["b", "k", "q"]).flat.agg(["mean", "size"]).unstack("q"); w = a["size"][0] * a["size"][1] / (a["size"][0] + a["size"][1]); add(p, "1a inside 5 bins of the 20d range level", dict(diff=100 * (((a["mean"][1] - a["mean"][0]) * w).sum() / w.sum())))
    g = x.assign(n=1).groupby("q").ay.agg(["mean", "median"]) * 1e4; add(p, "abs move bp quiet: mean, median / not quiet", dict(diff=g.loc[1, "mean"], lo=g.loc[1, "median"], hi=g.loc[0, "mean"], t=g.loc[0, "median"]))
r = pd.DataFrame(R); r.round(3).to_csv(lib.RES / "sk2_known.csv", index=False); print(r.pivot(index="test", columns="period", values="diff").round(1).to_string()); print(r[r.period.isin(["FIT+CHECK", "RECENT"])].round(2).to_string())
# AUCs: which inputs carry the forecast
def auc(s, y): n1 = y.sum(); return (rankdata(s)[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1))
for c in ("mv", "sr", "yv", "v5", "v20", "op"): d["L" + c] = np.log(np.maximum(d[c], 1e-5))
d["ms"] = d.sr / d.v20; m = d.dropna(subset=["Lv5", "Lv20", "Lyv"]).copy(); fit = m.per == "FIT"
def model(cols):
    Q = lambda x: np.c_[np.ones(len(x)), np.eye(9)[x.k][:, 1:], ((x[cols] - m[fit][cols].mean()) / m[fit][cols].std()).to_numpy()] if cols else np.c_[np.ones(len(x)), np.eye(9)[x.k][:, 1:]]
    A, y = Q(m[fit]), m[fit].flat.to_numpy(); f = lambda b: (np.logaddexp(0, A @ b) - y * (A @ b)).sum() + .001 * b @ b; g = lambda b: A.T @ (1 / (1 + np.exp(-A @ b)) - y) + .002 * b; b = minimize(f, np.zeros(A.shape[1]), jac=g, method="BFGS").x; return Q(m) @ b, b
O = []; S = {}
for n, c in {"clock": [], "quiet label": ["q"], "yesterday range": ["Lyv"], "5d+20d+yesterday range": ["Lyv", "Lv5", "Lv20"], "open 20-min range": ["Lop"], "today only (move, range, open20)": ["Lmv", "Lsr", "Lop"], "past vol + quiet label": ["Lyv", "Lv5", "Lv20", "q"], "past vol + today": ["Lyv", "Lv5", "Lv20", "Lmv", "Lsr", "Lop"], "past + today + quiet label": ["Lyv", "Lv5", "Lv20", "Lmv", "Lsr", "Lop", "q"]}.items():
    s, b = model(c); S[n] = s; row = dict(model=n + (" (+clock)" if n != "clock" else ""), last_coef=b[-1])
    for p in ("FIT", "CHECK", "RECENT"): i = (m.per == p).to_numpy(); row[p] = auc(s[i], m.flat.to_numpy()[i]); row[p + "_inslot"] = np.mean([auc(s[i & (m.k == k)], m.flat.to_numpy()[i & (m.k == k)]) for k in range(9)])
    O.append(row)
o = pd.DataFrame(O); o.round(3).to_csv(lib.RES / "sk2_known_auc.csv", index=False); print(o.round(3).to_string())
