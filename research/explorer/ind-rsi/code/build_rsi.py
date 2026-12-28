"""I2: adds 13 RSI readings (r_*.npy) to the I1 data pack (../../ind-vwap/code/build.py). Bars <= b only. 2-year backtest bars. Educational only - not financial advice.
usage: build_rsi.py PACK BARS1.   Two families: Wilder RSI on Hunch's 3-min closes, and the RSI our setups use (mcf.research.heat._rsi_simple: plain averages on continuous 5-min closes),
read at the last 5-min bar that had CLOSED by the 3-min bar's close."""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.hunch.data import _rsi
from mcf.research.heat import _rsi_simple
from mcf.data.bars import close_min
P, B1 = Path(sys.argv[1]), Path(sys.argv[2]); M = json.load(open(P / "meta.json")); DT, SY = M["dates"], M["symbols"]; C = np.load(P / "raw_c.npy", mmap_mode="r"); HI = np.load(P / "raw_h.npy", mmap_mode="r"); LO = np.load(P / "raw_l.npy", mmap_mode="r"); nd = len(DT)
RS = ["r_2", "r_7", "r_zone14", "r_s2", "r_s5", "r_s14", "r_slope14", "r_turn5", "r_pop5", "r_snap5", "r_div", "r_spy14", "r_rel14"]
def last3(e, n=3):
    """the latest non-zero event of the last n bars"""
    o = e.copy()
    for k in range(1, n): o = o.where(o != 0, e.shift(k).fillna(0))
    return o
def one(j):
    c = np.asarray(C[:, :, j]).ravel(); k = np.flatnonzero(np.isfinite(c)); x = pd.Series(c[k].astype(float)); h = pd.Series(np.asarray(HI[:, :, j]).ravel()[k].astype(float)); l = pd.Series(np.asarray(LO[:, :, j]).ravel()[k].astype(float)); o = {}
    r5, r14 = _rsi(x, 5), _rsi(x, 14); o["r_2"], o["r_7"] = _rsi(x, 2), _rsi(x, 7); o["r14"] = r14
    o["r_zone14"] = pd.Series(np.digitize(r14, [20, 30, 45, 55, 70, 80]).astype(float)); o["r_slope14"] = r14 - r14.shift(3); o["r_turn5"] = r5 - r5.shift(1); p = r5.shift(1)
    o["r_pop5"] = last3(pd.Series(np.where((r5 > 80) & (p <= 80), 1., np.where((r5 < 20) & (p >= 20), -1., 0.)))); o["r_snap5"] = last3(pd.Series(np.where((r5 > 20) & (p <= 20), 1., np.where((r5 < 80) & (p >= 80), -1., 0.))))
    o["r_div"] = pd.Series(np.where((h >= h.rolling(20).max()) & (r14 < r14.rolling(20).max()), -1., np.where((l <= l.rolling(20).min()) & (r14 > r14.rolling(20).min()), 1., 0.)))
    for q in o: o[q][:60] = np.nan
    F = {q: np.full(nd * 130, np.nan, np.float32) for q in RS + ["r14"]}
    for q, v in o.items(): F[q][k] = v
    m = pd.read_parquet(B1 / f"{SY[j]}.parquet", columns=["close"]).close; ix = m.index.tz_convert("America/New_York"); mi = np.asarray(ix.hour * 60 + ix.minute - 570); ds = np.asarray(ix.strftime("%Y-%m-%d")); lim = {d: close_min(d) - 570 for d in np.unique(ds)}; u = (mi >= 0) & (mi < np.array([lim[d] for d in ds]))
    f = pd.DataFrame({"d": ds[u], "b": mi[u] // 5, "c": m.to_numpy(float)[u]}).groupby(["d", "b"]).c.last(); S5 = {"r_s2": _rsi_simple(f, 2), "r_s5": _rsi_simple(f, 5), "r_s14": _rsi_simple(f, 14)}; b = np.arange(130); need = (3 * (b + 1)) // 5 - 1       # last complete 5-min bar at the close of 3-min bar b
    di = {d: i for i, d in enumerate(DT)}
    for q, v in S5.items():
        g = v.unstack().reindex(columns=range(78)).T.ffill().T; g = g[g.index.isin(di)]; a = np.full((nd, 78), np.nan, np.float32); a[[di[d] for d in g.index]] = g.to_numpy(); z = np.where(need >= 0, a[:, np.maximum(need, 0)], np.nan); z[~np.isfinite(np.asarray(C[:, :, j]))] = np.nan; F[q] = z.ravel()
    return {q: v.reshape(nd, 130) for q, v in F.items()}
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, range(len(SY)), chunksize=4)
    G = {q: np.stack([r[q] for r in R], -1) for q in RS[:-2] + ["r14"]}; r14 = G.pop("r14"); fl = np.load(P / "raw_filled.npy", mmap_mode="r"); live = np.where(np.asarray(fl) == 0, r14, np.nan)
    with np.errstate(all="ignore"): G["r_rel14"] = r14 - np.nanmean(live, -1, keepdims=True)
    G["r_spy14"] = np.where(np.isfinite(r14), r14[:, :, [SY.index("SPY")]], np.nan)
    ref = np.load(P / "rsi14.npy").astype(float); d = np.abs(ref - r14[:, 6:127])[3:]; print("rsi14 vs Hunch's own input: max diff", np.nanmax(d), "mean", np.nanmean(d), "days checked", nd - 3)
    for q in RS: np.save(P / f"{q}.npy", G[q][:, 6:127].astype(np.float16)); print(q, np.isfinite(G[q][:, 6:127]).mean().round(3), np.nanquantile(G[q][5:, 6:127:7], [.01, .1, .5, .9, .99]).round(1))
    M["rsi"] = RS; json.dump(M, open(P / "meta.json", "w"))
