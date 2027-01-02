"""GW11 step 3: survivor profile (ST3), day-type split, correlations, SIMULATED survivor book. Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
D, W = sys.argv[1], sys.argv[2]
T = pd.read_parquet(f"{D}/lots.parquet"); spy = pd.read_csv(f"{D}/spy_aft.csv", index_col=0)
S = "ST3-rsi5up-short-pm-t1s1-FD"
g = T[T.strategy == S].copy()
sess = sorted(T.date.unique())
out = {}
print(g.groupby("acct").agg(lots=("r", "size"), days=("date", "nunique"), R=("r", "sum"), first=("date", "min"), last=("date", "max")))
print("exit reasons", g.exit_reason.value_counts().to_dict())
d = g.groupby("date").r.agg(["size", "sum"])
print(d.round(2).T.to_string())
# day type
d = d.join(spy, how="left")
for col in ["spy_950_1555", "spy_1300_1555"]:
    up, dn = d[d[col] > 0], d[d[col] <= 0]
    print(col, "up days", len(up), "lots", up["size"].sum(), "R", round(up["sum"].sum(), 2), "avg/lot", round(up["sum"].sum() / up["size"].sum(), 3),
          "| down days", len(dn), "lots", dn["size"].sum(), "R", round(dn["sum"].sum(), 2), "avg/lot", round(dn["sum"].sum() / dn["size"].sum(), 3))
    out[col] = dict(up_days=len(up), up_lots=int(up["size"].sum()), up_R=round(up["sum"].sum(), 2), dn_days=len(dn), dn_lots=int(dn["size"].sum()), dn_R=round(dn["sum"].sum(), 2))
print("corr ST3 daily R vs SPY 09:50-15:55 (active days)", round(d["sum"].corr(d.spy_950_1555), 3), " vs 13:00-15:55", round(d["sum"].corr(d.spy_1300_1555), 3))
# short book = non-survivor short lots, non-Graveyard
sb = T[(T.side.astype(str).isin(["-1", "short"]) | (T.side == -1)) & (T.strategy != S)].groupby("date").r.sum().reindex(sess, fill_value=0)
st = g.groupby("date").r.sum().reindex(sess, fill_value=0)
act = st.index.isin(d.index)
out["corr_short_book_full_calendar"] = round(st.corr(sb), 3)
out["corr_short_book_active_days"] = round(st[act].corr(sb[act]), 3)
out["short_book_vs_spy950"] = round(sb.reindex(spy.index).corr(spy.spy_950_1555), 3)
print(out)
# tod and arena rate
print("tod quartiles", g.tod.quantile([.25, .5, .75]).tolist() if False else sorted(g.tod)[len(g)//4], sorted(g.tod)[len(g)//2], sorted(g.tod)[3*len(g)//4])
ar = g[g.date >= "2026-12-02"]; ns = len([s for s in sess if s >= "2026-12-02"])
print("ARENA lots/session", round(len(ar) / ns, 2), "active", ar.date.nunique(), "of", ns)
pre = g[g.date < "2026-12-02"]
# SIMULATED survivor book (hindsight; survivors = ST3 only)
book = st
res = dict(sessions=len(sess), active=int((book != 0).sum()), green=int((book > 0).sum()), red=int((book < 0).sum()),
           green_rate_all=round((book > 0).mean(), 3), green_rate_active=round((book[book != 0] > 0).mean(), 3),
           mean_all=round(book.mean(), 3), mean_active=round(book[book != 0].mean(), 3), median_active=round(book[book != 0].median(), 3),
           worst=round(book.min(), 2), best=round(book.max(), 2), total=round(book.sum(), 2))
print("SIMULATED survivor book", res); out["book"] = res
# post hoc loose book: eligible setups with >= 3 of 4 bars? only 1; use 'bars>=1' near misses for context (labelled post hoc)
C = pd.read_csv(f"{W}/census.csv"); e = C[C.elig & ((C.wo_top2 > 0) | (C.day_t >= 1.5))].setup.tolist()
lb = T[T.strategy.isin(e)].groupby("date").r.sum().reindex(sess, fill_value=0)
res2 = dict(setups=e, green_rate_all=round((lb > 0).mean(), 3), green_rate_active=round((lb[lb != 0] > 0).mean(), 3), mean=round(lb.mean(), 3),
            median=round(lb.median(), 3), worst=round(lb.min(), 2), total=round(lb.sum(), 2),
            total_wo_best=round(lb.sum() - lb.max(), 2), arena_total=round(lb[lb.index >= "2026-12-02"].sum(), 2),
            arena_green=round((lb[lb.index >= "2026-12-02"] > 0).mean(), 3))
print("POST HOC near-miss book", res2); out["near_miss_book"] = res2
# per-setup pairwise corr among near-miss set (full calendar)
M = T[T.strategy.isin(e)].groupby(["date", "strategy"]).r.sum().unstack().reindex(sess).fillna(0)
print(M.corr().round(2).to_string())
out["near_miss_corr"] = M.corr().round(3).to_dict()
# pooled all-setup daily R (context)
allb = T.groupby("date").r.sum().reindex(sess, fill_value=0)
out["pooled_green_rate"] = round((allb > 0).mean(), 3)
json.dump(out, open(f"{W}/profile.json", "w"), indent=1, default=str)
