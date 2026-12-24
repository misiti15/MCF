"""T4: is it the failure? Events minus matched controls (F1 top-bottom fifth; finalists; SPY itself), bootstrap by calendar day.
Interpretations: only events with >= 1 control enter a difference; an event's controls are averaged first; b = OLS slope (with intercept) of the
control-pair spread on s x SPY's return, one b per exit on all control pairs (FIT + TEST), refitted in every draw. Bootstrap: calendar days (event and
control days together) are redrawn, so a control day used by several events, or that is itself an event, moves as one block. t = difference / bootstrap SE.
Educational only - not financial advice."""
import json, lib, rules, numpy as np, pandas as pd
rng = np.random.default_rng(5); B = 5000
ev = pd.concat([rules.prep("ev", p) for p in ("FIT", "TEST")], ignore_index=True); ct = pd.concat([rules.prep("ct", p) for p in ("FIT", "TEST")], ignore_index=True)
R = [tuple(int(x) if x.isdigit() and i == 1 else x for i, x in enumerate(f.split("|"))) for f in json.load(open(lib.RES + "/finalists.json"))["finalists"]]
def table(t, by):
    g = t.groupby(by); o = g[["day", "k", "s", "spy60", "spyc"]].first(); 
    if by == "pair": o["event"] = g.event.first()
    for h in ("60", "c"):
        y = (t.s * t["h" + h]); a = y[t.qF1 == 5].groupby(t[by]).mean() - y[t.qF1 == 1].groupby(t[by]).mean()
        o["raw" + h] = a; o["spy_s" + h] = o.s * o["spy" + h]
    for r in R:
        n = "|".join(map(str, r)); o[n] = rules.rule(t, r, by=by).net
        a = t.copy(); a["q" + r[0]] = r[1]; o["univ|" + n] = rules.rule(a, r, by=by).net      # every common stock, same side, same minute
    return o
E, C = table(ev, "day"), table(ct, "pair"); C = C[C.event.isin(E.index)]
assert (C.k.to_numpy() == E.k.reindex(C.event).to_numpy()).all() and (C.s.to_numpy() == E.s.reindex(C.event).to_numpy()).all()
E["period"] = [lib.period(d) for d in E.index]; C["period"] = C.event.map(E.period); nc = C.groupby("event").size(); M = E[E.index.isin(nc.index)].copy()
trig = E.k; C["later_event"] = C.day.isin(E.index)
def slope(y, x, w): xm = (w * x).sum() / w.sum(); ym = (w * y).sum() / w.sum(); return (w * (x - xm) * (y - ym)).sum() / (w * (x - xm) ** 2).sum()
out, bs = [], {}
def diff(name, col, adj=None):
    y1, y2 = M[col].to_numpy(), C[col].to_numpy(); x1 = M["spy_s" + adj].to_numpy() if adj else 0 * y1; x2 = C["spy_s" + adj].to_numpy() if adj else 0 * y2
    b = slope(y2, x2, np.ones(len(y2))) if adj else 0.; a = 1 / nc.reindex(C.event).to_numpy()
    if adj: bs[adj] = {p: round(slope(y2[q], x2[q], np.ones(q.sum())), 3) for p, q in (("ALL", np.ones(len(y2), bool)), ("FIT", (C.period == "FIT").to_numpy()), ("TEST", (C.period == "TEST").to_numpy()))}
    cal = sorted(set(M.index) | set(C.day)); ix = {d: i for i, d in enumerate(cal)}; i1 = np.array([ix[d] for d in M.index]); i2 = np.array([ix[d] for d in C.day])
    d = pd.Series(y1 - b * x1, M.index) - pd.Series((y2 - b * x2), C.event).groupby(level=0).mean().reindex(M.index)
    W = np.stack([np.bincount(rng.integers(0, len(cal), len(cal)), minlength=len(cal)) for _ in range(B)]); bb = [slope(y2, x2, w[i2]) if adj else 0. for w in W]
    for p in ("FIT", "TEST", "POOLED"):
        m1 = (M.period == p).to_numpy() | (p == "POOLED"); m2 = (C.period == p).to_numpy() | (p == "POOLED"); dr = []
        for w, bj in zip(W, bb):
            u, v = w[i1] * m1, w[i2] * a * m2; dr.append((u * (y1 - bj * x1)).sum() / u.sum() - (v * (y2 - bj * x2)).sum() / v.sum())
        st = lib.stats(d[m1]); se = np.std(dr, ddof=1); lo, hi = np.percentile(dr, [2.5, 97.5])
        out.append(dict(test=name, period=p, n=st["n"], event=round((y1 - b * x1)[m1].mean(), 2), control=round((y1 - b * x1)[m1].mean() - st["mean"], 2), diff=st["mean"], boot_se=round(se, 2), boot_t=round(st["mean"] / se, 2),
            lo95=round(lo, 1), hi95=round(hi, 1), plain_t=st["t"], wo1=st["wo1"], wo2=st["wo2"], best_share=st["best_share"]))
for h in ("60", "c"): diff("F1 raw " + h, "raw" + h); diff("F1 adj " + h, "raw" + h, h); diff("SPY signed " + h, "spy_s" + h)
for r in R: diff("rule " + "|".join(map(str, r)), "|".join(map(str, r)))
T = pd.DataFrame(out); T.to_csv(lib.RES + "/t4_diff.csv", index=False)
U = []
for r in R:                                                             # finalist minus the same-minute equal-side mean, every event day
    n = "|".join(map(str, r)); post = np.array(E.index >= "2026-10-06")
    for p, m in (("FIT", E.period == "FIT"), ("TEST", E.period == "TEST"), ("POOLED", E.period != "")):
        for lab, v in (("rule net", E[n]), ("universe net", E["univ|" + n]), ("rule - universe", E[n] - E["univ|" + n])): U.append(dict(rule=n, period=p, what=lab, **lib.stats(v[m])))
U = pd.DataFrame(U); U.to_csv(lib.RES + "/t4_universe.csv", index=False)
S = [dict(who=w, period=p, exit=h, share_with_turn=round((t["spy_s" + h][m] > 0).mean(), 2), median=round(t["spy_s" + h][m].median(), 1), **lib.stats(t["spy_s" + h][m])) for w, t in (("event", E), ("event with control", M), ("control pair", C)) for h in ("60", "c") for p, m in (("FIT", t.period == "FIT"), ("TEST", t.period == "TEST"), ("POOLED", t.period != ""), ("s=+1", t.s > 0), ("s=-1", t.s < 0))]
S = pd.DataFrame(S); S.to_csv(lib.RES + "/t4_spy.csv", index=False)
print("events", E.period.value_counts().to_dict(), "with controls", M.period.value_counts().to_dict(), "controls per event", nc.value_counts().to_dict(), "pairs", len(C), "distinct control days", C.day.nunique(), "max reuse", C.day.value_counts().max(), "control days that trigger later", int(C.later_event.sum()))
print("b", bs); print(T.to_string()); print(U.to_string()); print(S.to_string())
E.to_csv(lib.RES + "/t4_event_days.csv"); C.to_csv(lib.RES + "/t4_control_pairs.csv")
