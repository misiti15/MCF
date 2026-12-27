"""A14 T2: D1 (ceiling, split-half) and D2 (60% overlap rule against Live). Older setups only (both first seated before 12-07).
Educational only - not financial advice.   python t2_rule60.py <work dir>   -> results.json, arrays for chart.py"""
import sys, json, re, os
import numpy as np, pandas as pd
W = sys.argv[1]; O = os.path.dirname(os.path.abspath(__file__)); B = 2000; rng = np.random.default_rng(1427)
CUT, OLD, A0, END = "2026-12-07", "2026-12-04", "2026-12-02", "2026-12-24"; cfgs = []
def cfg(name, planned=False): cfgs.append(("planned " if planned else "[added] ") + name)
# ---------- load
T = pd.read_csv(f"{W}/trades.csv.gz", low_memory=False); T = T[T.account != "graveyard"]
S = pd.read_csv(f"{W}/setup_sessions.csv.gz", low_memory=False); first = S.groupby("setup").date.min(); S = S[S.account != "graveyard"]
old = set(first[first < CUT].index); T = T[T.setup.isin(old)]; S = S[S.setup.isin(old)]
side = T.groupby("setup").side.agg(lambda x: x.mode()[0]); mixed = int((T.groupby("setup").side.nunique() > 1).sum())
D = T.pivot_table(index="date", columns="setup", values="r", aggfunc="mean").sort_index(); names = list(D.columns); ix = {k: i for i, k in enumerate(names)}
dates = np.array(D.index); V = D.to_numpy().T; M = np.isfinite(V); V0 = np.where(M, V, 0.); sg = side.reindex(names).to_numpy()
P = pd.read_parquet(f"{W}/pairs.parquet", columns=["a", "b", "same_side", "n_a", "n_b", "overlap", "x1"])
low = sorted(set(P.a[P.n_a < 30]) | set(P.b[P.n_b < 30]))
P = P[(P.n_a >= 30) & (P.n_b >= 30)]
base = lambda s: (lambda t: base(t) if t != s else s)(re.sub(r"(-WB\d+|-FD|-RQ[^-]*)$", "", s))
# clusters (item 5)
par = {}
def fd(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
allp = set(names) | set(P.a) | set(P.b)
for s in allp: par[fd(s)] = fd("#" + base(s))
for a, b in P.loc[P.x1 > .6, ["a", "b"]].to_numpy(): par[fd(a)] = fd(b)
cl = pd.factorize(np.array([fd(s) for s in names]))[0]; nc = cl.max() + 1
# ---------- helpers
def moments(I, J, m):
    m = M[I] & M[J] & m; x = np.where(m, V0[I], 0); y = np.where(m, V0[J], 0); return m.astype(float), x, y, x * x, y * y, x * y
def corr(mm, w=None):
    q = [k.sum(1) if w is None else k @ w for k in mm]; n = q[0]
    with np.errstate(all="ignore"):
        vx, vy, c = q[3] / n - (q[1] / n) ** 2, q[4] / n - (q[2] / n) ** 2, q[5] / n - q[1] * q[2] / n ** 2; r = c / np.sqrt(vx * vy)
        r = np.where((vx > 1e-12) & (vy > 1e-12), r, np.nan)
    return np.clip(r, -.95, .95)
def wc(x, y, w):       # weighted corr and slope of y on x, columns = draws
    s = w.sum(0); mx, my = (w * x).sum(0) / s, (w * y).sum(0) / s; c = (w * (x - mx) * (y - my)).sum(0); vx = (w * (x - mx) ** 2).sum(0)
    return c / np.sqrt(vx * (w * (y - my) ** 2).sum(0)), c / vx
def sadj(z, w, s):
    z = z.copy()
    for k in (-1, 1):
        m = s == k
        if m.any(): z[m] = z[m] - (w[m] * z[m]).sum(0) / w[m].sum(0)
    return z
def pw(I, J): e = rng.exponential(size=(nc, B)); return e[cl[I]] * e[cl[J]]
def rg(*xs):           # wider of the bootstrap ranges
    q = [np.nanpercentile(x, [2.5, 97.5]) for x in xs]; return [round(float(min(a[0] for a in q)), 3), round(float(max(a[1] for a in q)), 3)]
f3 = lambda x: round(float(x), 3)
allI, allJ = np.triu_indices(len(names), 1); E = dates <= OLD; L = dates >= CUT; AR = dates >= A0
R = {"note": "Educational only - not financial advice", "older_setups_live": len(names), "mixed_side_setups": mixed, "clusters_all": int(nc), "dropped_lt30_screen_signals": low}
# ---------- D1
def twin_period(I, J, ma, mb, na, nb, label):   # corr between two disjoint sets of days
    a, b = moments(I, J, ma), moments(I, J, mb); n1, n2 = a[0].sum(1), b[0].sum(1); r1, r2 = corr(a), corr(b)
    k = (n1 >= na) & (n2 >= nb) & np.isfinite(r1) & np.isfinite(r2); I, J, n1, n2, r1, r2 = I[k], J[k], n1[k], n2[k], r1[k], r2[k]
    a, b = [x[k] for x in a], [x[k] for x in b]; z1, z2 = np.arctanh(r1), np.arctanh(r2); s = sg[I] * sg[J]
    w = 1 / (1 / (n1 - 3) + 1 / (n2 - 3)); c0, s0 = wc(z1, z2, w); w1 = w[:, None]; adj = wc(sadj(z1, w, s), sadj(z2, w, s), w)[0]
    bs = pw(I, J) * w1; Z1, Z2 = z1[:, None], z2[:, None]; cs, ss = wc(Z1, Z2, bs); o = np.ones((1, B)); csa = wc(sadj(Z1 * o, bs, s), sadj(Z2 * o, bs, s), bs)[0]
    cd, sd, cda = [], [], []
    for _ in range(8):
        e = rng.exponential(size=(len(dates), B // 8)); y1, y2 = np.arctanh(corr(a, e)), np.arctanh(corr(b, e)); ww = np.repeat(w1, B // 8, 1); q = wc(y1, y2, ww)
        cd.append(q[0]); sd.append(q[1]); cda.append(wc(sadj(y1, ww, s), sadj(y2, ww, s), ww)[0])
    out = dict(pairs=int(k.sum()), setups=len(set(I) | set(J)), clusters=len(set(cl[I]) | set(cl[J])), median_days=[float(np.median(n1)), float(np.median(n2))], corr=f3(c0), corr_range=rg(cs, np.concatenate(cd)),
               corr_side_adjusted=f3(adj), corr_side_adjusted_range=rg(csa, np.concatenate(cda)), slope=f3(s0), slope_range=rg(ss, np.concatenate(sd)))
    out["by_first_r"] = []
    for lo, hi in ((-1, -.2), (-.2, 0), (0, .2), (.2, .5), (.5, 1)):
        m = (r1 >= lo) & (r1 < hi)
        if m.sum() < 10: continue
        nn = (n2 - 3)[m][:, None]; v = lambda ww: (ww * r2[m][:, None]).sum(0) / ww.sum(0); out["by_first_r"].append(dict(first_r=[lo, hi], pairs=int(m.sum()), mean_first=f3(np.average(r1[m], weights=n1[m] - 3)), mean_second=f3(v(nn)[0]), setup_range=rg(v(bs[m] / w1[m] * nn))))
    cfgs.append(label); return out
R["D1_ceiling"] = twin_period(allI, allJ, E, L, 5, 5, "planned D1 all older setups")
R["D1_early_ge10days"] = twin_period(allI, allJ, E, L, 10, 5, "[added] D1 early >= 10 days")
pk = {tuple(sorted((ix[a], ix[b]))) for a, b in zip(P.a, P.b) if a in ix and b in ix}; inP = np.array([(i, j) in pk for i, j in zip(allI, allJ)])
R["D1_screen_pool_only"] = twin_period(allI[inP], allJ[inP], E, L, 5, 5, "[added] D1 only pairs the P1 models can use")
# split half: odd / even common days of each pair, main window
for lab, per, tag in (("split_half_to_1204", E, "planned D1 split-half (asked in task)"), ("split_half_to_1224", dates <= END, "[added] split-half incl. December")):
    c = M[allI] & M[allJ] & per; o = np.cumsum(c, 1) * c; R[lab] = twin_period(allI, allJ, o % 2 == 1, c & (o % 2 == 0), 5, 5, tag)
    q = R[lab]; mm = moments(allI, allJ, c); n = mm[0].sum(1); r = corr(mm); k = (n >= 10) & np.isfinite(r); z = np.arctanh(r[k]); w = n[k] - 3
    m1, m2 = moments(allI, allJ, o % 2 == 1), moments(allI, allJ, c & (o % 2 == 0)); z1, z2 = np.arctanh(corr(m1)), np.arctanh(corr(m2)); g = np.isfinite(z1) & np.isfinite(z2) & (n >= 10); ww = w = (n[g] - 6)
    a1, a2 = np.average(z1[g], weights=w), np.average(z2[g], weights=w); tau = np.average((z1[g] - a1) * (z2[g] - a2), weights=w)
    q["spearman_brown_full"] = f3(2 * q["corr"] / (1 + q["corr"])); q["spread_of_true_links_sd_z"] = f3(np.sqrt(max(tau, 0)))
    rel = {}
    for nd in (5, 6, 8, 14, 20, 40):    # pure-noise variance of clipped z at n days, by simulation
        x, y = rng.standard_normal((2, 40000, nd)); x -= x.mean(1, keepdims=True); y -= y.mean(1, keepdims=True)
        v = np.arctanh(np.clip((x * y).sum(1) / np.sqrt((x * x).sum(1) * (y * y).sum(1)), -.95, .95)).var(); rel[nd] = dict(noise_sd_r=f3(1 / np.sqrt(nd - 1)), reliability=f3(tau / (tau + v)), best_possible_score=f3(np.sqrt(max(tau, 0) / (tau + v))))
    q["reliability_by_common_days"] = rel
# ---------- D2
P = P[P.a.isin(ix) & P.b.isin(ix)].reset_index(drop=True); I, J = P.a.map(ix).to_numpy(), P.b.map(ix).to_numpy(); s = P.same_side.to_numpy(); ov = P.overlap.to_numpy()
twin = np.array([base(a) == base(b) for a, b in zip(P.a, P.b)])
R["D2_side_check_mismatch_pairs"] = int((sg[I] * sg[J] != s).sum())
K = T.drop_duplicates(["setup", "date", "symbol"]); di = {d: i for i, d in enumerate(dates)}
key = pd.factorize(K.date + K.symbol)[0]; X = np.zeros((len(names), key.max() + 1), bool); X[K.setup.map(ix), key] = True; kd = np.zeros(key.max() + 1, int); kd[key] = K.date.map(di)
C = np.stack([X[:, kd == d].sum(1) for d in range(len(dates))], 1).astype(float)
IN = np.stack([(lambda x: x @ x.T)(X[:, kd == d].astype(np.float32)) for d in range(len(dates))], 2)   # setup x setup x date
IAB = IN[I, J].astype(float); MN = np.minimum(C[I], C[J])
seat = S.groupby(["date", "account"]).setup.agg(lambda x: [ix[k] for k in x if k in ix]); share = np.zeros((len(names), len(names), len(dates)), bool)
for (d, _), l in seat.items():
    if d in di: share[np.ix_(l, l, [di[d]])] = True
BANDS = [("0-20", -1, .2), ("20-40", .2, .4), ("40-60", .4, .6), ("60+", .6, 2)]
def d2(per, sel, bands=BANDS, sess=True):
    mm = moments(I, J, per); n = mm[0].sum(1); r = corr(mm); k = (n >= 5) & np.isfinite(r) & sel; w0 = np.where(k, n - 3, 0.); r = np.where(k, r, 0.)
    com = (M[I] & M[J] & per); a, b = np.where(com, IAB, 0), np.where(com, MN, 0); e = pw(I, J); draws = [rng.exponential(size=(len(dates), 250)) for _ in range(8)]; out = {}
    for sd, sn in ((1, "same_side"), (-1, "opposite_side")):
        rows = []; keep = {}
        for lab, lo, hi in bands:
            m = k & (s == sd) & (ov > lo) & (ov <= hi)
            if m.sum() < 3: rows.append(dict(band=lab, pairs=int(m.sum()), note="too few")); continue
            w = w0[m][:, None]; ew = e[m] * w; f = np.sum(w[:, 0] * r[m]) / w.sum(); fb = (ew * r[m][:, None]).sum(0) / ew.sum(0); sh = a[m].sum() / b[m].sum(); A, BB = a[m].sum(1)[:, None], b[m].sum(1)[:, None]
            shb = (e[m] * A).sum(0) / (e[m] * BB).sum(0); lst = [fb]; ls2 = [shb]
            if sess:
                sub = [x[m] for x in mm]; fd_, sd_ = [], []
                for g in draws: rr = corr(sub, g); fd_.append((np.nan_to_num(rr) * w).sum(0) / w.sum()); sd_.append((a[m].sum(0) @ g) / (b[m].sum(0) @ g))
                lst.append(np.concatenate(fd_)); ls2.append(np.concatenate(sd_))
            keep[lab] = (f, lst, sh, ls2); pi = r[m]
            rows.append(dict(band=lab, pairs=int(m.sum()), setups=len(set(I[m]) | set(J[m])), clusters=len(set(cl[I[m]]) | set(cl[J[m]])), name_twins=int(twin[m].sum()), median_days=float(np.median(n[m])), live_r=f3(f), live_r_range=rg(*lst), setup_range=rg(fb),
                             pct_pairs_r_ge_0p5=f3((pi >= .5).mean()), same_stock_day_share=f3(sh), share_range=rg(*ls2), stock_days_shared=int(a[m].sum())))
        gp = []
        for x, y in zip(bands[:-1], bands[1:]):
            if x[0] in keep and y[0] in keep: u, v = keep[x[0]], keep[y[0]]; gp.append(dict(step=f"{x[0]} -> {y[0]}", r_gap=f3(v[0] - u[0]), r_gap_range=rg(*[q - p for p, q in zip(u[1], v[1])]), share_gap=f3(v[2] - u[2]), share_gap_range=rg(*[q - p for p, q in zip(u[3], v[3])])))
        out[sn] = dict(bands=rows, steps=gp)
    return out
ALL = np.ones(len(P), bool)
R["D2_main_1006_1204"] = d2(E, ALL); cfg("D2 main window", True)
R["D2_arena_1202_1224"] = d2(AR, ALL); cfg("D2 ARENA window (asked in task, part of D2)", True)
se = share[I, J][:, E].any(1); sa = share[I, J][:, AR].any(1)
R["D2_main_never_shared_account"] = d2(E, ~se); R["D2_main_shared_account"] = d2(E, se); cfg("D2 account split (AMENDMENTS 14, part of D2)", True)
R["D2_arena_never_shared_account"] = d2(AR, ~sa); R["D2_arena_shared_account"] = d2(AR, sa)
R["D2_main_without_name_twins"] = d2(E, ~twin); cfg("D2 without -FD/-WB/-RQ copies")
fine = [(f"{x}-{x+10}", x / 100 if x else -1, (x + 10) / 100 if x < 90 else 2) for x in range(0, 100, 10)]
R["D2_main_fine"] = d2(E, ALL, fine); cfg("D2 10-point bands")
# rule as a detector: Live duplicate = >= 60% of the smaller setup's Live stock-days shared, >= 5 common days and >= 20 smaller-side stock-days
com = M[I] & M[J] & E; nn = com.sum(1); a, b = (IAB * com).sum(1), (MN * com).sum(1); ok = (nn >= 5) & (b >= 20); ls = np.where(ok, a / np.maximum(b, 1), 0); det = {}
for sd, sn in ((1, "same_side"), (-1, "opposite_side")):
    g = ok & (s == sd); det[sn] = {f"rule_{t}": dict(flagged=int((g & (ov > t)).sum()), live_dup=int((g & (ls >= .6)).sum()), both=int((g & (ov > t) & (ls >= .6)).sum())) for t in (.4, .5, .6, .7)}
det["pair_corr_screen_overlap_vs_live_share"] = f3(np.corrcoef(ov[ok], ls[ok])[0, 1]); det["pairs"] = int(ok.sum()); R["D2_detector_added"] = det; cfg("D2 rule as detector, cut-offs 40/50/60/70 (4 cut-offs)")
cfgs += ["[added] cut-off counted"] * 3
# blocked entries, ARENA, pair level: holder = other setup in the same account holding the symbol at signal time
Q = pd.read_csv(f"{W}/signals_arena.csv.gz", low_memory=False); Q = Q[Q.account != "graveyard"]; R["blocked_arena_bucket_counts_all_testing"] = {k: int((Q.bucket == k).sum()) for k in ("already_in_symbol", "twin", "opposite_side", "lot_cap")}
R["signals_arena_testing"] = len(Q); ovm = {(a, b): o for a, b, o in zip(P.a, P.b, P.overlap)}; ovm.update({(b, a): o for (a, b), o in list(ovm.items())})
H = pd.read_csv(f"{W}/trades.csv.gz", low_memory=False).query("account!='graveyard' and date>=@A0"); band = lambda o: next(l for l, lo, hi in BANDS if lo < o <= hi); res = {}
expo = {}                                    # setup-days seated together in one account, by side and band
for t in range(len(P)): 
    nd = int((share[I[t], J[t]] & AR).sum())
    if nd: q = ("same" if s[t] == 1 else "opp", band(ov[t])); expo[q] = expo.get(q, 0) + nd
for bk in ("opposite_side", "lot_cap"):
    c = {l: 0 for l, *_ in BANDS}; un = nb = nh = 0
    for q in Q[Q.bucket == bk].itertuples():
        h = H[(H.account == q.account) & (H.symbol == q.symbol) & (H.date == q.date) & (H.entry_time <= q.ts) & (H.exit_time >= q.ts) & (H.setup != q.setup)]
        if bk == "opposite_side": h = h[h.side == -q.side]
        hs = set(h.setup)
        if not hs: nh += 1; continue
        if q.setup not in old or not hs <= old: nb += 1; continue
        o = [ovm[(q.setup, x)] for x in hs if (q.setup, x) in ovm]
        if o: c[band(max(o))] += 1
        else: un += 1
    res[bk] = dict(events=int((Q.bucket == bk).sum()), no_holder_found=nh, new_setup_involved=nb, pair_not_in_screen=un, by_band=c, per_1000_seated_pair_days={l: (round(1000 * c[l] / expo[(("opp" if bk == "opposite_side" else "same"), l)], 2) if expo.get((("opp" if bk == "opposite_side" else "same"), l)) else None) for l in c})
res["pair_days_seated_together"] = {f"{a} {b}": v for (a, b), v in sorted(expo.items())}; R["D2_blocked_arena"] = res; cfg("lot-cap blocks")
# blocked entries, main window: only counts per setup-session exist -> band = highest overlap with a setup seated in the same account that day
O2 = np.full((len(names),) * 2, np.nan); O2[I, J] = O2[J, I] = ov; rows = []
SS = {}; 
for sd in (1, -1): m = np.where(s == sd); Y = np.full_like(O2, np.nan); Y[I[m], J[m]] = Y[J[m], I[m]] = ov[m]; SS[sd] = Y
for (d, ac), g in S[S.date <= OLD].groupby(["date", "account"]):
    l = [ix[k] for k in g.setup if k in ix]
    for q in g.itertuples():
        if q.setup in ix: 
            o = [x for x in l if x != ix[q.setup]]; h = {}
            for sd in (1, -1): v = SS[sd][ix[q.setup], o] if o else np.array([]); v = v[np.isfinite(v)]; h[sd] = v.max() if len(v) else np.nan
            rows.append((ix[q.setup], d, h[1], h[-1], q.signals, q.sig_already_in_symbol, q.sig_twin, q.sig_opposite_side))
Z = pd.DataFrame(rows, columns="i d same opp sig already twin opposite".split()); bl = {}
for nm, col, num, per in (("already_in_symbol (1 lot per symbol, 10-06..10-13)", "same", "already", Z.d <= "2026-10-13"), ("twin (10-20..11-10)", "same", "twin", (Z.d >= "2026-10-20") & (Z.d <= "2026-11-10")), ("opposite_side (10-13..12-04)", "opp", "opposite", Z.d >= "2026-10-13")):
    z = Z[per & Z[col].notna() & (Z.sig > 0)]; e = rng.exponential(size=(nc, B)); u = []
    for l, lo, hi in BANDS:
        g = z[(z[col] > lo) & (z[col] <= hi)]
        if len(g): v = e[cl[g.i]]; u.append(dict(band=l, setup_sessions=len(g), setups=int(g.i.nunique()), signals=int(g.sig.sum()), blocked=int(g[num].sum()), share=round(float(g[num].sum() / g.sig.sum()), 4), setup_range=rg((v * g[num].to_numpy()[:, None]).sum(0) / (v * g.sig.to_numpy()[:, None]).sum(0))))
    bl[nm] = u
R["D2_blocked_main_setup_level"] = bl; R["configs"] = cfgs; R["configs_planned"] = 2; R["configs_added"] = sum(c.startswith("[added]") for c in cfgs)
json.dump(R, open(f"{O}/results.json", "w"), indent=1, default=str)
