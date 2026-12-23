"""M1-M4 per PREREG.md. Educational only - not financial advice. All R = Live LR8 R after costs."""
import sys, json, numpy as np, pandas as pd
from scipy.stats import spearmanr
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import truth
T = pd.read_csv("trades_cv.csv"); sp = truth.split(); V = truth.verdicts().set_index("setup")
FIT, TEST = set(sp["by_setup"]["fit"]), set(sp["by_setup"]["test"])
CUT = sp["out_of_time"]["cutoff"]
CFG = {"A": ["X_A"], "B": ["X_B"], "C": ["X_C"], "D": ["X_A", "X_C"], "E": ["X_E"]}
rng = np.random.default_rng(1222)

def fit_beta(df, cols):
    out = {}
    for side, g in df.groupby("side"):
        X = g[cols].to_numpy(); mu = X.mean(0); Xc = X - mu
        b = np.linalg.lstsq(Xc, g.r.to_numpy() - g.r.mean(), rcond=None)[0]
        out[side] = (mu, b)
    return out

def adjust(df, cols, pars):
    r = df.r.to_numpy().copy()
    for side, (mu, b) in pars.items():
        m = (df.side == side).to_numpy()
        r[m] = r[m] - (df.loc[m, cols].to_numpy() - mu) @ b
    return r

def clvar(g, col):
    d = g.groupby("date")[col].agg(["sum", "size"]); N = d["size"].sum(); D = len(d); m = d["sum"].sum() / N
    return D / (D - 1) * ((d["sum"] - m * d["size"]) ** 2).sum() / N ** 2

def stats(g, col):
    d = g.groupby("date")[col].agg(["sum", "size"]).sort_values("sum", ascending=False)
    N = d["size"].sum(); avg = d["sum"].sum() / N
    wo = (d["sum"].sum() - d["sum"].iat[0]) / (N - d["size"].iat[0]) if len(d) > 1 else np.nan
    t = truth.day_t((d["sum"] / d["size"]).tolist())
    return avg, wo, t

def boot(vals_a, vals_b=None, f=None, n=2000):
    idx = np.arange(len(vals_a)); out = []
    for _ in range(n):
        s = rng.choice(idx, len(idx)); out.append(f(s))
    return np.percentile(out, [2.5, 97.5])

