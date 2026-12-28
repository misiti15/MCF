"""KH-02 skeptic (costs / universe / data lens): extra checks. DEV-only outcome cuts (2-year history bars);
HOLDOUT only as the frozen P0. Costed numbers reuse the builder's columns (engine "KH-02 bar-return event study
with costs"). Educational only - not financial advice."""
from skeptic_costs_lib import *
import json
OUT = {}
news = pd.read_parquet(f"{S}/news_all.parquet")
news["et"] = news.created_at.dt.tz_convert("America/New_York")
news["dom"] = news.url.str.extract(r"https?://(?:www\.)?([^/]+)")[0]
ses = pd.read_csv(f"{S}/sessions.csv")
nu = news[(news.pull_set == "u") & news.et_date.isin(ses.session)].copy()
nu["week"] = nu.et.dt.tz_localize(None).dt.to_period("W").astype(str).str[:10]
w = nu.groupby("week").agg(sessions=("et_date", "nunique"), items=("id", "size"), domains=("dom", "nunique"), symbols=("symbol", "nunique"),
                           mscreen=("dom", lambda x: round((x == "marketscreener.com").mean() * 100, 1)))
w["items/sess"] = (w["items"] / w.sessions).round(0)
print(w.head(14).to_string()); w.to_csv("../skeptic_costs/feed_by_week.csv")

o = pd.read_parquet(f"{S}/skeptic_costs_bars_dev.parquet")
ev, ct = load("dev")
e = p0(ev, ct)
oe = o[o.kind == "event"].set_index("event_id")
e = e.join(oe[["dec_rng_bp", "norm_rng_bp", "first_open"]], on="event_id")
oc = o[(o.kind == "ctrl") & o.event_id.isin(e.event_id)].copy()
# paired decision-bar range, zero-range rows kept (difference of bp, and ratio of means per session)
e["rng_c"] = e.event_id.map(oc.groupby("event_id").dec_rng_bp.mean()); e["d_rng"] = e.dec_rng_bp - e.rng_c
e["norm_c"] = e.event_id.map(oc.groupby("event_id").norm_rng_bp.mean())
e["d_norm"] = e.norm_rng_bp - e.norm_c
e["d_abn"] = (e.dec_rng_bp - e.norm_rng_bp) - (e.rng_c - e.norm_c)
e["own_abn"] = e.dec_rng_bp - e.norm_rng_bp
print("\ndecision-bar range (bp): events mean", round(e.dec_rng_bp.mean(), 2), "controls mean", round(e.rng_c.mean(), 2))
print(" event minus controls       :", fmt(stats(e, "d_rng"), 2))
print(" event minus own normal     :", fmt(stats(e, "own_abn"), 2))
print(" abnormal, event minus ctrl :", fmt(stats(e, "d_abn"), 2))
OUT["dec_bar_range_bp"] = dict(ev_mean=float(e.dec_rng_bp.mean()), ctrl_mean=float(e.rng_c.mean()), ev_minus_ctrl=stats(e, "d_rng"),
                               ev_minus_own_normal=stats(e, "own_abn"), abnormal_ev_minus_ctrl=stats(e, "d_abn"))
