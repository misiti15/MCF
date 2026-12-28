"""I3: adds 13 relative-volume readings (q_*.npy) to the I1 data pack (../../ind-vwap/code/build.py). 2-year backtest bars, volumes up to bar b's close and PRIOR sessions only. Educational only - not financial advice.
usage: build_rvol.py PACK BARS1
Norm = plain mean over the previous 14 sessions (>= 5) at the same minute, as mcf.backtest.engine.SymbolHistory (the setups' rvol). 5-min readings = mcf.research.heat / arena.indicators formulas,
read at the last 5-min bar that had CLOSED by the 3-min bar's close."""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, os.environ.get("MCF_ROOT", "/home/user/MCF"))
from mcf.data.bars import close_min
P, B1 = Path(sys.argv[1]), Path(sys.argv[2]); M = json.load(open(P / "meta.json")); DT, SY = M["dates"], M["symbols"]; C = np.load(P / "raw_c.npy", mmap_mode="r"); O = np.load(P / "raw_o.npy", mmap_mode="r"); nd = len(DT)
QS = ["q_cum14", "q_open20", "q_now5", "q_accel", "q_ratio5", "q_surge5", "q_day", "q_trend", "q_sgn", "q_dir", "q_climax", "q_spy", "q_mkt"]
norm = lambda a: pd.DataFrame(a).rolling(14, min_periods=5).mean().shift(1).to_numpy()
lg = lambda a, b: np.log(np.where((a > 0) & (b > 0), a, np.nan) / b)
def one(j):
    m = pd.read_parquet(B1 / f"{SY[j]}.parquet", columns=["volume"]).volume; ix = m.index.tz_convert("America/New_York"); mi = np.asarray(ix.hour * 60 + ix.minute - 570); ds = np.asarray(ix.strftime("%Y-%m-%d")); days = np.unique(ds); lim = {d: close_min(d) - 570 for d in days}
    u = (mi >= 0) & (mi < np.array([lim[d] for d in ds])); V = np.zeros((len(days), 390)); V[np.searchsorted(days, ds[u]), mi[u]] = m.to_numpy(float)[u]                 # sessions x minutes
    cv = V.cumsum(1); nc = norm(cv); b = np.arange(130); e = 3 * (b + 1) - 1; o = {}
    o["q_cum14"] = lg(cv[:, e], nc[:, e]); o["q_open20"] = np.repeat(lg(cv[:, 19], nc[:, 19])[:, None], 130, 1)
    back = lambda a: a[:, e] - np.where(e >= 15, a[:, np.maximum(e - 15, 0)], 0); o["q_now5"] = lg(back(cv), back(nc)); o["q_accel"] = o["q_now5"] - o["q_cum14"]
    v3 = V.reshape(len(days), 130, 3).sum(2); n3 = norm(v3); rel = np.clip(np.divide(v3, n3, out=np.full_like(v3, np.nan), where=n3 > 0), 0, 10)
    # 5-min frame: one continuous series of the session's own bars (half days are shorter), as the setups see it
    v5 = V.reshape(len(days), 78, 5).sum(2); n5 = np.array([lim[d] // 5 for d in days]); on = np.arange(78)[None] < n5[:, None]; s = pd.Series(v5[on]); r = s / s.rolling(20).mean().replace(0, np.nan); g = s.rolling(5).mean() / s.shift(5).rolling(15).mean().replace(0, np.nan)
    R, G = np.full(v5.shape, np.nan), np.full(v5.shape, np.nan); R[on], G[on] = r, g; S = np.where(np.arange(78) >= 3, R, np.nan)                                       # arena slots start with the bar closing 09:50
    cn = np.isfinite(S).cumsum(1); dy = np.where(cn > 0, np.nan_to_num(S).cumsum(1) / np.maximum(cn, 1), np.nan); T = pd.DataFrame(S.T); tr = (T.rolling(3).mean() / T.shift(3).rolling(6).mean()).to_numpy().T
    k = (3 * (b + 1)) // 5 - 1; at = lambda a: np.where(k >= 0, a[:, np.maximum(k, 0)], np.nan); o["q_ratio5"], o["q_surge5"], o["q_day"], o["q_trend"] = at(R), at(G), at(dy), at(tr)
    di = {d: i for i, d in enumerate(days)}; w = np.array([di.get(d, -1) for d in DT]); pick = lambda a: np.where((w >= 0)[:, None], a[np.maximum(w, 0)], np.nan)
    o = {q: pick(a) for q, a in o.items()}; rel = pick(rel); c, op = np.asarray(C[:, :, j], float), np.asarray(O[:, 0, j], float)[:, None]; d1 = np.sign(np.diff(c, axis=1, prepend=np.nan))
    o["q_sgn"] = d1 * rel; o["q_dir"] = np.sign(c - op) * np.clip(np.exp(o["q_cum14"]), 0, 10); ev = np.where(rel >= 3, np.nan_to_num(d1), 0); x = ev.copy()
    for h in (1, 2): x = np.where(x != 0, x, np.pad(ev, ((0, 0), (h, 0)))[:, :130])
    o["q_climax"] = np.where(np.isfinite(rel), x, np.nan); bad = ~np.isfinite(c); return {q: np.where(bad, np.nan, a).astype(np.float32) for q, a in o.items()}
if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, range(len(SY)), chunksize=4)
    G = {q: np.stack([r[q] for r in R], -1) for q in QS[:-2]}; fl = np.asarray(np.load(P / "raw_filled.npy", mmap_mode="r")); q0 = G["q_cum14"]; ok = np.isfinite(q0)
    G["q_spy"] = np.where(ok, q0[:, :, [SY.index("SPY")]], np.nan)
    with np.errstate(all="ignore"): import warnings; warnings.simplefilter("ignore"); G["q_mkt"] = np.where(ok, np.nanmedian(np.where(fl == 0, q0, np.nan), -1, keepdims=True), np.nan)
    for q in QS: np.save(P / f"{q}.npy", G[q][:, 6:127].astype(np.float16)); print(q, np.isfinite(G[q][:, 6:127]).mean().round(3), np.nanquantile(G[q][:, 6:127:7], [.01, .1, .5, .9, .99]).round(2))
    M["rvol"] = QS; json.dump(M, open(P / "meta.json", "w"))
