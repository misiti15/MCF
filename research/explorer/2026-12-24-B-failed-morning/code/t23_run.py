"""T1, T2, T3 of PREREG B5. Writes results/t23_*.csv. Unit = one value per day, bp of price. Educational only - not financial advice.
Interpretations: b = OLS slope (with intercept) of the raw spread on s x SPY's return over all control pairs, FIT + TEST pooled, refitted per
feature/exit/variant (per-period b shown as a check). Late entries reuse the normal-entry b (no late control table exists). Rows with F4 missing are left out of F4 fifths."""
import numpy as np, pandas as pd, lib
from scipy.stats import t as TD
P = ("FIT", "TEST"); F = ("F1", "F2", "F4", "F5", "F6", "F7"); EV = pd.read_csv(lib.RES + "/events.csv").set_index("day")
def load(n):
    t = pd.concat([pd.read_parquet(f"{lib.DATA}/{n}_{p}.parquet") for p in P], ignore_index=True); t["cal"] = t.day
    if "event" in t: t["day"] = t.event + "|" + t.day
    return t
def halfbeta(t):
    """F1 and the hedge rebuilt with 0.5 x beta + 0.5 (exact: F1_new = F1 + (beta - beta_new) x SPY move to its extreme x price / ATR x d)."""
    L = []
    for (day, cal, k), g in t.groupby(["day", "cal", "k"]):
        z = lib.day(cal); i, m = lib.spy_m(z); j, _ = lib.extreme(m, k); p0 = z["o"][:, 4]; c = lib.ff(z["c"], z["o"]); mv = c[i, j] / p0[i] - 1
        q = pd.Series(p0, index=z["sym"]).reindex(g.sym).to_numpy(); nb = .5 * g.beta + .5; g = g.copy()
        g["F1"] = g.F1 + (g.beta - nb) * mv * q / g.atr * -g.s
        for h in ("60", "c"): g["h" + h] = g["r" + h] - nb * g["spy" + h]
        g["beta"] = nb; L.append(g)
    return pd.concat(L)
def spread(t, f, h, unit="bp"):
    """Per day: raw = mean s x hedged return of fifth 5 minus fifth 1; x = s x SPY's return."""
    t = t[t[f].notna()]; q = lib.fifth(t, f, None if f == "F5" else "beta"); y = t.s * t["h" + h]
    if unit == "atr": y = y / 1e4 * t.px / t.atr * 100           # hundredths of the stock's ATR
    m = y.groupby([t.day, q]).mean().unstack(); g = t.groupby("day"); return pd.DataFrame(dict(raw=m[5.] - m[1.], x=(g.s.first() * g["spy" + h].first())))
def slope(c): c = c.dropna(); return np.polyfit(c.x, c.raw, 1)[0]
def adj(e, c): b = slope(c); e = e.copy(); e["adj"] = e.raw - b * e.x; return e, b
def rows(name, v, extra={}):
    d = v.index.str[:10]; T = d >= "2026"; new = d >= "2026-10-06"; s = np.sign(-EV.x.reindex(d).to_numpy()); O = []
    for w, m in dict(pooled=T | True, FIT=~T, TEST=T, TEST_before_1006=T & ~new, TEST_from_1006=new, turn_up=s > 0, turn_down=s < 0).items():
        r = lib.stats(v[m]); z = v[m]; O.append(dict(test=name, window=w, **r, detectable=round(2.8 * r["se"], 2), wo_abs5=round(z[z.abs().rank(ascending=False) > 5].mean(), 2), **extra))
    return O
def label(R):
    r = {q["window"]: q for q in R}; t, a, b = r["pooled"]["t"], r["FIT"]["mean"], r["TEST"]["mean"]
    return "NO EFFECT SEEN" if abs(t) < 2 else "UNSTABLE" if a * b <= 0 else "FOLLOW" if t > 0 else "FADE"
def reg(t, h):
    """Per-day regression of s x hedged return on F1 (winsorised 1/99%, z-scored) and beta (z-scored): coefficient on F1."""
    o = {}
    for d, g in t.groupby("day"):
        a = g.F1.clip(*g.F1.quantile([.01, .99])); z = lambda v: (v - v.mean()) / v.std(); X = np.c_[np.ones(len(g)), z(a), z(g.beta)]
        o[d] = np.linalg.lstsq(X, (g.s * g["h" + h]).to_numpy(), rcond=None)[0][1]
    g = t.groupby("day"); return pd.DataFrame(dict(raw=pd.Series(o), x=g.s.first() * g["spy" + h].first()))
