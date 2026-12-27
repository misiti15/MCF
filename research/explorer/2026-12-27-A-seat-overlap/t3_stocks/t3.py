"""A14 T3: D3 (does 2-year-screen overlap predict Live overlap of stock-days?) and D4 (freshness of the December arrivals).
Educational only - not financial advice.   python3 t3.py <work dir>   writes results.json, d3_pairs.csv.gz, d4_arrivals.csv here"""
import sys, os, re, json
import numpy as np, pandas as pd
W = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); NB = 2000; rng = np.random.default_rng(1427)
AH = "primary testing testing2 explore1 livelab testingd testinge testingf".split(); CUT = "2026-12-07"; r3 = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 3)
m = pd.read_csv(f"{W}/meta.csv"); P = pd.read_parquet(f"{W}/pairs.parquet"); sig = pd.read_parquet(f"{W}/sig.parquet")
t = pd.read_csv(f"{W}/trades.csv.gz", low_memory=False); t = t[t.account != "graveyard"]
ss = pd.read_csv(f"{W}/setup_sessions.csv.gz", low_memory=False); first = ss.groupby("setup").date.min(); sa = ss[ss.account != "graveyard"]
nsig = sig.groupby("setup").size().reindex(m.setup, fill_value=0); dropped = sorted(nsig[nsig < 30].index)
S = [s for s in m.setup if s not in dropped]; ix = {s: i for i, s in enumerate(S)}; N = len(S)
side = m.set_index("setup").side.reindex(S).to_numpy(); isnew = first.reindex(S).to_numpy() >= CUT
days = sorted(t.date.unique()); dj = {d: j for j, d in enumerate(days)}; D = np.array(days)
assert not sig.date.between("2024-11-01", "2025-02-28").any()
def cube(x):                                             # per date: setup x setup count of shared symbols (diagonal = own stock-days)
    C = np.zeros((len(days), N, N), "float32"); x = x[x.setup.isin(ix)].drop_duplicates(["setup", "date", "symbol"])
    for d, g in x.groupby("date"):
        c, u = pd.factorize(g.symbol); M = np.zeros((N, len(u)), "float32"); M[g.setup.map(ix).to_numpy(), c] = 1; C[dj[d]] = M @ M.T
    return C
L = cube(t)
seat = np.zeros((len(days), N), bool); q = sa[sa.setup.isin(ix) & sa.date.isin(dj)]; seat[q.date.map(dj).to_numpy(), q.setup.map(ix).to_numpy()] = True
acc = sorted(sa.account.unique()); Z = np.zeros((len(days), N, len(acc)), "float32"); Z[q.date.map(dj).to_numpy(), q.setup.map(ix).to_numpy(), q.account.map({a: i for i, a in enumerate(acc)}).to_numpy()] = 1
same_acc = np.einsum("dia,dja->dij", Z, Z) > 0
OV = np.zeros((N, N)); LB = OV.copy(); X3 = OV.copy()
p = P[P.a.isin(ix) & P.b.isin(ix)]; ia, ib = p.a.map(ix).to_numpy(), p.b.map(ix).to_numpy()
for M, c in ((OV, "overlap"), (LB, "label")): M[ia, ib] = M[ib, ia] = p[c]
# repaired x3 (AMENDMENTS 2)
RAW = {"open", "close", "high", "low", "volume", "atr_d", "adv20"}; cols = {}
for s, c in zip(m.setup, m.cols.fillna("")):
    k = set(filter(None, c.split("+"))) - RAW
    if s.startswith(("CWT", "LIQ")): z = s.split("-"); k |= {z[0], z[0] + ":" + "-".join(z[1:3])}
    cols[s] = k
v = [(len(cols[a] & cols[b]) / len(cols[a] | cols[b]) if cols[a] | cols[b] else 0) for a, b in zip(p.a, p.b)]; X3[ia, ib] = X3[ib, ia] = np.array(v) * p.window_jac.to_numpy()
# clusters (AMENDMENTS 5)
par = list(range(N))
def f(i):
    while par[i] != i: i = par[i]
    return i
