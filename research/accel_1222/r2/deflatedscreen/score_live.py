"""Step 2: join frozen scores.csv to Live outcomes (truth), pre-registered tests. Educational only - not financial advice."""
import hashlib, json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
TR = os.path.join(HERE, "../../truth"); sys.path.insert(0, TR)
import truth

h = hashlib.sha256(open(os.path.join(HERE, "scores.csv"), "rb").read()).hexdigest()
assert open(os.path.join(HERE, "scores.sha256")).read().split()[0] == h, "scores changed after freeze"
sc = pd.read_csv(os.path.join(HERE, "scores.csv"))
sc["PBO_INV"] = -sc["PBO"]                     # higher = better for every score
SCORES = ["RAW", "RAW_T", "DSR", "PBO_INV", "DEFL", "Z"]
v = truth.verdicts()
ss, tr = truth.load()
sc = sc.merge(v[["setup", "group", "part", "verdict"]], on="setup", how="left")
sc = sc[sc["part"].notna()].copy()             # placed + seated (in truth)
ERAS = {"ALL": (None, None), "PRE": (None, "2026-12-02"), "ARENA": ("2026-12-02", None)}


def era_rec(lo, hi):
    t = tr[tr.setup.isin(sc.setup)]
    if lo: t = t[t.date >= lo]
    if hi: t = t[t.date < hi]
    g = t.groupby("setup").agg(n=("r", "size"), avg=("r", "mean"), act=("date", "nunique"))
    return g[(g.n >= 10) & (g.act >= 3)]


def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); w = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (round((c - w) / d, 3), round((c + w) / d, 3))


rng = np.random.default_rng(20261222)
B = 2000
res = {"n_universe_in_truth": int(len(sc)), "scores_sha256": h, "holdouts": {}}
for H, fitm, testm in (("H1_by_setup", sc.part == "fit", sc.part == "test"),
                       ("H2_oot_rundate", sc.date < "2026-11-15", sc.date >= "2026-11-15")):
    fit, test = sc[fitm], sc[testm]
    thr = {s: float(np.nanpercentile(fit[s].dropna(), 33.333)) for s in SCORES}
    out = {"n_fit": int(len(fit)), "n_test": int(len(test)), "thresholds": thr, "eras": {}}
    for era, (lo, hi) in ERAS.items():
        rec = era_rec(lo, hi)
        d = test.merge(rec, left_on="setup", right_index=True)
        d = d.dropna(subset=SCORES)
        e = {"n_setups": int(len(d)), "n_groups": int(d.group.nunique()),
             "avg_R_all_setups": round(float(d.avg.mean()), 4) if len(d) else None}
        if len(d) < 6:
            out["eras"][era] = e; continue
        groups = d.group.unique(); gi = {g: np.flatnonzero(d.group.values == g) for g in groups}
        kept = {s: (d[s].values > thr[s]) for s in SCORES}
        av = d.avg.values

        def gap(ix, s):
            k = kept[s][ix]
            if k.all() or (~k).all(): return np.nan
            return av[ix][k].mean() - av[ix][~k].mean()
        boots = {s: [] for s in SCORES}; rho = {s: [] for s in SCORES}
        for _ in range(B):
            gs = rng.choice(groups, len(groups), replace=True)
            ix = np.concatenate([gi[g] for g in gs])
            for s in SCORES:
                boots[s].append(gap(ix, s))
                rho[s].append(spearmanr(d[s].values[ix], av[ix]).statistic)
        for s in SCORES:
            bs = np.array(boots[s]); rb = np.array(rho[s])
            row = {"n_kept": int(kept[s].sum()), "n_cut": int((~kept[s]).sum()),
                   "avg_kept": round(float(av[kept[s]].mean()), 4) if kept[s].any() else None,
                   "avg_cut": round(float(av[~kept[s]].mean()), 4) if (~kept[s]).any() else None,
                   "gap": round(float(gap(np.arange(len(d)), s)), 4),
                   "gap_ci": [round(float(x), 4) for x in np.nanpercentile(bs, [2.5, 97.5])],
                   "spearman": round(float(spearmanr(d[s], av).statistic), 3),
                   "spearman_ci": [round(float(x), 3) for x in np.nanpercentile(rb, [2.5, 97.5])]}
            if s != "RAW":
                db = bs - np.array(boots["RAW"])
                row["gap_minus_raw"] = round(row["gap"] - gap(np.arange(len(d)), "RAW"), 4)
                row["gap_minus_raw_ci"] = [round(float(x), 4) for x in np.nanpercentile(db, [2.5, 97.5])]
            e[s] = row
        out["eras"][era] = e
    # (b) not-BAD shares, verdicted test setups
    vt = test[test.verdict.isin(["BAD", "UNDECIDED", "GOOD"])]
    nb = {"n_verdicted": int(len(vt)), "n_notBAD": int((vt.verdict != "BAD").sum())}
    for s in SCORES:
        x = vt.dropna(subset=[s]); k = x[s] > thr[s]; good = x.verdict != "BAD"
        nk, nc = int(k.sum()), int((~k).sum())
        nb[s] = {"notBAD_share_kept": round(float(good[k].mean()), 3) if nk else None, "n_kept": nk,
                 "notBAD_share_cut": round(float(good[~k].mean()), 3) if nc else None, "n_cut": nc,
                 "notBAD_demoted": f"{int((good & ~k).sum())}/{int(good.sum())}",
                 "demoted_wilson": wilson(int((good & ~k).sum()), int(good.sum())),
                 "BAD_cut": f"{int((~good & ~k).sum())}/{int((~good).sum())}"}
        if good.sum() and (~good).sum():
            from scipy.stats import mannwhitneyu
            nb[s]["auc_notBAD_higher"] = round(float(mannwhitneyu(x[s][good], x[s][~good]).statistic / (good.sum() * (~good).sum())), 3)
    out["notBAD"] = nb
    res["holdouts"][H] = out
json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
