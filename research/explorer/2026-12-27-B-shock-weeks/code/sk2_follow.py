"""B18 skeptic, POST HOC follow-up: single legs, S1 without the Nov-Dec 2026 episode against calm, simultaneous intervals, HOLD with either sign. Educational only - not financial advice."""
import numpy as np, pandas as pd, stats as S
from scipy.stats import t as Tq
S.G = np.random.default_rng(205); r = pd.concat([S.load("fit").assign(per="FIT"), S.load("hold").assign(per="HOLD")], ignore_index=True); r = r[r.delay == 0]; s = r[r.use == "shock"]; c = r[r.use == "calm"]
SG = {t: (-1 if t in ("I2", "S2", "S5") else 1) for t in S.V}; R = []; add = lambda k, t, p, **o: R.append(dict(kind=k, test=t, per=p, **o))
def ci(v, ep, a): m = v.mean(); g = ep.nunique(); se = m / S.ept(v, ep); h = Tq.ppf(1 - a, g - 1) * se; return m - h, m + h
for t in S.V:
    d = s[s.test == t]; g = SG[t] * d.bp; lo, hi = ci(g, d.ep, .05 / 7); add("simultaneous 90% (7 tests)", t, "POOL", gross=g.mean(), cost=d.cost.mean(), lo=lo, hi=hi)
    if t[0] == "S":
        for L in ("long", "short"):
            for p in ("FIT", "HOLD", "POOL"):
                k = d[(d.per == p) | (p == "POOL")]; q = c[(c.test == t) & ((c.per == p) | (p == "POOL"))]; sg = np.sign(d[L].mean()); v = sg * k[L]; lo, hi = ci(v, k.ep, .05); dif, pp = S.vs_calm(k.assign(bp=k[L]), q.assign(bp=q[L]), sg)
                add("leg " + L, t, p, sign=sg, gross=v.mean(), cost=k.cost.mean(), lo=lo, hi=hi, net=(v - k.cost).mean(), t_gross=S.ept(v, k.ep), t_net=S.ept(v - k.cost, k.ep), calm=sg * q[L].mean(), diff_sc=dif, p_diff=pp)
for nm, k in (("HOLD", (s.per == "HOLD")), ("HOLD_xNov26", (s.per == "HOLD") & (s.date < "2026-11-01")), ("POOL_xNov26", s.date < "2026-11-01"), ("Nov26 only", s.date >= "2026-11-01")):
    d = s[k & (s.test == "S1")]; q = c[(c.test == "S1") & (c.per.isin(d.per.unique()))]
    if d.ep.nunique() > 1: dif, pp = S.vs_calm(d, q, 1); lo, hi = ci(d.bp, d.ep, .05); add("S1 vs calm", "S1", nm, gross=d.bp.mean(), cost=d.cost.mean(), lo=lo, hi=hi, net=(d.bp - d.cost).mean(), t_gross=S.ept(d.bp, d.ep), diff_sc=dif, p_diff=pp)
    else: add("S1 vs calm", "S1", nm, gross=d.bp.mean(), cost=d.cost.mean(), net=(d.bp - d.cost).mean(), t_gross=d.bp.mean() / d.bp.std() * len(d)**.5)
R = pd.DataFrame(R); R.to_csv(S.HERE + "/results/sk2_follow.csv", index=False, float_format="%.4f"); print(R.round(3).to_string(index=False))
# identity check of the published score on the frozen test
print(pd.DataFrame([S.row(S.load("hold"), "I2", -1)])[["days", "eps", "move", "cost", "net", "t_net", "p_net", "p_diff"]])