base = {}
for s in S: base.setdefault(re.sub(r"-(WB\d+|FD|RQ[^-]*)(?=-|$)", "", s), []).append(ix[s])
for g in base.values():
    for i in g[1:]: par[f(i)] = f(g[0])
for i, j in zip(*np.nonzero(np.triu((OV > .6) & (side[:, None] == side), 1))): par[f(i)] = f(j)
cl = pd.factorize(np.array([f(i) for i in range(N)]))[0]; nc = cl.max() + 1; grp = rng.integers(0, 5, nc)[cl]
iu, ju = np.triu_indices(N, 1)
def build(C, dmask, both="traded", new=False, minn=10):
    n = np.einsum("dii->di", C); ok = (n[:, iu] > 0) & (n[:, ju] > 0) if both == "traded" else seat[:, iu] & seat[:, ju]
    ok = ok & dmask[:, None]; keep = side[iu] == side[ju]; keep &= (isnew[iu] | isnew[ju]) if new else ~(isnew[iu] | isnew[ju])
    I = C[:, iu, ju] * ok; A = n[:, iu] * ok; B = n[:, ju] * ok; keep &= (A.sum(0) >= minn) & (B.sum(0) >= minn)
    k = np.flatnonzero(keep); i, j = iu[k], ju[k]; I, A, B = I[:, k], A[:, k], B[:, k]
    y = I.sum(0) / np.minimum(A.sum(0), B.sum(0)); sh = (same_acc[:, i, j] & ok[:, k]).sum(0)
    return dict(i=i, j=j, I=I, A=A, B=B, y=y, x=OV[i, j], ndays=ok[:, k].sum(0), shared=sh, pool=I.sum(0).sum() / np.minimum(A.sum(0), B.sum(0)).sum())
def wc(x, y, w):                                         # weighted correlation; w is pairs x draws or pairs
    w = w / w.sum(0); mx, my = x @ w, (y * w).sum(0) if y.ndim > 1 else y @ w
    X = x[:, None] - mx if w.ndim > 1 else x - mx; Y = (y if y.ndim > 1 or w.ndim == 1 else y[:, None]) - my
    sxy = (w * X * Y).sum(0); sx = (w * X * X).sum(0); return sxy / np.sqrt(sx * (w * Y * Y).sum(0)), sxy / sx
rk = lambda v: pd.Series(v).rank().to_numpy()
ci = lambda v: [r3(np.nanpercentile(v, 2.5)), r3(np.nanpercentile(v, 97.5))]
def fit(x, y): b = np.polyfit(x, y, 1); return b[1], b[0]
def cross(o, F=None):
    F = o["x"] if F is None else F; pr = np.full(len(F), np.nan)
    for a in range(5):
        for b in range(a, 5):
            te = ((grp[o["i"]] == a) & (grp[o["j"]] == b)) | ((grp[o["i"]] == b) & (grp[o["j"]] == a)); tr = ~(np.isin(grp[o["i"]], [a, b]) | np.isin(grp[o["j"]], [a, b]))
            if te.any(): c = fit(F[tr], o["y"][tr]); pr[te] = c[0] + c[1] * F[te]
    return pr
def bootw(o):
    e = rng.exponential(size=(nc, NB)); a, b = cl[o["i"]], cl[o["j"]]; return e[a] * e[b]
def sessy(o):                                             # date-reweighted Live overlap, pairs x draws
    e = rng.exponential(size=(len(days), NB)).astype("float32"); return (o["I"].T @ e) / np.minimum(o["A"].T @ e, o["B"].T @ e)
