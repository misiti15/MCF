"""Skeptic 3c (after the fact): fairer versions of the luck test. (1) OLD minus new names re-weighted to OLD's year x size mix, whole days bootstrapped;
(2) random name sets drawn WITH replacement (the first test reuses most of a small pool of big new names, so its spread is too narrow); (3) 159 vs other names of the same point-in-time size.
Label: 1-minute event backtest. Educational only - not financial advice. Usage: EG_DATA=<dir> python sk3_extra.py (after sk3_luck.py)"""
import os, json, numpy as np, pandas as pd
from score import RES
D = os.environ["EG_DATA"]; G = np.random.default_rng(1224); A = pd.read_parquet(D + "/sk3/v1_ranked.parquet"); L = A[A.day >= "2021"]; o, n = L[L.in159], L[~L.in159]; J = {}
def cell(x, yr): return (x.day.str[:4] if yr == 1 else np.where(x.day < "2025", "a", "b") if yr == 2 else pd.Series("", x.index)) + pd.Series(np.digitize(x.adv, [1e8, 3e8, 1e9]).astype(str), x.index)
def wboot(a, b, lab, yr, k=5000):
    """Pooled per-trade difference, b re-weighted to a's cells; whole days resampled; cells empty in b are dropped from both."""
    ca, cb = cell(a, yr), cell(b, yr); cs = sorted(set(ca) & set(cb)); a, b = a[ca.isin(cs)], b[cb.isin(cs)]; ca, cb = ca[a.index].map(cs.index).to_numpy(), cb[b.index].map(cs.index).to_numpy(); dy = {d: i for i, d in enumerate(sorted(set(a.day) | set(b.day)))}; da, db = a.day.map(dy).to_numpy(), b.day.map(dy).to_numpy(); C = len(cs); out = {}
    for col in ("R", "net"):
        va, vb = a[col].to_numpy(), b[col].to_numpy()
        def f(w):
            wa, wb = w[da], w[db]; q = np.bincount(ca, wa, C); s = np.bincount(cb, wb * vb, C); m = np.bincount(cb, wb, C); g = m > 0; return (wa * va).sum() / wa.sum() - (q[g] * s[g] / m[g]).sum() / q[g].sum()
        x = f(np.ones(len(dy))); r = np.array([f(np.bincount(G.integers(0, len(dy), len(dy)), minlength=len(dy)).astype(float)) for _ in range(k)]); out[col] = dict(target=va.mean(), matched_new=va.mean() - x, diff=x, t=x / r.std(), lo=np.quantile(r, .025), hi=np.quantile(r, .975), p_le0=(r <= 0).mean())
    J[lab] = dict(n=len(a), n_new=len(b), **out)
c = lambda x: x[x.day > "2025"]; f = lambda x: x[x.day < "2025"]; e = A[A.day < "2021"]
wboot(o, n, "2021+ year x size", 1); wboot(o, n, "2021+ size only", 0); wboot(c(o), c(n), "2025-26 size", 0); wboot(f(o), f(n), "2021-24 year x size", 1); wboot(e[e.in159], e[~e.in159], "2016-20 year x size (159 before its list years)", 1); wboot(A[A.in159], A[~A.in159], "2016+ year x size", 1)
def sets(tg, pool, lab, yr, k=2000):
    """Names drawn with replacement (bootstrap of names), each new draw adds that name's trades until OLD's cell quota is full."""
    ct, cp = cell(tg, yr), cell(pool, yr); q = ct.value_counts(); q = q[q.index.isin(set(cp))]; P = pool[cp.isin(q.index)]; cp = cp[P.index]; by = {s: list(zip(x.R, x.net, cp[x.index])) for s, x in P.groupby("sym")}; nm = list(by); r = []
    for _ in range(k):
        left = q.to_dict(); tot = sum(left.values()); need = tot; R = N = 0.
        while need:
            for a, b, z in by[nm[G.integers(len(nm))]]:
                if left[z]: left[z] -= 1; need -= 1; R += a; N += b
        r.append((R / tot, N / tot))
    r = np.array(r); t = tg[ct.isin(q.index)]; J["sets " + lab] = dict(n=int(q.sum()), **{c: dict(target=t[c].mean(), sets_mean=r[:, i].mean(), sd=r[:, i].std(), p95=np.quantile(r[:, i], .95), share_as_good=(r[:, i] >= t[c].mean()).mean()) for i, c in enumerate(("R", "net"))})
sets(o, n, "2021+ year x size", 1); sets(o, n, "2021+ size only", 0); sets(c(o), c(n), "2025-26 size", 0); sets(f(o), f(n), "2021-24 year x size", 1); sets(e[e.in159], e[~e.in159], "2016-20", 1)
def dt(x): d = x.groupby("day").R.mean(); return dict(n=len(x), R=d.mean(), t=d.mean() / d.std() * len(d) ** .5, pooledR=x.R.mean(), bp=x.net.mean())
for lab, X in (("2021+", L), ("2016+", A)):
    b = X[X.rk0 <= 105]; wboot(b[b.in159], b[~b.in159], lab + " top-105 at event: 159 vs others (era x size)", 2)
    J[lab + " size bands"] = {f"{h} rank0 {a}-{z}": dt(X[(X.in159 == k) & X.rk0.between(a, z)]) for a, z in ((1, 50), (51, 105), (106, 200), (201, 500)) for k, h in ((True, "159"), (False, "other"))}
    J[lab + " growth"] = {f"{h} {g}": dt(X[(X.in159 == k) & X.rk0.notna() & (m)]) for k, h in ((True, "159"), (False, "other")) for g, m in (("rank improved to today", X.rkT < X.rk0), ("rank fell", X.rkT >= X.rk0), ("not big at event (>105), later rank at least halved", (X.rk0 > 105) & (X.rkT < X.rk0 / 2)))}
J["OLD without MRNA 2026-08-19"] = dt(o[~((o.sym == "MRNA") & (o.day == "2026-08-19"))]); J["OLD 2025-26 without that day"] = dt(c(o)[c(o).day != "2026-08-19"])
s = o.groupby("sym").R.sum().sort_values(ascending=False); J["OLD top names R"] = s.head(6).to_dict(); J["OLD total R"] = o.R.sum(); J["159 all years"] = dt(A[A.in159]); J["OLD 2021-24 + 2016-20 (never the check set)"] = dt(A[A.in159 & (A.day < "2025")])
json.dump(J, open(RES + "/sk3_extra.json", "w"), indent=1, default=float)
for k, v in J.items(): print(k, json.dumps(v, default=lambda x: float(x)) if False else {a: ({c: round(float(d), 4) for c, d in b.items()} if isinstance(b, dict) else round(float(b), 4)) for a, b in v.items()} if isinstance(v, dict) else v)
