"""A14 T1: does a pre-seat forecast predict Live daily correlation of two setups?  Educational only - not financial advice.
python t1.py p1 | power | p2 | chart  <work dir>   (run in that order; p2 refuses without frozen.json + power.json)"""
import os, sys, re, json, time, hashlib
os.environ.setdefault("OMP_NUM_THREADS", "2"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np, pandas as pd
O = os.path.dirname(os.path.abspath(__file__)); STAGE, W = sys.argv[1], sys.argv[2]
CUT, P1END, P2END = "2026-12-07", "2026-12-04", "2026-12-24"; SEED = 1427; NB = 2000
MODELS = {"Label": ["label"], "Rule60": ["rule60"], "Text": ["x3"], "Screen": ["x1", "x2"], "Both": ["x1", "x2", "x3"], "SideOnly": ["same_side"]}
RAW = {"open", "close", "high", "low", "volume", "atr_d", "adv20"}
M = pd.read_csv(f"{W}/meta.csv").set_index("setup"); P = pd.read_parquet(f"{W}/pairs.parquet")

# ---- features (items 1, 2)
def tokens(s):
    c = set(str(M.cols[s]).split("+")) - {"", "nan"} - RAW
    if s.startswith(("CWT", "LIQ")):
        q = s.split("-"); c |= {q[0], q[0] + ":" + "-".join(q[1:3])}
    return c
T = {s: tokens(s) for s in M.index}
j = np.array([len(T[a] & T[b]) / len(T[a] | T[b]) if T[a] | T[b] else 0. for a, b in zip(P.a, P.b)])
P["x3"] = P.same_side * j * P.window_jac; P["rule60"] = (P.overlap > .6).astype(float)
nsig = pd.concat([P.set_index("a").n_a, P.set_index("b").n_b]); nsig = nsig[~nsig.index.duplicated()]
low = sorted(nsig[nsig < 30].index); n_drop = P[(P.n_a < 30) | (P.n_b < 30)]; P = P[(P.n_a >= 30) & (P.n_b >= 30)].reset_index(drop=True)
P["fa"], P["fb"] = P.a.map(M["first"]), P.b.map(M["first"]); P["new_a"], P["new_b"] = P.fa >= CUT, P.fb >= CUT
# ---- clusters (item 5): all usable lab setups
base = lambda s: re.sub(r"-RQ.*$|-WB\d+|-FD(?=-|$)", "", re.sub(r"-RQ.*$", "", s))
S = sorted(set(P.a) | set(P.b)); par = {s: s for s in S}
def find(x):
    while par[x] != x: x = par[x]
    return x
byb = {}
for s in S: par[find(s)] = find(byb.setdefault(base(s), s))
for a, b in P.loc[P.x1 > .6, ["a", "b"]].itertuples(index=False): par[find(a)] = find(b)
CL = {s: find(s) for s in S}

def live(lo, hi):
    t = pd.read_csv(f"{W}/trades.csv.gz", low_memory=False, usecols=["account", "setup", "date", "r"])
    t = t[(t.account != "graveyard") & (t.date >= lo) & (t.date <= hi)]
    return t.pivot_table(index="date", columns="setup", values="r", aggfunc="mean")
def stack(D, p):
    """pair x day arrays, zero where not both traded"""
    X = D.reindex(columns=p.a).to_numpy().T; Y = D.reindex(columns=p.b).to_numpy().T; m = np.isfinite(X) & np.isfinite(Y)
    return np.where(m, X, 0.), np.where(m, Y, 0.), m.astype(float)
def wcorr(X, Y, m, g):
    """g: draws x days -> draws x pairs weighted Pearson r"""
    f = lambda A: g @ A.T
    s = f(m); mx, my = f(X) / s, f(Y) / s
    return np.clip((f(X * Y) / s - mx * my) / np.sqrt(np.maximum((f(X * X) / s - mx**2) * (f(Y * Y) / s - my**2), 1e-18)), -.95, .95)
def attach(D, p):
    X, Y, m = stack(D, p); n = m.sum(1); k = n >= 5; p, X, Y, m, n = p[k].copy(), X[k], Y[k], m[k], n[k]
    sd = lambda A: (A * A).sum(1) / n - (A.sum(1) / n)**2
    ok = (sd(X) > 1e-12) & (sd(Y) > 1e-12); p, X, Y, m, n = p[ok].copy(), X[ok], Y[ok], m[ok], n[ok]
    p["n"] = n.astype(int); return p.reset_index(drop=True), X, Y, m
def setr(p, X, Y, m): p["r"] = wcorr(X, Y, m, np.ones((1, X.shape[1])))[0]; p["z"] = np.arctanh(p.r)

def fit(X, z, w):
    w = w / w.mean(); mu = (w[:, None] * X).sum(0) / w.sum(); sd = np.sqrt((w[:, None] * (X - mu)**2).sum(0) / w.sum()); sd = np.where(sd > 1e-12, sd, 1.)
    A = np.c_[np.ones(len(X)), (X - mu) / sd]; b = np.linalg.solve(A.T @ (w[:, None] * A) + np.diag([0.] + [1.] * X.shape[1]), A.T @ (w * z))
    return dict(a=float(b[0]), b=b[1:].tolist(), mu=mu.tolist(), sd=sd.tolist())
pred = lambda f, X: f["a"] + ((X - np.array(f["mu"])) / np.array(f["sd"])) @ np.array(f["b"])
def mom(p, z, w):
    """weighted corr, slope(z on p) along last axis (broadcast)"""
    s = w.sum(-1, keepdims=True); p = p - (w * p).sum(-1, keepdims=True) / s; z = z - (w * z).sum(-1, keepdims=True) / s
    pz, pp, zz = (w * p * z).sum(-1), (w * p * p).sum(-1), (w * z * z).sum(-1); return pz / np.sqrt(np.maximum(pp * zz, 1e-30)), pz / np.maximum(pp, 1e-30)
def demean(v, w, side):
    v, w = np.broadcast_arrays(v, w); o = np.array(v, float)
    for k in (side > 0, side <= 0):
        if k.any(): o[..., k] = v[..., k] - (w[..., k] * v[..., k]).sum(-1, keepdims=True) / w[..., k].sum(-1, keepdims=True)
    return o
def adj(p, z, w, side): return mom(demean(p, w, side), demean(z, w, side), w)
def cluster_w(p, nb, rng):
    c = {k: i for i, k in enumerate(sorted({CL[s] for s in set(p.a) | set(p.b)}))}; g = rng.exponential(size=(nb, len(c)))
    return g[:, [c[CL[s]] for s in p.a]] * g[:, [c[CL[s]] for s in p.b]] * (p.n.to_numpy() - 3)
q = lambda v: [round(float(x), 4) for x in np.nanpercentile(v, [2.5, 97.5])]
def comb(v1, v2):
    a, b = q(v1), q(v2); w = a if a[1] - a[0] >= b[1] - b[0] else b
    return dict(setups=a, sessions=b, wider=w, lower=min(a[0], b[0]), upper=max(a[1], b[1]))
def shuffler(p, F, nb, rng):
    """predicted z after permuting setups inside new/old x side; F = full prediction matrix (DataFrame)"""
    ss = sorted(set(p.a) | set(p.b)); ix = {s: i for i, s in enumerate(ss)}; A = F.loc[ss, ss].to_numpy()
    grp = {}
    for s in ss: grp.setdefault((M["first"][s] >= CUT, M.side[s]), []).append(ix[s])
    pm = np.tile(np.arange(len(ss)), (nb, 1))
    for g in grp.values(): g = np.array(g); pm[:, g] = g[rng.random((nb, len(g))).argsort(1)]
    return A[pm[:, [ix[s] for s in p.a]], pm[:, [ix[s] for s in p.b]]]
def fullF(f, cols):
    v = pred(f, P[cols].to_numpy(float)); F = pd.DataFrame(np.nan, index=S, columns=S); ix = {s: i for i, s in enumerate(S)}; A = F.to_numpy().copy()
    a, b = P.a.map(ix).to_numpy(), P.b.map(ix).to_numpy(); A[a, b] = v; A[b, a] = v; return pd.DataFrame(A, index=S, columns=S)
def dump(o, f): json.dump(o, open(f"{O}/{f}", "w"), indent=1)

if STAGE == "p1":
    D = live("2026-10-06", P1END); old = P[~P.new_a & ~P.new_b]; p, X, Y, m = attach(D, old); setr(p, X, Y, m)
    raw_n = len(attach(D, n_drop[(n_drop.a.map(M["first"]) < CUT) & (n_drop.b.map(M["first"]) < CUT)])[0])
    ss = sorted(set(p.a) | set(p.b)); cl = sorted({CL[s] for s in ss}); rng = np.random.default_rng(SEED)
    gof = dict(zip([cl[i] for i in rng.permutation(len(cl))], np.arange(len(cl)) % 5)); ga, gb = p.a.map(lambda s: gof[CL[s]]).to_numpy(), p.b.map(lambda s: gof[CL[s]]).to_numpy()
    w, z = p.n.to_numpy() - 3., p.z.to_numpy(); fits = []
    for u in range(5):
        for v in range(u, 5):
            te = ((ga == u) & (gb == v)) | ((ga == v) & (gb == u)); tr = ~np.isin(ga, [u, v]) & ~np.isin(gb, [u, v]); fits.append((u, v, int(tr.sum()), int(te.sum())))
            for k, c in MODELS.items():
                if te.any(): p.loc[te, "p_" + k] = pred(fit(p.loc[tr, c].to_numpy(float), z[tr], w[tr]), p.loc[te, c].to_numpy(float))
    sd = p.same_side.to_numpy(); r2 = np.random.default_rng(SEED + 1); wb = cluster_w(p, NB, r2); g = r2.exponential(size=(NB, X.shape[1])); out = {}; bs = {}
    zs = np.vstack([np.arctanh(wcorr(X, Y, m, g[i:i + 250])).astype(np.float32) for i in range(0, NB, 250)])
    ch = lambda fn: np.concatenate([fn(slice(i, i + 250)) for i in range(0, NB, 250)])
    for k in MODELS:
        v = p["p_" + k].to_numpy(); b1, b2 = ch(lambda s: mom(v, z, wb[s])[0]), ch(lambda s: mom(v, zs[s], w)[0]); bs[k] = (b1, b2)
        sc, sl = mom(v, z, w); a1, a2 = ch(lambda s: adj(v, z, wb[s], sd)[0]), ch(lambda s: adj(v, zs[s], w, sd)[0])
        out[k] = dict(score=float(sc), ci=comb(b1, b2), slope=float(sl), side_adjusted=float(adj(v, z, w, sd)[0]), side_adjusted_ci=None if k == "SideOnly" else comb(a1, a2))
    dif = {k: dict(diff=out["Both"]["score"] - out[k]["score"], ci=comb(bs["Both"][0] - bs[k][0], bs["Both"][1] - bs[k][1])) for k in MODELS if k != "Both"}
    b3 = all(dif[k]["diff"] >= .05 and dif[k]["ci"]["lower"] > 0 for k in ("Label", "SideOnly"))
    sz = pd.Series(CL).value_counts(); f = {"model": "Both", "cols": MODELS["Both"], **fit(p[MODELS["Both"]].to_numpy(float), z, w), "fit_pairs": len(p), "fit_window": ["2026-10-06", P1END], "written": time.strftime("%F %T")}
    dump(f, "frozen.json"); fl = p["p_Both"] >= np.arctanh(.2)
    desc = {n: [int(k.sum()), round(float(np.average(p.r[k], weights=w[k])), 4)] for n, k in {"all": p.n > 0, "same_side": sd > 0, "opposite": sd < 0, "same_family": p.label == 1, "other_family": p.label == 0, "overlap>0.6": p.overlap > .6, "Both pred>=0.20": fl}.items()}
    dump(dict(pairs=len(p), setups=len(ss), clusters=len(cl), largest_clusters_all=sz.head(5).tolist(), largest_clusters_p1=pd.Series([CL[s] for s in ss]).value_counts().head(5).tolist(), group_sizes=pd.Series([gof[CL[s]] for s in ss]).value_counts().sort_index().tolist(),
              sessions=X.shape[1], n_common_median=float(p.n.median()), dropped_low_signal=low, dropped_pairs=raw_n, folds=fits, models=out, both_minus=dif, B3=bool(b3), live_mean_r=desc), "p1.json")
    p[["a", "b", "n", "r", "z", "same_side", "x1", "x2", "x3", "label", "rule60"] + ["p_" + k for k in MODELS]].round(5).to_csv(f"{O}/p1_pairs.csv", index=False); print(open(f"{O}/p1.json").read()); print(f)

def b1_eval(pz, sh, wb, zs_fn, p, z):
    """all of item 7 for one outcome vector z; returns stats"""
    w = p.n.to_numpy() - 3.; sd = p.same_side.to_numpy(); zs = zs_fn; o = {}
    for nm, fn in (("raw", lambda a, b, c: mom(a, b, c)[0]), ("side_adjusted", lambda a, b, c: adj(a, b, c, sd)[0])):
        s = float(fn(pz, z, w)); c = comb(fn(pz, z, wb), fn(pz, zs, w)); pv = float((1 + (fn(sh, z, w) >= s).sum()) / (1 + len(sh)))
        o[nm] = dict(score=s, ci=c, p=pv, ok=bool(s > 0 and c["lower"] > 0 and pv < .05))
    return o
def b2_eval(pz, wb, p, r):
    w = p.n.to_numpy() - 3.; fl = np.tanh(pz) >= .2; ss = p.same_side.to_numpy() > 0; new = {s for s, k in zip(np.r_[p.a[fl], p.b[fl]], np.r_[p.new_a[fl], p.new_b[fl]]) if k}
    o = dict(flagged=int(fl.sum()), new_setups=len(new), enough=bool(fl.sum() >= 15 and len(new) >= 5))
    av = lambda k, W: (W[..., k] * r[k]).sum(-1) / W[..., k].sum(-1)
    if fl.any(): o.update(mean_flagged=float(av(fl, w)), mean_rest=float(av(~fl, w)), mean_same_side_rest=float(av(~fl & ss, w)), gap=float(av(fl, w) - av(~fl, w)), gap_same_side=float(av(fl, w) - av(~fl & ss, w)), gap_same_side_ci=q(av(fl, wb) - av(~fl & ss, wb)))
    o["ok"] = bool(o["enough"] and o["gap"] >= .15 and o["gap_same_side"] >= .15 and o["gap_same_side_ci"][0] > 0); return o

if STAGE in ("power", "p2"):
    f = json.load(open(f"{O}/frozen.json")); F = fullF(f, f["cols"]); D = live(CUT, P2END)
    if STAGE == "power": D = D.notna().astype(float).where(D.notna())          # only WHO traded WHEN is kept; results are discarded here
    cand = P[P.new_a | P.new_b]; X, Y, m = stack(D, cand); n = m.sum(1); k = n >= 5
    p, X, Y, m = cand[k].reset_index(drop=True), X[k], Y[k], m[k]; p["n"] = n[k].astype(int); pz = pred(f, p[f["cols"]].to_numpy(float))

if STAGE == "power":
    t0 = time.time(); rng = np.random.default_rng(SEED + 2); ss = sorted(set(p.a) | set(p.b)); ix = {s: i for i, s in enumerate(ss)}; ia, ib = p.a.map(ix).to_numpy(), p.b.map(ix).to_numpy()
    sg = M.side[ss].to_numpy(float); C = np.tanh(F.loc[ss, ss].to_numpy()); np.fill_diagonal(C, 1.); C = np.where(np.isfinite(C), C, 0.)
    def valid(C): l, v = np.linalg.eigh(C); B = (v * np.clip(l, 0, None)) @ v.T; d = np.sqrt(np.diag(B)); B = B / np.outer(d, d); l, v = np.linalg.eigh(B); return B, v * np.sqrt(np.clip(l, 0, None))
    Ca, La = valid(C); cc = .1 * np.outer(sg, sg); np.fill_diagonal(cc, 1.); L = {"a_P1_coefficients_true": La, "b_no_links": np.eye(len(ss)), "c_side_factor_10pct": valid(cc)[1]}
    NS, NI = 1000, 200; nd = m.shape[1]; out = {}; iu = np.triu_indices(len(ss), 1)
    for nm, l in L.items():
        a = np.zeros((NS, 4), bool); sc = np.zeros((NS, 2))
        for s in range(NS):
            V = l @ rng.standard_normal((len(ss), nd)); XX, YY = V[ia] * m, V[ib] * m; r = wcorr(XX, YY, m, np.ones((1, nd)))[0]
            zs = np.arctanh(wcorr(XX, YY, m, rng.exponential(size=(NI, nd)))); wb = cluster_w(p, NI, rng); e = b1_eval(pz, shuffler(p, F, NI, rng), wb, zs, p, np.arctanh(r)); e2 = b2_eval(pz, wb, p, r)
            a[s] = e["raw"]["ok"], e["side_adjusted"]["ok"], e["raw"]["ok"] and e["side_adjusted"]["ok"], e2["ok"]; sc[s] = e["raw"]["score"], e["side_adjusted"]["score"]
        out[nm] = dict(B1=float(a[:, 2].mean()), raw_part=float(a[:, 0].mean()), side_adjusted_part=float(a[:, 1].mean()), B2=float(a[:, 3].mean()), mean_score_raw=float(sc[:, 0].mean()), mean_score_adj=float(sc[:, 1].mean()), se=float(np.sqrt(max(a[:, 2].mean() * (1 - a[:, 2].mean()), .25 / NS) / NS)))
    bad = [k for k in ("b_no_links", "c_side_factor_10pct") if out[k]["B1"] - 1.96 * np.sqrt(.05 * .95 / NS) > .05]; b2 = b2_eval(pz, cluster_w(p, 10, rng), p, np.zeros(len(p)))
    dump(dict(sims=NS, inner=NI, pairs=len(p), setups=len(ss), new_setups=int(sum(M["first"][s] >= CUT for s in ss)), clusters=len({CL[s] for s in ss}), eig_change_max=float(np.abs(Ca - C)[iu].max()), predicted_r=dict(zip(["min", "p25", "median", "p75", "max"], np.round(np.tanh(np.percentile(pz, [0, 25, 50, 75, 100])), 4).tolist())), flagged=b2["flagged"], flagged_new=b2["new_setups"], cases=out, B1_invalid_because=bad, frozen_sha=hashlib.sha256(open(f"{O}/frozen.json", "rb").read()).hexdigest(), written=time.strftime("%F %T"), secs=round(time.time() - t0)), "power.json"); print(open(f"{O}/power.json").read())

if STAGE == "p2":
    pw = json.load(open(f"{O}/power.json")); assert pw["frozen_sha"] == hashlib.sha256(open(f"{O}/frozen.json", "rb").read()).hexdigest()
    setr(p, X, Y, m); z, w, sd = p.z.to_numpy(), p.n.to_numpy() - 3., p.same_side.to_numpy(); rng = np.random.default_rng(SEED + 3)
    def score(p, pz, z, X, Y, m):
        wb = cluster_w(p, NB, rng); zs = np.arctanh(wcorr(X, Y, m, rng.exponential(size=(NB, m.shape[1])))); return b1_eval(pz, shuffler(p, F, NB, rng), wb, zs, p, z), wb, zs
    e, wb, zs = score(p, pz, z, X, Y, m); sl = float(mom(pz, z, w)[1]); slc = comb(mom(pz, z, wb)[1], mom(pz, zs, w)[1]); b2 = b2_eval(pz, wb, p, p.r.to_numpy())
    k = (p.n >= 6).to_numpy(); e6, _, _ = score(p[k].reset_index(drop=True), pz[k], z[k], X[k], Y[k], m[k]); frag = any(np.sign(e6[x]["score"]) != np.sign(e[x]["score"]) for x in e)
    raw1 = e["raw"]["ok"] and e["side_adjusted"]["ok"]; b1 = bool(raw1 and not frag and not pw["B1_invalid_because"]); b4 = .5 <= sl <= 1.5; P1 = json.load(open(f"{O}/p1.json")); b3 = P1["B3"]
    av = lambda k: [int(k.sum()), round(float(np.average(p.r[k], weights=w[k])), 4)] if k.any() else [0, None]; pa = pw["cases"]["a_P1_coefficients_true"]["B1"]
    res = dict(pairs=len(p), new_setups=pw["new_setups"], common_days=p.n.value_counts().sort_index().to_dict(), new_ids=sorted({s for s, x in zip(np.r_[p.a, p.b], np.r_[p.new_a, p.new_b]) if x}), clipped_pairs=int((p.r.abs() >= .95).sum()), overlap_max=float(p.overlap.max()), B1_stats=e, B1_n6=dict(pairs=int(k.sum()), **e6), B1_fragile=frag, B2_stats=b2, slope=sl, slope_ci=slc,
               live_mean_r={"all": av(p.n > 0), "same_side": av(p.same_side > 0), "opposite": av(p.same_side < 0), "same_label": av(p.label == 1), "other_label": av(p.label == 0)},
               bars=dict(B1=b1, B2=b2["ok"], B3=b3, B4=bool(b4)), power_B1=pa, B1_wording="met" if b1 else "could not tell" if pa < .5 else "missed", verdict="PASS" if b1 and b2["ok"] and b3 and b4 else "PROMISING" if b3 and (b1 or b2["ok"]) else "FAIL")
    p["pred_z"], p["pred_r"] = pz, np.tanh(pz); p[["a", "b", "new_a", "new_b", "n", "r", "z", "pred_z", "pred_r", "same_side", "label", "overlap", "x1", "x2", "x3"]].round(5).to_csv(f"{O}/p2_pairs.csv", index=False)
    dump(dict(note="Educational only - not financial advice", P1=P1, frozen=f, power=pw, P2=res), "results.json"); print(json.dumps(res, indent=1, default=str))
