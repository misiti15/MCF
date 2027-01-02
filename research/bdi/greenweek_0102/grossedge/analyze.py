"""GW4 step 2: per-setup gross vs cost, classes, buckets, SIMULATED green-day effect (PREREG.md + AMENDMENTS.md A1).
Usage: python analyze.py REPO_ROOT LIVE.parquet OUTDIR. Source: Live (run 1), A-H accounts, LR8. Educational only."""
import sys, json
import numpy as np, pandas as pd
ROOT, SRC, OUT = sys.argv[1:4]
sys.path.insert(0, ROOT)
from mcf.analytics.robust import day_t, wo_top_days
t = pd.read_parquet(SRC)
ctx_gen = t[t.account == "gen"]
t = t[t.account != "gen"].copy()
t["cost"] = t.gross - t.net
t["hold"] = (pd.to_datetime(t.exit_time, utc=True, format="mixed") - pd.to_datetime(t.entry_time, utc=True, format="mixed")).dt.total_seconds() / 60
t["stopbps"] = (t.entry - t.stop).abs() / t.entry * 1e4
H1 = t.date <= "2026-12-15"

def stats(x, col="net"):
    d = x.groupby("date")[col].agg(["count", "sum"])
    days = {k: [int(v["count"]), float(v["sum"])] for k, v in d.iterrows()}
    tot, n = d["sum"].sum(), d["count"].sum()
    best = d["sum"].idxmax()
    wob = (tot - d.loc[best, "sum"]) / (n - d.loc[best, "count"]) if n > d.loc[best, "count"] else np.nan
    share = d.loc[best, "sum"] / tot if tot > 0 else np.nan
    return dict(avg=tot / n, wob=wob, share=share, t=day_t((d["sum"] / d["count"]).tolist()), wo2=wo_top_days(days, 2))

rows = []
last10 = sorted(t.date.unique())[-10:]
for s, x in t.groupby("strategy"):
    if len(x) < 30: continue
    n, g = stats(x, "net"), stats(x, "gross")
    rows.append(dict(setup=s, accounts="/".join(sorted(x.account.unique())), lots=len(x), days=x.date.nunique(),
                     gross_avg=g["avg"], gross_wob=g["wob"], gross_t=g["t"], cost_lot=x.cost.mean(), net_avg=n["avg"],
                     net_wob=n["wob"], best_share=n["share"], day_t=n["t"], net_wo2=n["wo2"], net_total=x.net.sum(),
                     gross_total=x.gross.sum(), cost_total=x.cost.sum(), pct_cost_gt10=(x.cost > 0.10).mean(),
                     last10_R=x[x.date.isin(last10)].net.sum(),
                     h1_lots=int(H1[x.index].sum()), h1_gross=x[H1[x.index]].gross.mean() if H1[x.index].any() else np.nan))
P = pd.DataFrame(rows)
P["cls"] = np.where(P.net_avg > 0, "C3_NETPOS", np.where(P.gross_avg > 0, "C1_COSTFLIP", "C2_GROSSNEG"))
P["robust_gross"] = P.gross_wob > 0
P["footrace_exit"] = (P.days >= 15) & (P.lots >= 30) & (P.net_avg <= 0) & (P.net_wob <= 0) & (P.day_t <= -1.5)
P["retire_r3"] = (P.days >= 20) & (P.lots >= 150) & (P.net_wob <= -0.10) & (P.last10_R <= 0)
P = P.sort_values(["cls", "net_total"])
P.round(4).to_csv(OUT + "/per_setup.csv", index=False)
res = {"eligible_setups": len(P), "eligible_lots": int(P.lots.sum()), "all_lots": len(t),
       "pooled": dict(gross=t.gross.sum(), cost=t.cost.sum(), net=t.net.sum()),
       "gen_context": dict(lots=len(ctx_gen), gross=ctx_gen.gross.sum(), net=ctx_gen.net.sum()),
       "classes": P.groupby("cls").agg(n=("setup", "size"), lots=("lots", "sum"), gross=("gross_total", "sum"),
                                       cost=("cost_total", "sum"), net=("net_total", "sum")).round(1).to_dict("index")}

# buckets
B = {"price": ("entry", [0, 10, 20, 50, 100, 1e9]), "spread_bps": ("spread_bps", [0, 5, 10, 20, 1e9]),
     "stop_bps": ("stopbps", [0, 50, 100, 200, 1e9]), "hold_min": ("hold", [-1, 15, 60, 1e9]),
     "stop_cost_r": ("stop_cost_r", [-1, 0.05, 0.10, 0.15, 1e9])}
