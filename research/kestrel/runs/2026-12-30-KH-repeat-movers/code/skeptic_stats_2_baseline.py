# Educational only — not financial advice
"""KH-04 skeptic STATS, part 2: is the repeat flag more than a noisy copy of volatility clustering?

Source of every number: a bar study on 2-year history bars (DEV; first 88 HOLDOUT sessions) and Live session bars
(last 53 HOLDOUT sessions). Not Live trades, not a 2-year backtest. No trade is simulated here.
EVERY row of this file is POST-HOC (the holdout was scored once by the freeze stage): labelled, counted, cannot be a
finalist and cannot change a verdict cell. One fixed model configuration each, no search, nothing re-run to improve.

Models (fit on DEV-fit -> scored on DEV-score; fit on all 280 DEV sessions -> scored on the HOLDOUT):
  L_*  logistic regression, L2 C = 1.0 (the registered form), per-session percentile features
  G_*  gradient-boosted trees (sklearn HistGradientBoostingClassifier, 300 trees, rate 0.05, 15 leaves, min leaf 200,
       l2 1.0) on the nine percentile features AND their raw values
  feature sets: B = the nine 09:50 facts; S = B + continuous catalogue-history sizes (yesterday's best 90-minute move
  in ATR, the largest and the mean of the last 5 sessions, number of the 5 on which the name was eligible);
  +R = the registered flags mem_1..mem_5, CNT5 / 5.

Run: /home/user/kh04-scratch/venv/bin/python code/skeptic_stats_2_baseline.py
"""
import math, os, warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = "/home/user/kh04-scratch"
OUT = os.path.join(RUN, "skeptic_stats")
DISC = "# Educational only — not financial advice\n"
BASE = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
BPR = [f + "_pr" for f in BASE]
MEM = [f"mem_{k}" for k in range(1, 6)]
ROWS = []


def wcsv(df, name):
    with open(os.path.join(OUT, name), "w") as f:
        f.write(DISC); df.to_csv(f, index=False)


def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return 0.0 if len(x) < 3 or not x.std(ddof=1) > 0 else float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


def nw_t(x, L=5):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x); e = x - x.mean(); v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def row(block, look, label, ps, n=None, **kw):
    v = pd.Series(ps).dropna().astype(float); s = np.sort(v.values)[::-1]; tot = s.sum()
    r = dict(block=block, look=look, label=label, n=n, sessions=len(v), avg=s.mean(), wo_best=s[1:].mean(), wo_top2=s[2:].mean(),
             best_share=(s[0] / tot if tot > 0 else np.nan), day_t=tstat(v.values), nw5_t=nw_t(v.values))
    r.update(kw); ROWS.append(r); return r


def pr(g):
    return (g.rank(method="average") - 0.5) / g.notna().sum()


cols = (["session", "symbol", "split", "dev_part", "tier", "y", "y_pct", "CNT5", "REP5", "lag_last", "H_pr", "lev_inv"] + BASE + BPR + MEM
        + [f"{a}_{k}" for k in range(1, 6) for a in ("mv_up", "mv_dn", "elig")])
U = pd.read_parquet(f"{DATA}/universe.parquet", columns=cols)
U["session"] = U.session.astype(str); U["split"] = U.split.astype(str)
U = U[U.split.isin(["dev", "holdout"])].sort_values(["session", "symbol"]).reset_index(drop=True)
for c in ["y", "y_pct", "REP5"] + MEM:
    U[c] = U[c].astype(float)
U["cnt5_5"] = U.CNT5 / 5.0
pm = np.column_stack([np.fmax(U[f"mv_up_{k}"].values.astype(float), U[f"mv_dn_{k}"].values.astype(float)) for k in range(1, 6)])
for k in range(5):
    pm[~U[f"elig_{k + 1}"].astype(bool).values, k] = np.nan
