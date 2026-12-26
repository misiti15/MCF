"""B14 skeptic 2 (statistics): upper bounds of every side cut (60 min and 15:55) against cost, drift at 15:55, FIT against CHECK, C without the 3-event floor, robust 1c. All POST HOC. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, warnings
warnings.filterwarnings("ignore"); P, C1 = [], []
for rg in ("old", "new"):
    d = lib.attach(lib.events(rg), rg, opened=True); s = lib.sig(rg); z = np.load(lib.D / f"out_{rg}.npz", allow_pickle=True); h = (z["r55"] - s["beta"][:, :, None] * z["r55"][0][None]) * 1e4; mm = {sd: np.nanmean(np.where(s["elig"] & (s["etb"][:, None, None] | (sd == 1)), h, np.nan), 0) for sd in (1, -1)}; d["x55"] = d.h55 - np.where(d.side == 1, mm[1][d.t, d.k], -mm[-1][d.t, d.k]); d["flat"] = np.abs(z["spy_950_close"][d.t]) <= .003; P.append(d)
    a = np.where(s["elig"], np.abs(z["r60"] - s["beta"][:, :, None] * z["r60"][0][None]) * 1e4, np.nan); T = len(s["days"]); r = np.array(np.load(lib.D / f"cube_{rg}_h.npy", mmap_mode="r")[0, s["U"]], float); l = np.array(np.load(lib.D / f"cube_{rg}_l.npy", mmap_mode="r")[0, s["U"]], float); v = pd.Series(np.log(np.nanmax(r, 1) / np.nanmin(l, 1))); f = lambda x: np.repeat(np.asarray(x)[:, None], 9, 1).ravel()
    C1.append(pd.DataFrame(dict(date=np.repeat(s["days"], 9), k=np.tile(np.arange(9), T), tape=s["tape"].ravel(), mean=np.nanmean(a, 0).ravel(), med=np.nanmedian(a, 0).ravel(), spy=np.abs(z["r60"][0]).ravel() * 1e4, yv=f(v.shift(1)), v20=f(v.shift(1).rolling(20).mean()))))
d = pd.concat(P, ignore_index=True); d["SP"] = np.where(d.per == "RECENT", "RECENT", "FIT+CHECK"); q = d[d.tape == 0]; R = []
for (p, v), x in q.groupby(["SP", "ev"]):
    for nm, y in (("both", x), ("long", x[x.side == 1]), ("short", x[x.side == -1]), ("HINDSIGHT flat day", x[x.flat]), ("both, no 3-event floor", x)):
        for c in ("h60", "x60", "h55", "x55"):
            fl = 1 if "floor" in nm else 3; r = lib.score(y.dropna(subset=[c]), c, fl); g = y.groupby("date")[c].agg(["sum", "size"]); tw = g["sum"].sum() / g["size"].sum(); se = np.sqrt(((g["sum"] - tw * g["size"]) ** 2).sum()) / g["size"].sum(); cost = lib.daily(y, "cost_h", fl)["mean"].mean(); R.append(dict(period=p, event=v, cut=nm, col=c, n=r["n"], days=r["days"], mean=r["mean"], t=r["t"], hi95=r["hi"], cost=cost, excluded=r["hi"] < cost, wo_best=r["wo_best"], best_share=r["best_share"], tw=tw, tw_t=tw / se, tw_hi=tw + 1.96 * se))
r = pd.DataFrame(R); r.round(3).to_csv(lib.RES / "sk2_bounds.csv", index=False); print(r[r.col.isin(["h60", "h55"])].round(2).to_string()); print(r[(r.event != "C") & r.col.isin(["x60", "x55"])].round(2).to_string())
for v in "ABC": a, b = (lib.score(q[(q.ev == v) & (q.per == p)]) for p in ("FIT", "CHECK")); s = np.hypot(a["mean"] / a["t"], b["mean"] / b["t"]); print("FIT - CHECK", v, round(a["mean"] - b["mean"], 2), "t", round((a["mean"] - b["mean"]) / s, 2))
# 1c: ratio of |move| quiet / loud from log OLS with slot, then + month + past volatility
m = pd.concat(C1); m["per"] = lib.period(m.date); m = m[(m.per != "") & m.tape.isin([0, 2])].dropna(); m["SP"] = np.where(m.per == "RECENT", "RECENT", "FIT+CHECK"); m = m[m.spy > 0]
for p, x in m.groupby("SP"):
    D = lambda s: pd.get_dummies(s).to_numpy(float); qd = (x.tape == 0).to_numpy(float); b0 = D(x.k); b1 = np.c_[b0, D(x.date.str[:7])[:, 1:], np.log(x.yv), np.log(x.v20)]
    for c in ("mean", "med", "spy"):
        o = []
        for X in (b0, b1):
            X = np.c_[qd, X]; y = np.log(x[c].to_numpy()); i = np.linalg.pinv(X.T @ X); b = i @ X.T @ y; e = X * (y - X @ b)[:, None]; u, cl = np.unique(x.date, return_inverse=True); S = np.zeros((len(u), X.shape[1])); np.add.at(S, cl, e); se = np.sqrt((i @ S.T @ S @ i)[0, 0]); o.append(f"{np.exp(b[0]):.3f} ({np.exp(b[0]-1.96*se):.3f}..{np.exp(b[0]+1.96*se):.3f})")
        print("1c quiet/loud", p, {"mean": "stock mean", "med": "stock median", "spy": "SPY"}[c], "slot only", o[0], "| + month + past vol", o[1])
