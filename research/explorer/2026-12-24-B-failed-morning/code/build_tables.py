"""Write events.csv, ev_<FIT|TEST>.parquet (event days) and ct_<FIT|TEST>.parquet (control day pairs) into B5_DATA. Prints counts only."""
import numpy as np, pandas as pd, lib
G, ETB = lib.groups(); D = lib.days(); M = {}; E = []; A = {}
for d in D:
    i, m = lib.spy_m(lib.day(d)); assert np.isfinite(m).all(), d; M[d] = m; q = lib.trigger(m)
    if q: E.append((d, *q))
trig = {e[0]: e[1] for e in E}; pairs = []
for d, k, j, x in E:                                          # up to 3 controls, nearest extreme first
    w = []
    for q in D:
        if q == d or lib.period(q) != lib.period(d) or trig.get(q, 99) <= k: continue
        jj, xx = lib.extreme(M[q], k)
        if np.sign(xx) == np.sign(x) and abs(abs(xx) - abs(x)) <= .10 and abs(xx) >= .20 and M[q][k] * np.sign(xx) > -.05: w.append((abs(abs(xx) - abs(x)), q, jj, xx))
    for a, q, jj, xx in sorted(w)[:3]: pairs.append((d, q, k, jj, xx))
P = pd.DataFrame(pairs, columns=["event", "day", "k", "j", "x"]); H = lib.Hist(); ev, ct, late = [], [], []
def tag(t): t["grp"] = t.sym.map(G).fillna("unknown"); t["etb"] = t.sym.map(ETB).fillna(False).astype(bool); return t
for d in D:
    z = None; e = [q for q in E if q[0] == d]; z = lib.day(d)
    for q in e: ev.append(tag(lib.table(d, z, H, *q[1:]))); late.append(tag(lib.table(d, z, H, *q[1:], extra=1)))
    for r in P[P.day == d].itertuples(): t = tag(lib.table(d, z, H, r.k, r.j, r.x)); t["event"] = r.event; ct.append(t)
    H.add(d, z)
Z = pd.DataFrame(E, columns=["day", "k", "j", "x"]); Z["period"] = Z.day.map(lib.period); Z["time"] = Z.k.map(lambda k: f"{(575 + 5 * k) // 60:02d}:{(575 + 5 * k) % 60:02d}")
Z["n_ctrl"] = Z.day.map(P.groupby("event").size()).fillna(0).astype(int); Z.to_csv(lib.RES + "/events.csv", index=False)
for n, L in (("ev", ev), ("late", late), ("ct", ct)):
    T = pd.concat(L, ignore_index=True)
    for p, g in T.groupby("period"): g.to_parquet(f"{lib.DATA}/{n}_{p}.parquet")
    A[n] = T.groupby("period").day.nunique().to_dict()
T = pd.concat(ev); print("sessions", len(D), pd.Series(D).map(lib.period).value_counts().to_dict()); print(A, "pairs", len(P)); print(Z.groupby(["period", np.sign(Z.x)]).size())
print("rows/day by group", (T.groupby("grp").size() / T.day.nunique()).round().to_dict(), "daily-beta share", round((T.nb < 10).mean(), 3)); print(T[["F1", "F2", "F4", "beta", "F6", "F7"]].describe().round(2).to_string())
