"""Part 0: the nightly top-10 candidates group, 5-minute MTM path per session (Live lots + Alpaca 1-minute marks)."""
import json
import numpy as np
import pandas as pd
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
c = pd.read_pickle(f"{W}/cand.pkl").reset_index(drop=True)
b = pd.read_pickle(f"{W}/bars0.pkl")
b["date"] = b["ts"].dt.strftime("%Y-%m-%d")
c["risk"] = (c["entry"] - c["stop"]).abs()
c["cost_r"] = c["r"] - c["gross_r"]
c["et"] = c["entry_time_et"]; c["xt"] = c["exit_time_et"]
# latch / halt flatten = a 'flatten' before 15:50; stop = 'stop'
c["early_flat"] = (c["exit_reason"] == "flatten") & ((c["xt"].dt.hour * 60 + c["xt"].dt.minute) < 950)

# betas vs SPY from 5-minute returns over 12-01..12-16 (all symbols, all sessions available)
b5 = b.copy(); b5["bk"] = b5["ts"].dt.floor("5min")
p5 = b5.groupby(["symbol", "bk"])["close"].last().unstack(0)
r5 = np.log(p5).groupby(p5.index.date).diff()
spy = r5["SPY"]
beta = {}
for s in r5.columns:
    x = pd.concat([r5[s], spy], axis=1).dropna()
    beta[s] = float(np.clip(np.cov(x.iloc[:, 0], x.iloc[:, 1])[0, 1] / x.iloc[:, 1].var(), -4, 4)) if len(x) > 30 else 1.0
c["beta"] = c["symbol"].map(beta).fillna(1.0)

def px_at(bd, sym, when):
    """last close of a bar that started before `when` (the price known at `when`)"""
    g = bd.get(sym)
    if g is None:
        return np.nan
    i = g.index.searchsorted(when) - 1
    if i < 0:
        return float(g["open"].iloc[0])
    return float(g["close"].iloc[i])

