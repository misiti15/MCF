"""B14 Part 3: quiet-label events as trades. `fit` = FIT only, 12 configs, writes frozen.json (best exit per event by FIT avg R). `check` = CHECK and RECENT for the three frozen ones, once, against the average eligible stock. R after costs, label E4. Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd, lib, sim
def trades(rg, pers, exits, quiet=True):
    s = lib.sig(rg); e = lib.events(rg); e = e[e.per.isin(pers) & ((e.tape == 0) | (not quiet))].reset_index(drop=True); e["k0"] = lib.KC[e.k] + 1; e["tc"] = s["U"][e.t]; cube = {n: np.load(lib.D / f"cube_{rg}_{n}.npy", mmap_mode="r") for n in "ohlc"}; cube = {n: np.array(v) for n, v in cube.items()}
    for x in exits: G, C, K = sim.run(e, cube, x); e[f"g_{x}"] = G; e[f"c_{x}"] = C; e[f"r_{x}"] = G - C; e[f"k_{x}"] = K
    return e
def stats(r, date):
    g = pd.DataFrame(dict(r=np.asarray(r), d=np.asarray(date))).dropna().groupby("d").r.agg(["sum", "size", "mean"]); T, N = g["sum"], g["size"]; o = T.sort_values(ascending=False).index; w = lambda j: (T.sum() - T[o[:j]].sum()) / (N.sum() - N[o[:j]].sum()); m, t, n = lib.tstat(g["mean"])
    return dict(n=int(N.sum()), days=n, avgR=T.sum() / N.sum(), day_t=t, eq_day=m, wo_best=w(1), wo_top2=w(2), best_share=T.max() / T.sum() if T.sum() > 0 else np.nan)
if __name__ == "__main__":
    X = list(sim.EXITS)
    if sys.argv[1] == "fit":
        e = trades("old", ["FIT"], X); out = [dict(event=v, exit=x, **stats(d[f"r_{x}"], d.date), gross=d[f"g_{x}"].mean(), cost=d[f"c_{x}"].mean()) for v, d in e.groupby("ev") for x in X]
        o = pd.DataFrame(out); o.round(4).to_csv(lib.RES / "t3_fit.csv", index=False); print(o.round(3).to_string()); b = o.loc[o.groupby("event").avgR.idxmax()].set_index("event").exit.to_dict(); json.dump(b, open(lib.RES / "frozen.json", "w")); print(b)
    if sys.argv[1] == "check":
        # comparator, fixed before the first look: every eligible stock at the same day, slot and side (shorts easy-to-borrow), same exit, own ATR and own cost, averaged per cell = "avg stock"; a 20-stock random draw (seed 14, event stock itself left out) is the cross-check. "Beats" = pooled mean of (trade - its cell average) > 0
        F = json.load(open(lib.RES / "frozen.json")); rng = np.random.default_rng(14); al = []
        for rg, per in (("old", "CHECK"), ("new", "RECENT")):
            e = trades(rg, [per], []); s = lib.sig(rg); cube = {n: np.array(np.load(lib.D / f"cube_{rg}_{n}.npy", mmap_mode="r")) for n in "ohlc"}
            for v, x in F.items():
                d = e[e.ev == v].reset_index(drop=True); d["exit"] = x; d["g"], d["c"], d["kind"] = sim.run(d, cube, x); d["r"] = d.g - d.c
                q = d[["t", "k", "side", "tc", "k0"]].drop_duplicates(["t", "k", "side"]).reset_index(drop=True); q["cell"] = q.index; m = s["elig"][:, q.t, q.k] & (s["etb"][:, None] | (q.side.to_numpy() == 1)[None]); j, w = np.nonzero(m); a = q.iloc[w].reset_index(drop=True); a["i"] = j
                for n in ("atr", "pf", "gap"): a[n] = s[n][a.i, a.t]
                a["g"], a["c"], _ = sim.run(a, cube, x); a["r"] = a.g - a.c; a = a.dropna(subset=["r"]); d = d.merge(q[["t", "k", "side", "cell"]]); d = d.merge(a.groupby("cell").agg(ca=("r", "mean"), cag=("g", "mean"), cac=("c", "mean"), cn=("r", "size")).reset_index(), how="left")
                pool = {c: (i, r) for c, i, r in ((c, b.i.to_numpy(), b.r.to_numpy()) for c, b in a.groupby("cell"))}; sm = np.full(len(d), np.nan)
                pick = {c: rng.permutation(len(i))[:21] for c, (i, r) in pool.items()}
                for n, (c, i) in enumerate(zip(d.cell, d.i)):
                    if c in pool: ii, rr = pool[c]; p = pick[c]; sm[n] = rr[p[ii[p] != i][:20]].mean()
                d["c20"] = sm; al.append(d)
        e = pd.concat(al, ignore_index=True); print("rows without a price:", e.r.isna().sum()); e = e.dropna(subset=["r"]); e["year"] = e.date.str[:4]; e["dif"] = e.r - e.ca; e["dif20"] = e.r - e.c20; e.to_pickle(lib.D.parent / "t3_check_trades.pkl"); out = []
        def row(d, **k):
            z = stats(d.dif, d.date); return dict(k, **stats(d.r, d.date), gross=d.g.mean(), gross_day_t=stats(d.g, d.date)["day_t"], cost=d.c.mean(), hit=(d.kind == 1).mean(), stopped=(d.kind == 2).mean(), win=(d.r > 0).mean(), avg_stock=d.ca.mean(), avg_stock_gross=d.cag.mean(), avg_stock_cost=d.cac.mean(), beats=z["avgR"], beats_day_t=z["day_t"], beats_wo_best=z["wo_best"], beats_gross=(d.g - d.cag).mean(), avg_stock20=d.c20.mean(), beats20=d.dif20.mean())
        for v, d in e.groupby("ev"):
            for p, a in [("POOLED", d)] + list(d.groupby("per")):
                for sd, b in (("both", a), ("long", a[a.side == 1]), ("short", a[a.side == -1])): out.append(row(b, event=v, exit=F[v], cut=p, side=sd))
            for y, a in d.groupby("year"):
                for sd, b in (("both", a), ("long", a[a.side == 1]), ("short", a[a.side == -1])): out.append(row(b, event=v, exit=F[v], cut=y, side=sd))
        o = pd.DataFrame(out); o.round(4).to_csv(lib.RES / "t3_check.csv", index=False); print(o.round(3).to_string()); ver = []
        for v in F:
            g = lambda p: o[(o.event == v) & (o.cut == p) & (o.side == "both")].iloc[0]; P, C, R = g("POOLED"), g("CHECK"), g("RECENT"); c = {"CHECK>0": C.avgR > 0, "RECENT>0": R.avgR > 0, "day_t>=2.24": P.day_t >= 2.24, "wo_best>0": P.wo_best > 0, "best_share<50%": P.avgR > 0 and P.best_share < .5, "beats_avg_stock": P.beats > 0}
            ver.append(dict(event=v, exit=F[v], **c, verdict="PASS" if all(c.values()) else "PROMISING" if C.avgR > 0 and R.avgR > 0 and P.day_t >= 1.5 and P.wo_best > 0 else "FAIL"))
        w = pd.DataFrame(ver); w.to_csv(lib.RES / "t3_verdict.csv", index=False); print(w.T.to_string())
