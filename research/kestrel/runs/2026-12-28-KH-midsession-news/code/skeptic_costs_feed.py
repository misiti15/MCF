"""KH-02 skeptic (costs / universe / data lens): news-feed coverage over time, universe / tier facts, the
decision-bar range pairing and the plain-LR8 trade number. News counts use no price outcome. Outcome cuts are
DEV only (2-year history bars); HOLDOUT appears only as the frozen P0 and as counts.
Educational only - not financial advice."""
from skeptic_costs_lib import *
import json
OUT = {}
news = pd.read_parquet(f"{S}/news_all.parquet")
news["et"] = news.created_at.dt.tz_convert("America/New_York")
news["month"] = news.et.dt.strftime("%Y-%m"); news["dow"] = news.et.dt.dayofweek
news["hm"] = news.et.dt.hour * 60 + news.et.dt.minute
news["dom"] = news.url.str.extract(r"https?://(?:www\.)?([^/]+)")[0]
ses = pd.read_csv(f"{S}/sessions.csv")
nu = news[(news.pull_set == "u") & news.et_date.isin(ses.session)]
g = nu.groupby("month")
tab = pd.DataFrame({
    "sessions": g.et_date.nunique(), "items": g.size(), "items_per_session": (g.size() / g.et_date.nunique()).round(0),
    "symbols": g.symbol.nunique(),
    "pct_premkt(<09:30)": (g.apply(lambda d: (d.hm < 570).mean()) * 100).round(1),
    "pct_0930_1600": (g.apply(lambda d: d.hm.between(570, 959).mean()) * 100).round(1),
    "pct_after": (g.apply(lambda d: (d.hm >= 960).mean()) * 100).round(1),
    "mid_items(0950-1500)/sess": (g.apply(lambda d: d.hm.between(590, 900).sum() / d.et_date.nunique())).round(0),
    "pct_mid_in_14:00_batch": (g.apply(lambda d: d.hm.between(840, 845).sum() / max(d.hm.between(590, 900).sum(), 1)) * 100).round(1),
    "pct_mid_in_11:00_batch": (g.apply(lambda d: d.hm.between(660, 665).sum() / max(d.hm.between(590, 900).sum(), 1)) * 100).round(1),
    "pct_stamp_:00-:05/:30-:35": (g.apply(lambda d: ((d.hm % 30) <= 5).mean()) * 100).round(1),
    "sources": g.source.nunique(), "domains": g.dom.nunique(),
})
print(tab.to_string()); tab.to_csv("../skeptic_costs/feed_by_month.csv")
top = nu.dom.value_counts().head(8).index
dm = (nu[nu.dom.isin(top)].groupby(["month", "dom"]).size().unstack(fill_value=0).div(g.size(), axis=0) * 100).round(1)
print("\n% of items by url domain, by month\n", dm.to_string()); dm.to_csv("../skeptic_costs/feed_domain_by_month.csv")
print("\nsource values:", news.source.value_counts().to_dict(), "| n_symbols:", news.n_symbols.value_counts().to_dict(),
      "| updated != created:", int((news.updated_at != news.created_at).sum()))
# id order vs stamp order (backfill check): ids increasing but created_at earlier than a previous id's
s = nu.sort_values("id"); back = (s.created_at.diff().dt.total_seconds() < -3600)
print("items whose stamp is > 1 h earlier than the previous id's stamp (possible back-dated inserts):", int(back.sum()), "of", len(s),
      "; by month", s[back].groupby("month").size().to_dict())
# per-session mid-session item counts: lowest sessions
ps = nu[nu.hm.between(590, 900)].groupby("et_date").size().reindex(ses[ses.split.isin(["dev", "holdout"])].session, fill_value=0)
print("mid-session universe items per session: min", ps.min(), "p10", ps.quantile(.1), "median", ps.median(), "max", ps.max(), "| sessions < 40:", ps[ps < 40].to_dict())

# events per session by month, share in batches
ev = pd.concat([pd.read_parquet(f"{S}/events_dev.parquet", columns=["session", "symbol", "delay", "is_earn", "absX", "m_s", "n_ctrl_P", "split", "etb", "side", "in_u", "p_dec", "cost_lr8_bp", "cost_strict_bp", "cost_lr8_R", "cost_strict_R"]),
                pd.read_parquet(f"{S}/events_holdout.parquet", columns=["session", "symbol", "delay", "is_earn", "absX", "m_s", "n_ctrl_P", "split", "etb", "side", "in_u", "p_dec", "cost_lr8_bp", "cost_strict_bp", "cost_lr8_R", "cost_strict_R"])])
ev = ev[(ev.delay == 0) & ~ev.is_earn]; ev["month"] = ev.session.str[:7]
p = ev[(ev.absX >= .1) & (ev.n_ctrl_P > 0)]
t2 = pd.DataFrame({"sessions": ev.groupby("month").session.nunique(), "events/sess": (ev.groupby("month").size() / ev.groupby("month").session.nunique()).round(1),
                   "P0/sess": (p.groupby("month").size() / p.groupby("month").session.nunique()).round(1),
                   "P0 %14:00": (p.groupby("month").apply(lambda d: d.m_s.between(270, 275).mean()) * 100).round(0),
                   "P0 symbols": p.groupby("month").symbol.nunique(),
                   "LR8 bp mean": p.groupby("month").cost_lr8_bp.mean().round(2), "strict bp mean": p.groupby("month").cost_strict_bp.mean().round(2),
                   "strict R mean": p.groupby("month").cost_strict_R.mean().round(3), "median px": p.groupby("month").p_dec.median().round(0)})
print("\nevents (decision-time facts only)\n", t2.to_string()); t2.to_csv("../skeptic_costs/events_by_month.csv")

# universe / tier
cl = pd.read_csv("/home/user/MCF-research/research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv")
U = cl[cl.kind == "STOCK"]; print("\nU list:", len(U), "ETB", int(U.etb.sum()), "tradable", int(U.tradable.sum()))
rows = []
for r in ses[ses.scored].itertuples():
    ss = pd.read_parquet(f"{S}/symsum/{r.session}.parquet"); d = pd.read_parquet(f"{S}/daily/{r.session}.parquet")
    inpack = U.symbol.isin(ss.symbol); ind = U.symbol.isin(d.symbol)
    dd = d[d.symbol.isin(U.symbol)]
    okU = ((dd.prev_close >= 5) & (dd.dv_med20 >= 25e6) & (dd.atr14 / dd.prev_close >= .01) & (dd.n_daily >= 21)).sum()
    rows.append(dict(session=r.session, split=r.split, n_pack=len(ss), u_in_pack=int(inpack.sum()), u_daily=int(ind.sum()), u_pass=int(okU)))
u = pd.DataFrame(rows); u["month"] = u.session.str[:7]
print(u.groupby("month")[["n_pack", "u_in_pack", "u_daily", "u_pass"]].median().to_string()); u.to_csv("../skeptic_costs/universe_by_session.csv", index=False)
evs = ev.groupby("split").symbol.unique()
print("event symbols dev", len(evs["dev"]), "holdout", len(evs["holdout"]), "holdout-only", len(set(evs["holdout"]) - set(evs["dev"])), "dev-only", len(set(evs["dev"]) - set(evs["holdout"])))
