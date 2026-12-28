"""KM-01 analyst C: anatomy of move vs R. Descriptive only (labels + realised LR8 R, Live lots); no model, no score.
Run: python analyst_c.py <v1.parquet> <out.json>.  Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr, pearsonr

D = pd.read_parquet(sys.argv[1])
assert D.date.max() <= "2026-12-24" and len(D) == 47822
D["cost"] = D.r_gross - D.r
D["er"] = D.exit_reason.where(D.exit_reason.isin(["stop", "target", "flatten", "timestop"]), "other")
OOS = D[D.date >= "2026-11-04"]
OUT = {}


def tstat(x):
    x = np.asarray([v for v in x if np.isfinite(v)], float)
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))


def st(df, col):
    """per-lot mean, day-clustered t, w/o best day, best-day share, w/o top 2 days (best = largest day total)."""
    x = df[["date", col]].dropna()
    g = x.groupby("date")[col].agg(["sum", "count", "mean"])
    tot, n = g["sum"].sum(), g["count"].sum()
    o = g.sort_values("sum", ascending=False)
    wo1 = (tot - o["sum"].iloc[0]) / (n - o["count"].iloc[0]) if len(o) > 1 else np.nan
    wo2 = (tot - o["sum"].iloc[:2].sum()) / (n - o["count"].iloc[:2].sum()) if len(o) > 2 else np.nan
    return dict(n=int(n), days=int(len(g)), mean=float(tot / n), median=float(x[col].median()), day_t=tstat(g["mean"]),
                wo_best=float(wo1), best_share=float(o["sum"].iloc[0] / tot) if tot > 0 else None, wo_top2=float(wo2),
                green_days=float((g["mean"] > 0).mean()))


COLS = ["move30_atr", "move60_atr", "move30_r", "move60_r", "move30_atr_adj", "move60_atr_adj", "r_gross", "r", "cost"]

# ---- (1) how much of R is the move
def assoc(df, x, y, clip=None):
    rows = []
    for d, g in df.groupby("date"):
        g = g[[x, y]].dropna()
        if len(g) < 20:
            continue
        a, b = (g[x].clip(-clip, clip), g[y].clip(-clip, clip)) if clip else (g[x], g[y])
        rows.append((spearmanr(g[x], g[y]).correlation, pearsonr(a, b)[0] ** 2))
    R = pd.DataFrame(rows, columns=["sp", "r2"])
    p = df[[x, y]].dropna()
    a, b = (p[x].clip(-clip, clip), p[y].clip(-clip, clip)) if clip else (p[x], p[y])
    return dict(sessions=len(R), sp_mean=float(R.sp.mean()), sp_min=float(R.sp.min()), sp_max=float(R.sp.max()),
                sp_t=tstat(R.sp), r2_mean=float(R.r2.mean()), r2_median=float(R.r2.median()),
                pooled_sp=float(spearmanr(p[x], p[y]).correlation), pooled_r2=float(pearsonr(a, b)[0] ** 2))

A = {}
for name, df in [("all", D), ("oos", OOS)]:
    for x in ["move30_r", "move60_r", "move30_atr", "move60_atr"]:
        for y in ["r", "r_gross"]:
            A[f"{name}|{y}~{x}"] = assoc(df, x, y)
            A[f"{name}|{y}~{x}|clip3"] = assoc(df, x, y, clip=3)
OUT["assoc"] = A

def conv(df, key, q=10):
    x = df.dropna(subset=[key]).copy()
    x["dec"] = pd.qcut(x[key], q, labels=False) + 1
    rows = []
    for k, g in x.groupby("dec"):
        row = dict(**st(g, "r"), dec=int(k), lo=float(g[key].min()), hi=float(g[key].max()), move_mean=float(g[key].mean()),
                   move_med=float(g[key].median()), m60r_med=float(g.move60_r.median()), m60r_mean=float(g.move60_r.mean()),
                   r_gross=float(g.r_gross.mean()), r=float(g.r.mean()), r_med=float(g.r.median()), cost=float(g.cost.mean()),
                   win=float((g.r > 0).mean()), hold_med=float(g.hold_min.median()))
        for e in ["stop", "target", "flatten", "timestop", "other"]:
            row["pct_" + e] = float((g.er == e).mean())
        rows.append(row)
    return rows

OUT["conv_move60_r"] = conv(D, "move60_r")
OUT["conv_move60_atr"] = conv(D, "move60_atr")
OUT["conv_move60_r_oos"] = conv(OOS, "move60_r")

# where a good move fails: lots with move60_r > 0, and the top decile, by exit reason
def by_exit(g):
    rows = []
    for e, h in g.groupby("er"):
        rows.append(dict(er=e, n=len(h), share=len(h) / len(g), m60r_med=float(h.move60_r.median()), m60r_mean=float(h.move60_r.mean()),
                         r_gross=float(h.r_gross.mean()), r=float(h.r.mean()), cost=float(h.cost.mean()), hold_med=float(h.hold_min.median()),
                         exit_before_60=float((h.hold_min < 60).mean()), r_sum=float(h.r.sum()),
                         gap_sum=float((h.move60_r - h.r).sum()), gap_clip_sum=float((h.move60_r.clip(-3, 3) - h.r).sum())))
    return sorted(rows, key=lambda z: -z["n"])

X = D.dropna(subset=["move60_r"]).copy()
X["dec"] = pd.qcut(X.move60_r, 10, labels=False) + 1
OUT["exit_all"] = by_exit(X)
OUT["exit_pos_move"] = by_exit(X[X.move60_r > 0])
OUT["exit_neg_move"] = by_exit(X[X.move60_r <= 0])
OUT["exit_top_dec"] = by_exit(X[X.dec == 10])
OUT["exit_top3_dec"] = by_exit(X[X.dec >= 8])
OUT["exit_bot_dec"] = by_exit(X[X.dec == 1])
# stop anatomy: of stops, share whose 60-min move ended positive / beyond +1R / beyond target multiple
S = X[X.er == "stop"]
OUT["stops"] = dict(n=len(S), share_all=len(S) / len(X), move_pos=float((S.move60_r > 0).mean()), move_gt_half=float((S.move60_r > 0.5).mean()),
                    move_gt1=float((S.move60_r > 1).mean()), hold_med=float(S.hold_min.median()), stop_before60=float((S.hold_min < 60).mean()),
                    r_mean=float(S.r.mean()), r_gross=float(S.r_gross.mean()),
                    pos_move_stop_r_sum=float(S[S.move60_r > 0].r.sum()), pos_move_stop_n=int((S.move60_r > 0).sum()),
                    pos_move_stop_m60_med=float(S[S.move60_r > 0].move60_r.median()))
T = X[X.er == "target"]
OUT["targets"] = dict(n=len(T), r_mean=float(T.r.mean()), r_gross=float(T.r_gross.mean()), tgt_r_med=float(T.tgt_r.median()),
                      m60_med=float(T.move60_r.median()), m60_gt_rgross=float((T.move60_r > T.r_gross).mean()),
                      m60_lt0=float((T.move60_r < 0).mean()), hold_med=float(T.hold_min.median()),
                      capped_excess_med=float((T.move60_r - T.r_gross)[T.move60_r > T.r_gross].median()),
                      kept_vs_move_med=float((T.r_gross - T.move60_r).median()))
F = X[X.er == "flatten"]
OUT["flatten"] = dict(n=len(F), r=float(F.r.mean()), r_gross=float(F.r_gross.mean()), m60_med=float(F.move60_r.median()), hold_med=float(F.hold_min.median()),
                      m60_pos=float((F.move60_r > 0).mean()), r_pos=float((F.r > 0).mean()))
# positive-move lots: what R they booked
P = X[X.move60_r > 0]
OUT["pos_move"] = dict(n=len(P), share=len(P) / len(X), r=float(P.r.mean()), r_gross=float(P.r_gross.mean()), m60_med=float(P.move60_r.median()),
                       lose=float((P.r <= 0).mean()), stopped=float((P.er == "stop").mean()))
N = X[X.move60_r <= 0]
OUT["neg_move"] = dict(n=len(N), r=float(N.r.mean()), r_gross=float(N.r_gross.mean()), m60_med=float(N.move60_r.median()),
                       win=float((N.r > 0).mean()), target=float((N.er == "target").mean()), stopped=float((N.er == "stop").mean()))
# wiggle both ways: stopped before the 60-min mark with a positive 60-min move vs target before 60 with a negative one
def cell(g):
    return dict(n=len(g), share=len(g) / len(X), r_sum=float(g.r.sum()), r=float(g.r.mean()), m60r_med=float(g.move60_r.median()),
                m60r_clip_sum=float(g.move60_r.clip(-3, 3).sum()))
OUT["wiggle"] = dict(stop_pre60_move_pos=cell(X[(X.er == "stop") & (X.hold_min < 60) & (X.move60_r > 0)]),
                     stop_post60_move_pos=cell(X[(X.er == "stop") & (X.hold_min >= 60) & (X.move60_r > 0)]),
                     tgt_pre60_move_neg=cell(X[(X.er == "target") & (X.hold_min < 60) & (X.move60_r <= 0)]),
                     tgt_post60_move_neg=cell(X[(X.er == "target") & (X.hold_min >= 60) & (X.move60_r <= 0)]),
                     tgt_pre60_move_above=cell(X[(X.er == "target") & (X.hold_min < 60) & (X.move60_r > X.r_gross)]),
                     stop_pre60_move_below=cell(X[(X.er == "stop") & (X.hold_min < 60) & (X.move60_r < X.r_gross)]),
                     exit_pre60=cell(X[X.hold_min < 60]), exit_post60=cell(X[X.hold_min >= 60]))
OUT["sign"] = dict(move60_pos=float((X.move60_r > 0).mean()), move30_pos=float((X.move30_r > 0).mean()), r_gross_pos=float((D.r_gross > 0).mean()),
                   r_pos=float((D.r > 0).mean()), agree_m60_r=float(((X.move60_r > 0) == (X.r > 0)).mean()))
# pooled gap decomposition (clipped +/-3 move so single tiny-stop lots do not drive it; unclipped also given)
OUT["decomp"] = {k: dict(m60r=float(g.move60_r.mean()), m60r_clip3=float(g.move60_r.clip(-3, 3).mean()), m60r_med=float(g.move60_r.median()),
                         r_gross=float(g.r_gross.mean()), r=float(g.r.mean()), cost=float(g.cost.mean()))
                 for k, g in [("all", X), ("oos", X[X.date >= "2026-11-04"])]}
# hold-time buckets
X["hb"] = pd.cut(X.hold_min, [-1, 5, 15, 30, 60, 120, 1000], labels=["<=5", "5-15", "15-30", "30-60", "60-120", ">120"])
OUT["hold"] = [dict(hb=str(k), n=len(g), m60r_med=float(g.move60_r.median()), m60r_clip=float(g.move60_r.clip(-3, 3).mean()), m60_atr=float(g.move60_atr.mean()),
                    r_gross=float(g.r_gross.mean()), r=float(g.r.mean()), stop=float((g.er == "stop").mean()), target=float((g.er == "target").mean()),
                    sp=float(spearmanr(g.move60_r, g.r).correlation)) for k, g in X.groupby("hb", observed=True)]

# ---- (2) + (4) unconditional size
def block(df):
    return {c: st(df, c) for c in COLS}

U = {"all": block(D), "oos": block(OOS), "long": block(D[D.side == 1]), "short": block(D[D.side == -1]),
     "oos_long": block(OOS[OOS.side == 1]), "oos_short": block(OOS[OOS.side == -1]),
     "pre_arena": block(D[D.date < "2026-12-02"]), "arena": block(D[D.date >= "2026-12-02"]),
     "no_split": block(D[D.split_fix == 0]), "no_trunc60": block(D[D.trunc_60 == 0]),
     "no_graveyard": block(D[~D.acct.str.contains("grave", case=False)]),
     "first_per_symdayside": block(D.sort_values("entry_time").drop_duplicates(["symbol", "date", "side"]))}
OUT["uncond"] = U
OUT["accts"] = D.acct.value_counts().to_dict()
OUT["m60r_clip3_all"] = st(D.assign(c=D.move60_r.clip(-3, 3)), "c")
OUT["m30r_clip3_all"] = st(D.assign(c=D.move30_r.clip(-3, 3)), "c")
OUT["spy"] = dict(side_spy60_bps=float((D.side * D.spy_ret60).mean() * 1e4), side_spy30_bps=float((D.side * D.spy_ret30).mean() * 1e4),
                  spy60_bps=float(D.spy_ret60.mean() * 1e4), long_share=float((D.side == 1).mean()))
D["move60_bps"] = D.side * (D.p60 / D.entry - 1) * 1e4
D["move30_bps"] = D.side * (D.p30 / D.entry - 1) * 1e4
D["cost_bps"] = D.cost * D.stop_dist / D.entry * 1e4
D["cost_atr"] = D.cost * D.stop_dist / D.atr_usd
OUT["bps"] = {c: st(D, c) for c in ["move30_bps", "move60_bps", "cost_bps", "cost_atr"]}
OUT["stop_atr_med"] = float((D.stop_dist / D.atr_usd).median())
fam = D.family.value_counts().head(10).index.tolist()
OUT["families"] = {f: dict(setups=int(D[D.family == f].strategy.nunique()), long_share=float((D[D.family == f].side == 1).mean()),
                           **{c: st(D[D.family == f], c) for c in COLS}) for f in sorted(fam)}

# ---- (3) oracle ceiling: within-session top decile by the TRUE label (train.py decile_gap, target r)
def oracle(df, col, q=0.9, y="r"):
    rows = []
    for d, g in df.dropna(subset=[col]).groupby("date"):
        if len(g) < 20:
            continue
        thr = g[col].quantile(q)
        top, rest = g[g[col] >= thr], g[g[col] < thr]
        rows.append((d, top[y].mean(), rest[y].mean(), top[y].sum(), len(top), (top.er == "stop").mean(), (top.er == "target").mean(), top[col].median()))
    G = pd.DataFrame(rows, columns=["date", "top", "rest", "top_sum", "top_n", "stop", "target", "lab_med"])
    G["gap"] = G.top - G.rest
    o = G.sort_values("top_sum", ascending=False)
    tot, n = G.top_sum.sum(), G.top_n.sum()
    return dict(sessions=len(G), top_n=int(n), top_avg=float(tot / n), top_day_t=tstat(G.top), gap=float(G.gap.mean()), gap_t=tstat(G.gap),
                gap_wo_best=float(G[G.date != o.date.iloc[0]].gap.mean()),
                top_wo_best=float((tot - o.top_sum.iloc[0]) / (n - o.top_n.iloc[0])), top_wo_top2=float((tot - o.top_sum.iloc[:2].sum()) / (n - o.top_n.iloc[:2].sum())),
                best_share=float(o.top_sum.iloc[0] / tot) if tot > 0 else None, rest_avg=float(G.rest.mean()), top_total=float(tot),
                top_stop=float(G["stop"].mean()), top_target=float(G["target"].mean()), label_med_in_top=float(G.lab_med.mean()),
                green=float((G.top > 0).mean()))

O = {}
for name, df in [("all", D), ("oos", OOS)]:
    for col in ["move60_atr", "move60_r", "move30_atr", "move30_r", "move60_atr_adj", "r", "r_gross"]:
        O[f"{name}|{col}"] = oracle(df, col)
    O[f"{name}|move60_atr|bottom"] = oracle(df.assign(neg=-df.move60_atr), "neg")
    O[f"{name}|move60_atr|top_half"] = oracle(df, "move60_atr", q=0.5)
    O[f"{name}|move60_atr|gross"] = oracle(df, "move60_atr", y="r_gross")
OUT["oracle"] = O
# partial oracle: noisy forecast with a given rank correlation to move60_atr (gaussian copula, 20 seeds), OOS, top-decile avg r
def noisy(df, rho, seeds=20):
    res, sps = [], []
    x = df.dropna(subset=["move60_atr"])
    z = x.groupby("date").move60_atr.rank(pct=True).clip(1e-4, 1 - 1e-4)
    from scipy.stats import norm
    zn = norm.ppf(z)
    for s in range(seeds):
        e = np.random.default_rng(s).standard_normal(len(x))
        sc = rho * zn + np.sqrt(1 - rho ** 2) * e
        y = x.assign(sc=sc)
        o = oracle(y, "sc")
        res.append((o["top_avg"], o["gap"]))
        sps.append(np.mean([spearmanr(g.sc, g.move60_atr).correlation for _, g in y.groupby("date") if len(g) >= 20]))
    r = np.array(res)
    return dict(rho=rho, sp_move=float(np.mean(sps)), top_avg=float(r[:, 0].mean()), top_lo=float(r[:, 0].min()), top_hi=float(r[:, 0].max()), gap=float(r[:, 1].mean()))
OUT["noisy_oracle_oos"] = [noisy(OOS, r) for r in [0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]]
json.dump(OUT, open(sys.argv[2], "w"), indent=1, default=float)
print("ok")
