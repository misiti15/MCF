"""A10 skeptic 2: independent attacks on T2. 2-year screen engine only. Env A10_PANEL. No code is shared with score.py / run.py.
Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
P = os.environ["A10_PANEL"]; HERE = os.path.dirname(os.path.abspath(__file__)); R = {}
r4 = lambda x: None if x is None or not np.isfinite(x) else round(float(x), 4)
f = pd.read_parquet(P + "/specs.parquet")
flag = pd.read_csv(P + "/days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]
m = (f.in_registry & ~f.lab_seed & f.rankable).to_numpy(); ix = np.flatnonzero(m); ix = ix[~f.key.iloc[ix].duplicated().to_numpy()]
g = f.iloc[ix].reset_index(drop=True)
g["act"] = g.per_day.between(1, 40); g["open"] = g.geom.isin(["hold", "holdtr"]); g["cell"] = (g.side == "short") * 2 + g.open * 1
g["pos"] = (g.train_exp_r > 0) & (g.valid_exp_r > 0)
def ld(n, ks):
    z = np.load(f"{P}/{n}.npz"); ok = (flag.loc[z["days"]] == "").to_numpy()
    assert (z["key"][ix] == g.key.to_numpy(str)).all()
    return z["days"][ok], {k: z[k][ix][:, ok].astype(np.float32) for k in ks}
fd, F = ld("forward", ["N", "S", "G", "C", "CG"]); assert len(fd) == 49 and list(fd) == sorted(fd)
F["X"], F["XG"] = F["S"] - F["C"], F["G"] - F["CG"]
N, X, XG, S = F["N"], F["X"], F["XG"], F["S"]
act, pos, cell = g.act.to_numpy(), g.pos.to_numpy(), g.cell.to_numpy()
el = act & (N.sum(1) >= 15) & ((N > 0).sum(1) >= 5)
def score(V, dd=slice(None), n=N):
    with np.errstate(all="ignore"): return V[:, dd].sum(1) / n[:, dd].sum(1)
def gap(v, kept, rej, strat, minc=10):
    """kept-weighted gap inside strata; returns gap, kept used, strata used"""
    d = pd.DataFrame(dict(v=v, k=kept, s=strat))[(kept | rej) & np.isfinite(v)]
    a = d.groupby(["s", "k"]).v.agg(["mean", "size"]).unstack()
    a = a.dropna(); a = a[(a["size"][True] >= minc) & (a["size"][False] >= minc)]
    w = a["size"][True]
    return float((w * (a["mean"][True] - a["mean"][False])).sum() / w.sum()), int(w.sum()), len(a)
K, J = el & pos, el & ~pos
vx, vg, vs = score(X), score(XG), score(S)
# 1. reproduce + finer matching: context side, liquidity floor, activity
ctx = g.context.str.contains(">").map({True: "mkt up", False: "mkt down"})
adv = g.min_adv.map(lambda x: f"{x/1e6:.0f}")
pdq = pd.cut(g.per_day, [0, 3, 10, 40.01], labels=["rare", "mid", "busy"]).astype(str)
cs = g.cell.astype(str)
STR = {"side x exit (frozen)": cs, "+ market filter up/down": cs + ctx, "+ liquidity floor": cs + adv, "+ trades per day (3 bins)": cs + pdq,
       "+ filter + trades per day": cs + ctx + pdq, "side x 6 exits": g.side + g.geom, "+ time window": cs + g.window}
R["G1a_matching"] = {k: dict(net=r4(gap(vx, K, J, s, 5)[0]), gross=r4(gap(vg, K, J, s, 5)[0]), raw=r4(gap(vs, K, J, s, 5)[0]), kept_used=gap(vx, K, J, s, 5)[1], cells=gap(vx, K, J, s, 5)[2]) for k, s in STR.items()}
R["G1a_mix"] = {n: dict(mkt_up_filter=r4((ctx[z] == "mkt up").mean()), long=r4((g.side[z] == "long").mean()), median_per_day=r4(g.per_day[z].median()), median_adv_floor_m=float(g.min_adv[z].median() / 1e6), cost_per_trade=r4((vg - vx)[z].mean()), gross_minus_net_raw=r4((score(F["G"]) - vs)[z].mean())) for n, z in (("kept", K), ("rejected", J))}
R["G1a_mix_by_side_ctx_kept"] = (g.side + " " + ctx)[K].value_counts().to_dict(); R["G1a_mix_by_side_ctx_rejected"] = (g.side + " " + ctx)[J].value_counts().to_dict()
# 2. daily gap: sign counts, day jackknife, dropping more days, runs
def wgap(V, w):
    n = N @ w; 
    with np.errstate(all="ignore"): v = np.where(n > 0, (V @ w) / n, np.nan)
    return gap(v, K, J, cs)[0]
full = wgap(X, np.ones(49, np.float32)); loo = np.array([wgap(X, 1 - np.eye(49, dtype=np.float32)[j]) for j in range(49)])
o = np.argsort(loo); R["G1a_drop_days"] = {}
for k in (1, 2, 3, 5, 10):
    w = np.ones(49, np.float32); w[o[:k]] = 0; w2 = np.ones(49, np.float32); w2[o[-k:]] = 0
    R["G1a_drop_days"][k] = dict(without_best=r4(wgap(X, w)), without_worst=r4(wgap(X, w2)))
infl = (full - loo) * 48; R["G1a_days_helping"] = [int((infl > 0).sum()), 49]; R["G1a_jackknife_se"] = r4(np.sqrt(48 / 49 * ((loo - loo.mean()) ** 2).sum()))
# 3. effective number of specs (daily excess, kept v a random 282 of the rejected)
def neff(z):
    with np.errstate(all="ignore"): d = np.where(N[z] > 0, X[z] / N[z], np.nan)
    d = d - np.nanmean(d, 1, keepdims=True); d = np.where(np.isfinite(d), d, 0); d /= np.maximum(d.std(1, keepdims=True), 1e-9)
    e = np.linalg.eigvalsh(d.T @ d); return r4(e.sum() ** 2 / (e ** 2).sum()), r4(e.max() / e.sum())
rng = np.random.default_rng(3); q = np.flatnonzero(J)
R["effective_specs"] = dict(kept_282=neff(np.flatnonzero(K)), random_282_rejected=neff(rng.choice(q, 282, replace=False)), all_rejected=neff(q), note="participation ratio of daily excess R; ceiling is 48 because there are 49 days")
# 4. placebo: do random picks of 282 (same cells) give gaps this large?  Only spec noise, days fixed
pl = []
E = np.flatnonzero(el); kc = np.bincount(cell[K], minlength=4)
for _ in range(2000):
    pl.append(sum(kc[c] * (vx[rng.choice(E[cell[E] == c], kc[c], replace=False)].mean() - vx[E[cell[E] == c]].mean()) for c in range(4)) / kc.sum())
R["placebo_random_282"] = dict(sd=r4(np.std(pl)), share_at_least_observed=r4(np.mean(np.array(pl) >= full)))
# 5. is a spec's score repeatable at all? H1 v H2 excess, and the best G5 could do
h1, h2 = slice(0, 27), slice(27, 49)
e5 = act & (N[:, h1].sum(1) >= 8) & ((N[:, h1] > 0).sum(1) >= 3) & (N[:, h2].sum(1) >= 8) & ((N[:, h2] > 0).sum(1) >= 3)
def rel(V):
    a, b = score(V, h1), score(V, h2)
    d = pd.DataFrame(dict(a=a, b=b, c=cell))[e5]; d[["a", "b"]] -= d.groupby("c")[["a", "b"]].transform("mean")
    return d
R["H1_H2_repeat"] = {}
for n, V in (("net excess", X), ("gross excess", XG), ("raw net", S)):
    d = rel(V); cov = (d.a * d.b).mean()
    R["H1_H2_repeat"][n] = dict(pearson=r4(d.a.corr(d.b)), spearman=r4(d.a.rank().corr(d.b.rank())), sd_h1=r4(d.a.std()), sd_h2=r4(d.b.std()), cov=round(float(cov), 6), implied_true_sd=r4(np.sqrt(cov)) if cov > 0 else 0.0)
# G5: raw level the kept fifth must climb from, and what a perfect look-ahead fifth makes
b2 = score(S, h2); kept_o = np.zeros(len(g), bool)
x2 = score(X, h2); x1 = score(X, h1); kept_5 = np.zeros(len(g), bool)
for c in range(4):
    i = np.flatnonzero(e5 & (cell == c)); n = round(len(i) / 5)
    kept_o[i[np.argsort(-x2[i])[:n]]] = True; kept_5[i[np.argsort(-x1[i], kind="stable")[:n]]] = True
R["G5_bar"] = dict(gap_net=r4(gap(x2, kept_5, e5 & ~kept_5, cs)[0]), raw_h2_all=r4(b2[e5].mean()), raw_h2_kept=r4(b2[kept_5].mean()), needed_excess_over_average_for_raw_above_0=r4(-b2[e5].mean()),
    perfect_hindsight_fifth_raw_h2=r4(b2[kept_o].mean()), perfect_hindsight_gap=r4(gap(x2, kept_o, e5 & ~kept_o, cs)[0]),
    share_specs_raw_above_0_h2=r4((b2[e5] > 0).mean()), h1_pick_gap=r4(gap(x1, kept_5, e5 & ~kept_5, cs)[0]))
R["G5_matching"] = {k: r4(gap(x2, kept_5, e5 & ~kept_5, s, 5)[0]) for k, s in STR.items()}
R["G5_kept_raw_by_cell_H2"] = {c: [r4(b2[kept_5 & (cell == i)].mean()), r4(b2[e5 & ~kept_5 & (cell == i)].mean())] for i, c in enumerate(["long capped", "long open", "short capped", "short open"])}
# 6. history: the same G5 on 14 earlier windows as evidence of repeatability (G5 pick is out of sample there too)
hd, H = ld("history", ["N", "S", "C"]); HX = H["S"] - H["C"]; L = len(hd)
def g5(n, x, s, a, b, c):
    n1, n2 = n[:, a:b], n[:, b:c]
    e = act & (n1.sum(1) >= 8) & ((n1 > 0).sum(1) >= 3) & (n2.sum(1) >= 8) & ((n2 > 0).sum(1) >= 3)
    with np.errstate(all="ignore"): u, v, r = x[:, a:b].sum(1) / n1.sum(1), x[:, b:c].sum(1) / n2.sum(1), s[:, b:c].sum(1) / n2.sum(1)
    k = np.zeros(len(e), bool)
    for q_ in range(4):
        i = np.flatnonzero(e & (cell == q_)); k[i[np.argsort(-u[i], kind="stable")[:round(len(i) / 5)]]] = True
    return gap(v, k, e & ~k, cs)[0], r[k].mean(), r[e & ~k].mean()
hw = [g5(H["N"], HX, H["S"], e - 49, e - 22, e) for e in range(L, 48, -22)][::-1]
hg = np.array([w[0] for w in hw]); R["G5_history_windows"] = dict(n=len(hw), sd=r4(hg.std(ddof=1)), kept_raw_above_0=int(sum(w[1] > 0 for w in hw)), kept_raw_range=[r4(min(w[1] for w in hw)), r4(max(w[1] for w in hw))])
R["G5_history_windows"]["note"] = "bar check only (raw R of the kept fifth); gap means are not reported (amendment 17). Added after the result, never a verdict"
# 7. which SE would have been needed for a different answer
sd = {"1-day bootstrap": .01719, "history SD (used)": .02635}
R["G1a_t_by_se"] = {k: r4(full / v) for k, v in sd.items()} | {"jackknife": r4(full / R["G1a_jackknife_se"])}
# 8. short-label echo: is kept-v-rejected only good labels in a similar market? drop 10-08..10-19 (grammar leak)
late = np.array([d > "2026-10-19" for d in fd]).astype(np.float32); R["G1a_after_1019_only"] = dict(days=int(late.sum()), net=r4(wgap(X, late)), gross=r4(wgap(XG, late)))
R["G1a_net"] = r4(full); R["G1a_gross"] = r4(wgap(XG, np.ones(49, np.float32)))
noq = np.array([not ("2026-10-20" <= d <= "2026-11-10") for d in fd]).astype(np.float32); R["G1a_without_earnings_thin_days"] = dict(days=int(noq.sum()), net=r4(wgap(X, noq)), gross=r4(wgap(XG, noq)))
json.dump(R, open(HERE + "/attack.json", "w"), indent=1); print(json.dumps(R, indent=1))
