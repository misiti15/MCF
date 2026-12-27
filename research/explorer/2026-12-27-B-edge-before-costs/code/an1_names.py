"""an1 follow-up (POST HOC): 1) same-day matching drops events with < 5 controls; here every event is matched to the PERIOD's non-event curve (hour bucket x distance bin x volatility tercile, day-equal weights), so all events count.
2) do the event-specific leftovers repeat from MAIN to RECENT? python an1_names.py after an1_structure.py. Educational only - not financial advice."""
import warnings
import numpy as np, pandas as pd, an1_structure as a, score as s
warnings.filterwarnings("ignore", "Mean of empty")
def perlev(e, rg, T):
    R = {c: np.load(a.TMP / f"{rg}_{c}.npy") for c in ("t", "k", "h", "b", "ter", "fl", *a.C)}; x = R["h"] - R["b"]; ok = (R["fl"] == 0) & np.isfinite(x); hr = np.searchsorted(a.HB, R["k"], side="right"); r = e.r.to_numpy()
    for m in a.C:
        g = ((np.searchsorted(a.E, R[m]) * 4 + hr) * 3 + R["ter"]).astype(np.int64); j = np.flatnonzero(ok & np.isfinite(R[m])); w = 19 * 12; key = R["t"][j].astype(np.int64) * w + g[j]; n = np.bincount(key, minlength=T * w); d = (np.bincount(key, x[j], T * w) / np.where(n > 0, n, np.nan)).reshape(T, w); nd = np.isfinite(d).sum(0); lv = np.where(nd >= 20, np.nanmean(d, 0), np.nan); c = lv[g[r]]; c[~np.isfinite(R[m][r])] = np.nan; e[f"pexp_{m}"] = -e.dir * c; e[f"p_{m}"] = e.chk - e[f"pexp_{m}"]
    return e
if __name__ == "__main__":
    O = []
    for rg, per in (("old", "MAIN"), ("new", "RECENT")):
        e, _, T, dn = a.run(rg, per); e = perlev(e, rg, T); cr = {}
        for m in a.C: X = np.column_stack([a.dayavg(g.t.to_numpy(np.int64), g[f"p_{m}"].to_numpy(), T) for _, g in e[e.ev > 0].groupby(["ev", "dir"])]); X = X[np.isfinite(X).any(1)]; X = X[:, np.isfinite(X).sum(0) >= 60]; cr[m] = s.tband(X)[0]
        for (v, d), g in e.groupby(["ev", "dir"]):
            tt = g.t.to_numpy(np.int64); z = a.stat(tt, g.chk.to_numpy(), T); row = dict(period=per, ev=v, name=s.NAME[v], dir="up" if d > 0 else "down", n=z["n"], days=z["days"], chk=z["avg"], chk_t=z["t"])
            for m in a.C:
                q = a.stat(tt, g[f"p_{m}"].to_numpy(), T); row |= {f"left_{m}_{k}": q.get(k) for k in ("n", "days", "avg", "t", "wo_best", "best_share")} | {f"exp_{m}": np.nanmean(a.dayavg(tt, g[f"pexp_{m}"].to_numpy(), T)), f"left_{m}_crit": cr[m]}
                y = g[f"m_non_{m}"].to_numpy(); own = np.where(np.isfinite(y), g.chk, np.nan); un = np.where(np.isfinite(y), np.nan, g.chk); q1, q2 = a.stat(tt, own, T), a.stat(tt, un, T); row |= {f"sameday_{m}_cover": np.isfinite(y).mean(), f"sameday_{m}_own": q1.get("avg"), f"nomatch_{m}_own": q2.get("avg"), f"nomatch_{m}_days": q2["days"]}
            O.append(row)
    o = pd.DataFrame(O); o.to_csv(s.RES / "an1_names.csv", index=False, float_format="%.3f"); pd.set_option("display.width", 300, "display.max_columns", 60, "display.max_rows", 100)
    print(o[["period", "ev", "name", "dir", "n", "chk", "chk_t", *[f"{p}_{m}{q}" for m in a.C for p, q in (("exp", ""), ("left", "_avg"), ("left", "_t"))]]].round(2).to_string()); print(o[o.ev.isin([5, 10])][["period", "ev", "dir", *[c for c in o if "sameday" in c or "nomatch" in c], "left_vw_n", "left_vw_days", "left_vw_wo_best", "left_vw_best_share"]].round(2).T.to_string()); print(o.groupby("period")[[f"left_{m}_crit" for m in a.C]].first().round(2))
    ev = pd.read_csv(s.RES / "an1_events.csv"); L = []
    def pair(f, col, tcol, tag, drop=()):
        w = f[(f.ev > 0) & ~f.ev.isin([6, *drop])].pivot(index=["ev", "dir"], columns="period"); x, y = w[col]["MAIN"], w[col]["RECENT"]; se = [(w[col][p] / w[tcol][p]).abs() for p in ("MAIN", "RECENT")]; W = 1 / (se[0] ** 2 + se[1] ** 2); mx, my = (W * x).sum() / W.sum(), (W * y).sum() / W.sum(); wc = (W * (x - mx) * (y - my)).sum() / np.sqrt((W * (x - mx) ** 2).sum() * (W * (y - my) ** 2).sum()); L.append(dict(what=tag, dropped=str(drop), cells=len(x), corr=np.corrcoef(x, y)[0, 1], rank_corr=x.corr(y, method="spearman"), weighted_corr=wc, same_sign=int((np.sign(x) == np.sign(y)).sum())))
    for drop in ((), (7, 8, 10)):
        pair(o, "chk", "chk_t", "event average, drift-checked", drop)
        for m in a.C: pair(ev, f"m_non_{m}_avg", f"m_non_{m}_t", f"left after same-day match {m}", drop); pair(o, f"left_{m}_avg", f"left_{m}_t", f"left after period match {m}", drop)
    c = pd.DataFrame(L); print(c.round(2).to_string())
    for m in a.C:
        for p in ("MAIN", "RECENT"): f = o[(o.ev > 0) & (o.ev != 6) & (o.period == p)]; g = ev[(ev.ev > 0) & (ev.period == p)]; print(m, p, "corr actual~expected", np.corrcoef(f.chk, f[f"exp_{m}"])[0, 1].round(2), "sum sq actual", (f.chk ** 2).sum().round(0), "left", (f[f"left_{m}_avg"] ** 2).sum().round(0), "over luck line: period match", (lambda z: (z[f"left_{m}_t"].abs() > z[f"left_{m}_crit"]).sum())(o[(o.ev > 0) & (o.period == p)]), "no match", (lambda z: (z.chk_t.abs() > z[f"left_{m}_crit"]).sum())(o[(o.ev > 0) & (o.period == p)]), "same-day match", (g[f"m_non_{m}_t"].abs() > g[f"m_non_{m}_crit"]).sum(), "of 28")
    c.to_csv(s.RES / "an1_repeat.csv", index=False, float_format="%.3f"); print("cells: events", len(o[o.ev > 0]) * 4, "coverage", len(o[o.ev > 0]) * 6, "corr", len(c))