res = {"configs_tried": len(CFG), "source": "Live (run 1) LR8 R after costs; CV-E factor also uses What-if gross rows of OTHER families"}
for name, cols in CFG.items():
    R = {}
    pars = fit_beta(T[T.setup.isin(FIT)], cols)
    R["beta"] = {s: [round(float(x), 4) for x in p[1]] for s, p in pars.items()}
    R["mu"] = {s: [round(float(x), 4) for x in p[0]] for s, p in pars.items()}
    T["ra"] = adjust(T, cols, pars)
    # trade-level variance reduction on fit vs test
    for part, S in (("fit", FIT), ("test", TEST)):
        g = T[T.setup.isin(S)]
        R[f"trade_var_ratio_{part}"] = round(float(g.r.var() / g.ra.var()), 4)
    # M1 + M2 on test setups (>= 10 active days), full window
    rows = []
    for s, g in T[T.setup.isin(TEST)].groupby("setup"):
        if g.date.nunique() < 10: continue
        rows.append((s, clvar(g, "r"), clvar(g, "ra"), g.r.mean(), g.ra.mean(), g.date.nunique(), len(g)))
    m1 = pd.DataFrame(rows, columns=["setup", "v_raw", "v_adj", "avg_raw", "avg_adj", "active", "trades"])
    vr, va = m1.v_raw.to_numpy(), m1.v_adj.to_numpy(); diff = (m1.avg_adj - m1.avg_raw).to_numpy()
    ratio = vr / va
    R["M1"] = {"n_setups": len(m1), "pooled_mult": round(vr.sum() / va.sum(), 3),
               "pooled_ci": [round(x, 3) for x in boot(vr, f=lambda s: vr[s].sum() / va[s].sum())],
               "median_mult": round(float(np.median(ratio)), 3),
               "median_ci": [round(x, 3) for x in boot(vr, f=lambda s: np.median(ratio[s]))],
               "share_setups_mult_gt1": round(float((ratio > 1).mean()), 3),
               "p10_p90_mult": [round(float(x), 3) for x in np.percentile(ratio, [10, 90])]}
    R["M2"] = {"mean_adj_minus_raw": round(float(diff.mean()), 4), "ci": [round(x, 4) for x in boot(diff, f=lambda s: diff[s].mean())],
               "mean_abs": round(float(np.abs(diff).mean()), 4)}
    # M3a within-setup time split
    m3 = {}
    for k in (5, 8):
        P = []
        for s, g in T[T.setup.isin(TEST)].groupby("setup"):
            days = sorted(g.date.unique())
            if len(days) < 10 or len(days) <= k: continue
            e, l = g[g.date.isin(days[:k])], g[g.date.isin(days[k:])]
            P.append((e.r.mean(), e.ra.mean(), l.r.mean()))
        P = np.array(P); tgt = P[:, 2]
        def summ(est):
            err = est - tgt; slope = np.polyfit(est, tgt, 1)[0]
            return {"mse": round(float((err ** 2).mean()), 5), "bias": round(float(err.mean()), 4),
                    "spearman": round(float(spearmanr(est, tgt)[0]), 3), "calib_slope": round(float(slope), 3)}
        dm = (P[:, 1] - tgt) ** 2 - (P[:, 0] - tgt) ** 2
        m3[f"k{k}"] = {"n": len(P), "raw": summ(P[:, 0]), "adj": summ(P[:, 1]),
                       "mse_adj_minus_raw": round(float(dm.mean()), 5), "ci": [round(x, 5) for x in boot(dm, f=lambda s: dm[s].mean())]}
    R["M3a"] = m3
    # M3b out-of-time: params from fit setups pre-cutoff
    pre = T[T.date < CUT]; pars2 = fit_beta(pre[pre.setup.isin(FIT)], cols)
    T["rb"] = adjust(T, cols, pars2)
    m3b = {}
    for part, S in (("test", TEST), ("all", FIT | TEST)):
        P = []
        for s, g in T[T.setup.isin(S)].groupby("setup"):
            a, b = g[g.date < CUT], g[g.date >= CUT]
            if a.date.nunique() < 5 or b.date.nunique() < 5: continue
            P.append((a.r.mean(), a.rb.mean(), b.r.mean()))
        P = np.array(P); tgt = P[:, 2]
        if len(P) < 5: m3b[part] = {"n": len(P)}; continue
        dm = (P[:, 1] - tgt) ** 2 - (P[:, 0] - tgt) ** 2
        m3b[part] = {"n": len(P), "mse_raw": round(float(((P[:, 0] - tgt) ** 2).mean()), 5), "mse_adj": round(float(((P[:, 1] - tgt) ** 2).mean()), 5),
                     "bias_raw": round(float((P[:, 0] - tgt).mean()), 4), "bias_adj": round(float((P[:, 1] - tgt).mean()), 4),
                     "spearman_raw": round(float(spearmanr(P[:, 0], tgt)[0]), 3), "spearman_adj": round(float(spearmanr(P[:, 1], tgt)[0]), 3),
                     "mse_diff_ci": [round(x, 5) for x in boot(dm, f=lambda s: dm[s].mean())]}
    R["M3b_oot"] = m3b
    # M4 early BAD call on test setups with an eventual verdict
    m4 = {}
    vt = V[(V.index.isin(TEST)) & V.verdict.isin(["BAD", "UNDECIDED", "GOOD"])]
    for k in (5, 8):
        out = {}
        for est in ("r", "ra"):
            c1 = {"BAD": 0, "nonBAD": 0}; c2 = {"BAD": 0, "nonBAD": 0}; nb = int((vt.verdict == "BAD").sum()); nn = len(vt) - nb
            for s in vt.index:
                g = T[T.setup == s]; days = sorted(g.date.unique())[:k]; e = g[g.date.isin(days)]
                avg, wo, t = stats(e, est); lab = "BAD" if vt.at[s, "verdict"] == "BAD" else "nonBAD"
                if avg <= 0 and wo <= 0: c1[lab] += 1
                if t <= -1.5: c2[lab] += 1
            out["raw" if est == "r" else "adj"] = {"R1_bad_caught": f"{c1['BAD']}/{nb}", "R1_nonbad_flagged": f"{c1['nonBAD']}/{nn}",
                                                   "R2_bad_caught": f"{c2['BAD']}/{nb}", "R2_nonbad_flagged": f"{c2['nonBAD']}/{nn}"}
        m4[f"k{k}"] = out
    R["M4"] = m4
    res[f"CV-{name}"] = R
    print(name, json.dumps({k: R[k] for k in ("beta", "trade_var_ratio_fit", "trade_var_ratio_test", "M1", "M2")}))
json.dump(res, open("results.json", "w"), indent=1)
