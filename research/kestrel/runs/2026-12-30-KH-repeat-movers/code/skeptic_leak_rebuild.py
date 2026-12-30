# Educational only — not financial advice
"""Educational only — not financial advice

KH-04 skeptic LEAK, part 3: independent rebuild of the primary cells (A5, A6, A1, B1) with own code.

Inputs: the builder's REDUCED per-session pack files in scratch (daily/<day>.parquet, catraw/<day>.parquet,
spy/<day>.npz) = one row per pack symbol with its daily bar, the 09:30-09:49 facts, the best 90-minute moves and
the entry / exit prices.  NOT the builder's universe / controls / catalogue tables: eligibility, ATR14, ADV20,
break hold, the top-25 lists, repeat flags, baseline features, percentiles, rankers, betas and matched controls
are recomputed here symbol by symbol.  (The reduce step itself is checked against raw packs in
skeptic_leak_rawcheck.py.)  Then the result is compared row by row with universe.parquet.

Source label: a bar study on 2-year history bars (to 2026-10-05) and Live session bars (from 2026-10-06).
Not Live trades, not a 2-year backtest.  The holdout was already scored once; this is a re-computation of the
frozen cells, plus post-hoc looks that are labelled and counted in SKEPTIC_LEAK.md.  No Alpaca request.
"""
import os, sys, json, math
import numpy as np, pandas as pd

S = "/home/user/kh04-scratch"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_leak")
LN15 = math.log(1.5)
st = pd.read_csv(f"{S}/sessions.csv")
assert st.session.min() >= "2025-03-03"
good = st[st.good].session.tolist()
G = {s: i for i, s in enumerate(good)}
blk = dict(zip(st.session, st.block)); tier = dict(zip(st.session, st.tier)); dpart = dict(zip(st.session, st.dev_part.fillna("")))

# ------------------------------------------------------------------ load reduced data
fr = []
for s in good:
    d = pd.read_parquet(f"{S}/daily/{s}.parquet")
    c = pd.read_parquet(f"{S}/catraw/{s}.parquet", columns=["symbol", "mv_u", "mv_d", "pmv_u", "pmv_d"])
    d = d.merge(c, on="symbol", how="left")
    d["session"] = s; d["g"] = G[s]
    fr.append(d)
D = pd.concat(fr, ignore_index=True).sort_values(["symbol", "g"]).reset_index(drop=True)
print("pack symbol-sessions on good sessions:", len(D))

# ------------------------------------------------------------------ per-symbol prior facts (own loop)
n = len(D)
cols = {k: np.full(n, np.nan) for k in ("pc", "pc2", "atr14", "adv20", "tr1", "tr5", "dv1", "v20m", "low1")}
nd = np.zeros(n, int); hold = np.zeros(n, bool); isbrk = np.zeros(n, bool); span = np.zeros(n, int)
sym_arr = D.symbol.to_numpy().astype(str)
bounds = np.flatnonzero(np.r_[True, sym_arr[1:] != sym_arr[:-1], True])
O, H, L, C, DV, V20, Gi = (D[k].to_numpy(float) for k in ("open", "high", "low", "close", "dv", "vol20", "g"))
for a, b in zip(bounds[:-1], bounds[1:]):
    m = b - a
    o, h, l, c, dv, v20, g = O[a:b], H[a:b], L[a:b], C[a:b], DV[a:b], V20[a:b], Gi[a:b]
    pc = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isnan(pc), h - l, np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))))
    brk = np.zeros(m, bool)
    with np.errstate(all="ignore"):
        brk[1:] = np.abs(np.log(o[1:] / pc[1:])) >= LN15
    lastb = -10 ** 9
    for i in range(m):
        if brk[i]:
            lastb = g[i]
        hold[a + i] = (g[i] - lastb) <= 14
        nd[a + i] = i
        if i >= 1:
            cols["pc"][a + i] = c[i - 1]; cols["tr1"][a + i] = tr[i - 1]; cols["dv1"][a + i] = dv[i - 1]; cols["low1"][a + i] = l[i - 1]
        if i >= 2:
            cols["pc2"][a + i] = c[i - 2]
        if i >= 5:
            cols["tr5"][a + i] = tr[i - 5:i].mean()
        if i >= 14:
            cols["atr14"][a + i] = tr[i - 14:i].mean()
        if i >= 20:
            cols["adv20"][a + i] = dv[i - 20:i].mean(); cols["v20m"][a + i] = v20[i - 20:i].mean()
            span[a + i] = g[i] - g[i - 20]
    isbrk[a:b] = brk
