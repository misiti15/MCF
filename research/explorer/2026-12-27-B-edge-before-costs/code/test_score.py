"""B16: synthetic check of verdict() and the luck line. No real data. python test_score.py. Educational only - not financial advice."""
import os, numpy as np, pandas as pd
os.environ.setdefault("B16_DATA", "/tmp"); import score as s
def fake(mu, nd=300, seed=1):
    g = np.random.default_rng(seed); R = []
    for (ev, d), m in mu.items():
        for t in range(nd):
            for _ in range(5): R.append(dict(ev=ev, dir=d, date=f"{t:04d}", i=0, cost=8., gap=0., **{f"{a}{h}": m + g.normal(0, 30) for a in "hxdr" for h in s.HZ}))
    return pd.DataFrame(R)
MU = {(0, 1): 0, (1, 1): 20, (2, -1): -20, (3, 1): 0, (5, 1): 4, (6, 1): 20}; m = s.table(fake(MU)); m["survives"] = (m.ev > 0) & (m.t.abs() > m.crit) & (m.move.abs() > m.cost_day)
S = [dict(ev=r.ev, dir=r["dir"], min=r["min"], side="follow" if r.move > 0 else "fade") for _, r in m[m.survives].iterrows()]; assert {(x["ev"], x["side"]) for x in S} == {(1, "follow"), (2, "fade"), (6, "follow")}
MU[6, 1] = -20; e = fake(MU, seed=2); r = s.table(e); cal = sorted(e.date.unique()); pv = {(x["ev"], x["dir"], x["min"]): s.boot_p(s.days(e, f"h{x['min']}")[(x["ev"], 1 if x["dir"] == "up" else -1)].reindex(cal).to_numpy(), 1 if x["side"] == "follow" else -1) for x in S}
m["v"], h = s.verdict(m, r, S, pv); print(m.groupby("ev").v.unique(), "\nluck line", m.crit[0]); v = m.groupby("ev").v.agg(set); assert v[1] == {"PASS"} and v[2] == {"PASS"} and v[6] == {"DID NOT REPEAT"} and v[3] == {"RULED OUT"} and v[5] == {"RULED OUT (real but too small)"}; print("ok")
