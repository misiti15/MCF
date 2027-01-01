"""KH-16 skeptic (statistics) 03 - lane C (C1 capture lost): what carries the PASS.
Educational only - not financial advice.  Bar study on HOLDOUT Live session bars (52 sessions with a dated borrow
flag) unless a row says otherwise.  Post hoc, descriptive, every row counted; nothing re-tuned."""
import os, math
import numpy as np, pandas as pd
P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_stats")
rng = np.random.default_rng(163)
ses = pd.read_csv(P+"sessions.csv"); ho = ses[(ses.block == "holdout") & ses.scored]
cols = ["session","symbol","tier","in_uliq","ref_ok","carry","dn950_rank","rdn950_rk","dn950_left_atr","r_e","borrow_ok","borrow_known",
        "b_shortable","b_etb","common","state","atr14","pc","borrow_snap_date","borrow_built_after_0950","borrow_stale","kind","cls3","atr_pct","adv20",
        "bf_borrow_ok","bf_known","etb","lev_inv","o_first","c950"]
nm = pd.read_parquet(P+"holdout_outcomes_names.parquet", columns=cols)
nm = nm[nm.session.isin(ho.session) & nm.in_uliq].copy()
nm["has_snap"] = nm.borrow_snap_date.notna() & (nm.borrow_snap_date.astype(str).str.len() > 0)
L = nm[(nm.tier == "live") & nm.has_snap & nm.ref_ok].copy()
L["restr"] = L.r_e.fillna(False).astype(bool)
L["bok"] = L.borrow_ok.fillna(False).astype(bool) & L.borrow_known.fillna(False).astype(bool)
L["nt"] = L.restr | ~L.bok
L["top50"] = (L.rdn950_rk >= 0) & (L.rdn950_rk < 50)
L["d950"] = L.dn950_rank.between(1, 25)
L["room"] = L.dn950_left_atr >= 0.25
rows = []
def t_of(x, null=0.0):
    x = np.asarray(x, float); return (x.mean()-null)/(x.std(ddof=1)/math.sqrt(len(x)))
def row(name, g, col="nt", null=5.0, note=""):
    """per-session share (points) + pooled + cluster bootstrap of the pooled ratio."""
    a = g.groupby("session")[col].agg(["sum", "size"])
    v = 100*a["sum"]/a["size"]; n = len(v)
    idx = rng.integers(0, n, (20000, n)); S = a["sum"].to_numpy()[idx].sum(1); N = a["size"].to_numpy()[idx].sum(1)
    pb = 100*S/N
    bm = v.to_numpy()[idx].mean(1)
    o = np.argsort(-v.to_numpy())
    rows.append({"row": name, "names": int(a["size"].sum()), "hits": int(a["sum"].sum()), "sessions": n, "mean_session": v.mean(),
                 "pooled": 100*a["sum"].sum()/a["size"].sum(), "median_session": v.median(), "day_t_vs_null": t_of(v, null), "null": null,
                 "day_t_vs_10": t_of(v, 10.0), "boot_p_mean_le_5": float((bm <= 2*v.mean()-5).mean()) if False else float(((bm - v.mean()) >= (v.mean()-5)).mean()),
                 "boot_p_mean_le_10": float(((bm - v.mean()) >= (v.mean()-10)).mean()),
                 "pooled_ci_lo": np.quantile(pb, .025), "pooled_ci_hi": np.quantile(pb, .975),
                 "wo_best": np.delete(v.to_numpy(), o[:1]).mean(), "wo_top5": np.delete(v.to_numpy(), o[:5]).mean(),
                 "sessions_zero": int((v == 0).sum()), "sessions_ge_50": int((v >= 50).sum()), "note": note})
    return v
den = L[L.top50 & L.d950 & L.room]
v1 = row("C1 as registered (top50 & D950 & >=1R left): not takeable", den)
row("C1 restriction only", den, "restr")
den2 = den.assign(bfail=~den.bok & ~den.restr)
row("C1 borrow-only part (not restricted, flag fails)", den2, "bfail", null=0.0)
# --- base rates: is the loss specific to the movers, or just the list / the universe? ---
row("BASE top50 RDN950, all names (movers or not): not takeable", L[L.top50], note="base rate of the list")
row("BASE top50 RDN950, NOT on D950: not takeable", L[L.top50 & ~L.d950], note="list names that did not become top-25 movers")
row("BASE top50 RDN950: restricted only", L[L.top50], "restr")
row("BASE all U-liq names: not takeable", L, note="universe base rate")
row("BASE all U-liq names: restricted at entry", L, "restr")
row("BASE all U-liq names: borrow flag fails", L.assign(bf=~L.bok), "bf")
row("D950 all 25 rows at 09:51 (not list-filtered): not takeable", L[L.d950])
row("D950 & room, NOT in top50: not takeable", L[L.d950 & L.room & ~L.top50])
# paired: movers vs non-movers inside the top-50 list, per session
a = 100*L[L.top50 & L.d950 & L.room].groupby("session").nt.mean(); b = 100*L[L.top50 & ~(L.d950 & L.room)].groupby("session").nt.mean()
j = pd.concat([a, b], axis=1, keys=["mov", "non"]).dropna(); dlt = j.mov-j.non
rows.append({"row": "PAIRED movers - non-movers inside top50 (not takeable)", "sessions": len(j), "mean_session": dlt.mean(), "day_t_vs_null": t_of(dlt), "null": 0,
             "median_session": dlt.median(), "note": f"levels {j.mov.mean():.2f} vs {j.non.mean():.2f}"})