# plain LR8 on T1: gross R - LR8 round trip - LR8 stop surcharge max($0.02, 4 bp) on stopped trades
stop_extra = np.where(e.t1_stopped_60, np.maximum(0.02, 4e-4 * e.t1_fill.fillna(0)), 0.0) / e.one_r
e["t1_lr8"] = e.t1_gross_R_60 - e.cost_lr8_R - stop_extra
e["t1_strict_chk"] = e.t1_gross_R_60 - e.cost_strict_R - stop_extra
print("\nT1 on plain LR8 (R):", fmt(stats(e, "t1_lr8"), 3), "| mean LR8 R", round(e.cost_lr8_R.mean(), 4), "+ stop", round(stop_extra.mean(), 4))
print("T1 strict re-derived max diff vs builder:", float((e.t1_strict_chk - e.t1_R_60).abs().max()))
e["t1_zero"] = e.t1_gross_R_60
OUT["t1_lr8"] = stats(e, "t1_lr8")
# break-even cost: what round-trip cost in bp would make raw 60-minute carry zero
print("gross raw carry bp:", fmt(stats(e, "raw_60"), 6))
# open gap > 5% vs prior close (unflagged catalyst days)
e["gap_open"] = np.log(e.first_open / e.prev_close).abs()
print("\nP0 events with |open gap| > 5%:", int((e.gap_open > .05).sum()), "; rescored without:")
print(" ", fmt(stats(e[e.gap_open <= .05], "ex")))
OUT["no_open_gap5"] = stats(e[e.gap_open <= .05], "ex")
# ex-May (feed composition changed during May)
for lab, m in [("DEV from 2026-06-01", e.session >= "2026-06-01"), ("DEV May only", e.session < "2026-06-01")]:
    d = e[m]; d = d.assign(net=d.raw_60 * 1e4 - d.cost_strict_bp)
    print(lab, "| excess", fmt(stats(d, "ex")), "| net strict bp", fmt(stats(d, "net"), 2), "| T1", fmt(stats(d, "t1_R_60"), 3))
    OUT[lab] = dict(excess=stats(d, "ex"), net_strict_bp=stats(d, "net"), t1=stats(d, "t1_R_60"))
# tier difference: DEV (2-year history bars) vs HOLDOUT (Live session bars), frozen P0 only
evh, cth = load("holdout"); eh = p0(evh, cth)
a = e.groupby("session").ex.mean(); b = eh.groupby("session").ex.mean()
se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
print("\ntier: DEV", round(a.mean(), 4), "HOLDOUT", round(b.mean(), 4), "diff", round(b.mean() - a.mean(), 4), "Welch t", round((b.mean() - a.mean()) / se, 2))
allm = pd.concat([a, b]); print("pooled 146 sessions (descriptive, both blocks): mean", round(allm.mean(), 4), "day t", round(day_t(allm), 2))
OUT["tier"] = dict(dev=float(a.mean()), holdout=float(b.mean()), welch_t=float((b.mean() - a.mean()) / se), pooled=float(allm.mean()), pooled_t=day_t(allm))
OUT["holdout_p0"] = stats(eh, "ex")
# universe coverage: liquid names in the pack vs the 1,021 list
cl = pd.read_csv("/home/user/MCF-research/research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv")
U = set(cl[cl.kind == "STOCK"].symbol); known = set(cl.symbol)
rows = []
for r in ses[ses.scored].itertuples():
    d = pd.read_parquet(f"{S}/daily/{r.session}.parquet")
    ok = d[(d.prev_close >= 5) & (d.dv_med20 >= 25e6) & (d.atr14 / d.prev_close >= .01) & (d.n_daily >= 21)]
    rows.append(dict(session=r.session, split=r.split, liquid_all=len(ok), in_U=int(ok.symbol.isin(U).sum()),
                     other_listed_kinds=int((ok.symbol.isin(known) & ~ok.symbol.isin(U)).sum()), unknown=int((~ok.symbol.isin(known)).sum()),
                     dv_share_U=float(ok[ok.symbol.isin(U)].dv_med20.sum() / ok.dv_med20.sum())))
u = pd.DataFrame(rows); print("\nnames passing the price / $25M / ATR floors per session (median by block):")
print(u.groupby("split")[["liquid_all", "in_U", "other_listed_kinds", "unknown", "dv_share_U"]].median().round(3).to_string())
u.to_csv("../skeptic_costs/universe_coverage.csv", index=False)
OUT["universe"] = u.groupby("split")[["liquid_all", "in_U", "other_listed_kinds", "unknown", "dv_share_U"]].median().to_dict()
json.dump(OUT, open("../skeptic_costs/extra.json", "w"), indent=1, default=float)