def score(o, pr, shuffle=True, boot=True):
    y = o["y"]; one = np.ones(len(y)); c, s = wc(pr, y, one); cs, sl = wc(o["x"], y, one)
    d = dict(pairs=len(y), setups=len(set(o["i"]) | set(o["j"])), clusters=len(set(cl[o["i"]]) | set(cl[o["j"]])), score=r3(c), raw_pearson=r3(cs), rank_corr=r3(np.corrcoef(rk(o["x"]), rk(y))[0, 1]),
             slope_obs_on_pred=r3(s), slope_obs_on_screen=r3(sl), mean_live=r3(y.mean()), mean_screen=r3(o["x"].mean()), mean_pred=r3(pr.mean()), mae=r3(abs(y - pr).mean()), mae_if_constant=r3(abs(y - np.median(y)).mean()),
             pooled_live=r3(o["pool"]), median_days=float(np.median(o["ndays"])), median_min_stockdays=float(np.median(np.minimum(o["A"].sum(0), o["B"].sum(0)))), score_weighted_by_min_stockdays=r3(wc(pr, y, np.minimum(o["A"].sum(0), o["B"].sum(0)))[0]))
    if o.get("subset"): d.pop("pooled_live")
    if boot:
        w = bootw(o); a = wc(pr, y, w); b = wc(pr, sessy(o), np.ones((len(y), NB))); d["score_ci_setups"], d["score_ci_sessions"] = ci(a[0]), ci(b[0]); d["score_ci"] = [min(d["score_ci_setups"][0], d["score_ci_sessions"][0]), max(d["score_ci_setups"][1], d["score_ci_sessions"][1])]; d["slope_pred_ci_setups"] = ci(a[1])
        d["mean_live_ci_setups"] = ci((y @ w) / w.sum(0))
    if shuffle:                                           # permute identities within side x (new/old)
        cnt = 0; key = side * 2 + isnew; g = [np.flatnonzero(key == u) for u in np.unique(key)]
        act = np.zeros(N, bool); act[o["i"]] = act[o["j"]] = True; g = [u[act[u]] for u in g]
        for _ in range(2000):
            pm = np.arange(N)
            for u in g: pm[u] = rng.permutation(u)
            cnt += np.corrcoef(OV[pm[o["i"]], pm[o["j"]]], y)[0, 1] >= cs
        d["shuffle_p_raw"] = round((1 + cnt) / 2001, 4)
    return d
BANDS = [0, .05, .2, .4, .6, 1.001]
def bands(o):
    out = []
    for a, b in zip(BANDS, BANDS[1:]):
        k = (o["x"] >= a) & (o["x"] < b); r = dict(band=f"{a*100:.0f}-{min(b,1)*100:.0f}%", pairs=int(k.sum()))
        if k.any():
            cc = lambda k: len({tuple(sorted(z)) for z in zip(cl[o["i"]][k], cl[o["j"]][k])})
            r.update(cluster_pairs=cc(k), clusters=len(set(cl[o["i"]][k]) | set(cl[o["j"]][k])), mean_screen=r3(o["x"][k].mean()), mean_live=r3(o["y"][k].mean()), median_live=r3(np.median(o["y"][k])), live_p10_p90=[r3(z) for z in np.percentile(o["y"][k], [10, 90])], share_live_over_60=r3((o["y"][k] > .6).mean()))
            for nm, z in (("never_shared_account", o["shared"] == 0), ("shared_account", o["shared"] > 0)): r[nm] = dict(pairs=int((k & z).sum()), mean_live=r3(o["y"][k & z].mean()) if (k & z).any() else None)
        out.append(r)
    return out