rows, paths, parts_rows, setup_rows = [], [], [], []
for d, cd in c.groupby("date"):
    bd = {s: g.set_index("ts").sort_index() for s, g in b[b["date"] == d].groupby("symbol")}
    grid = pd.date_range(f"{d} 09:30", f"{d} 16:00", freq="5min")
    mtm = np.zeros((len(cd), len(grid))); clo = np.zeros_like(mtm); mkt = np.zeros_like(mtm)
    spyp = np.array([px_at(bd, "SPY", g) for g in grid])
    for i, (_, t) in enumerate(cd.iterrows()):
        sp_e = px_at(bd, "SPY", t.et)
        for k, g in enumerate(grid):
            if t.xt <= g:
                mtm[i, k] = t.r; clo[i, k] = t.r
                sp_end = px_at(bd, "SPY", t.xt)
            elif t.et <= g:
                p = px_at(bd, t.symbol, g)
                mtm[i, k] = t.side * (p - t.entry) / t.risk + t.cost_r
                sp_end = spyp[k]
            else:
                continue
            # cumulative market part since entry: side * beta * SPY return * entry / risk
            mkt[i, k] = t.side * t.beta * (sp_end / sp_e - 1) * t.entry / t.risk
    tot = mtm.sum(0); cl = clo.sum(0)
    hm = np.array([g.hour * 60 + g.minute for g in grid])
    early = hm <= 13 * 60
    kt = int(np.argmin(np.where(early, tot, np.inf)))          # early trough (09:30-13:00)
    ka = int(np.argmin(tot)); kp = int(np.argmax(tot)); kc = int(np.argmin(cl))
    # decomposition open -> early trough
    inn = (cd["et"] <= grid[kt]).to_numpy()
    cst = np.where(inn, cd["cost_r"].to_numpy(), 0.0)
    res = mtm[:, kt] - mkt[:, kt] - cst
    cd = cd.assign(res=res, mk=mkt[:, kt], at=mtm[:, kt], cst=cst)
    hm_e = cd["et"].dt.hour * 60 + cd["et"].dt.minute
    stopx = (cd["xt"] <= grid[kt]) & ((cd["exit_reason"] == "stop") | cd["early_flat"])
    # densest 15-minute entry window among lots entered by the trough (>= 8 lots = a cluster)
    ein = cd.loc[cd["et"] <= grid[kt], "et"].sort_values()
    best_n, w0 = 0, None
    for e in ein:
        n = int(((ein >= e) & (ein < e + pd.Timedelta(minutes=15))).sum())
        if n > best_n:
            best_n, w0 = n, e
    inclus = (cd["et"] >= w0) & (cd["et"] < w0 + pd.Timedelta(minutes=15)) if (w0 is not None and best_n >= 8) else pd.Series(False, index=cd.index)
    clus = ~stopx & inclus
    shorts = ~stopx & ~clus & (cd["side"] < 0)
    rest = ~stopx & ~clus & ~shorts
    netb = float((cd.loc[(cd["et"] <= grid[kt]), "side"] * cd.loc[(cd["et"] <= grid[kt]), "beta"]).sum())
    parts = {"date": d, "trough_time": grid[kt].strftime("%H:%M"), "trough_r": round(tot[kt], 2),
             "market": round(cd["mk"].sum(), 2), "costs": round(cd["cst"].sum(), 2), "stop_exits_at_low": round(cd.loc[stopx, "res"].sum(), 2),
             "clustered_entries": round(cd.loc[clus, "res"].sum(), 2),
             "cluster_window": (w0.strftime("%H:%M") if (w0 is not None and best_n >= 8) else ""), "cluster_lots": int(best_n if best_n >= 8 else 0),
             "memo_cluster_total_at_trough": round(cd.loc[inclus, "at"].sum(), 2),
             "memo_market_shorts": round(cd.loc[cd["side"] < 0, "mk"].sum(), 2), "memo_market_longs": round(cd.loc[cd["side"] > 0, "mk"].sum(), 2),
             "shorts_stock_specific": round(cd.loc[shorts, "res"].sum(), 2),
             "longs_stock_specific": round(cd.loc[rest, "res"].sum(), 2),
             "spy_pct_open_to_trough": round(100 * (spyp[kt] / spyp[0] - 1), 2),
             "spy_pct_0950_to_trough": round(100 * (spyp[kt] / spyp[4] - 1), 2) if kt >= 4 else None,
             "net_beta_lots": round(netb, 1),
             "short_lots_by_trough": int(((cd["side"] < 0) & (cd["et"] <= grid[kt])).sum()),
             "long_lots_by_trough": int(((cd["side"] > 0) & (cd["et"] <= grid[kt])).sum())}
    parts_rows.append(parts)
    rows.append({"date": d, "lots": len(cd), "setups": cd["strategy"].nunique(), "short_share": round((cd.side < 0).mean(), 2),
                 "peak_r": round(tot[kp], 2), "peak_time": grid[kp].strftime("%H:%M"),
                 "early_trough_r": round(tot[kt], 2), "early_trough_time": grid[kt].strftime("%H:%M"),
                 "day_trough_r": round(tot[ka], 2), "day_trough_time": grid[ka].strftime("%H:%M"),
                 "close_r": round(tot[-1], 2), "closed_only_trough_r": round(cl[kc], 2), "closed_only_trough_time": grid[kc].strftime("%H:%M"),
                 "mtm_at_closed_trough": round(tot[kc], 2),
                 "r_1100": round(tot[np.where(hm == 660)[0][0]], 2), "r_1230": round(tot[np.where(hm == 750)[0][0]], 2),
                 "spy_day_pct": round(100 * (spyp[-1] / spyp[0] - 1), 2)})
    for k, g in enumerate(grid):
        paths.append({"date": d, "time": g.strftime("%H:%M"), "mtm_r": round(tot[k], 3), "closed_r": round(cl[k], 3),
                      "market_r": round(mkt[:, k].sum(), 3), "spy": spyp[k]})
    # per setup-day path
    for s, idx in cd.groupby("strategy").groups.items():
        ii = [cd.index.get_loc(j) for j in idx]
        ps = mtm[ii].sum(0)
        k11 = np.where(hm == 660)[0][0]; k1230 = np.where(hm == 750)[0][0]
        setup_rows.append({"date": d, "setup": s, "lots": len(ii), "side": "short" if cd.loc[idx, "side"].mean() < 0 else "long",
                           "min_before_1230": round(ps[:k1230 + 1].min(), 2), "r_1100": round(ps[k11], 2),
                           "r_1230": round(ps[k1230], 2), "close_r": round(ps[-1], 2)})
pd.DataFrame(rows).to_csv(f"{W}/p0_days.csv", index=False)
pd.DataFrame(parts_rows).to_csv(f"{W}/p0_parts.csv", index=False)
pd.DataFrame(paths).to_csv(f"{W}/p0_paths.csv", index=False)
pd.DataFrame(setup_rows).to_csv(f"{W}/p0_setupdays.csv", index=False)
json.dump(beta, open(f"{W}/beta0.json", "w"))
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
print(pd.DataFrame(rows)); print(pd.DataFrame(parts_rows))
