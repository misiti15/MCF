"""sk1: independent rebuild from PREREG.md only (lib/score/stats not read). Educational only - not financial advice."""
import os, sys, glob, numpy as np, pandas as pd
D = os.environ["SW_DATA"]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
def shock_days():
    s = pd.read_parquet(D + "/spy_daily.parquet").sort_values("date"); out = []; rng = {}
    for part in (s[s.date < "2024-11-01"], s[s.date >= "2025-03-01"]):
        d, h, l, c = part.date.values, part.h.values, part.l.values, part.c.values
        tr = np.full(len(d), np.nan)
        for i in range(1, len(d)): tr[i] = 100 * (max(h[i], c[i-1]) - min(l[i], c[i-1])) / c[i-1]
        on = set()
        for i in range(3, len(d)):
            last = tr[i-2:i+1]; base = tr[max(0, i-62):i-2]; base = base[~np.isnan(base)]
            m3 = np.mean(last)
            if i + 1 < len(d): rng[d[i+1]] = m3
            if np.isnan(m3) or len(base) < 15: continue
            if m3 >= 2 * np.median(base) and m3 >= 1.5: on |= set(range(i+1, min(i+6, len(d))))
        out += [(d[i], i, d[0]) for i in sorted(on)]
    ep = 0; rows = []; prev = None
    for day, i, seg in out:
        if prev is None or prev[1] != seg or i - prev[0] >= 10: ep += 1
        rows.append((day, ep)); prev = (i, seg)
    return pd.DataFrame(rows, columns=["date", "ep"]), rng
def daily_facts(days, elig):
    d = pd.read_parquet(D + "/daily.parquet", columns=["sym", "day", "o", "c", "rc", "rv"])
    d = d[d.sym.isin(set(elig.sym))]
    P = {k: d.pivot(index="day", columns="sym", values=k).astype("float64" if k in ("c", "o") else "float32") for k in ("c", "o", "rc", "rv")}
    idx = list(P["c"].index); C = P["c"].values; O = P["o"].values; rc = P["rc"].values; dv = rc * P["rv"].values
    syms = np.array(P["c"].columns); js = list(syms).index("SPY"); out = []
    seg = [0 if x < "2024-11-01" else 1 for x in idx]
    ret = np.full_like(C, np.nan); ret[1:] = C[1:] / C[:-1] - 1
    for i in range(1, len(idx)):
        if seg[i] != seg[i-1]: ret[i] = np.nan
    for day in days:
        i = idx.index(day); lo = max(i - 60, 0)
        while seg[lo] != seg[i]: lo += 1
        r = ret[lo:i]; m = r[:, js]; ok = ~np.isnan(r) & ~np.isnan(m)[:, None]; n = ok.sum(0)
        with np.errstate(all="ignore"):
            rr = np.where(ok, r, 0); mm = np.where(ok, m[:, None], 0); mr = rr.sum(0) / n; mk = mm.sum(0) / n
            b = ((rr * mm).sum(0) / n - mr * mk) / ((mm * mm).sum(0) / n - mk * mk)
            lo2 = max(i - 20, lo)
            out.append(pd.DataFrame(dict(date=day, sym=syms, my_b=b, my_n=n, my_prev=ret[i-1], my_prevm=ret[i-1, js], my_gap=O[i] / C[i-1] - 1, my_rc=rc[i-1], my_adv=np.nanmean(dv[lo2:i], 0))))
    return pd.concat(out)
def bars(days):
    out = {}
    for f in sorted(glob.glob(D + "/bars/*.npz")):
        z = np.load(f); dd = z["day"]; w = np.isin(dd, list(days))
        if not w.any(): continue
        x = z["x"][w]; s = z["sym"][w]; dd = dd[w]
        for day in np.unique(dd): out[day] = (s[dd == day], x[dd == day].astype(float))
    return out
