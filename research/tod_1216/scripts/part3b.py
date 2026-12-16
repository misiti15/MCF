import sys, json, numpy as np, pandas as pd
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code")
from mcf.analytics.robust import day_t
x = pd.read_pickle(f"{W}/p3_trades.pkl"); x = x[x.bar_dev <= 0.02].copy()  # 100 lots on split-adjusted bars dropped
y = x[x.base.notna()].copy()
print("covered", len(y), "live avg", round(y.r.mean(),4), "engine base", round(y.base.mean(),4), "corr", round(np.corrcoef(y.r, y.base)[0,1],3))
for v in ("ride","notarget","targetonly"): print(v, "delta/trade", round((y[v]-y.base).mean(),4), "total", round((y[v]-y.base).sum(),1), "day_t", round(day_t((y[v]-y.base).groupby(y.date).mean()),2))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 20)
rows = []
for s, g in y.groupby("strategy"):
    side = "short" if g.side.mean() < 0 else "long"
    has_t = g.target.notna().mean()
    rec = dict(setup=s, side=side, n=len(g), days=g.date.nunique(), target_share=round(has_t, 2),
               live_avg=g.r.mean(), engine_base_avg=g.base.mean())
    for v in ("ride", "notarget", "targetonly"):
        dl = (g[v] - g.base)
        dd = dl.groupby(g.date).agg(["sum", "mean", "size"])
        tot = dl.sum(); bd = dd["sum"].idxmax()
        rec[v + "_delta_avg"] = dl.mean(); rec[v + "_delta_total"] = tot
        rec[v + "_day_t"] = day_t(dd["mean"]) if len(dd) > 2 else 0.0
        rec[v + "_delta_wo_best_day"] = (tot - dd.loc[bd, "sum"]) / (len(g) - dd.loc[bd, "size"]) if len(g) > dd.loc[bd, "size"] else np.nan
        rec[v + "_best_day_share"] = dd["sum"].max() / tot if tot > 0 else np.nan
        # fit / check halves
        f, c = g.date <= "2026-11-20", g.date >= "2026-11-21"
        rec[v + "_fit_avg"] = dl[f].mean() if f.any() else np.nan
        rec[v + "_check_avg"] = dl[c].mean() if c.any() else np.nan
        rec[v + "_check_n"] = int(c.sum())
    rows.append(rec)
P = pd.DataFrame(rows); P.round(4).to_csv(f"{W}/p3_setup.csv", index=False)
bar = (P.days >= 15) & (P.n >= 30)
for v in ("ride", "notarget", "targetonly"):
    edge = bar & (P[v + "_day_t"] >= 1.5) & (P[v + "_delta_wo_best_day"] > 0)
    worse = bar & (P[v + "_day_t"] <= -1.5)
    print(v, "setups", len(P), "bar", bar.sum(), "improve", (P[v + "_delta_total"] > 0).sum(), "worsen", (P[v + "_delta_total"] < 0).sum(),
          "edge(t>=1.5,wo>0,bar)", edge.sum(), "clearly worse", worse.sum(), "sum gains", P.loc[P[v+'_delta_total']>0, v+'_delta_total'].sum().round(1),
          "sum losses", P.loc[P[v+'_delta_total']<0, v+'_delta_total'].sum().round(1))
    # fit-picked -> check
    pick = P[(P[v + "_fit_avg"] > 0) & (P.n >= 30)]
    fitpos = P[(P[v + "_fit_avg"] > 0.05)]
    chk = fitpos[fitpos[v + "_check_n"] >= 10]
    print("   fit avg>+0.05 picked", len(fitpos), "with check>=10 trades", len(chk), "check improve", (chk[v + "_check_avg"] > 0).sum(),
          "worse", (chk[v + "_check_avg"] < 0).sum(), "check delta R", (chk[v + "_check_avg"] * chk[v + "_check_n"]).sum().round(1))
    print(P[edge].sort_values(v + "_day_t", ascending=False)[["setup", "n", "days", "target_share", v + "_delta_avg", v + "_delta_total", v + "_day_t", v + "_delta_wo_best_day", v + "_best_day_share", v + "_fit_avg", v + "_check_avg", v + "_check_n"]].round(3).to_string())
# early underwater per setup (all live days since 10-06) for the 19 candidate setups
pit = json.load(open(f"{W}/pit10.json"))["pit"]; cands = sorted({s for v in pit.values() for s in v})
z = x[x.strategy.isin(cands)].copy()
z["e11"] = z["m11:00"].fillna(0.0)   # lots entered after 11:00 count 0 at 11:00
z["e1230"] = z["m12:30"].fillna(0.0)
sd = z.groupby(["strategy", "date"]).agg(lots=("r", "size"), at11=("e11", "sum"), at1230=("e1230", "sum"), close=("r", "sum"),
                                         early_lots=("m11:00", "count")).reset_index()
q = []
for s, g in sd.groupby("strategy"):
    g = g.assign(early=np.minimum(g.at11, g.at1230)); uw = g[g.early <= -1.0]
    q.append(dict(setup=s, days=len(g), total_r=round(g.close.sum(), 1), underwater_early_days=len(uw),
                  uw_finish_green=int((uw.close > 0).sum()), uw_finish_red=int((uw.close <= 0).sum()),
                  uw_close_r=round(uw.close.sum(), 1), uw_r_at_early_low=round(uw.early.sum(), 1), days_with_lots_by_1100=int((g.early_lots > 0).sum()),
                  green_at_1100_days=int((g.at11 >= 0.5).sum()), green_1100_finish_red=int(((g.at11 >= 0.5) & (g.close <= 0)).sum())))
Q = pd.DataFrame(q).sort_values("underwater_early_days", ascending=False)
Q.to_csv(f"{W}/p0_setup_early.csv", index=False); print(Q.to_string())
sd.to_csv(f"{W}/p0_setup_days_all.csv", index=False)
