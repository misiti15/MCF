"""GW17 Part B scoring (PREREG B1-B3): gated vs ungated 2-year backtest per setup and pooled.
Usage: python score_b.py SCRATCH OUTDIR. Educational only - not financial advice."""
import glob, json, sys
from math import erf, sqrt
import numpy as np, pandas as pd
sys.path.insert(0, ".")
from mcf.analytics.robust import day_t, wo_top_days
from mcf.research.gates import GEOMK
D, O = sys.argv[1], sys.argv[2]
x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{D}/bt_trades_*.parquet"))], ignore_index=True)
x = x[np.isfinite(x.r)].reset_index(drop=True)
S = json.load(open(f"{D}/setups.json")); M = json.load(open(f"{O}/spread_model.json"))
dn = x.geom.map(lambda g: {"hold": 1.0, "holdtr": 1.0}.get(g, GEOMK.get(g, (1, 1))[1])).astype(float)
stop = dn * 0.25 * x.atr_d
lim = x.setup.map(lambda k: float(S[k].get("max_stop_cost_r") or 0.15))
x["cf_r"] = (2 * (0.01 + x.close * 1e-4) + 0.02) / stop
x["w_cf"] = (x.cf_r <= lim).astype(float)
beta, sig, BK = np.array(M["beta"]), M["sigma"], M["tod_buckets"]
b = np.digitize(x.tod.astype(float), BK[1:-1])
X = np.column_stack([np.ones(len(x)), np.log(x.close), np.log(x.adv20.clip(lower=1))] + [(b == i).astype(float) for i in range(1, len(BK) - 1)])
z = (np.log(np.minimum(30.0, 0.25 * stop / x.close * 1e4)) - X @ beta) / sig
x["w_sp"] = 0.5 * (1 + np.vectorize(erf)(z / sqrt(2)))
bo = pd.read_parquet(f"{D}/borrow.parquet"); days = set(bo.date)
flag = bo.set_index(["symbol", "date"]).ok.astype(float)
share = bo.groupby("symbol").ok.mean()
k = pd.MultiIndex.from_arrays([x.symbol, x.date])
exact = pd.Series(flag.reindex(k).values, index=x.index)
inrec = x.date.isin(days)
x["w_etb"] = np.where(x.side == "short", np.where(inrec, exact.fillna(0.0), x.symbol.map(share).fillna(0.0)), 1.0)
x["w_all"] = x.w_cf * x.w_sp * x.w_etb
x["w_u"] = 1.0
V = {"UNGATED": "w_u", "CF": "w_cf", "SPREAD": "w_sp", "ETB": "w_etb", "ALL": "w_all"}
def st(g, wc):
    w = g[wc].to_numpy(); r = g.r.to_numpy()
    if w.sum() < 1: return None
    gg = pd.DataFrame({"date": g.date.values, "w": w, "wr": w * r}).groupby("date").sum()
    gg = gg[gg.w > 0]
    tot, n = gg.wr.sum(), gg.w.sum(); bd = gg.wr.idxmax()
    return dict(n_eff=round(n, 1), days=int(len(gg)), avg=round(tot / n, 4), wo_best=round((tot - gg.loc[bd, "wr"]) / max(1e-9, n - gg.loc[bd, "w"]), 4),
                best_share=round(gg.loc[bd, "wr"] / tot, 3) if tot > 0 else None, day_t=round(day_t((gg.wr / gg.w).tolist()), 2),
                wo_top2=(lambda v: None if v is None else round(float(v), 4))(wo_top_days({d: [float(a), float(c)] for d, a, c in zip(gg.index, gg.w, gg.wr)}, 2)))
rows = []
for s, g in x.groupby("setup"):
    row = {"setup": s, "side": g.side.iloc[0], "geom": g.geom.iloc[0], "n": len(g), "pass_cf": round(g.w_cf.mean(), 3),
           "pass_sp": round(g.w_sp.mean(), 3), "pass_etb": round(g.w_etb.mean(), 3), "pass_all": round(g.w_all.mean(), 3)}
    for v, wc in V.items():
        q = st(g, wc)
        for kk, vv in (q or {}).items():
            row[f"{v}_{kk}"] = vv
    for h, hg in (("H1", g[g.date < "2025-10-01"]), ("H2", g[g.date >= "2025-10-01"])):
        for v in ("UNGATED", "ALL"):
            q = st(hg, V[v]) if len(hg) else None
            row[f"{h}_{v}_avg"] = q["avg"] if q else None
    rows.append(row)
