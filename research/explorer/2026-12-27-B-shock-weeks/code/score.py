"""B18 scorer (PREREG.md). python score.py days fit|hold|apr -> day values per test; fit never reads HOLD bars. Bars: 10-minute, 09:30 = bar 0; time T open = bar (T-9:30)/10. Educational only - not financial advice."""
import glob, sys, warnings
import numpy as np, pandas as pd, lib
warnings.filterwarnings("ignore"); D = lib.D; HERE = __file__.rsplit("/", 2)[0]
T = lambda hhmm: (int(hhmm[:2]) * 60 + int(hhmm[3:]) - 570) // 10
OUT = T("15:50"); NB = 39
def ff(x): i = np.where(np.isfinite(x), np.arange(x.shape[1]), 0); np.maximum.accumulate(i, 1, out=i); return np.take_along_axis(x, i, 1)
def tests(o, c, e, m, delay=0):
    """o, c = open / close [stock, bar] (no print = last known price); m = same for SPY, QQQ rows. Returns {test: (day value, long leg, short leg, mean cost)}"""
    pc = lambda t: c[:, T(t) - 1]; b = 2 / 3 * e.beta.to_numpy() + 1 / 3; et = e.etb.to_numpy(); r = {}; mo, mc = m
    px = lambda x, t: x[:, T(t) + delay]
    ref = lambda q: q[:, T("09:50") - 1]                                                     # last price before 09:50
    I = lambda t: mo[:, OUT] / px(mo, t) - 1
    sg = lambda t: np.sign(mc[:, T(t) - 1] / ref(mc) - 1)
    ci = lambda early: 2 * (1.4 if early else 1) + .4 + 0
    r["I1"] = (I("10:00").mean(), np.nan, np.nan, ci(True) - .4); r["I2"] = ((sg("11:00") * I("11:00")).mean(), np.nan, np.nan, ci(False)); r["I3"] = ((sg("15:20") * I("15:20")).mean(), np.nan, np.nan, ci(False))
    rc = e.rc.to_numpy(); cent = 1e4 * .01 / rc; cost = lambda early: (1 + cent) * (1.4 if early else 1) + np.maximum(1, cent) + .4
    def ls(score, t, early):
        """long the lowest 10% of score, short the highest 10%"""
        f = o[:, OUT] / px(o, t) - 1 - b * (mo[0, OUT] / px(mo, t)[0] - 1); k = np.isfinite(score) & np.isfinite(f); n = max(int(k.sum() * .1), 1); s = np.where(k, score, np.nan); q = np.argsort(s, kind="stable")[:k.sum()]; lo, hi = q[:n], q[-n:]
        return ((f[lo].mean() - f[hi].mean()) / 2, f[lo].mean(), -f[hi].mean(), (cost(early) + 2 * b)[np.r_[lo, hi]].mean(), f[lo][et[lo]].mean(), -f[hi][et[hi]].mean())
    since = lambda t: pc(t) / ref(c) - 1 - b * (mc[0, T(t) - 1] / ref(mc)[0] - 1)
    r["S1"] = ls(since("11:00"), "11:00", False); r["S2"] = ls((e.gap - e.beta * e.gapm).to_numpy(), "10:00", True); r["S3"] = ls((e.prev - e.beta * e.prevm).to_numpy(), "10:00", True)
    r["S4"] = ls(e.braw.to_numpy(), "10:00", True); x = ls(since("15:00"), "15:00", False); r["S5"] = (-x[0], -x[2], -x[1], x[3], -x[5], -x[4]); r = {k: tuple(v) + (np.nan,) * (6 - len(v)) for k, v in r.items()}
    return r
def days(which, part=None):
    s = lib.sample(); s["per"] = lib.period(s.date); s = s[s.per == {"fit": "FIT", "hold": "HOLD", "apr": "APR25"}[which]].set_index("date"); E = pd.read_parquet(D + "/elig.parquet"); R = []
    for f in sorted(glob.glob(D + "/bars/*.npz"))[slice(None) if part is None else slice(part, None, 3)]:
        z = np.load(f); d = z["day"]
        if not np.isin(d, s.index).any(): continue
        X, sy = z["x"], z["sym"]
        for q in np.unique(d[np.isin(d, s.index)]):
            k = d == q; e = E[E.date == q].set_index("sym"); y = X[k]; n = sy[k]; ix = {a: i for i, a in enumerate(n)}; mi = [ix["SPY"], ix["QQQ"]]
            c = ff(y[:, 1].astype(float)); o = y[:, 0].astype(float); o = np.where(np.isfinite(o), o, np.c_[np.full(len(o), np.nan), c[:, :-1]])
            j = [i for i, a in enumerate(n) if a not in ("SPY", "QQQ") and a in e.index]; ee = e.loc[n[j]].assign(gapm=e.loc["SPY", "gap"]); rg = np.abs(y[j, 0, 0] / ee.rc.to_numpy() - 1); g = (np.abs(ee.gap.to_numpy()) <= rg + .05); j = np.array(j)[g]; ee = ee[g]
            for dl in (0, 1):
                for t, v in tests(o[j], c[j], ee, (o[mi], c[mi]), dl).items(): R.append((q, s.use[q], s.ep[q], t, dl, *[1e4 * u for u in v[:3]], v[3], 1e4 * v[4], 1e4 * v[5], len(j), 1e4 * (o[mi[0], OUT] / o[mi[0], {"I1": 3, "I2": 9, "I3": 35, "S1": 9, "S2": 3, "S3": 3, "S4": 3, "S5": 33}[t] + dl] - 1)))
    r = pd.DataFrame(R, columns="date use ep test delay bp long short cost long_etb short_etb n spy".split())
    if part is not None: return r
    r.to_csv(f"{HERE}/results/days_{which}.csv", index=False, float_format="%.3f"); return r
def par(which):
    from multiprocessing import Pool
    with Pool(3) as p: r = pd.concat(p.starmap(days, [(which, i) for i in range(3)])).sort_values(["date", "delay", "test"])
    r.to_csv(f"{HERE}/results/days_{which}.csv", index=False, float_format="%.3f"); return r
