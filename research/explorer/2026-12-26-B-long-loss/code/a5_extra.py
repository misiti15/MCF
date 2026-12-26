"""B15 S5 step 1: the same 20 similar stocks as build.py, read over other windows (exit one close later, entry 1-2 closes later, fixed holds, before entry, after exit) and other
benchmarks (nearest 10 / 50, and a placebo: the nearest peer scored as if it had been traded). Source: Live lots. Writes results/a5_extra.parquet (cache). No averages printed.
Educational only - not financial advice."""
from multiprocessing import Pool
import numpy as np, pandas as pd
import lib15
from build import S, K
H = [5, 15, 30, 60, 120]
def one(a):
    d, y = a; h = pd.read_parquet(S / f"bars/1day-{d}.parquet"); h["d"] = h.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"); h = h[h.d < d].sort_values(["symbol", "ts"]); h = h[h.d >= sorted(h.d.unique())[-40:][0]]
    h["pc"] = h.groupby("symbol").close.shift(); h["tr"] = np.maximum(h.high, h.pc) - np.minimum(h.low, h.pc); h["ret"] = h.close / h.pc - 1; h["dv"] = h.close * h.volume
    h["m"] = h.d.map(h[h.symbol == "SPY"].set_index("d").ret); g = h.groupby("symbol"); l20 = h[g.cumcount(ascending=False) < 20].groupby("symbol"); u = pd.DataFrame(dict(n=g.size(), close=g.close.last(), atr=l20.tr.mean(), adv=l20.dv.mean()))
    q = h.dropna(subset=["ret", "m"]); q = q.assign(rm=q.ret * q.m, mm=q.m ** 2); s = q.groupby("symbol")[["ret", "m", "rm", "mm"]].mean(); u["beta"] = (s.rm - s.ret * s.m) / (s.mm - s.m ** 2); u["atrp"] = u.atr / u.close
    b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "open", "close"]); ts = b.ts.dt.tz_convert("America/New_York"); b["m"] = ts.dt.hour * 60 + ts.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    u = u[(u.n >= 30) & np.isfinite(u.beta) & (u.atrp > 0)]; pool = u[(u.adv >= 20e6) & (u.close >= 5)].index; b = b[b.symbol.isin(pool.union(y.symbol.unique()).union(["SPY"]))]
    C = b.pivot(index="m", columns="symbol", values="close").reindex(range(390)); O = b.sort_values("m").groupby("symbol").open.first(); cnt = C.notna().sum(); M = np.vstack([O.reindex(C.columns).to_numpy()[None], C.ffill().to_numpy()]); sy = {s: i for i, s in enumerate(C.columns)}
    pool = [s for s in pool if s in sy and cnt[s] >= 60 and s != "SPY"]; pj = np.array([sy[s] for s in pool]); U = u.loc[pool]; j = y.symbol.map(sy).to_numpy(); P0 = M[:, pj]; c = lambda v: np.clip(v, 0, 390)
    me, mx = c((y.es.to_numpy() // 60).astype(int)), c((y["xs"].to_numpy() // 60).astype(int)); V = u.loc[y.symbol]; z = lambda f, v: (f(v) - f(U).mean()) / f(U).std(); dist = 0
    for f in (lambda q: np.log(q.atrp), lambda q: np.log(q.adv), lambda q: q.beta.clip(-4, 6)): dist = dist + (z(f, V).to_numpy()[:, None] - z(f, U).to_numpy()[None]) ** 2
    dist[j[:, None] == pj[None]] = np.inf; dist[~np.isfinite(P0[mx] / P0[me])] = np.inf; o = np.argsort(dist, 1)[:, :50]; ows = np.arange(len(y))[:, None]; sd = y.side.to_numpy(); w = y.w.to_numpy(); end = 385 if cnt["SPY"] > 300 else 205
    def ex(m0, m1, k=K):                       # own minus the mean of the k nearest, from close m0 to close m1
        m0, m1 = c(m0), c(np.maximum(m0, m1)); return M[m1, j] / M[m0, j] - np.nanmean(P0[m1[:, None], pj_(o[:, :k])] / P0[m0[:, None], pj_(o[:, :k])], 1)
    pj_ = lambda v: v; e = pd.DataFrame(dict(lot=y.lot.to_numpy(), me=me, mx=mx)); e["pick0"] = w * ex(me, mx); e["pick_x1"] = w * ex(me, mx + 1); e["pick_e1"] = w * ex(me + 1, mx); e["pick_e2"] = w * ex(me + 2, mx); e["pick_e1x1"] = w * ex(me + 1, np.maximum(mx + 1, me + 1))
    e["pick_k10"] = w * ex(me, mx, 10); e["pick_k50"] = w * ex(me, mx, 50); at = y.atrp.to_numpy()
    r = P0[mx[:, None], o[:, :K + 1]] / P0[me[:, None], o[:, :K + 1]] - 1; e["placebo"] = w * (r[:, 0] - r[:, 1:].mean(1))
    for k in H: e[f"h{k}"] = sd * ex(me, np.minimum(me + k, end)) / at
    e["heod"] = sd * ex(me, np.full(len(me), end)) / at; e["h60_e1"] = sd * ex(me + 1, np.minimum(me + 61, end)) / at; e["heod_e1"] = sd * ex(me + 1, np.full(len(me), end)) / at; e["m1"] = sd * ex(me, me + 1) / at; e["after"] = sd * ex(mx, np.full(len(me), end)) / at; e["pre30"] = sd * ex(np.maximum(me - 30, 0), me) / at
    e["h60_R"] = w * ex(me, np.minimum(me + 60, end)); e["heod_R"] = w * ex(me, np.full(len(me), end))
    return e
if __name__ == "__main__":
    x = lib15.load(); days = sorted(x.date.unique())
    with Pool(4) as p: e = pd.concat(p.map(one, [(d, x[x.date == d].reset_index(drop=True)) for d in days], chunksize=1), ignore_index=True)
    k = e.merge(x[["lot", "pick", "copies"]], on="lot"); print("lots", len(e), "max |pick rebuilt - pick| single-copy", (k.pick0 - k["pick"])[k.copies == 1].abs().max(), "| missing", e.isna().sum().loc[lambda s: s > 0].to_dict()); e.to_parquet(lib15.RES / "a5_extra.parquet")
