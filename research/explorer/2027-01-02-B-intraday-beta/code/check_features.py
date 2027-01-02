"""B27 check of features.py (no outcome is scored): (1) H1b5 / h1_n against B5's own Hist class, copied verbatim and run session by
session; (2) M1, q, M2, H4, p0 and the afternoon steps rebuilt by hand with numpy.polyfit / loops on random stock-days.
Usage: B27_DATA=<dir> python check_features.py      Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import panel_lib as pl, features as F
def ff(c, o): return pd.DataFrame(c).ffill(axis=1).to_numpy()
def spy_m(z):
    i = int(np.flatnonzero(z["sym"] == "SPY")[0]); return i, (z["c"][i] - z["o"][i, 4]) / z["atr"][i]
class Hist:                      # verbatim from research/explorer/2026-12-24-B-failed-morning/code/lib.py (d_ret cut to its last 20 columns by the caller)
    def __init__(s): s.q = []
    def add(s, d, z):
        i, _ = spy_m(z); c = ff(z["c"], z["o"]); r = np.diff(np.log(c), axis=1); x = r[i]; ok = np.isfinite(r) & np.isfinite(x)
        r0 = np.where(ok, r, 0); X = np.where(ok, x, 0)
        s.q.append((d, dict(zip(z["sym"], np.c_[(r0 * X).sum(1), (X * X).sum(1), r0.sum(1), X.sum(1), ok.sum(1)])), dict(zip(z["sym"], np.nancumsum(z["v"], 1)))))
        s.q = s.q[-20:]
    def look(s, d, z, k):
        lim = str((pd.Timestamp(d) - pd.Timedelta(days=45)).date()); q = [t for t in s.q if t[0] >= lim]; i, _ = spy_m(z); n = len(z["sym"])
        b, m, v = np.full(n, np.nan), np.zeros(n, int), np.full(n, np.nan); ds = z["d_ret"][i]
        for a, y in enumerate(z["sym"]):
            w = [t[1][y] for t in q if y in t[1]]; m[a] = len(w)
            if len(w) >= 10:
                t = np.sum(w, 0); b[a] = (t[0] - t[2] * t[3] / t[4]) / (t[1] - t[3] ** 2 / t[4]); v[a] = np.mean([p[2][y][k] for p in q if y in p[2]])
            else:
                g = z["d_ret"][a]; ok = np.isfinite(g) & np.isfinite(ds)
                if ok.sum() >= 10: b[a] = np.cov(g[ok], ds[ok])[0, 1] / np.var(ds[ok], ddof=1)
        return np.clip(b, .2, 3), m, v
S = pl.sessions(); H = Hist(); worst = 0; nchk = 0; rng = np.random.default_rng(1)
for t, d in enumerate(S):
    z = pl.load(d)
    if t < 45 or t % 12 == 0:    # the start (fallbacks, the gap across the locked block) and every 12th session after
        z2 = dict(z); z2["d_ret"] = z["d_ret"][:, -20:]; b, m, _ = H.look(d, z2, 17); f = np.load(f"{F.FEAT}/{d}.npz")
        assert np.array_equal(m, f["h1_n"]), d; assert np.array_equal(np.isnan(b), np.isnan(f["H1b5"])), d
        k = np.isfinite(b); worst = max(worst, np.abs(b[k] - f["H1b5"][k]).max()); nchk += 1
        assert np.array_equal(f["h1_fb"], m < 10)
        # hand rebuild of the session-local pieces on 15 random rows
        c = pl.closes(z); i = pl.spy_index(z); cp = z["c"].astype(float)
        for a in rng.choice(np.flatnonzero(f["ok"]) if f["ok"].any() else np.arange(len(m)), 15, replace=False):
            p0 = cp[a, 3] if np.isfinite(cp[a, 3]) else float(z["o"][a, 4]); assert np.isclose(p0, f["p0"][a], equal_nan=True)
            if not np.isfinite(p0): continue
            y = np.r_[c[a, 4] / p0, c[a, 5:18] / c[a, 4:17]] - 1; x = c[i, 4:18] / c[i, 3:17] - 1
            if not np.isfinite(y).all(): continue
            co = np.polyfit(x, y, 1); res = y - np.polyval(co, x); assert np.isclose(co[0], f["M1"][a], rtol=1e-6, atol=1e-8)
            assert np.isclose(res @ res / 12 / ((x - x.mean()) ** 2).sum(), f["q"][a], rtol=1e-6)
            m2 = sum(np.cov(y[1:13], x[j:j + 12])[0, 1] for j in (0, 1, 2)) / np.var(x[1:13], ddof=1); assert np.isclose(m2, f["M2"][a], rtol=1e-6, atol=1e-8)
            st = np.clip(c[a, F.TR][1:] / c[a, F.TR][:-1] - 1, -.1, .1); assert np.allclose(st, f["aft"][a], atol=1e-6)
            assert np.allclose(np.clip(c[a, 19:77] / c[a, 18:76] - 1, -.1, .1), f["r5"][a], atol=1e-6)
            # H4 by hand: loop the earlier sessions
            lim = str((pd.Timestamp(d) - pd.Timedelta(days=45)).date()); num = den = 0.; k4 = 0
            for u in [u for u in S[max(0, t - 20):t] if u >= lim]:
                zu = pl.load(u); w = np.flatnonzero(zu["sym"] == z["sym"][a])
                if len(w) == 0: continue
                cu = pl.closes(zu); iu = pl.spy_index(zu); pa = cu[w[0], F.TR]; ps = cu[iu, F.TR]
                if not np.isfinite(pa[0]): continue
                ra = np.clip(pa[1:] / pa[:-1] - 1, -.1, .1); rs = ps[1:] / ps[:-1] - 1; num += ra @ rs; den += rs @ rs; k4 += 1
            assert k4 == f["h4_n"][a]; assert (np.isnan(f["H4"][a]) and k4 < 10) or np.isclose(num / den, f["H4"][a], rtol=1e-5), (d, a)
    H.add(d, z)
print(f"H1b5 and h1_n equal B5's Hist.look on {nchk} sessions: largest |difference| {worst:.2e}; M1, q, M2, H4, p0, steps rebuilt by hand on 15 rows each: OK")