# bar index: 0=09:30, 2=09:50, 3=10:00, 9=11:00, 33=15:00, 35=15:20, 38=15:50
T = {"I1": 3, "I2": 9, "I3": 35, "S1": 9, "S2": 3, "S3": 3, "S4": 3, "S5": 33}
def day_values(g, x, delay=0, spyx=None, qqqx=None, picks=None, cbeta=False):
    """g: rows aligned with x: sym,beta,braw,prev,prevm,gap"""
    s = g.sym.values; isp = int(np.where(s == "SPY")[0][0]); iq = int(np.where(s == "QQQ")[0][0])
    op, cl = x[:, 0], x[:, 1]; ex = op[:, 38]; res = {}
    bh = 2/3 * g.beta.values + 1/3; stock = ~np.isin(s, ["SPY", "QQQ"]); b = g.beta.values if cbeta else bh
    for t, k in T.items():
        e = op[:, k + delay]; f = ex / e - 1; early = 1.4 if k + delay < 6 else 1.0
        if t[0] == "I":
            sg = np.ones(2)
            if t != "I1": sg = np.sign(cl[[isp, iq], k-1] / op[[isp, iq], 2] - 1)
            res[t] = (1e4 * np.mean(sg * f[[isp, iq]]), np.nan, np.nan, 1.4 * early / 1.4 * 1.0 + 1.4 if 0 else 2.4 + (0.4 if early > 1 else 0), tuple(sg), 2)
            continue
        mv = cl[:, k-1] / op[:, 2] - 1
        sc = {"S1": -(mv - b * mv[isp]), "S2": -(g.gap.values - b * g.gap.values[isp]), "S3": -(g.prev.values - b * g.prevm.values), "S4": -g.braw.values, "S5": mv - b * mv[isp]}[t]
        ok = stock & np.isfinite(sc) & np.isfinite(f) & np.isfinite(op[:, k]) & np.isfinite(ex)
        ii = np.where(ok)[0]; o = ii[np.argsort(sc[ii], kind="stable")]; n = max(1, int(len(o) * 0.1)); lo, hi = o[-n:], o[:n]
        h = f - bh * f[isp]; L, S = 1e4 * h[lo].mean(), -1e4 * h[hi].mean()
        q = np.r_[lo, hi]; c = (1 + 100 / e[q]) * early + np.maximum(100 / ex[q], 1) + 0.4 + 2 * bh[q]
        res[t] = ((L + S) / 2, L, S, c.mean(), (tuple(sorted(s[lo])), tuple(sorted(s[hi]))), len(o))
    return res
def main():
    sh, rng = shock_days(); have = None
    e = pd.read_parquet(D + "/elig.parquet"); sh.to_csv(R + "/sk1_shockdays.csv", index=False)
    print("shock days", len(sh), "episodes", sh.ep.nunique(), "with bars", sh.date.isin(set(e.date)).sum())
    B = bars(set(sh.date)); use = sh[sh.date.isin(B)]; e = e[e.date.isin(set(use.date))]
    print("april", sh[(sh.date > "2025-03") & (sh.date < "2025-06")].date.agg(["min", "max", "count"]).tolist(), "no bars:", sorted(set(sh.date) - set(B)))
    F = daily_facts(list(use.date), e); e = e.merge(F, on=["date", "sym"], how="left")
    e.to_parquet(D + "/../sk1_facts.parquet"); rows = []; rows2 = []; rnd = np.random.default_rng(1); flips = 0; same = 0
    for day, ep in use.itertuples(index=False):
        s, x = B[day]; g = e[e.date == day].set_index("sym").reindex(s).reset_index()
        for col in ("prev", "prevm", "gap"): g[col] = g["my_" + col]
        g["braw"] = g.my_b; g["beta"] = g.my_b.clip(0.2, 3)
        for dl in (0, 1):
            for t, v in day_values(g, x, dl).items(): rows.append((day, ep, t, dl, *v[:4], v[5], rng[day]))
        # look-ahead: scramble everything from the entry bar on (its open is only the fill price), per test
        base = day_values(g, x)
        for t, k in T.items():
            y = x.copy(); y[:, :, k:] = x[:, :, k:] * np.exp(rnd.normal(0, .03, (len(s), 1, 39 - k)))
            z = day_values(g, y)[t]
            if z[4] == base[t][4]: same += 1
            else: flips += 1
    r = pd.DataFrame(rows, columns="date ep test delay bp long short cost n rng".split()); r.to_csv(R + "/sk1_days.csv", index=False, float_format="%.4f")
    print("look-ahead scramble: picks/signs identical", same, "changed", flips)
main() if __name__ == "__main__" else None