T = pd.DataFrame(rows)
T = T[T.n >= 30].copy()                              # a setup needs >= 30 ungated backtest trades to be scored
T["lift"] = T.ALL_avg - T.UNGATED_avg
for v in ("CF", "SPREAD", "ETB"):
    T[f"lift_{v}"] = T[f"{v}_avg"] - T.UNGATED_avg
T["lift_H1"] = T.H1_ALL_avg - T.H1_UNGATED_avg; T["lift_H2"] = T.H2_ALL_avg - T.H2_UNGATED_avg
def verdict(p):
    pos = (T[f"{p}_avg"] > 0) & (T[f"{p}_wo_best"] > 0) & (T[f"{p}_day_t"] >= 1.5)
    bad = (T[f"{p}_avg"] <= -0.05) & (T[f"{p}_day_t"] <= -2.0)
    return pos, bad
pu, bu = verdict("UNGATED"); pa, ba = verdict("ALL")
T["verdict_U"] = np.select([pu, bu], ["POSITIVE", "REALLY-BAD"], "neither"); T["verdict_ALL"] = np.select([pa, ba], ["POSITIVE", "REALLY-BAD"], "neither")
# B3: Live ARENA avg R (LR8) for setups with >= 30 lots
l = pd.read_parquet(f"{D}/lots.parquet"); l = l[np.isfinite(l.r)]
la = l.groupby("strategy").r.agg(["size", "mean"]); la = la[la["size"] >= 30]
T["live_n"] = T.setup.map(la["size"]); T["live_avg"] = T.setup.map(la["mean"]).round(4)
J = T.dropna(subset=["live_avg"])
res = {"setups_scored": int(len(T)), "trades": int(T.n.sum()),
       "B1": {"mean_lift": round(T.lift.mean(), 4), "median_lift": round(T.lift.median(), 4), "share_improve": round((T.lift > 0).mean(), 3),
              "n_improve": int((T.lift > 0).sum()), "n_worse": int((T.lift < 0).sum()),
              "improve_mean": round(T.loc[T.lift > 0, "lift"].mean(), 4), "worse_mean": round(T.loc[T.lift < 0, "lift"].mean(), 4),
              "mean_lift_H1": round(T.lift_H1.mean(), 4), "mean_lift_H2": round(T.lift_H2.mean(), 4),
              "per_gate_mean_lift": {v: round(T[f"lift_{v}"].mean(), 4) for v in ("CF", "SPREAD", "ETB")},
              "per_gate_share_improve": {v: round((T[f"lift_{v}"] > 0).mean(), 3) for v in ("CF", "SPREAD", "ETB")},
              "mean_pass": {c: round(T[c].mean(), 3) for c in ("pass_cf", "pass_sp", "pass_etb", "pass_all")}},
       "B2": {"U->ALL": pd.crosstab(T.verdict_U, T.verdict_ALL).to_dict(), "flips": int((T.verdict_U != T.verdict_ALL).sum())},
       "B3": {"rank_corr_U_vs_ALL": round(T.UNGATED_avg.rank().corr(T.ALL_avg.rank()), 3), "live_setups": int(len(J)),
              "rank_corr_live_U": round(J.live_avg.rank().corr(J.UNGATED_avg.rank()), 3) if len(J) > 4 else None,
              "rank_corr_live_ALL": round(J.live_avg.rank().corr(J.ALL_avg.rank()), 3) if len(J) > 4 else None,
              "mean_abs_gap_live_U": round((J.live_avg - J.UNGATED_avg).abs().mean(), 4) if len(J) else None,
              "mean_abs_gap_live_ALL": round((J.live_avg - J.ALL_avg).abs().mean(), 4) if len(J) else None,
              "mean_live_minus_U": round((J.live_avg - J.UNGATED_avg).mean(), 4) if len(J) else None,
              "mean_live_minus_ALL": round((J.live_avg - J.ALL_avg).mean(), 4) if len(J) else None}}
b1 = res["B1"]; res["B1"]["pass"] = bool(b1["mean_lift"] >= 0.02 and b1["share_improve"] >= 0.6 and b1["mean_lift_H1"] > 0 and b1["mean_lift_H2"] > 0)
# pooled (all trades, each trade once) gated vs ungated
res["pooled_trades"] = {v: st(x, wc) for v, wc in V.items()}
T.sort_values("lift", ascending=False).to_csv(f"{O}/b_per_setup.csv", index=False)
json.dump(res, open(f"{O}/part_b.json", "w"), indent=1, default=float); print(json.dumps(res, indent=1, default=float))