for k, v in cols.items():
    D[k] = v
D["nd"], D["hold"], D["isbrk"], D["span20"] = nd, hold, isbrk, span

# ------------------------------------------------------------------ eligibility E(s)
with np.errstate(all="ignore"):
    base = (D.nd >= 20) & (D.pc >= 5) & (D.atr14 / D.pc >= 0.01) & (D.adv20 >= 75e6)
cover = (D.n20 >= 15) & D.has_late5
U = D[base & ~D.hold & cover & (D.g >= 20)].copy()
U["atr_pct"] = U.atr14 / U.pc; U["ladv"] = np.log(U.adv20); U["prng"] = U.tr1 / U.atr14; U["rr5"] = U.tr5 / U.atr14
U["pdv"] = U.dv1 / U.adv20; U["gap"] = (U.o930 - U.pc).abs() / U.atr14; U["or20"] = (U.hi20 - U.lo20) / U.atr14
U["rvol20"] = np.where(U.v20m > 0, U.vol20 / U.v20m, np.nan); U["fo20"] = (U.c950 - U.o930).abs() / U.atr14
U["mu"] = U.mv_u / U.atr14; U["md"] = U.mv_d / U.atr14
BASE9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
U = U.sort_values(["g", "symbol"]).reset_index(drop=True)
gs = U.groupby("g")
for f in BASE9:
    cnt = gs[f].transform("count")
    U[f + "_pr"] = ((gs[f].rank(method="average") - 0.5) / cnt).fillna(0.5)
U["q_rr5"] = np.minimum((U.rr5_pr * 5).astype(int), 4); U["q_or"] = np.minimum((U.or20_pr * 5).astype(int), 4)
U["t_atr"] = np.minimum((U.atr_pct_pr * 3).astype(int), 2)

# ------------------------------------------------------------------ top-25 lists (ties A-Z) and the % label
def toplist(x, col, k=25):
    x = x[np.isfinite(x[col])].sort_values([col, "symbol"], ascending=[False, True])
    return x.symbol.to_numpy()[:k], x[col].to_numpy()[:k]
lists = {}
yu = np.zeros(len(U), bool); ydn = np.zeros(len(U), bool); ypu = np.zeros(len(U), bool); ypd = np.zeros(len(U), bool)
for g, ix in gs.indices.items():
    x = U.iloc[ix]
    su, vu = toplist(x, "mu"); sd, vd = toplist(x, "md")
    lists[g] = (dict(zip(su, vu)), dict(zip(sd, vd)), set(x.symbol))
    s2 = x.symbol.to_numpy()
    yu[ix] = np.isin(s2, su); ydn[ix] = np.isin(s2, sd)
    pu, _ = toplist(x, "pmv_u"); pd_, _ = toplist(x, "pmv_d")
    ypu[ix] = np.isin(s2, pu); ypd[ix] = np.isin(s2, pd_)
U["y_up"], U["y_dn"] = yu, ydn; U["y"] = yu | ydn; U["y_pct"] = ypu | ypd

# ------------------------------------------------------------------ repeat flags from prior good sessions' lists
N = len(U); mem = np.zeros((N, 5), bool); cnt5 = np.zeros(N, int); lag_last = np.zeros(N, int); last_side = np.zeros(N, int)
gg = U.g.to_numpy(); ss = U.symbol.to_numpy().astype(str)
for i in range(N):
    for k in range(1, 6):
        t = lists.get(gg[i] - k)
        if t is None:
            continue
        up, dn, _ = t
        iu, idn = ss[i] in up, ss[i] in dn
        if iu or idn:
            mem[i, k - 1] = True
            if lag_last[i] == 0:
                lag_last[i] = k
                last_side[i] = (1 if up[ss[i]] >= dn[ss[i]] else -1) if (iu and idn) else (1 if iu else -1)
