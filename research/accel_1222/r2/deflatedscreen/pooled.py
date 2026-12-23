"""EXPLORATORY (added after scoring, not pre-registered): all universe setups pooled (no score was fitted on any part;
the fit part only set the cut thresholds). Tercile cut on the pooled score distribution. Live LR8 after costs.
Educational only - not financial advice."""
import json, os, sys, numpy as np, pandas as pd
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../truth")); import truth
sc = pd.read_csv(os.path.join(HERE, "scores.csv")); sc["PBO_INV"] = -sc["PBO"]
v = truth.verdicts(); ss, tr = truth.load()
sc = sc.merge(v[["setup", "group", "verdict"]], on="setup")
S = ["RAW", "RAW_T", "DSR", "PBO_INV", "DEFL", "Z"]; rng = np.random.default_rng(7); out = {}
for era, lo, hi in (("ALL", None, None), ("PRE", None, "2026-12-02"), ("ARENA", "2026-12-02", None)):
    t = tr[tr.setup.isin(sc.setup)]
    if lo: t = t[t.date >= lo]
    if hi: t = t[t.date < hi]
    g = t.groupby("setup").agg(n=("r", "size"), avg=("r", "mean"), act=("date", "nunique")); g = g[(g.n >= 10) & (g.act >= 3)]
    d = sc.merge(g, left_on="setup", right_index=True); av = d.avg.values
    gr = d.group.unique(); gi = {x: np.flatnonzero(d.group.values == x) for x in gr}
    e = {"n": len(d), "share_avg_le0": round(float((av <= 0).mean()), 3)}
    bs = {s: [] for s in S}
    for _ in range(2000):
        ix = np.concatenate([gi[x] for x in rng.choice(gr, len(gr))])
        for s in S: bs[s].append(spearmanr(d[s].values[ix], av[ix]).statistic)
    for s in S:
        thr = np.nanpercentile(d[s], 33.333); k = d[s].values > thr
        e[s] = {"rho": round(float(spearmanr(d[s], av).statistic), 3), "rho_ci": [round(float(x), 3) for x in np.nanpercentile(bs[s], [2.5, 97.5])],
                "kept_avg": round(float(av[k].mean()), 4), "cut_avg": round(float(av[~k].mean()), 4)}
        if s != "RAW":
            dd = np.array(bs[s]) - np.array(bs["RAW"]); e[s]["rho_minus_raw_ci"] = [round(float(x), 3) for x in np.nanpercentile(dd, [2.5, 97.5])]
    vt = d[d.verdict.isin(["BAD", "UNDECIDED", "GOOD"])]
    e["verdicted"] = {"n": len(vt), "notBAD": int((vt.verdict != "BAD").sum())}
    for s in S:
        thr = np.nanpercentile(d[s], 33.333); k = vt[s] > thr; gd = vt.verdict != "BAD"
        e["verdicted"][s] = {"notBAD_demoted": f"{int((gd & ~k).sum())}/{int(gd.sum())}", "BAD_cut": f"{int((~gd & ~k).sum())}/{int((~gd).sum())}"}
    out[era] = e
json.dump(out, open(os.path.join(HERE, "pooled.json"), "w"), indent=1)
for era, e in out.items():
    print(era, e["n"], e["share_avg_le0"])
    for s in S: print("  ", s, e[s])
    print("  ", e["verdicted"])
