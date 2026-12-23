"""accel r1 wild: M1 neighbour pool, M2 common-day control variate. Live LR8 R after costs. Educational only."""
import sys, re, json
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
OUT = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r1/verify_wild/"
rng = np.random.default_rng(20261222)
ss, tr = truth.load(); v = truth.verdicts(); sp = truth.split()
FIT, TEST = set(sp["by_setup"]["fit"]), set(sp["by_setup"]["test"])
grp = dict(zip(v.setup, v.group)); fam = dict(zip(v.setup, v.family)); side = dict(zip(v.setup, v.side))
def gtok(s):
    if not s.startswith("GEN-"): return ""
    p = s.split("-"); t = p[3] if len(p) > 3 else ""
    return re.sub(r"(ge|le|gt|lt)m?[0-9p]+$", "", t)
tr = tr[tr.setup.isin(grp)].copy()
# per setup-day (all accounts)
sd = tr.groupby(["setup", "date"]).r.agg(["sum", "size"]).reset_index(); sd["dm"] = sd["sum"] / sd["size"]
sd["side"] = sd.setup.map(side); sd["grp"] = sd.setup.map(grp)
dates = sorted(tr.date.unique())
# common day factor, leave own group out
tot = sd.groupby(["date", "side"]).dm.agg(["sum", "size"])
gtot = sd.groupby(["date", "side", "grp"]).dm.agg(["sum", "size"])
def f_of(row):
    a = tot.loc[(row.date, row.side)]; b = gtot.loc[(row.date, row.side, row.grp)]
    n = a["size"] - b["size"]; return (a["sum"] - b["sum"]) / n if n > 0 else np.nan
sd["f"] = sd.apply(f_of, axis=1)
# day-level factor for Fbar (all setups of side; leave-out ignored at day level, tiny effect)
dayf = sd.groupby(["side", "date"]).dm.mean()

def wo_best(sums, sizes):
    if len(sums) < 2: return np.nan
    i = int(np.argmax(sums)); return (sums.sum() - sums[i]) / (sizes.sum() - sizes[i])

def build(trd, sdd, k, min_fwd_active, fwd_from=None):
    """per setup: early window first k active days in trd/sdd; forward = later days (or days >= fwd_from)."""
    rows = []
    for s, g in sdd.groupby("setup"):
        g = g.sort_values("date")
        if fwd_from is None:
            if len(g) < k + min_fwd_active: continue
            e, fw = g.iloc[:k], g.iloc[k:]
        else:
            pre = g[g.date < fwd_from]; fw = g[g.date >= fwd_from]
            if len(pre) < k or len(fw) < min_fwd_active: continue
            e = pre.iloc[:k]
        lastd = e.date.iloc[-1]
        fb = dayf.loc[side[s]]; Fbar = fb[fb.index <= lastd].mean()
        rows.append(dict(setup=s, grp=grp[s], fam=fam[s], side=side[s], tok=gtok(s),
            n=int(e["size"].sum()), raw=e["sum"].sum() / e["size"].sum(), dmean=e.dm.mean(),
            fmean=e.f.mean(), Fbar=Fbar, naive_bad=(e["sum"].sum() <= 0) and (wo_best(e["sum"].values, e["size"].values) <= 0 if len(e) > 1 else True),
            fwd=fw["sum"].sum() / fw["size"].sum(),
            fwd_bad=(fw["sum"].sum() <= 0) and (wo_best(fw["sum"].values, fw["size"].values) <= 0)))
    return pd.DataFrame(rows)

def prior_table(fit_rec):
    """fit_rec: per-setup full record (setup, trades, total_r) from FIT setups -> dict of neighbourhood priors."""
    fit_rec = fit_rec.copy(); fit_rec["fam"] = fit_rec.setup.map(fam); fit_rec["side"] = fit_rec.setup.map(side)
    fit_rec["tok"] = fit_rec.setup.map(gtok); fit_rec["grp"] = fit_rec.setup.map(grp)
    return fit_rec

def prior_for(row, P):
    Q = P[P.grp != row.grp]
    for m in [(Q.fam == row.fam) & (Q.side == row.side) & (Q.tok == row.tok) & (row.tok != ""),
              (Q.fam == row.fam) & (Q.side == row.side), (Q.side == row.side), Q.side.notna()]:
        sub = Q[m]
        if len(sub) >= 3: return sub.total_r.sum() / sub.trades.sum()
    return np.nan

def spearman(a, b): return pd.Series(a).rank().corr(pd.Series(b).rank())
def auc(score_bad, y):  # higher score = more likely BAD
    y = np.asarray(y, bool); s = np.asarray(score_bad, float)
    p, n = s[y], s[~y]
    if len(p) == 0 or len(n) == 0: return np.nan
    return (np.mean(p[:, None] > n[None, :]) + 0.5 * np.mean(p[:, None] == n[None, :]))