cnt5 = mem.sum(axis=1)
for k in range(5):
    U[f"mem_{k+1}"] = mem[:, k]
U["CNT5"], U["REP5"], U["lag_last"], U["last_side"] = cnt5, cnt5 > 0, lag_last, last_side
U["split"] = U.session.map(blk); U["tier"] = U.session.map(tier); U["dev_part"] = U.session.map(dpart)
U["hist_gap"] = U.span20 != 20

# ------------------------------------------------------------------ betas (own: per row, prior 60 good sessions)
px = D.pivot(index="g", columns="symbol", values="close").reindex(range(len(good)))
ret = np.log(px / px.shift())
spy_r = ret["SPY"].to_numpy()
beta = np.ones(N)
colpos = {s: j for j, s in enumerate(ret.columns)}
R = ret.to_numpy()
for i in range(N):
    g = gg[i]; a = max(0, g - 60)
    y = R[a:g, colpos[ss[i]]]; x = spy_r[a:g]
    ok = np.isfinite(y) & np.isfinite(x)
    if ok.sum() >= 30 and g - a >= 30:
        xx, yy = x[ok], y[ok]
        vx = ((xx - xx.mean()) ** 2).sum()
        if vx > 0:
            b = ((xx - xx.mean()) * (yy - yy.mean())).sum() / vx
            if np.isfinite(b):
                beta[i] = min(4.0, max(-3.0, b))
U["beta"] = beta

# ------------------------------------------------------------------ forward move 09:51+ -> 90 minutes (unsigned), SPY leg
spyz = {s: np.load(f"{S}/spy/{s}.npz") for s in good}
adj = np.full(N, np.nan); raw = np.full(N, np.nan)
me, pe, p90, m90 = U.m_e.to_numpy(), U.p_e.to_numpy(float), U.px90.to_numpy(float), U.mx90.to_numpy()
sess = U.session.to_numpy()
for i in range(N):
    if me[i] < 21 or not np.isfinite(p90[i]) or not np.isfinite(pe[i]):
        continue
    assert me[i] <= 25 and m90[i] >= me[i]
    z = spyz[sess[i]]
    so = z["O"][me[i]]
    cc = z["C"][: m90[i] + 1]; fin = np.flatnonzero(np.isfinite(cc))
    if not np.isfinite(so) or not len(fin):
        continue
    lr = math.log(p90[i] / pe[i]); ls = math.log(cc[fin[-1]] / so)
    raw[i] = lr * pe[i] / U.atr14.iat[i]; adj[i] = (lr - beta[i] * ls) * pe[i] / U.atr14.iat[i]
U["adj90"], U["raw90"] = adj, raw
U["valid90"] = np.isfinite(adj)

# ------------------------------------------------------------------ matched controls (own loop), excess e90
e90 = np.full(N, np.nan); nctrl = np.zeros(N, int)
key = U.g.to_numpy() * 100 + U.q_rr5.to_numpy() * 10 + U.t_atr.to_numpy()
orv = U.or20.to_numpy(float); val = U.valid90.to_numpy()
for _, ix in pd.Series(np.arange(N)).groupby(key).indices.items():
    pool = [j for j in ix if val[j] and cnt5[j] == 0]
    if not pool:
        continue
    for i in ix:
        if not (val[i] and cnt5[i] > 0):
            continue
        cand = sorted(pool, key=lambda j: (abs(orv[j] - orv[i]), ss[j]))[:5]
        nctrl[i] = len(cand)
        e90[i] = last_side[i] * (adj[i] - np.mean([adj[j] for j in cand]))
U["e90"], U["nctrl"] = e90, nctrl
U.to_parquet(f"{S}/skeptic_leak_universe.parquet", index=False)
print("rows", len(U), U.groupby("split").size().to_dict())