c1 = set(P[P.cls == "C1_COSTFLIP"].setup)
bk = []
for name, (col, edges) in B.items():
    t["b"] = pd.cut(t[col], edges, right=False)
    for scope, x in (("all_AH", t), ("C1", t[t.strategy.isin(c1)])):
        for b, y in x.groupby("b", observed=True):
            r = dict(dim=name, bucket=str(b), scope=scope, lots=len(y), gross=y.gross.mean(), cost=y.cost.mean(), net=y.net.mean(),
                     net_total=y.net.sum())
            for hn, hm in (("H1", y.date <= "2026-12-15"), ("H2", y.date > "2026-12-15")):
                z = y[hm]; r[f"{hn}_lots"] = len(z); r[f"{hn}_gross"] = z.gross.mean() if len(z) else np.nan; r[f"{hn}_net"] = z.net.mean() if len(z) else np.nan
            r["eats_edge"] = bool(r["gross"] > 0 and r["net"] < 0)
            r["fix_candidate"] = bool(scope == "C1" and name != "hold_min" and all(
                r[f"{h}_lots"] >= 20 and r[f"{h}_gross"] >= 0 and r[f"{h}_net"] < 0 for h in ("H1", "H2")))
            bk.append(r)
BK = pd.DataFrame(bk); BK.round(4).to_csv(OUT + "/buckets.csv", index=False)
# per C1 setup: where its cost bites (cheapest vs dearest half by stop_cost_r)
pc = []
for s in c1:
    x = t[t.strategy == s]; m = x.stop_cost_r.median()
    for lab, y in (("low_pre_cost", x[x.stop_cost_r <= m]), ("high_pre_cost", x[x.stop_cost_r > m])):
        pc.append(dict(setup=s, half=lab, lots=len(y), pre_cost_med=y.stop_cost_r.median(), price_med=y.entry.median(),
                       stop_bps_med=y.stopbps.median(), gross=y.gross.mean(), cost=y.cost.mean(), net=y.net.mean()))
pd.DataFrame(pc).round(4).to_csv(OUT + "/c1_halves.csv", index=False)

# SIMULATED green days
def green(x, days):
    d = x.groupby("date").net.sum().reindex(days, fill_value=0.0)
    return d
alld = sorted(t.date.unique())
c2 = set(P[P.cls == "C2_GROSSNEG"].setup)
base = green(t, alld); wo = green(t[~t.strategy.isin(c2)], alld)
res["insample_hindsight"] = dict(removed_setups=len(c2), green_base=int((base > 0).sum()), green_wo=int((wo > 0).sum()),
                                 net_base=base.sum(), net_wo=wo.sum(), days=len(alld))
h1 = t[H1]; h2 = t[~H1]; d2 = sorted(h2.date.unique())
q = h1.groupby("strategy").agg(n=("gross", "size"), g=("gross", "mean"))
rm = set(q[(q.n >= 15) & (q.g <= 0)].index)
b2 = green(h2, d2); w2 = green(h2[~h2.strategy.isin(rm)], d2)
remd = h2[h2.strategy.isin(rm)].groupby("date").net.sum().reindex(d2, fill_value=0.0)
per = h2[h2.strategy.isin(rm)].groupby("strategy").net.agg(["size", "sum"]).reset_index()
res["walkforward"] = dict(removed_setups=len(rm), h2_days=len(d2), h2_removed_lots=int(h2.strategy.isin(rm).sum()),
                          green_base=int((b2 > 0).sum()), green_wo=int((w2 > 0).sum()), net_base=b2.sum(), net_wo=w2.sum(),
                          removed_net=remd.sum(), removed_day_t=day_t(remd.tolist()),
                          removed_wo_best_saved=(remd.sum() - remd.min()),
                          per_setup_removal_helps=int((per["sum"] < 0).sum()), per_setup_removal_hurts=int((per["sum"] > 0).sum()),
                          helps_R=-per[per["sum"] < 0]["sum"].sum(), hurts_R=per[per["sum"] > 0]["sum"].sum(),
                          flipped_days=[d for d in d2 if (b2[d] > 0) != (w2[d] > 0)],
                          daily=[[d, round(b2[d], 1), round(w2[d], 1)] for d in d2])
# same walk-forward with C1 (gross>0, net<=0 in H1) for context
rm1 = set(h1.groupby("strategy").agg(n=("net", "size"), g=("gross", "mean"), nn=("net", "mean")).query("n>=15 and g>0 and nn<=0").index)
x1 = h2[h2.strategy.isin(rm1)]
res["walkforward_C1_context"] = dict(setups=len(rm1), h2_lots=len(x1), h2_gross=x1.gross.mean(), h2_net=x1.net.mean(), h2_net_total=x1.net.sum())
# walk-forward persistence of gross sign
h2q = h2.groupby("strategy").agg(n2=("gross", "size"), g2=("gross", "mean"))
j = q[q.n >= 15].join(h2q[h2q.n2 >= 15], how="inner")
res["gross_sign_persistence"] = dict(setups=len(j), rank_corr=float(j.g.rank().corr(j.g2.rank())),
                                     neg_then_neg=float((j[j.g <= 0].g2 <= 0).mean()), pos_then_pos=float((j[j.g > 0].g2 > 0).mean()))
json.dump(res, open(OUT + "/results.json", "w"), indent=1, default=lambda v: round(float(v), 4) if isinstance(v, (float, np.floating)) else str(v))
print(json.dumps(res, indent=1, default=lambda v: round(float(v), 3) if isinstance(v, (float, np.floating)) else str(v)))