def run(trd, sdd, k, minfwd, fwd_from, label, fit_rec, tau_fixed=None):
    D = build(trd, sdd, k, minfwd, fwd_from)
    P = prior_table(fit_rec)
    D["prior"] = D.apply(lambda r: prior_for(r, P), axis=1)
    F, T = D[D.setup.isin(FIT)].copy(), D[D.setup.isin(TEST)].copy()
    # beta per side on FIT early windows: pooled within-setup slope of dm on f
    e_rows = []
    for s in F.setup:
        g = sdd[sdd.setup == s].sort_values("date")
        g = g[g.date < fwd_from] if fwd_from else g
        g = g.iloc[:k].dropna(subset=["f"])
        if len(g) >= 2: e_rows.append(g.assign(x=g.dm - g.dm.mean(), z=g.f - g.f.mean()))
    E = pd.concat(e_rows); beta = {sd_: (E[E.side == sd_].x * E[E.side == sd_].z).sum() / (E[E.side == sd_].z ** 2).sum() for sd_ in ["long", "short"]}
    for X in (F, T):
        X["cv"] = X.dmean - X.side.map(beta) * (X.fmean - X.Fbar)
    taus = [25, 50, 100, 200, 400]
    if tau_fixed is None:
        sc = {t: spearman((F.n / (F.n + t)) * F.raw + (t / (F.n + t)) * F.prior, F.fwd) for t in taus}
        tau = max(sc, key=sc.get)
    else: tau, sc = tau_fixed, {}
    for X in (F, T):
        w = X.n / (X.n + tau)
        X["pool"] = w * X.raw + (1 - w) * X.prior
        X["combo"] = w * X.cv + (1 - w) * X.prior
    res = dict(label=label, k=k, beta=beta, tau=tau, tau_scores=sc, n_fit=len(F), n_test=len(T),
               test_fwd_bad=int(T.fwd_bad.sum()), test_not_bad=int((~T.fwd_bad).sum()))
    # matched-error threshold: naive flag rate among fit not-BAD
    nb = F[~F.fwd_bad]; naive_fp = nb.naive_bad.mean() if len(nb) else np.nan
    res["naive"] = dict(fit_fp_rate=naive_fp, test_caught=int(T[T.fwd_bad].naive_bad.sum()),
                        test_wrong=int(T[~T.fwd_bad].naive_bad.sum()))
    for est in ["raw", "dmean", "pool", "cv", "combo", "prior"]:
        thr = np.nanquantile(nb[est], naive_fp) if len(nb) and naive_fp > 0 else -np.inf
        kill = T[est] <= thr
        r = dict(spearman=spearman(T[est], T.fwd), auc=auc(-T[est], T.fwd_bad), thr=thr,
                 caught=int((kill & T.fwd_bad).sum()), wrong=int((kill & ~T.fwd_bad).sum()))
        if est != "raw":
            bs, ba = [], []
            idx = np.arange(len(T))
            for _ in range(2000):
                b = T.iloc[rng.choice(idx, len(idx))]
                bs.append(spearman(b[est], b.fwd) - spearman(b.raw, b.fwd))
                ba.append(auc(-b[est], b.fwd_bad) - auc(-b.raw, b.fwd_bad))
            r["d_spear_ci"] = [float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))]
            r["d_auc_ci"] = [float(np.nanpercentile(ba, 2.5)), float(np.nanpercentile(ba, 97.5))]
        res[est] = r
    T.to_csv(OUT + f"rows_{label}_k{k}.csv", index=False)
    return res

out = []
full_rec = truth.record(tr); fit_full = full_rec[full_rec.setup.isin(FIT)]
for k in [3, 5, 8]:
    out.append(run(tr, sd, k, 8, None, "bysetup", fit_full))
# OOT: priors from <12-02 trades of FIT setups only; day factor uses only days in their own windows (causal)
pre = tr[tr.date < "2026-12-02"]; fit_pre = truth.record(pre[pre.setup.isin(FIT)])
for k in [3, 5, 8]:
    out.append(run(tr, sd, k, 5, "2026-12-02", "oot", fit_pre))
json.dump(out, open(OUT + "results.json", "w"), indent=1, default=float)
for r in out:
    print(f"\n== {r['label']} k={r['k']} tau={r['tau']} beta={ {a: round(b, 3) for a, b in r['beta'].items()} } fit={r['n_fit']} test={r['n_test']} (fwdBAD {r['test_fwd_bad']} / notBAD {r['test_not_bad']})")
    print("  naive:", r["naive"])
    for est in ["raw", "dmean", "pool", "cv", "combo", "prior"]:
        x = r[est]; print(f"  {est:6s} rho={x['spearman']:.3f} auc={x['auc']:.3f} caught={x['caught']} wrong={x['wrong']}",
                         ("dRho CI %s dAUC CI %s" % (np.round(x['d_spear_ci'], 3), np.round(x['d_auc_ci'], 3))) if 'd_spear_ci' in x else "")