old, new = D < CUT, D >= CUT; res = dict(note="Educational only - not financial advice. Live = paper trades, testing accounts, Graveyard out; screen = 2-year screen Jan-Mar, Aug, Sep 1-15 2026.", dropped_under_30_signals=dropped, setups=N, clusters=int(nc), biggest_cluster=int(np.bincount(cl).max()))
o = build(L, old); po = cross(o); a, b = fit(o["x"], o["y"]); res["fit_older"] = dict(intercept=r3(a), slope=r3(b))
w = build(L, new, new=True); pw = a + b * w["x"]
res["D3_older"] = score(o, po); res["D3_older"]["bands"] = bands(o)
res["D3_arrivals"] = score(w, pw); res["D3_arrivals"].update(bands=bands(w), new_setups=sorted({S[k] for k in np.r_[w["i"], w["j"]] if isnew[k]}), screen_max=r3(w["x"].max()), live_zero_share=r3((w["y"] == 0).mean()))
res["D3_arrivals"]["n_new_setups"] = len(res["D3_arrivals"]["new_setups"])
ns = pd.concat([pd.Series(w[k][isnew[w[k]]]) for k in "ij"]).map(lambda i: S[i]).value_counts(); res["D3_arrivals"]["pairs_per_new_setup"] = ns.to_dict()
loo = {s: r3(np.corrcoef(w["x"][z], w["y"][z])[0, 1]) for s in ns.index for z in [(w["i"] != ix[s]) & (w["j"] != ix[s])]}; res["D3_arrivals"]["score_leave_one_new_setup_out"] = loo
# ---- added checks
AD = {}
for nm, C, dm, nw in (("older_both_seated_dates", L, old, False), ("arrivals_both_seated_dates", L, new, True)):
    z = build(C, dm, both="seated", new=nw); AD[nm] = score(z, a + b * z["x"], shuffle=False, boot=False) | {"bands": bands(z)}
z = build(L, new); AD["older_pairs_in_arrival_window"] = score(z, a + b * z["x"], shuffle=False) | {"bands": bands(z)}
low = o["x"] <= w["x"].max(); sub = lambda o, k: {q: (v[:, k] if getattr(v, "ndim", 0) == 2 else v[k] if getattr(v, "ndim", 0) == 1 else v) for q, v in o.items()} | {"subset": True}
z = sub(o, low); AD["older_only_overlap_range_of_arrivals"] = score(z, po[low], shuffle=False)
k = cl[o["i"]] != cl[o["j"]]; AD["older_without_same_cluster_pairs"] = score(sub(o, k), po[k], shuffle=False)
k2 = cl[w["i"]] != cl[w["j"]]; AD["arrivals_without_same_cluster_pairs"] = score(sub(w, k2), pw[k2], shuffle=False)
wb = bootw(o); sy = sessy(o); one = np.ones((len(o["y"]), NB)); full = (wc(po, o["y"], wb)[0], wc(po, sy, one)[0])
for nm, M in (("same_family", LB), ("shared_rules_x3", X3)):
    q1 = cross(o, M[o["i"], o["j"]]); c = wc(q1, o["y"], np.ones(len(q1)))[0]; d1, d2 = full[0] - wc(q1, o["y"], wb)[0], full[1] - wc(q1, sy, one)[0]
    q2 = np.polyval(np.polyfit(M[o["i"], o["j"]], o["y"], 1), M[w["i"], w["j"]]) ; AD[f"baseline_{nm}"] = dict(older_score=r3(c), overlap_minus_this=r3(res["D3_older"]["score"] - c), ci_setups=ci(d1), ci_sessions=ci(d2), arrivals_score=r3(np.corrcoef(q2, w["y"])[0, 1]) if q2.std() > 0 else None)
# ceilings: Live odd vs even dates; screen Jan-Mar vs Aug-Sep; own earlier Live overlap
def ab(C, d1, d2, nw):
    u, v = build(C, d1, new=nw), build(C, d2, new=nw); K = {(i, j): y for i, j, y in zip(u["i"], u["j"], u["y"])}; K2 = [(K[i, j], y, OV[i, j]) for i, j, y in zip(v["i"], v["j"], v["y"]) if (i, j) in K]
    K2 = np.array(K2); return dict(pairs=len(K2), live_vs_live=r3(np.corrcoef(K2[:, 0], K2[:, 1])[0, 1]), screen_vs_live_same_pairs=r3(np.corrcoef(K2[:, 2], K2[:, 1])[0, 1])) if len(K2) > 5 else dict(pairs=len(K2))
odd = np.arange(len(D)) % 2 == 0
AD["ceiling_live_odd_vs_even_dates"] = dict(older=ab(L, old & odd, old & ~odd, False), arrivals=ab(L, new & odd, new & ~odd, True)); AD["ceiling_own_earlier_live_to_later_live"] = ab(L, old, new, False)
def sov(x):
    x = x[x.setup.isin(ix)]; c, _ = pd.factorize(x.symbol + x.date); u, uc = np.unique(c, return_inverse=True); M = np.zeros((N, len(u)), "float32"); M[x.setup.map(ix).to_numpy(), uc] = 1; G = M @ M.T; n = np.diag(G); return G, n
