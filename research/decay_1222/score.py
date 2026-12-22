"""DECAY-1222 scoring (pre-registered in PREREG.md). Report only.
    python research/decay_1222/score.py <lots.parquet> <daytypes.csv> <primary_candidates.json>
Writes research/decay_1222/{rows.csv, results.json, past_vs_future.png, slope_by_bin.png}.
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path("research/decay_1222")
L = pd.read_parquet(sys.argv[1])
DT = pd.read_csv(sys.argv[2])[["date", "bucket"]]
PC = json.load(open(sys.argv[3]))
CUTS = ["2026-10-30", "2026-11-06", "2026-11-13", "2026-11-20", "2026-11-27"]
NMIN, FMIN, ARENA = 20, 5, "2026-12-02"
SESS = sorted(L.date.unique())
L = L.merge(DT, on="date", how="left")
L["bucket"] = L["bucket"].fillna("flat")
rng = np.random.default_rng(1222)


def past_stats(x):
    n = len(x)
    day = x.groupby("date").r.agg(["sum", "count", "mean"])
    tot = day["sum"].sum()
    best = day["sum"].idxmax()
    ex = x[x.date != best].r
    sd = day["mean"].std(ddof=1)
    t = day["mean"].mean() / (sd / np.sqrt(len(day))) if len(day) > 1 and sd > 0 else np.nan
    # C20: first 20 lots per setup-day by entry time
    c = x.sort_values("entry_time").groupby("date").head(20).r
    avg = x.r.mean()
    return dict(n=n, sess=len(day), avg=avg, exbest=ex.mean() if len(ex) else np.nan, t=t,
                bshare=(day["sum"].max() / tot) if tot > 0 else 1.0,
                shrunk=n / (n + 150) * avg + 150 / (n + 150) * -0.10,
                c20=c.mean() * len(c) / (len(c) + 20))


rows = []
for cut in CUTS:
    i = SESS.index(cut)
    for H in (15, 20):
        fut = SESS[i + 1:i + 1 + H]
        if len(fut) < H:
            continue
        P = L[L.date <= cut]
        F = L[L.date.isin(fut)]
        cnt = P.groupby("strategy").size()
        for s in cnt[cnt >= NMIN].index:
            x, y = P[P.strategy == s], F[F.strategy == s]
            r = dict(cut=cut, H=H, setup=s, **past_stats(x), fn=len(y))
            r["fut"] = y.r.mean() if len(y) else np.nan
            r["fut_sess"] = y.groupby("date").r.mean().mean() if len(y) else np.nan
            r["fut_pre"] = y[y.date < ARENA].r.mean() if (y.date < ARENA).any() else np.nan
            r["fut_post"] = y[y.date >= ARENA].r.mean() if (y.date >= ARENA).any() else np.nan
            r["fn_post"] = int((y.date >= ARENA).sum())
            # day-type mix-expected future
            pb = x.groupby("bucket").r.agg(["mean", "count"])
            if len(y):
                fs = y.bucket.value_counts(normalize=True)
                r["mixexp"] = sum(w * (pb.loc[b, "mean"] if b in pb.index and pb.loc[b, "count"] >= 5 else r["avg"])
                                  for b, w in fs.items())
                fb = y.groupby("bucket").r.mean()
                for b in ("up", "flat", "down"):
                    r[f"past_{b}"] = pb.loc[b, "mean"] if b in pb.index else np.nan
                    r[f"pastn_{b}"] = int(pb.loc[b, "count"]) if b in pb.index else 0
                    r[f"fut_{b}"] = fb.get(b, np.nan)
                    r[f"futn_{b}"] = int((y.bucket == b).sum())
            rows.append(r)
R = pd.DataFrame(rows)
R.to_csv(OUT / "rows.csv", index=False, float_format="%.4f")


def ols_cr(df, xcol, ycol="fut"):
    d = df[[xcol, ycol, "setup"]].dropna()
    if len(d) < 5 or d.setup.nunique() < 3:
        return dict(n=len(d), setups=d.setup.nunique(), a=np.nan, b=np.nan, se_b=np.nan, se_a=np.nan, r2=np.nan)
    X = np.c_[np.ones(len(d)), d[xcol].values]
    y = d[ycol].values
    XtXi = np.linalg.inv(X.T @ X)
    beta = XtXi @ X.T @ y
    e = y - X @ beta
    meat = np.zeros((2, 2))
    G = d.setup.nunique()
    for _, g in d.groupby("setup").groups.items():
        idx = d.index.get_indexer(g)
        s = X[idx].T @ e[idx]
        meat += np.outer(s, s)
    c = G / (G - 1) * (len(d) - 1) / (len(d) - 2)
    V = c * XtXi @ meat @ XtXi
    r2 = 1 - (e @ e) / ((y - y.mean()) @ (y - y.mean()))
    return dict(n=len(d), setups=G, a=beta[0], b=beta[1], se_a=np.sqrt(V[0, 0]), se_b=np.sqrt(V[1, 1]), r2=r2)


def boot_setups(df, fn, B):
    setups = df.setup.unique()
    groups = {s: df[df.setup == s] for s in setups}
    out = []
    for _ in range(B):
        pick = rng.choice(setups, len(setups), replace=True)
        bd = pd.concat([groups[s].assign(setup=f"{s}#{j}") for j, s in enumerate(pick)], ignore_index=True)
        out.append(fn(bd))
    return out


res = {"config": dict(cutoffs=CUTS, nmin=NMIN, fut_min=FMIN, lots=int(len(L)), setups=int(L.strategy.nunique()),
                      sessions=len(SESS), first=SESS[0], last=SESS[-1])}
for H in (15, 20):
    for oc in ("fut", "fut_sess"):
        D = R[(R.H == H) & (R.fn >= FMIN)].reset_index(drop=True)
        key = f"H{H}_{oc}"
        bins = {"all": D,
                "trades 20-40": D[D.n < 40], "trades 40-80": D[(D.n >= 40) & (D.n < 80)],
                "trades 80-150": D[(D.n >= 80) & (D.n < 150)], "trades 150+": D[D.n >= 150],
                "sess <10": D[D.sess < 10], "sess 10-15": D[(D.sess >= 10) & (D.sess < 15)],
                "sess 15-25": D[(D.sess >= 15) & (D.sess < 25)], "sess 25+": D[D.sess >= 25]}
        tab = {}
        for name, b in bins.items():
            f = ols_cr(b, "avg", oc)
            f.update(past=b.avg.mean(), future=b[oc].mean(), decay=b.avg.mean() - b[oc].mean(),
                     past_pos=float((b.avg > 0).mean()) if len(b) else np.nan,
                     fut_pos_given_past_pos=float((b[b.avg > 0][oc] > 0).mean()) if (b.avg > 0).any() else np.nan)
            tab[name] = f
        pred = {}
        for m in ("avg", "exbest", "t", "shrunk", "c20", "bshare", "n", "sess"):
            f = ols_cr(D, m, oc)
            d = D[[m, oc]].dropna()
            f["rho"] = d[m].rank().corr(d[oc].rank())
            pred[m] = f
        res[key] = dict(rows=len(D), setups=int(D.setup.nunique()), quiet=int(((R.H == H) & (R.fn < FMIN)).sum()),
                        bins=tab, predictors=pred)

# survivor check
Q = R[(R.H == 15)]
res["survivor"] = dict(fit_past_avg=Q[Q.fn >= FMIN].avg.mean(), quiet_past_avg=Q[Q.fn < FMIN].avg.mean(),
                       quiet_n=int((Q.fn < FMIN).sum()), fit_n=int((Q.fn >= FMIN).sum()))

# bootstrap of all-rows slope (H15, fut)
D = R[(R.H == 15) & (R.fn >= FMIN)].reset_index(drop=True)
bs = boot_setups(D, lambda bd: ols_cr(bd, "avg")["b"], 2000)
res["H15_fut"]["slope_boot"] = dict(p10=float(np.nanpercentile(bs, 10)), p50=float(np.nanpercentile(bs, 50)),
                                    p90=float(np.nanpercentile(bs, 90)), p2_5=float(np.nanpercentile(bs, 2.5)),
                                    p97_5=float(np.nanpercentile(bs, 97.5)))

# shrink fit
KS = np.r_[np.arange(0, 2001, 5), 1e9]
PRI = np.round(np.arange(-0.30, 0.2001, 0.005), 3)


def fit_shrink(d, ncol="n", acol="avg", w=None):
    n, a, y = d[ncol].values[:, None], d[acol].values[:, None], d["fut"].values[:, None]
    ww = np.ones(len(d)) if w is None else d[w].values.astype(float)
    best = (np.inf, None, None)
    for p in PRI:
        pred = n / (n + KS[None, :]) * a + KS[None, :] / (n + KS[None, :]) * p
        mse = (ww[:, None] * (pred - y) ** 2).sum(0) / ww.sum()
        j = int(np.argmin(mse))
        if mse[j] < best[0]:
            best = (float(mse[j]), float(KS[j]), float(p))
    return best


def mse_at(d, k, p, ncol="n", acol="avg", w=None):
    n, a, y = d[ncol].values, d[acol].values, d["fut"].values
    ww = np.ones(len(d)) if w is None else d[w].values.astype(float)
    pred = n / (n + k) * a + k / (n + k) * p
    return float((ww * (pred - y) ** 2).sum() / ww.sum()), float(pd.Series(pred).rank().corr(pd.Series(y).rank()))


shr = {}
for name, kw in {"trades": dict(), "sessions": dict(ncol="sess"), "exbest": dict(acol="exbest"),
                 "trades_wfut": dict(w="fn")}.items():
    d = D.dropna(subset=["exbest"]) if kw.get("acol") == "exbest" else D
    mse, k, p = fit_shrink(d, **kw)
    cur = mse_at(d, 150 if name != "sessions" else 150, -0.10, **kw)
    shr[name] = dict(k=k, prior=p, mse=mse, mse_current=cur[0], rho_fit=mse_at(d, k, p, **kw)[1], rho_current=cur[1],
                     mse_mean_only=float(((d.fut - d.fut.mean()) ** 2).mean()),
                     mse_raw=mse_at(d, 0, 0, **kw)[0])
bk = boot_setups(D, lambda bd: fit_shrink(bd)[1:], 500)
ks, ps = np.array([b[0] for b in bk]), np.array([b[1] for b in bk])
shr["trades"]["boot"] = dict(k_p10=float(np.percentile(ks, 10)), k_p50=float(np.percentile(ks, 50)),
                             k_p90=float(np.percentile(ks, 90)), prior_p10=float(np.percentile(ps, 10)),
                             prior_p50=float(np.percentile(ps, 50)), prior_p90=float(np.percentile(ps, 90)),
                             k_inf_share=float((ks >= 1e9).mean()))
# leave-one-cutoff-out check of fitted vs current
oos = []
for c in CUTS:
    tr, te = D[D.cut != c], D[D.cut == c]
    if not len(te):
        continue
    _, k, p = fit_shrink(tr)
    oos.append(dict(cut=c, k=k, prior=p, mse_fit=mse_at(te, k, p)[0], mse_cur=mse_at(te, 150, -0.10)[0], n=len(te)))
shr["trades"]["loco"] = oos
res["shrink"] = shr

# day-type mix
M = D.dropna(subset=["mixexp"])
res["daytype"] = dict(past=M.avg.mean(), mixexp=M.mixexp.mean(), future=M.fut.mean(),
                      mix_part=(M.avg - M.mixexp).mean(), within_part=(M.mixexp - M.fut).mean())
for b in ("up", "flat", "down"):
    m = M[(M[f"pastn_{b}"] >= 5) & (M[f"futn_{b}"] >= 3)]
    res["daytype"][b] = dict(rows=len(m), past=m[f"past_{b}"].mean(), future=m[f"fut_{b}"].mean())
fs = {b: float(M[f"futn_{b}"].sum() / M.fn.sum()) for b in ("up", "flat", "down")}
ps_ = {b: float(M[f"pastn_{b}"].sum() / M.n.sum()) for b in ("up", "flat", "down")}
res["daytype"]["trade_share_past"], res["daytype"]["trade_share_future"] = ps_, fs

# per cutoff (ARENA)
res["by_cut"] = {c: dict(**ols_cr(D[D.cut == c], "avg"), past=D[D.cut == c].avg.mean(), future=D[D.cut == c].fut.mean(),
                         fut_pre=D[D.cut == c].fut_pre.mean(), fut_post=D[D.cut == c].fut_post.mean())
                 for c in CUTS}
# top past performers (the "candidate-like" rows): past avg > 0 and exbest > 0
G = D[(D.avg > 0) & (D.exbest > 0)]
res["candidate_like"] = dict(rows=len(G), past=G.avg.mean(), future=G.fut.mean(), fut_pos=float((G.fut > 0).mean()),
                             young=dict(rows=int((G.n < 80).sum()), past=G[G.n < 80].avg.mean(),
                                        future=G[G.n < 80].fut.mean()),
                             old=dict(rows=int((G.n >= 80).sum()), past=G[G.n >= 80].avg.mean(),
                                      future=G[G.n >= 80].fut.mean()))

# today's candidates
k, p = shr["trades"]["k"], shr["trades"]["prior"]
today = []
for s in PC["setups"]:
    n, a = s["trades"], s["avg_r"]
    today.append(dict(setup=s["setup"], rank=s["rank"], trades=n, sessions=s["sessions"], avg=a, exbest=s["exbest_avg_r"],
                      bshare=s["best_share"], c3bar2=n / (n + 150) * a + 150 / (n + 150) * -0.10,
                      fitted=(n / (n + k) * a + k / (n + k) * p) if k < 1e9 else p,
                      slope_pred=None))
res["today"] = today
json.dump(res, open(OUT / "results.json", "w"), indent=1, default=lambda o: None if o is None else float(o))
print(json.dumps({k_: res[k_] for k_ in ("config", "survivor", "shrink", "daytype", "by_cut", "candidate_like")},
                 indent=1, default=float))
for key in ("H15_fut", "H15_fut_sess", "H20_fut"):
    print(key, res[key]["rows"], res[key]["setups"], "quiet", res[key]["quiet"])
    print(pd.DataFrame(res[key]["bins"]).T[["n", "setups", "past", "future", "a", "b", "se_b", "r2"]].round(3))
    print(pd.DataFrame(res[key]["predictors"]).T[["b", "se_b", "r2", "rho"]].round(3))
print(res["H15_fut"]["slope_boot"])
print(pd.DataFrame(today).round(3).drop(columns=["slope_pred"]))
