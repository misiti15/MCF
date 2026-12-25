"""B8 T2 knock-out, and T4b the same on the 200 pool setups and fresh random specs. 2-year screen. Usage: python t2_knock.py <pool.csv>. Educational only - not financial advice."""
import json, sys, time
import numpy as np, pandas as pd
from lib import *
from types import SimpleNamespace
from mcf.research.generator import screen as SC
from mcf.research.generator.spec import IND
OUT = Path(__file__).parents[1] / "results"; P = Panel(); main = np.array([d <= MAIN_END for d in P.days]); mrow = main[P.day]; T0 = time.time()

def knock(r, trades, others, kval_ok, fires):
    """trades: trade rows; others: rows meeting every condition but K, with K finite and failing; fires: every row where the full rule is true"""
    if not len(trades): return None
    ff = np.full(P.sd[-1] + 1, 10**9); f = P.first(fires); ff[P.sd[f]] = P.bar[f]
    o = others[mrow[others]]; o = o[P.bar[o] < ff[P.sd[o]]]; v = np.clip(np.asarray(P.a[f"g_{r.side}_{r.geom}"][o], float), -3, 3); ok = np.isfinite(v); o, v = o[ok], v[ok]
    n = np.bincount(P.slot[o], minlength=P.n_days * 63); m = np.bincount(P.slot[o], v, minlength=P.n_days * 63); y = np.clip(np.asarray(P.a[f"g_{r.side}_{r.geom}"][trades], float), -3, 3); s = P.slot[trades]
    has = n[s] > 0; 
    with np.errstate(all="ignore"): d = np.where(has, y - m[s] / n[s], np.nan)
    b, se, t, k, G = tmean(d, P.day[trades]); return dict(n=len(trades), share=float(has.mean()), med_comp=float(np.median(n[s][has])) if has.any() else 0, days=G, b=b, se=se, t=t, testable=bool(has.mean() >= .5 and G >= 20)), d

def gen(r, K, trades=None):
    base = P.where(r, drop={K}); v = np.asarray(P.a[K][base], np.float32); hit = np.ones(len(base), bool)
    for n, op, x in r.conds:
        if n == K: hit &= cmp(v, op, np.float32(np.float16(x)))
    fires = base[hit]; tr = P.first(fires) if trades is None else trades; return knock(r, tr[mrow[tr]], base[~hit & np.isfinite(v)], None, fires)

rows, D2 = [], {}
for rank, key, fam, K, *_ in SU.S:
    if rank in SU.NOT_TESTABLE: continue
    r, tr = P.trades(rank, key)
    if r.conds: q = gen(r, K, tr)
    else: i, c = P.hand(key); o = allbut(c, "K"); q = knock(r, tr[mrow[tr]], i[o & ~c["K"]], None, i[o & c["K"]])
    if q: rows.append(dict(rank=rank, key=key, fam=fam, K=K, side=r.side, **q[0])); D2[rank] = (q[1], P.day[tr[mrow[tr]]])
F = pd.DataFrame(rows).set_index("rank")
rng = np.random.default_rng(20261226); W = rng.choice([-1., 1.], (5000, P.n_days)); Z = {}
for k, (d, day) in D2.items():
    ok = np.isfinite(d); 
    if ok.sum() < 10: continue
    u, i = np.unique(day[ok], return_inverse=True); s0 = np.bincount(i, d[ok]); den = np.sqrt((s0 ** 2).sum()); z = W[:, u] @ s0 / den; o = s0.sum() / den; F.loc[k, "p"] = (1 + (z >= o).sum()) / 5001; F.loc[k, "p_wrong"] = (1 + (z <= o).sum()) / 5001; Z[k] = W[:, u] @ s0 / ok.sum()
F.to_csv(OUT / "t2_knock.csv"); print(F.round(3).to_string(), round(time.time() - T0), flush=True)
fam = {f: dict(b=float(F.b[g].mean()), se=float(np.column_stack([Z[k] for k in g]).mean(1).std()), n=len(g)) for f, g in ((f, [k for k in x.index if k in Z and x.testable[k]]) for f, x in F.groupby("fam")) if g}

def firstK(conds): return next((c[0] for c in conds if c[0] in IND and IND[c[0]][0] == "trigger"), None)
def one(src, name, side, window, geom, adv, conds):
    r = Rule(side, geom, adv, WINDOWS[window], conds=[tuple(c) for c in conds]); K = firstK(conds); q = gen(r, K); return dict(src=src, name=name, side=side, geom=geom, K=K, **q[0]) if q else None
R = []
pool = pd.read_csv(sys.argv[1])
for _, x in pool.iterrows(): j = json.loads(x.spec_json); R.append(one("pool", x.pool_id, j["side"], j["window"], j["geom"], j["min_adv"], j["conds"]))
print("pool done", round(time.time() - T0), flush=True)
shim = SimpleNamespace(a=P.a, split=np.array([0 if d <= "2025-12-31" else 1 for d in P.days], np.int8)[P.day]); seen = set(pool.spec_key); npass = 0
for sd in (2026122801, 2026122802):
    sp, _ = SC.generate(SC.quantile_table(shim, seed=sd), 1000, sd, seen, set()); seen |= {s.key() for s in sp}
    for s in sp:
        r = Rule(s.side, s.geom, s.min_adv, WINDOWS[s.window], conds=[tuple(c) for c in s.conds]); i = P.first(P.where(r)); i = i[mrow[i]]
        if not len(i): continue
        x = P.net(r, i); e = np.array([d <= "2025-12-31" for d in P.days])[P.day[i]]; ok = np.isfinite(x)
        if (e & ok).sum() < 30 or (~e & ok).sum() < 15 or not 1 <= len(i) / main.sum() <= 40 or x[e & ok].mean() <= 0 or x[~e & ok].mean() <= 0: continue
        npass += 1; R.append(one("random", s.key(), s.side, s.window, s.geom, s.min_adv, s.conds))
    print("random", sd, npass, round(time.time() - T0), flush=True)
C = pd.DataFrame([x for x in R if x]); C.to_csv(OUT / "t4b_comparators.csv", index=False)
G = C[C.testable].groupby(["src", "side"]).b.describe(); med = C[(C.src == "random") & C.testable].groupby("side").b.median()
F["rand_median"] = F.side.map(med); F["above_random"] = F.b > F.rand_median; F.to_csv(OUT / "t2_knock.csv")
S = dict(families=fam, random_pass=npass, medians=med.to_dict(), n_testable=int(F.testable.sum()), pos=int((F.b[F.testable] > 0).sum()), above=int(F.above_random[F.testable].sum())); (OUT / "t2_summary.json").write_text(json.dumps(S, indent=1)); print(G, S)