U["pm1"] = pm[:, 0]; U["pm5max"] = np.nanmax(np.where(np.isnan(pm), -np.inf, pm), axis=1); U.loc[np.isinf(U.pm5max), "pm5max"] = np.nan
U["pm5mean"] = np.nanmean(pm, axis=1); U["nelig5"] = (~np.isnan(pm)).sum(1)
U["pmpct1"] = U.pm1 * U.atr_pct; U["pmpct5"] = U.pm5max * U.atr_pct
HIST = ["pm1", "pm5max", "pm5mean", "pmpct1", "pmpct5"]
for f in HIST:
    U[f + "_pr"] = U.groupby("session")[f].transform(pr).fillna(0.5); U[f + "_miss"] = U[f].isna().astype(float)
HPR = [f + "_pr" for f in HIST] + ["pm1_miss", "pm5max_miss"]
U["lrv"] = np.log(U.rvol20.clip(lower=1e-6))
RAW = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "lrv", "fo20"]
FS = {"L_B": BPR, "L_BR": BPR + MEM + ["cnt5_5"], "L_S": BPR + HPR, "L_SR": BPR + HPR + MEM + ["cnt5_5"],
      "G_B": BPR + RAW, "G_BR": BPR + RAW + MEM + ["CNT5"], "G_S": BPR + RAW + HIST + ["nelig5"],
      "G_SR": BPR + RAW + HIST + ["nelig5"] + MEM + ["CNT5"]}
print("history size missing share:", {f: round(float(U[f].isna().mean()), 4) for f in ["pm1", "pm5max"]})
print("corr(mem_1, pm1_pr) =", round(float(np.corrcoef(U.mem_1, U.pm1_pr)[0, 1]), 3), " corr(REP5, pm5max_pr) =", round(float(np.corrcoef(U.REP5, U.pm5max_pr)[0, 1]), 3),
      " corr(REP5, rr5_pr) =", round(float(np.corrcoef(U.REP5, U.rr5_pr)[0, 1]), 3), " corr(REP5, atr_pct_pr) =", round(float(np.corrcoef(U.REP5, U.atr_pct_pr)[0, 1]), 3))


def fit(df, name, ycol):
    X = df[FS[name]].values.astype(float); yv = df[ycol].values.astype(int)
    if name[0] == "L":
        m = LogisticRegression(C=1.0, max_iter=5000, tol=1e-9).fit(X, yv); return lambda d: m.decision_function(d[FS[name]].values.astype(float))
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=200, l2_regularization=1.0,
                                       early_stopping=False, random_state=0).fit(X, yv)
    return lambda d: m.decision_function(d[FS[name]].values.astype(float))


def recall(df, score, ycol, K):
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "y": df[ycol].values, "s": score})
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort"); t["r"] = t.groupby("session").cumcount()
    return 100 * t[t.r < K].groupby("session").y.sum().reindex(t.session.unique()).fillna(0) / t.groupby("session").y.sum()


def calibrated(df, score, ycol):
    """Shift the score by one constant a session so that the predicted movers equal the actual movers that session."""
    p = np.empty(len(df)); yv = df[ycol].values
    for s, ix in df.groupby("session").indices.items():
        sc = score[ix]; tgt = yv[ix].sum(); lo, hi = -15.0, 15.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if (1 / (1 + np.exp(-(sc + mid)))).sum() > tgt: hi = mid
            else: lo = mid
        p[ix] = 1 / (1 + np.exp(-(sc + (lo + hi) / 2)))
    return p


