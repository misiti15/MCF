"""B14 skeptic 3, POST HOC: Part 1a under other quiet rules (move only, range only, lowest fifth of the range) and other flat limits (0.2%, 0.5%) = 5 new configs. Same slots averaged equally, blocks of 10 sessions, 3,000 draws. Then the loud >= 1 ATR fade by how many stocks had already fired that day (3 cuts, sides pooled, R with a 1.0 ATR stop is not used here: hedged bp to 15:55).
Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
def blk(n, g, L=10): return (g.integers(0, max(n - L + 1, 1), (3000, n // L + 1))[:, :, None] + np.arange(L)).reshape(3000, -1)[:, :n]
D = {}; out = []; P = []
for rg in ("old", "new"):
    s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); per = lib.period(s["days"]); mv, sr = s["spy_mv"], s["spy_rng"]; T = len(per); q = lambda x, p: np.array([np.nanquantile(x[t - 60:t], p, axis=0) if t >= 60 else np.full(9, np.nan) for t in range(T)]); a, b, c = q(mv, .5), q(sr, .5), q(sr, .2)
    R = {"both": (mv <= a) & (sr <= b), "move": mv <= a, "range": sr <= b, "range20": sr <= c}; ok = (per != "") & (s["tape"][:, 0] >= 0); y = np.abs(z["r55"][0]); lab = np.where(per[ok] == "RECENT", "RECENT", "FIT+CHECK")
    for r, f in (("both", .003), ("move", .003), ("range", .003), ("range20", .003), ("both", .002), ("both", .005)):
        Q, F = R[r][ok].astype(float), (y[ok] <= f).astype(float); g = np.random.default_rng(1); w = blk(len(Q), g); d = lambda i: ((Q[i] * F[i]).sum(-2) / Q[i].sum(-2) - ((1 - Q[i]) * F[i]).sum(-2) / (1 - Q[i]).sum(-2)).mean(-1); v = d(w); out.append(dict(rule=r, flat=f, per=lab[0], days=len(Q), quiet_share=Q.mean(), quiet_rate=(Q * F).sum() / Q.sum(), diff=d(np.arange(len(Q))), lo=np.quantile(v, .025), hi=np.quantile(v, .975)))
    H = (z["r55"] - s["beta"][:, :, None] * z["r55"][0][None]) * 1e4
    for sd, m in zip((1, -1), lib.masks(s)["A"]):
        m = m & (per != "")[None, :, None] & (s["tape"] >= 0)[None] & (s["rng"] >= 1); m &= np.cumsum(m, 2) == 1; n = np.cumsum(m.sum(0), 1); i, t, k = np.nonzero(m); d_ = pd.DataFrame(dict(side=sd, date=s["days"][t], per=np.where(per[t] == "RECENT", "RECENT", "FIT+CHECK"), tape=s["tape"][t, k], nsf=n[t, k], h=sd * H[i, t, k], cost=np.where(np.abs(s["gap"][i, t]) >= .2, 3, 1) * 2 * (100 / s["pf"][i, t] / z["entry"][i, t, k] + 1) + 1.4 + 2.2 * s["beta"][i, t])); P.append(d_.dropna())
o = pd.DataFrame(out); o.round(4).to_csv(lib.RES / "sk3_known.csv", index=False); print(o.round(3).to_string()); e = pd.concat(P); e = e[e.tape == 2]; e["net"] = e.h - e.cost; e["crowd"] = pd.cut(e.nsf, [0, 10, 50, 9999], labels=["1-10", "11-50", "51+"]).astype(str); R = []
for (p, sd, c), g in e.groupby(["per", "side", "crowd"]): x, n = lib.score(g, "h", 1), lib.score(g, "net", 1); R.append(dict(per=p, side=sd, crowd=c, n=x["n"], days=x["days"], mean=x["mean"], t=x["t"], wo_best=x["wo_best"], best_share=x["best_share"], tw=x["tw"], net=n["mean"], net_tw=n["tw"]))
R = pd.DataFrame(R); R.round(3).to_csv(lib.RES / "sk3_loud_crowd.csv", index=False); print(R.round(2).to_string())