h1, h2 = sig[sig.date < "2026-06"], sig[sig.date > "2026-06"]; (G1, n1), (G2, n2) = sov(h1), sov(h2)
for nm, o1 in (("older", o), ("arrivals", w)):
    i, j = o1["i"], o1["j"]; g = np.minimum(np.minimum(n1[i], n1[j]), np.minimum(n2[i], n2[j])) >= 10; x1, x2 = [(G[i, j] / np.maximum(1, np.minimum(n[i], n[j])))[g] for G, n in ((G1, n1), (G2, n2))]
    AD[f"ceiling_screen_JanMar_vs_AugSep_{nm}"] = dict(pairs=int(g.sum()), corr=r3(np.corrcoef(x1, x2)[0, 1]), mean_JanMar=r3(x1.mean()), mean_AugSep=r3(x2.mean()))
# level: same dates, all signals vs filled trades; universe; screen counted on common days only
sg = pd.read_csv(f"{W}/signals_arena.csv.gz", low_memory=False); sg = sg[(sg.account != "graveyard") & sg.date.isin(dj)]; Q = cube(sg); dm = D >= "2026-12-02"; LV = {}
sd = sorted(sig.date.unique()); G = np.zeros((N, N)); MN = G.copy(); MA = G.copy()
for d, g in sig[sig.setup.isin(ix)].groupby("date"):
    c, u = pd.factorize(g.symbol); M = np.zeros((N, len(u)), "float32"); M[g.setup.map(ix).to_numpy(), c] = 1; q1 = M @ M.T; n = np.diag(q1); G += q1; MA += np.outer(n, n > 0)
SC = G / np.maximum(1, np.minimum(MA, MA.T))
def u2(nw):
    A_, B_ = build(L, dm, new=nw), build(Q, dm, new=nw); K = {(i, j): n for n, (i, j) in enumerate(zip(B_["i"], B_["j"]))}; k = [(n, K[i, j]) for n, (i, j) in enumerate(zip(A_["i"], A_["j"])) if (i, j) in K]; k = np.array(k)
    i, j = A_["i"][k[:, 0]], A_["j"][k[:, 0]]; yt, ys = A_["y"][k[:, 0]], B_["y"][k[:, 1]]; un = A_["shared"][k[:, 0]] == 0; hi = OV[i, j] >= .4
    s = lambda z: dict(pairs=int(z.sum()), screen=r3(OV[i, j][z].mean()), screen_on_common_days=r3(SC[i, j][z].mean()), live_signals=r3(ys[z].mean()), live_trades=r3(yt[z].mean())) if z.any() else dict(pairs=0)
    return dict(all=s(un | True), never_shared=s(un), shared=s(~un), screen_over_40=s(hi), screen_over_40_never_shared=s(hi & un), corr_screen_vs_signals=r3(np.corrcoef(OV[i, j], ys)[0, 1]), corr_screen_vs_trades=r3(np.corrcoef(OV[i, j], yt)[0, 1]))
