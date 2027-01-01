"""KH-16 skeptic (statistics) 05 - extras: C1 against its own base rates (paired per session), the trade-form rows
re-derived (bar study, KH-04 bar-return event study with costs, LR8 via the panel's ts_R_lr8 column), and who the
high short-exempt names outside the proxy are.  Educational only - not financial advice.  HOLDOUT Live session bars
(52 sessions with a dated borrow flag).  Post hoc, descriptive, counted."""
import os, math, json
import numpy as np, pandas as pd
P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_stats")
ses = pd.read_csv(P+"sessions.csv"); ho = ses[(ses.block == "holdout") & ses.scored]
cols = ["session","symbol","tier","in_uliq","ref_ok","dn950_rank","rdn950_rk","dn950_left_atr","r_e","borrow_ok","borrow_known","common","borrow_snap_date",
        "shortable950","ts_valid","ts_R_lr8","ts_R_quote","ts_gross_R","ts_stopped","kind"]
nm = pd.read_parquet(P+"holdout_outcomes_names.parquet", columns=cols)
nm = nm[nm.session.isin(ho.session) & nm.in_uliq & (nm.tier == "live") & nm.borrow_snap_date.notna() & (nm.borrow_snap_date.astype(str).str.len() > 0)].copy()
nm["restr"] = nm.r_e.fillna(False).astype(bool); nm["bok"] = nm.borrow_ok.fillna(False).astype(bool) & nm.borrow_known.fillna(False).astype(bool)
nm["top50"] = (nm.rdn950_rk >= 0) & (nm.rdn950_rk < 50)
R = nm[nm.ref_ok].copy(); R["nt"] = R.restr | ~R.bok
den = R[R.top50 & R.dn950_rank.between(1, 25) & (R.dn950_left_atr >= 0.25)]
def t(x): x = np.asarray(x, float); return x.mean()/(x.std(ddof=1)/math.sqrt(len(x)))
rows = []
c1 = 100*den.groupby("session").nt.mean()
for lab, base in (("all U-liq names", R), ("top-50 list, all names", R[R.top50]), ("top-50 list, names that are not flagged movers", R[R.top50 & ~R.index.isin(den.index)]),
                  ("common U-liq names", R[R.common.fillna(False).astype(bool)])):
    b = 100*base.groupby("session").nt.mean(); d = (c1-b).dropna()
    rows.append({"row": f"C1 minus same-session base rate: {lab}", "sessions": len(d), "c1": c1.mean(), "base": b.reindex(d.index).mean(), "diff": d.mean(), "day_t": t(d),
                 "median_diff": d.median(), "share_sessions_pos": (d > 0).mean()})
c1c = 100*den[den.common.fillna(False).astype(bool)].groupby("session").nt.mean()
b = 100*R[R.common.fillna(False).astype(bool) & R.top50].groupby("session").nt.mean(); d = (c1c-b).dropna()
rows.append({"row": "C1 common only minus base rate: common names of the top-50 list", "sessions": len(d), "c1": c1c.mean(), "base": b.reindex(d.index).mean(), "diff": d.mean(), "day_t": t(d),
             "median_diff": d.median(), "share_sessions_pos": (d > 0).mean()})
pd.DataFrame(rows).to_csv(os.path.join(OUT, "05_c1_vs_base.csv"), index=False, float_format="%.4f")
# ---- trade rows (no verdict in the run; re-derived for the statistics line) ----
T1 = nm[nm.top50 & nm.shortable950.fillna(False).astype(bool) & nm.ts_valid.fillna(False).astype(bool)].copy()
T1["tk"] = T1.ref_ok & ~T1.restr & T1.bok & T1.common.fillna(False).astype(bool)
tr = []
def trade(name, g, col="ts_R_lr8"):
    s = g.groupby("session")[col].agg(["sum", "mean", "size"]); o = s["sum"].sort_values(ascending=False).index
    tot = s["sum"].sum()
    tr.append({"row": name, "cost": col, "n": len(g), "sessions": len(s), "avg_R": g[col].mean(), "mean_of_sessions": s["mean"].mean(),
               "wo_best_day": g[~g.session.isin(o[:1])][col].mean(), "wo_top2_days": g[~g.session.isin(o[:2])][col].mean(),
               "best_day_share": s["sum"].max()/tot if tot > 0 else np.nan, "day_t": t(s["mean"]), "total_R": tot, "stop_rate": g.ts_stopped.mean()})
for c in ("ts_R_lr8", "ts_R_quote"):
    trade("C-T1", T1, c); trade("C-T2 takeable", T1[T1.tk], c); trade("C-T3 dropped", T1[~T1.tk], c)
pd.DataFrame(tr).to_csv(os.path.join(OUT, "05_trade_rows.csv"), index=False, float_format="%.4f")
# ---- A15: who are the high-exempt names the proxy does not call restricted ----
sv = pd.read_parquet(P+"holdout_outcomes_a15_shortvol.parquet")
sv = sv[sv.good_session & sv.in_pack & sv.pc.notna() & (sv.short_volume >= 10000) & sv.in_uliq].copy()
sv["ex"] = sv.short_exempt_volume/sv.short_volume; sv["pr"] = sv.proxy_restricted.fillna(False).astype(bool)
keep = sv.groupby("session").pr.sum()[lambda s: s >= 5].index; sv = sv[sv.session.isin(keep)]
hi = sv[(sv.ex >= 0.05) & ~sv.pr].copy(); hi["low_ratio"] = hi.day_low/hi.pc
kinds = pd.read_parquet(P+"holdout_outcomes_names.parquet", columns=["session", "symbol", "kind", "common"]).drop_duplicates(["symbol"]).set_index("symbol")
hi["kind"] = hi.symbol.map(kinds.kind); 
a = {"uliq_name_days": int(len(sv)), "proxy_restricted": int(sv.pr.sum()), "others_with_exempt_share_ge_5pct": int(len(hi)),
     "of_those_day_low_within_2pct_above_line": int(((hi.low_ratio > 0.90) & (hi.low_ratio <= 0.92)).sum()),
     "of_those_day_low_above_0p95": int((hi.low_ratio > 0.95).sum()), "by_kind": hi.kind.fillna("n/a").value_counts().head(8).to_dict(),
     "top_symbols": hi.symbol.value_counts().head(12).to_dict(),
     "median_exempt_share_proxy_restricted": float(sv[sv.pr].ex.median()), "median_exempt_share_others": float(sv[~sv.pr].ex.median())}
json.dump(a, open(os.path.join(OUT, "05_a15_outside_proxy.json"), "w"), indent=1)
pd.set_option("display.width", 300, "display.max_columns", 40, "display.max_colwidth", 80)
print(pd.DataFrame(rows).round(3).to_string()); print(pd.DataFrame(tr).round(4).to_string()); print(json.dumps(a, indent=1))