def main():
    ev, late, ct = load("ev"), load("late"), load("ct"); com = lambda t: t[t.grp == "common"]; E, L, C = com(ev), com(late), com(ct); pd.set_option("display.width", 250)
    g = E.groupby("day"); T1 = []; T2 = []; S = {}
    for h in ("60", "c"): T1 += rows("T1 SPY exit " + h, g.s.first() * g["spy" + h].first())
    T1 = pd.DataFrame(T1); T1.to_csv(lib.RES + "/t23_t1.csv", index=False); print(T1.to_string())
    def go(name, e, c):
        a, b = adj(e, c); S[name] = a
        for w in ("raw", "adj"): R = rows(f"{name} {w}", a[w], dict(b=round(b, 4))); T2.extend(R); print(name, w, "b", round(b, 3), label(R))
        return a, b
    e, c = spread(E, "F1", "c"), spread(C, "F1", "c"); a, b = go("T2 primary", e, c)
    bp = {p: slope(c[(c.index.str[-10:] >= "2026") == (p == "TEST")]) for p in P}; v = pd.Series({d: r.raw - bp[lib.period(d)] * r.x for d, r in e.iterrows()}); T2.extend(rows(f"T2 per-period b {bp}", v))
    X = np.c_[np.ones(len(c)), c.x]; u = c.raw - X @ np.linalg.lstsq(X, c.raw, rcond=None)[0]; print("controls: pairs", len(c), "calendar days", c.index.str[-10:].nunique(), "se(b)", round(float(np.sqrt(u.var() / ((c.x - c.x.mean()) ** 2).sum())), 4), "mean x events", round(e.x.mean(), 2), "b on events (not used)", round(slope(e), 3), "control mean raw", round(c.raw.mean(), 2))
    go("T2 half-shrunk beta", spread(halfbeta(E), "F1", "c"), spread(halfbeta(C), "F1", "c")); go("T2 regression per 1 sd F1", reg(E, "c"), reg(C, "c")); go("T2 ATR units x100", spread(E, "F1", "c", "atr"), spread(C, "F1", "c", "atr"))
    go("T2 one bar later", spread(L, "F1", "c"), c)
    for q in ("unknown", "etf"): go("T2 group " + q, spread(ev[ev.grp == q], "F1", "c"), spread(ct[ct.grp == q], "F1", "c"))
    big = e.x.abs().rank(ascending=False) <= 5; T2.extend(rows("T2 adj w/o 5 biggest SPY-move days", a.adj[~big])); T2 = pd.DataFrame(T2); T2.to_csv(lib.RES + "/t23_t2.csv", index=False)
    pd.DataFrame(a).assign(period=a.index.map(lib.period)).round(2).to_csv(lib.RES + "/t23_t2_days.csv"); print(T2.to_string()); G = []
    for f in F:
        for h in ("60", "c"):
            a, b = adj(spread(E, f, h), spread(C, f, h)); r = dict(cell=f"{f} {h}", b=round(b, 3))
            for w in ("adj", "raw"):
                R = rows("", a[w]); q = {z["window"]: z for z in R}; p = q["pooled"]; tt = a[w].mean() / (a[w].std() / len(a) ** .5)
                r.update({w: p["mean"], w + "_t": p["t"], w + "_p": 2 * TD.sf(abs(tt), p["n"] - 1), w + "_FIT": q["FIT"]["mean"], w + "_FIT_t": q["FIT"]["t"], w + "_TEST": q["TEST"]["mean"], w + "_TEST_t": q["TEST"]["t"], w + "_wo1": p["wo1"], w + "_share": p["best_share"], w + "_label": label(R)})
                # for a negative mean the 'best' day of the fade side is the lowest one
                if p["mean"] < 0: m = lib.stats(-a[w]); r[w + "_wo1"], r[w + "_share"] = -m["wo1"], m["best_share"]
            r["n"] = p["n"]; G.append(r)
    G = pd.DataFrame(G)
    for w in ("adj", "raw"):
        o = G[w + "_p"].sort_values(); k = np.flatnonzero(o.to_numpy() <= .10 * np.arange(1, 13) / 12); G[w + "_fdr10"] = G[w + "_p"].rank(method="first") <= (k.max() + 1 if len(k) else 0)
    G.round(4).to_csv(lib.RES + "/t23_t3.csv", index=False)
    for w in ("adj", "raw"): print(G[["cell", "n", "b"] + [q for q in G if q.startswith(w)]].round(3).to_string())
if __name__ == "__main__": main()