# --- sensitivity (counted, post hoc): snapshots, stale, class, size weighting, thresholds ---
row("C1 without the 4 sessions whose snapshot was built at/after 09:50", den[~den.borrow_built_after_0950.fillna(False).astype(bool)])
row("C1 without stale-snapshot sessions", den[~den.borrow_stale.fillna(False).astype(bool)])
row("C1 common names only", den[den.common.fillna(False).astype(bool)])
row("C1 non-common names only", den[~den.common.fillna(False).astype(bool)])
row("C1 no room filter (top50 & D950)", L[L.top50 & L.d950])
row("C1 room >= 0.5 atr (2R)", L[L.top50 & L.d950 & (L.dn950_left_atr >= 0.5)])
row("C1 borrow from the second source (borrow file flag), sessions it covers", den[den.bf_known.fillna(False).astype(bool)].assign(nt2=lambda d: d.restr | ~d.bf_borrow_ok.fillna(False).astype(bool)), "nt2")
# size-weighted (fall left in atr): share of the fall left that sits in untakeable names
g = den.assign(w=den.dn950_left_atr, wn=den.dn950_left_atr*den.nt).groupby("session")[["w", "wn"]].sum()
sv = 100*g.wn/g.w
rows.append({"row": "C1 SIZE-weighted (fall left, atr) in untakeable names", "sessions": len(sv), "mean_session": sv.mean(), "pooled": 100*g.wn.sum()/g.w.sum(),
             "median_session": sv.median(), "day_t_vs_null": t_of(sv, 5), "null": 5, "day_t_vs_10": t_of(sv, 10)})
# --- weighting: sessions with few names dominate a mean of ratios ---
a = den.groupby("session").nt.agg(["sum", "size"])
for lo in (3, 5):
    k = a[a["size"] >= lo]; v = 100*k["sum"]/k["size"]
    rows.append({"row": f"C1 sessions with >= {lo} names in the denominator", "sessions": len(v), "names": int(k["size"].sum()), "mean_session": v.mean(),
                 "pooled": 100*k["sum"].sum()/k["size"].sum(), "median_session": v.median(), "day_t_vs_null": t_of(v, 5), "null": 5, "day_t_vs_10": t_of(v, 10)})
# halves by date (drift inside the 52 sessions)
ss = sorted(a.index); h = len(ss)//2
for lab, part in (("first 26 sessions", ss[:h]), ("last 26 sessions", ss[h:])):
    k = a.loc[part]; v = 100*k["sum"]/k["size"]
    rows.append({"row": f"C1 {lab}", "sessions": len(v), "names": int(k["size"].sum()), "mean_session": v.mean(), "pooled": 100*k["sum"].sum()/k["size"].sum(),
                 "day_t_vs_null": t_of(v, 5), "null": 5})
# --- the 13 borrow-only names: who are they, is the flag persistent ---
bo = den[~den.restr & ~den.bok][["session", "symbol", "kind", "cls3", "common", "lev_inv", "b_shortable", "b_etb", "etb", "bf_known", "bf_borrow_ok", "adv20", "atr_pct", "borrow_built_after_0950"]]
allf = L[["session", "symbol", "bok"]].sort_values(["symbol", "session"])
allf["prev_bok"] = allf.groupby("symbol").bok.shift(1); allf["next_bok"] = allf.groupby("symbol").bok.shift(-1)
bo = bo.merge(allf[["session", "symbol", "prev_bok", "next_bok"]], on=["session", "symbol"], how="left")
bo.to_csv(os.path.join(OUT, "03_c1_borrow_only_names.csv"), index=False)
print(bo.to_string())
# flag flip rate in the universe (day-to-day), for scale
f = allf.dropna(subset=["prev_bok"]); print("U-liq flag fails today:", (~f.bok).mean(), " of those, also failed previous session:", (~f[~f.bok].prev_bok.astype(bool)).mean())
den[den.restr][["session","symbol","state","kind","common"]].to_csv(os.path.join(OUT, "03_c1_restricted_names.csv"), index=False)
print("restricted by session (top):", den[den.nt].groupby("session").size().sort_values(ascending=False).head(8).to_dict())
print("symbols repeated among the 51:", den[den.nt].symbol.value_counts().head(8).to_dict(), "distinct", den[den.nt].symbol.nunique())
df = pd.DataFrame(rows); df.to_csv(os.path.join(OUT, "03_lane_c.csv"), index=False, float_format="%.4f")
pd.set_option("display.width", 320, "display.max_columns", 40, "display.max_colwidth", 70)
print(df.drop(columns=["note"]).round(3).to_string())
