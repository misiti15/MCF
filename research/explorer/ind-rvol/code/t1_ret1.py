"""I3 T1, planned: does each reading add to the last bar's own move (ret1)? Joint table (20 ret1 bins x the reading's Bin1 cells, shrunk k=2000 to the ret1 bin) against the ret1-only table (I1's t1_added.py method).
usage: t1_ret1.py PACK RESULTS SCRATCH (rows.npz from t1.py). Educational only - not financial advice."""
import sys; from pathlib import Path; from multiprocessing import Pool; import numpy as np, pandas as pd; from scipy import stats
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L
R15 = ["vol20", "vol_tod", "q_cum14", "q_open20", "q_now5", "q_accel", "q_ratio5", "q_surge5", "q_day", "q_trend", "q_sgn", "q_dir", "q_climax", "q_spy", "q_mkt"]
pk = L.Pack(sys.argv[1]); V = pk.valid; y = pk.y[V].astype(float); r = pk.f("ret1", V); Z = np.load(Path(sys.argv[3]) / "rows.npz"); T0 = np.searchsorted(V, Z["idx"][0]); T1 = T0 + len(Z["idx"]); d = Z["day"].astype(int); FO = [(slice(np.searchsorted(V, a[0]), np.searchsorted(V, a[-1]) + 1), slice(np.searchsorted(V, b[0]), np.searchsorted(V, b[-1]) + 1)) for _, a, b in pk.folds()]
def one(v):
    x = pk.f(v, V); p, p0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan)
    for a, b in FO:
        M = L.Bin1(20, 2000).fit(r[a], y[a]); X = L.Bin1(20, 2000, v == "q_climax").fit(x[a], y[a]); n, w = len(M.t), len(X.t); c = M.code(r[a]) * w + X.code(x[a]); t = (np.bincount(c, y[a], n * w) + 2000 * np.repeat(M.t, w)) / (np.bincount(c, minlength=n * w) + 2000)
        s = slice(b.start - T0, b.stop - T0); k = M.code(r[b]); p[s] = t[k * w + X.code(x[b])]; p0[s] = M.t[k]
    (B, G), (B0, G0) = L.bl(p, y[T0:T1]), L.bl(p0, y[T0:T1]); s = L.skill(B, B0, d); return dict(variant=v, vs="ret1 alone", **s, p2=2 * stats.t.sf(abs(s["t"]), s["days"] - 1), ll_skill=L.skill(G, G0, d)["skill"])
if __name__ == "__main__":
    with Pool(2) as P: R = pd.DataFrame(P.map(one, R15, chunksize=1))
    o = R.sort_values("p2").index; R.loc[o, "p_holm"] = np.minimum(1, np.maximum.accumulate(R.loc[o, "p2"].to_numpy() * np.arange(15, 0, -1))); R.to_csv(Path(sys.argv[2]) / "t1_over_ret1.csv", index=False, float_format="%.6g"); print(R.to_string())