LV["from_1202_older"], LV["from_1202_arrivals"] = u2(False), u2(True)
u = sg[sg.setup.isin(ix)]; f1 = u.drop_duplicates(["setup", "date", "symbol"]); fil = u[u.status == "submitted"].drop_duplicates(["setup", "date", "symbol"]); LV["signal_stockdays_1202_1224"] = len(f1); LV["filled_or_sent_share"] = r3(len(fil) / len(f1)); LV["skip_reasons_rows"] = u[u.status != "submitted"].bucket.value_counts().to_dict()
su = set(sig.symbol); tl = t[t.setup.isin(ix)].drop_duplicates(["setup", "date", "symbol"]); LV["live_stockdays_in_names_the_screen_ever_signalled"] = r3(tl.symbol.isin(su).mean()); 
npd = nsig[S] / len(sd); s5 = sa[sa.setup.isin(ix)]; lpd = tl.groupby("setup").size().reindex(S, fill_value=0) / s5.drop_duplicates(["setup", "date"]).groupby("setup").size().reindex(S); LV["median_stockdays_per_session_screen_vs_live"] = [r3(npd.median()), r3(lpd.median())]; LV["ratio_of_totals_live_over_screen_per_seated_session"] = r3((lpd * s5.drop_duplicates(["setup", "date"]).groupby("setup").size().reindex(S)).sum() / (npd * s5.drop_duplicates(["setup", "date"]).groupby("setup").size().reindex(S)).sum())
z = np.array([OV[i, j] - SC[i, j] for i, j in zip(o["i"], o["j"])]); LV["older_pairs_mean_screen_all_days_vs_common_days"] = [r3(o["x"].mean()), r3((o["x"] - z).mean())]; LV["older_live_never_vs_ever_shared_account"] = [r3(o["y"][o["shared"] == 0].mean()), r3(o["y"][o["shared"] > 0].mean())]
AD["level"] = LV
# ---- D4 (A7 definition: strict fresh active day = >=1 trade in a symbol+side no other Testing A-H or Generator setup traded that day)
arrA = sorted(set(sa[(sa.date >= CUT) & sa.account.isin(AH)].setup) & set(first[first >= CUT].index)); T = t[t.date >= CUT]; cnt = T.groupby(["date", "symbol", "side"]).setup.transform("nunique"); act = T.drop_duplicates(["setup", "date"]).groupby("setup").size(); fr = T[cnt == 1].drop_duplicates(["setup", "date"]).groupby("setup").size()
keys = {s: set(zip(g.symbol, g.date)) for s, g in sig.groupby("setup")}; rows = []; unr = {}
miss = json.load(open(f"{W}/signals.json"))["not_lab_or_no_config"]; sidem = m.set_index("setup").side
for s in arrA:
    d = first[s]; bk = set(sa[sa.date == d].setup) - {s}; unr[d] = sorted(bk & set(miss)) + sorted(bk & set(dropped)); e = dict(setup=s, first=d, seated=int(sa[(sa.setup == s) & (sa.date >= CUT)].date.nunique()), active=int(act.get(s, 0)), fresh_days=int(fr.get(s, 0)), screen_signals=int(nsig.get(s, 0)))
    if s in ix:
        r = {b: OV[ix[s], ix[b]] for b in bk if b in ix}; sm = {b: v for b, v in r.items() if sidem[b] == sidem[s]}; inc = {b: v for b, v in sm.items() if first[b] < CUT or first[b] < d}
        U = set().union(*[keys[b] for b in sm]); mx = max(sm, key=sm.get); e.update(max_overlap_same_side=sm[mx], closest=mx, max_overlap_any_side=max(r.values()), max_overlap_earlier_book=max(inc.values()), screen_only_share=1 - len(keys[s] & U) / len(keys[s]), book_runnable=len(r), book_not_runnable=len(bk) - len(r))
    rows.append(e)
A = pd.DataFrame(rows); A["pred_live_overlap"] = a + b * A.max_overlap_same_side; A["fresh_share"] = A.fresh_days / A.active.where(A.active > 0); A.round(4).to_csv(f"{H}/d4_arrivals.csv", index=False)
g = A[(A.active > 0) & A.max_overlap_same_side.notna()]; 
def cw(x, y, w, k=slice(None)): return wc(np.asarray(x, float), np.asarray(y, float), np.asarray(w, float))[0]
def d4(g, c):
    if len(g) < 4 or g[c].std() == 0 or g.fresh_share.std() == 0: return dict(n=len(g), note="too few to score")
    x, y, wt = g[c].to_numpy(float), g.fresh_share.to_numpy(float), g.active.to_numpy(float); k = cw(x, y, wt); e = rng.exponential(size=(len(g), NB)) * wt[:, None]; pm = [cw(rng.permutation(x), y, wt) for _ in range(2000)]
    return dict(n=len(g), corr_weighted_by_active_days=r3(k), ci=ci(wc(x, y, e)[0]), corr_unweighted=r3(np.corrcoef(x, y)[0, 1]), rank_corr=r3(np.corrcoef(rk(x), rk(y))[0, 1]), shuffle_p_two_sided=round((1 + sum(abs(q) >= abs(k) for q in pm)) / 2001, 4))
