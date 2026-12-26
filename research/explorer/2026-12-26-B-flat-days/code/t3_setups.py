"""B14 Part 3: quiet-label events as trades. `fit` = FIT only, 12 configs, writes frozen.json (best exit per event by FIT avg R). `check` = CHECK and RECENT for the three frozen ones, once. R after costs, label E4. Educational only - not financial advice."""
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