def auc_by_session(df, score, ycol):
    out = {}
    for s, ix in df.groupby("session").indices.items():
        yv = df[ycol].values[ix]; r = pd.Series(score[ix]).rank().values; n1 = yv.sum(); n0 = len(yv) - n1
        out[s] = (r[yv == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
    return pd.Series(out)


DEV = U[U.split == "dev"]; HO = U[U.split == "holdout"]
BLOCKS = {"dev": (DEV[DEV.dev_part == "fit"], DEV[DEV.dev_part == "score"]), "holdout": (DEV, HO)}
SC = {}
for block, (tr, te) in BLOCKS.items():
    for ycol in ("y", "y_pct"):
        for name in FS:
            if ycol == "y_pct" and name in ("G_S", "G_SR"):
                continue
            SC[(block, ycol, name)] = fit(tr, name, ycol)(te)
            print("fitted", block, ycol, name, flush=True)

for block, (tr, te) in BLOCKS.items():
    n = len(te)
    R = {(yc, nm): recall(te, SC[(block, yc, nm)], yc, 50) for (b, yc, nm) in SC if b == block}
    lv = lambda yc, a, b_: dict(level=float(R[(yc, a)].mean()), base=float(R[(yc, b_)].mean()))
    # --- stronger learner / stronger baseline, recall@50 (target CAT75)
    row(block, "S1", "recall@50 G_B minus L_B: is a tree model a stronger baseline than the registered logistic?", R[("y", "G_B")] - R[("y", "L_B")], n, **lv("y", "G_B", "L_B"))
    row(block, "S2", "recall@50 G_BR minus G_B: A1 on the stronger learner", R[("y", "G_BR")] - R[("y", "G_B")], n, **lv("y", "G_BR", "G_B"))
    row(block, "S3", "recall@50 G_S minus G_B: continuous history sizes added to the baseline", R[("y", "G_S")] - R[("y", "G_B")], n, **lv("y", "G_S", "G_B"))
    row(block, "S4", "recall@50 G_SR minus G_S: the flag on top of continuous history sizes", R[("y", "G_SR")] - R[("y", "G_S")], n, **lv("y", "G_SR", "G_S"))
    row(block, "S5", "recall@50 L_S minus L_B: continuous history sizes, logistic", R[("y", "L_S")] - R[("y", "L_B")], n, **lv("y", "L_S", "L_B"))
    row(block, "S6", "recall@50 L_SR minus L_S: the flag on top of continuous sizes, logistic", R[("y", "L_SR")] - R[("y", "L_S")], n, **lv("y", "L_SR", "L_S"))
    # --- other list sizes and threshold-free metrics for the registered pair (L_BR vs L_B)
    for K in (25, 100, 200):
        d = recall(te, SC[(block, "y", "L_BR")], "y", K) - recall(te, SC[(block, "y", "L_B")], "y", K)
        row(block, f"M-rec{K}", f"recall@{K} L_BR minus L_B (registered rankers)", d, n)
    aB = auc_by_session(te, SC[(block, "y", "L_B")], "y"); aR = auc_by_session(te, SC[(block, "y", "L_BR")], "y")
    row(block, "M-auc", "per-session AUC x 100, L_BR minus L_B", 100 * (aR - aB), n, level=float(100 * aR.mean()), base=float(100 * aB.mean()))
    aG = auc_by_session(te, SC[(block, "y", "G_B")], "y"); aGR = auc_by_session(te, SC[(block, "y", "G_BR")], "y")
    row(block, "M-aucG", "per-session AUC x 100, G_BR minus G_B", 100 * (aGR - aG), n, level=float(100 * aGR.mean()), base=float(100 * aG.mean()))
    yv = te.y.values
    ll = {}
    for nm in ("L_B", "L_BR", "G_B", "G_BR", "G_S", "G_SR"):
        p = np.clip(calibrated(te, SC[(block, "y", nm)], "y"), 1e-9, 1 - 1e-9); te = te.assign(**{"p_" + nm: p})
        ll[nm] = pd.Series(-(yv * np.log(p) + (1 - yv) * np.log(1 - p))).groupby(te.session.values).sum()
    row(block, "M-ll", "log-loss per session (nats, lower is better): L_B minus L_BR (positive = flags help)", ll["L_B"] - ll["L_BR"], n)
    row(block, "M-llG", "log-loss per session: G_B minus G_BR (positive = flags help)", ll["G_B"] - ll["G_BR"], n)
    row(block, "M-llS", "log-loss per session: G_S minus G_SR (positive = flags help on top of continuous sizes)", ll["G_S"] - ll["G_SR"], n)
    row(block, "M-llBS", "log-loss per session: G_B minus G_S (positive = continuous sizes help)", ll["G_B"] - ll["G_S"], n)
    # --- observed minus expected movers among repeat names (the absorbed test in probability terms)
    for nm in ("L_B", "G_B", "G_S"):
        for lab, msk in (("REP5", te.REP5 > 0), ("lag 1", te.mem_1 > 0), ("CNT5 >= 2", te.CNT5 >= 2), ("most recent lag 3-5", te.lag_last >= 3)):
            d = te[msk]; g = d.groupby("session")
            obs = 100 * g.y.mean(); exp = 100 * g["p_" + nm].mean()
            row(block, f"OE-{nm}-{lab}", f"observed minus expected mover rate of {lab} names under baseline {nm} (points)", obs - exp, len(d),
                level=float(obs.mean()), base=float(exp.mean()), ratio=float(obs.mean() / exp.mean()))
    # --- % label (A4): tiers, stronger baseline
    d4 = R[("y_pct", "L_BR")] - R[("y_pct", "L_B")]
    row(block, "P1", "A4 again (% label): recall@50 L_BR minus L_B", d4, n, **lv("y_pct", "L_BR", "L_B"))
    row(block, "P2", "% label: recall@50 L_S minus L_B (continuous history sizes incl. % size)", R[("y_pct", "L_S")] - R[("y_pct", "L_B")], n, **lv("y_pct", "L_S", "L_B"))
    row(block, "P3", "% label: recall@50 L_SR minus L_S (flag on top of continuous sizes)", R[("y_pct", "L_SR")] - R[("y_pct", "L_S")], n, **lv("y_pct", "L_SR", "L_S"))
    row(block, "P4", "% label: recall@50 G_BR minus G_B (A4 on the stronger learner)", R[("y_pct", "G_BR")] - R[("y_pct", "G_B")], n, **lv("y_pct", "G_BR", "G_B"))
    row(block, "P5", "% label: recall@50 G_B minus L_B", R[("y_pct", "G_B")] - R[("y_pct", "L_B")], n, **lv("y_pct", "G_B", "L_B"))
    if block == "holdout":
        tier = te.groupby("session").tier.first().astype(str)
        for t in ("2y", "live"):
            ix = tier.index[tier == t]
            row(block, f"P1-{t}", f"A4 on {'2-year history bars' if t == '2y' else 'Live session bars'}", d4.reindex(ix), None)
            row(block, f"S2-{t}", f"G_BR minus G_B recall@50 on {'2-year history bars' if t == '2y' else 'Live session bars'}", (R[('y', 'G_BR')] - R[('y', 'G_B')]).reindex(ix), None)
    BLOCKS[block] = (tr, te)

# ---- DEV cross-fit: A1 / A4 with ~220 training sessions (5 contiguous folds, 5 sessions purged on each side)
ds = sorted(DEV.session.unique()); folds = np.array_split(np.arange(len(ds)), 5)
for ycol, look in (("y", "X-A1"), ("y_pct", "X-A4")):
    parts = []
    for f in folds:
        test_s = set(ds[i] for i in f); purge = set(ds[i] for i in range(max(0, f[0] - 5), min(len(ds), f[-1] + 6))) - test_s
        tr = DEV[~DEV.session.isin(test_s | purge)]; te = DEV[DEV.session.isin(test_s)]
        parts.append(recall(te, fit(tr, "L_BR", ycol)(te), ycol, 50) - recall(te, fit(tr, "L_B", ycol)(te), ycol, 50))
    d = pd.concat(parts)
    row("dev", look, f"DEV cross-fit (5 folds, purged; ~220 training sessions): recall@50 L_BR minus L_B, target {ycol}", d, len(DEV))
    row("dev", look + "-2nd", "  same, last 140 DEV sessions only", d[d.index >= ds[140]], None)

# ---- dose-response: is the flag a threshold on a continuous size?
DR = []
for block, df in (("dev", DEV), ("holdout", HO)):
    d = df[df.pm1.notna()].copy()
    d["bin"] = pd.cut(d.pm1_pr, [0, .5, .8, .9, .95, .98, 1.0001], labels=["0-50", "50-80", "80-90", "90-95", "95-98", "98-100"], include_lowest=True)
    base = 100 * df.y.mean()
    for b, g in d.groupby("bin"):
        for mlab, gg in (("all", g), ("on yesterday's list", g[g.mem_1 > 0]), ("not on yesterday's list", g[g.mem_1 == 0])):
            if len(gg) >= 200:
                ps = 100 * gg.groupby("session").y.mean()
                DR.append(dict(block=block, yesterdays_move_percentile=b, group=mlab, rows=len(gg), mover_rate_pct=100 * gg.y.mean(), base_pct=base,
                               ratio=100 * gg.y.mean() / base, sessions=len(ps), se_points=float(ps.std(ddof=1) / math.sqrt(len(ps)))))
    # paired within-bin difference member vs non-member (top two bins hold nearly all members)
    top = d[d.pm1_pr >= 0.9].copy(); top["b2"] = (20 * top.pm1_pr).astype(int)
    g = top.groupby(["session", "b2", "mem_1"]).y.agg(["sum", "count"]).unstack("mem_1")
    g = g[(g[("count", 0.0)] >= 3) & (g[("count", 1.0)] >= 1)]
    diff = (g[("sum", 1.0)] - g[("sum", 0.0)] / g[("count", 0.0)] * g[("count", 1.0)]).groupby("session").sum() / g[("count", 1.0)].groupby("session").sum() * 100
    row(block, "D1", "yesterday's members minus non-members inside the same 5%-band of yesterday's move size (top 10% bands), points", diff, int(g[("count", 1.0)].sum()))
wcsv(pd.DataFrame(DR), "dose_response.csv"); print(pd.DataFrame(DR).round(3).to_string())

# ---- finer matching for A6 and eligibility composition for A5
def a6(df, keys, minother=3):
    keys = ["session"] + keys
    r = df[df.REP5 > 0].groupby(keys).y.agg(sr="sum", nr="count"); o = df[df.REP5 == 0].groupby(keys).y.agg(so="sum", no="count")
    c = r.join(o, how="left").fillna(0); ok = c[c.no >= minother]; ok = ok.assign(exp=ok.so / ok.no * ok.nr)
    s = ok.groupby("session")[["sr", "exp", "nr"]].sum()
    return 100 * (s.sr - s.exp) / s.nr, 100 * s.sr / s.nr, 100 * s.exp / s.nr, int(ok.nr.sum()), float(1 - ok.nr.sum() / c.nr.sum())


for f, q in (("rr5", 10), ("or20", 10), ("atr_pct", 3), ("rvol20", 5), ("prng", 5), ("pdv", 5), ("pm5max", 5), ("rr5", 5), ("or20", 5)):
    U[f"{f}_q{q}"] = np.minimum((q * U[f + "_pr"]).astype(int), q - 1)
DEV = U[U.split == "dev"]; HO = U[U.split == "holdout"]
for block, df in (("dev", DEV), ("holdout", HO)):
    for look, keys, lab in (("F1", ["rr5_q10", "or20_q10", "atr_pct_q3"], "rr5 decile x or20 decile x ATR% tercile"),
                            ("F2", ["rr5_q5", "or20_q5", "rvol20_q5", "pdv_q5"], "rr5 x or20 x opening volume x yesterday's dollar volume quintiles"),
                            ("F3", ["or20_q5", "rvol20_q5", "pm5max_q5"], "or20 x opening volume x largest 5-session move size quintiles"),
                            ("F4", ["or20_q10", "rvol20_q5", "prng_q5"], "or20 decile x opening volume x yesterday's range quintiles")):
        d, r, b, n, out = a6(df, keys)
        row(block, look, f"A6 with finer / other cells: {lab}", d, n, level=float(r.mean()), base=float(b.mean()), ratio=float(r.mean() / b.mean()), outside=out)
    e5 = df[df.nelig5 == 5]
    base = 100 * e5.groupby("session").y.mean(); r = 100 * e5[e5.REP5 > 0].groupby("session").y.mean()
    row(block, "E1", "A5 among names eligible on all 5 prior sessions only", r - base, int((e5.REP5 > 0).sum()), level=float(r.mean()), base=float(base.mean()), ratio=float(r.mean() / base.mean()))

R = pd.DataFrame(ROWS); wcsv(R, "baseline_rows.csv")
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 105); pd.set_option("display.max_rows", 500)
print(R[["block", "look", "label", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "nw5_t", "level", "base", "ratio"]].round(4).to_string())
print("post-hoc rows in this file:", len(R), "of which holdout:", int((R.block == "holdout").sum()))
