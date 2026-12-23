"""B1 Part 1b, step 3 (descriptive, added after seeing step 2): the pool's 6 on the same columns as the fresh specs, the fresh
tier-1 up-context up-day-positive specs listed, and a predictive P for "6 of 28". Educational only - not financial advice."""
import os, sys, json, pickle
sys.path[:0] = ["/home/user/MCF", os.path.dirname(os.path.abspath(__file__))]
import numpy as np, pandas as pd
from types import SimpleNamespace
from scipy.stats import betabinom
from common import Panel, stats
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import Spec, CONTEXT
P = Panel(); shim = SimpleNamespace(a=P.a); T = os.environ["B1_TMP"]
up = P.daytype == "up"; va = np.array([d >= "2026-01-01" for d in P.days]); X = P.days == "2025-04-07"
def row(name, c, t1basis=""):
    s = Spec(c["side"], c["window"], c["geom"], c["min_adv"], [tuple(x) for x in c["conds"]])
    i = P.first(SC.spec_mask_idx(shim, s)); r = P.r(s.geom, i); k = np.isfinite(r); i, r = i[k], r[k]; d = P.day[i]; o = stats(r, d)
    x = r - P.control(s.geom, i, True, s.min_adv); P._c.clear(); u = up[d]; f = lambda m, v=r: stats(v[m], d[m])
    uu, a, b, e = f(u), f(u & ~va[d]), f(u & va[d]), f(u & ~X[d]); ex = f(u & va[d], x)
    return dict(name=name, window=s.window, geom=s.geom, conds=" & ".join(f"{q[0]}{q[1]}{q[2]:g}" for q in s.conds), min_adv=s.min_adv, n=o["n"], avg=o["avg"], t=o["t"], wo_best=o["wo_best"], best_share=o["best_share"],
                up_n=uu["n"], up_avg=uu["avg"], up_t=uu.get("t"), up_wo_best=uu.get("wo_best"), up_wo_0407=e.get("avg"), up_FIT_n=a["n"], up_FIT=a.get("avg"), up_VALID_n=b["n"], up_VALID=b.get("avg"), up_VALID_t=b.get("t"), up_VALID_excess=ex.get("avg"), up_VALID_excess_t=ex.get("t"))
q = pd.read_csv(os.environ["B1_POOL"]).set_index("pool_id"); R = [row(k, json.loads(q.spec_json[k])) for k in [f"POOL1222-{j}" for j in ("006", "117", "128", "144", "166", "188")]]
tot = []
for arm in ("main", "supp"):
    z = np.load(f"{T}/{arm}.npz"); p = pickle.load(open(f"{T}/{arm}.pkl", "rb"))["specs"]; N, S = z["N"], z["Sp"].astype(float)
    n1, n2 = N[:, ~va].sum(1), N[:, va].sum(1); pdy = N.sum(1) / P.n_days
    with np.errstate(all="ignore"): t1 = (S[:, ~va].sum(1) > 0) & (S[:, va].sum(1) > 0) & (n1 >= 30) & (n2 >= 15) & (pdy >= 1) & (pdy <= 40) & (N[:, up].sum(1) >= 30) & (S[:, up].sum(1) > 0)
    for i in np.flatnonzero(t1):
        if next(c for c in p[i][1]["conds"] if c[0] in CONTEXT)[1] == ">": R.append(row(f"fresh-{arm}-{i}", p[i][1]))
R = pd.DataFrame(R).round(4); R.to_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../results/p1b_six_vs_fresh.csv"), index=False); print(R.drop(columns=["min_adv"]).to_string())
for nm, k, n in (("main", 7, 11), ("supp", 7, 28), ("both", 14, 39)): b = betabinom(28, k + .5, n - k + .5); print(nm, "predictive P(>=6 of 28)", round(b.sf(5), 3), "P(<=6)", round(b.cdf(6), 3))
