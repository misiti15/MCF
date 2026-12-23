"""Part 0b: the days that carry the reproduced shorts, and point-in-time re-derivation of spy_fo / breadth / rvol_day from 1-minute bars. Educational only - not financial advice."""
import json, sys, io, contextlib
from pathlib import Path
import numpy as np, pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from p0_gate import P, a, day, tod, sd, sh, mask_idx, OUT
C = Path("/home/user/MCF/data/cache_hist/1Min")
et = lambda s: (lambda x: x.set_index(x.index.tz_convert("America/New_York")))(pd.read_parquet(C / f"{s}.parquet"))
rows = []
for i in ("006", "166", "117", "128", "144", "188"):
    q = sh[sh.pool_id == "POOL1222-" + i].iloc[0]; idx = P.first(mask_idx(q.s)); r = P.r(q.geom, idx); ok = np.isfinite(r); idx, r = idx[ok], r[ok]
    g = pd.Series(r).groupby(P.days[day[idx]]).agg(["sum", "size", "mean"]).sort_values("sum", ascending=False).head(2)
    for d, x in g.iterrows():
        k = idx[P.days[day[idx]] == d]
        rows.append([i, d, P.daytype[list(P.days).index(d)], round(x["sum"], 1), int(x["size"]), round(x["mean"], 2), round(100 * x["sum"] / r.sum()), sorted(set(tod[k].tolist()))[:6]])
b = pd.DataFrame(rows, columns="pool day daytype sumR n avg pct_total tods".split()); print(b.to_string()); b.to_csv(OUT / "p0_bestdays.csv", index=False)
spy = et("SPY")
for d in b.day.unique():
    x = spy[spy.index.strftime("%Y-%m-%d") == d]
    print(d, len(x), {t: float(x.close.asof(pd.Timestamp(f"{d} {t}", tz=x.index.tz))) for t in ("09:30", "09:49", "10:29", "12:59", "13:19", "14:59", "15:54", "15:59")})
# point in time: recompute from 1-minute bars strictly before the bar close, SPY + a few names
rng = np.random.default_rng(1); err = {"spy_fo": 0., "rvol_day": 0., "fromOpen_atr": 0., "or_high_dist_atr": 0., "bars_since_hod": 0.}; n = 0
opn = spy.open.groupby(spy.index.strftime("%Y-%m-%d")).first()
names = [s for s in ("NVDA", "AMD", "JPM", "XOM", "COIN", "PLTR")]
for s in names:
    m = et(s); ds = m.index.strftime("%Y-%m-%d"); code = np.flatnonzero(P.sym_names == s)[0]
    rowsS = np.flatnonzero(np.asarray(P.sym_codes) == code)
    for j in rng.choice(rowsS, 25, False):
        d, t = P.days[day[j]], int(tod[j]); end = pd.Timestamp(f"{d} {t//100:02d}:{t%100:02d}", tz=m.index.tz)
        h = m[(m.index < end) & (m.index >= end - pd.Timedelta(days=12))]                      # truncated history: no bar at/after the close
        f5 = h.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
        vr = f5.volume / f5.volume.rolling(20).mean(); td = f5[f5.index.strftime("%Y-%m-%d") == d]
        vd = vr[td.index][td.index >= pd.Timestamp(f"{d} 09:45", tz=m.index.tz)]
        atr = float(a["atr_d_pct"][j]) / 100 * td.close.iloc[-1]
        sp = spy[(spy.index < end) & (spy.index >= pd.Timestamp(f"{d} 09:30", tz=m.index.tz))]
        orh = td.high[:4].max(); hh = td.high.cummax(); nh = (td.high >= hh).to_numpy()[3:]
        est = {"spy_fo": (sp.close.iloc[-1] / sp.open.iloc[0] - 1) * 100, "rvol_day": vd.mean(), "fromOpen_atr": (td.close.iloc[-1] - td.open.iloc[0]) / atr, "or_high_dist_atr": (td.close.iloc[-1] - orh) / atr}
        if nh.any(): est["bars_since_hod"] = len(nh) - 1 - np.flatnonzero(nh)[-1]
        for k, v in est.items(): err[k] = max(err[k], abs(v - float(a[k][j])))
        n += 1
print("point-in-time max abs error over", n, "rows", err)
# breadth: truncated recompute at 3 minutes over the frame universe (panel rows omit adv20 < $20M and blackout names, so use every cached symbol)
chk = [("2025-08-13", 1000), ("2026-03-17", 1130), ("2026-11-12", 1430)]; acc = {c: [] for c in chk}
import pyarrow.parquet as pq
for f in sorted(C.glob("*.parquet")):
    x = pd.read_parquet(f, columns=["open", "high", "low", "close", "volume"])
    for d, t in chk:
        lo = pd.Timestamp(f"{d} 09:30", tz="America/New_York").tz_convert(x.index.tz); hi = pd.Timestamp(f"{d} {t//100}:{t%100:02d}", tz="America/New_York").tz_convert(x.index.tz)
        i0, i1 = x.index.searchsorted(lo), x.index.searchsorted(hi)
        z = x.iloc[i0:i1]
        if not len(z) or z.index[-1] < hi - pd.Timedelta(minutes=5): continue
        g = z.groupby(z.index.floor("5min")).agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"})
        acc[(d, t)].append(float(g.close.iloc[-1] > (((g.high + g.low + g.close) / 3 * g.volume).sum() / g.volume.sum())))
br = {}
for (d, t), v in acc.items():
    k = np.flatnonzero((day == list(P.days).index(d)) & (tod == t))[0]; br[f"{d} {t}"] = [round(np.mean(v), 4), float(a["breadth"][k]), len(v)]
print("breadth truncated recompute vs panel", br)
u = float(np.median(a["rvol_day"][rng.choice(P.n, 200000, False)])); print("rvol_day median", u)
k = np.sort(rng.choice(P.n, 1000000, False)); print("rvol_day median by time", pd.Series(a["rvol_day"][k].astype(float)).groupby(tod[k] // 100).median().round(2).to_dict())
(OUT / "p0_pit.json").write_text(json.dumps({"rows": n, "max_abs_err": {k: float(v) for k, v in err.items()}, "breadth": br, "rvol_day_median": u}, indent=1))