res["D4"] = dict(arrivals=len(A), with_any_active_day=int((A.active > 0).sum()), usable=len(g), with_3plus_active_days=int((g.active >= 3).sum()), with_5plus=int((g.active >= 5).sum()), active_days=int(A.active.sum()), fresh_days=int(A.fresh_days.sum()), usable_active_days=int(g.active.sum()), usable_fresh_days=int(g.fresh_days.sum()),
    primary_max_overlap_same_side=d4(g, "max_overlap_same_side"), book_setups_not_runnable_or_dropped=unr,
    by_date={d: dict(arrivals=len(x), traded=int((x.active > 0).sum()), active_days=int(x.active.sum()), fresh_days=int(x.fresh_days.sum()), median_max_overlap=r3(x.max_overlap_same_side.median()), range_max_overlap=[r3(x.max_overlap_same_side.min()), r3(x.max_overlap_same_side.max())], median_screen_only_share=r3(x.screen_only_share.median())) for d, x in A.groupby("first")})
md = g.max_overlap_same_side.median(); res["D4"]["split_at_median"] = {n: dict(arrivals=len(x), active_days=int(x.active.sum()), fresh_days=int(x.fresh_days.sum()), fresh_share=r3(x.fresh_days.sum() / x.active.sum())) for n, x in (("lower_overlap", g[g.max_overlap_same_side <= md]), ("higher_overlap", g[g.max_overlap_same_side > md]))} | {"median": r3(md)}
AD["D4_max_overlap_any_side"], AD["D4_screen_only_share_union"], AD["D4_earlier_book_only"] = [d4(g, c) for c in ("max_overlap_any_side", "screen_only_share", "max_overlap_earlier_book")]
AD["D4_only_3plus_active_days"] = d4(g[g.active >= 3], "max_overlap_same_side")
nc_ = g[g.max_overlap_same_side <= .6]; AD["D4_without_near_copies_over_60"] = d4(nc_, "max_overlap_same_side") | dict(active_days=int(nc_.active.sum()), fresh_days=int(nc_.fresh_days.sum())); cp = g[g.max_overlap_same_side > .6]
AD["D4_near_copies_over_60"] = dict(n=len(cp), active_days=int(cp.active.sum()), fresh_days=int(cp.fresh_days.sum()))
z = g.copy(); z["tpd"] = z.setup.map(T.groupby("setup").size()) / z.active
for c in ("max_overlap_same_side", "fresh_share"):                       # remove arrival-date means and trades per active day
    X = np.column_stack([pd.get_dummies(z["first"]).to_numpy(float), np.log(z.tpd)]); sw = np.sqrt(z.active.to_numpy(float)); z[c] = z[c] - X @ np.linalg.lstsq(X * sw[:, None], z[c] * sw, rcond=None)[0]
AD["D4_within_arrival_date_and_trades_per_day"] = d4(z, "max_overlap_same_side")
res["added"] = AD; res["configurations"] = dict(planned=["D3", "D4"], planned_n=2, added=list(AD) + ["D3 weighted by stock-days", "D3 leave one new setup out"]); res["configurations"]["added_n"] = len(res["configurations"]["added"])
json.dump(res, open(f"{H}/results.json", "w"), indent=1, default=lambda v: v.item())
pd.concat([pd.DataFrame(dict(set=n, a=[S[i] for i in q["i"]], b=[S[i] for i in q["j"]], screen=q["x"], live=q["y"], pred=r, days=q["ndays"], shared_days=q["shared"], min_stockdays=np.minimum(q["A"].sum(0), q["B"].sum(0)))) for n, q, r in (("older", o, po), ("arrivals", w, pw))]).round(4).to_csv(f"{H}/d3_pairs.csv.gz", index=False)
print(json.dumps(res, indent=None, default=lambda v: v.item()))
