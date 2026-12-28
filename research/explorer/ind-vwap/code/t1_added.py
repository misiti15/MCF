"""[added] after seeing T1, 2 configs: do the two readings that pass Holm (v_reclaim, v_touch) add to the last bar's own move (ret1)?
Joint table (20 ret1 bins x category, shrunk k=2000 to the ret1 bin) against the ret1-only table. Also the paired CI of the above/below +-2 sd lean.
usage: t1_added.py PACK RESULTS SCRATCH. Educational only - not financial advice."""
import sys; from pathlib import Path; import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import ielib as L
pk = L.Pack(sys.argv[1]); V = pk.valid; y = pk.y[V].astype(float); r = pk.f("ret1", V); rows = []
Z = np.load(Path(sys.argv[3]) / "rows.npz"); T0 = np.searchsorted(V, Z["idx"][0]); T1 = T0 + len(Z["idx"]); d = Z["day"].astype(int)
for v in ("v_reclaim", "v_touch"):
    x = np.nan_to_num(pk.f(v, V)).astype(int) + 1; p, p0 = np.full(T1 - T0, np.nan), np.full(T1 - T0, np.nan)
    for m, a, b in pk.folds():
        a = slice(np.searchsorted(V, a[0]), np.searchsorted(V, a[-1]) + 1); b = slice(np.searchsorted(V, b[0]), np.searchsorted(V, b[-1]) + 1); M = L.Bin1(20, 2000).fit(r[a], y[a]); n = len(M.t)
        c = M.code(r[a]) * 3 + x[a]; t = (np.bincount(c, y[a], n * 3) + 2000 * np.repeat(M.t, 3)) / (np.bincount(c, minlength=n * 3) + 2000); s = slice(b.start - T0, b.stop - T0); k = M.code(r[b]); p[s] = t[k * 3 + x[b]]; p0[s] = M.t[k]
    (B, G), (B0, G0) = L.bl(p, y[T0:T1]), L.bl(p0, y[T0:T1]); rows.append(dict(variant=v, vs="ret1 alone [added]", **L.skill(B, B0, d), ll_skill=L.skill(G, G0, d)["skill"]))
pd.DataFrame(rows).to_csv(Path(sys.argv[2]) / "t1_added.csv", index=False, float_format="%.6g"); print(pd.DataFrame(rows).T)
vb = pk.f("v_band", V)[T0:T1]; o = []
for lab in ("y", "y_skip"):
    yy = Z[lab].astype(float); k = np.isfinite(yy); D = d.max() + 1; e = 0; e2 = {}; q = {}
    for nm, u in (("hi", k & (vb > 2)), ("lo", k & (vb < -2))): a, n = np.bincount(d[u], yy[u], D), np.bincount(d[u], minlength=D); q[nm] = a.sum() / n.sum(); e2[nm] = (a - q[nm] * n) / n.sum()
    e = e2["hi"] - e2["lo"]; se = 100 * np.sqrt((e ** 2).sum() * 332 / 331); df = 100 * (q["hi"] - q["lo"]); o.append(dict(label=lab, above_minus_below_2sd_pts=df, lo=df - 1.96 * se, hi=df + 1.96 * se, t=df / se))
pd.DataFrame(o).to_csv(Path(sys.argv[2]) / "t1_lean_diff.csv", index=False, float_format="%.6g"); print(pd.DataFrame(o))
