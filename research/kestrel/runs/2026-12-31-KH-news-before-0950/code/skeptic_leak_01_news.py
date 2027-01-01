# Educational only — not financial advice
"""KH-10 leak skeptic, step 1: the headline facts rebuilt with OWN code from the RAW pull (news_raw/*.jsonl), and
the stamp / back-fill / window / symbol-tag checks.  No Alpaca request, no MarcoFlow.  Counts only (no outcome).
Flags written to scratch skl/own_news_flags.parquet (one row per builder E(s) name-session, DEV + HOLDOUT):
  n_all   items in [W0, 09:50)            -> hl_any      n_0930 items in [W0, 09:30) -> hl_strict
  n_0910  items in [W0, 09:10)  (the 09:00 sweep is the last one in; >= 40 minutes old at 09:50)
  n_0900  items in [W0, 09:00)  (the 08:30 sweep is the last one in)
  n_eve   items in [W0, 00:00 of the session date)  (prior evening / weekend only)
  n_res   results items (registered regexes) in [W0, 09:50);  n_named = items whose headline names the company
W0 = 16:00 ET of the prior trading day (13:00 after the 2026-11-27 half-day), own calendar (weekdays minus
2026-11-26), checked against the pack sessions."""
import datetime as dt, glob, json, os, re
import numpy as np, pandas as pd

SCR = "/home/user/kh10-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
OUT = os.path.join(RUN, "skeptic_leak")
ET = "America/New_York"
res = {"note": "Educational only - not financial advice. KH-10 leak skeptic: news checks, counts only."}

# ---------------------------------------------------------------- raw items
rows = []
for f in sorted(glob.glob(f"{SCR}/news_raw/*.jsonl")):
    for ln in open(f):
        rows.append(json.loads(ln))
R = pd.DataFrame(rows)
res["raw_rows"] = int(len(R)); res["raw_unique_ids"] = int(R.id.nunique())
R = R.drop_duplicates("id")
R["nsym"] = R.symbols.map(len)
res["items_by_symbol_count"] = {int(k): int(v) for k, v in R.nsym.value_counts().items()}
res["sources"] = R.source.value_counts().to_dict()
res["updated_ne_created"] = int((R.created_at != R.updated_at).sum())
R["symbol"] = R.symbols.map(lambda x: x[0])
R["et"] = pd.to_datetime(R.created_at, utc=True).dt.tz_convert(ET).dt.tz_localize(None)
assert R.et.min() >= pd.Timestamp("2026-09-30") and R.et.max() < pd.Timestamp("2026-12-25")
LIVE = pd.Timestamp("2026-10-18 21:00:00")
R["pre_live_stamp"] = R.et < LIVE
R["bf_id"] = R.id.between(122_197_089, 122_438_048)
res["backfill"] = {"stamp_before_live_cut": int(R.pre_live_stamp.sum()), "id_in_backfill_block": int(R.bf_id.sum()),
                   "both": int((R.pre_live_stamp & R.bf_id).sum()),
                   "live_id_min": int(R.id[~R.bf_id].min()), "live_id_max": int(R.id[~R.bf_id].max())}
# id order against stamp order among live items: an item whose stamp is far behind the running maximum of the
# stamps of LOWER ids was written with an old stamp (back-dated insert)
Lv = R[~R.bf_id].sort_values("id").copy()
Lv["behind_s"] = (Lv.et.cummax() - Lv.et).dt.total_seconds()
res["live_id_order"] = {"items": int(len(Lv)), "stamp_behind_running_max_over_120s": int((Lv.behind_s > 120).sum()),
                        "over_1800s": int((Lv.behind_s > 1800).sum()), "max_behind_s": float(Lv.behind_s.max())}
late_ids = set(Lv.id[Lv.behind_s > 120])
sec_in_half = (Lv.et.dt.minute % 30) * 60 + Lv.et.dt.second
res["sweep_grid"] = {"share_within_6_min_of_a_half_hour": float((sec_in_half < 360).mean()),
                     "off_grid_items": int((sec_in_half >= 360).sum())}

# ---------------------------------------------------------------- own calendar and windows
st = pd.read_csv(os.path.join(RUN, "build", "sessions.csv"))
packs = sorted(st.session.astype(str)[st.session.astype(str) >= "2026-10-01"])
cal = [str(d.date()) for d in pd.bdate_range("2026-10-01", "2026-12-23") if str(d.date()) != "2026-11-26"]
res["calendar_equals_pack_sessions"] = cal == packs
scored = sorted(st[st.good & st.block10.isin(["dev", "holdout"])].session.astype(str))
W = {}
for s in scored:
    p = cal[cal.index(s) - 1]
    W[s] = (pd.Timestamp(f"{p} {'13' if p == '2026-11-27' else '16'}:00:00"), pd.Timestamp(f"{s} 09:50:00"))
    assert W[s][0] >= LIVE
res["windows"] = {"sessions": len(W), "hours_min": min((b - a).total_seconds() / 3600 for a, b in W.values()),
                  "hours_max": max((b - a).total_seconds() / 3600 for a, b in W.values()),
                  "longer_than_one_night": {s: round((b - a).total_seconds() / 3600, 2) for s, (a, b) in W.items()
                                            if (b - a).total_seconds() > 18 * 3600}}

# ---------------------------------------------------------------- regexes (registered text) and company names
src = open(os.path.join(ROOT, "research", "earnings_cal_1222", "build_calendar.py")).read()
ns = {"re": re}
exec(compile(src[src.index("PERIOD = ("):src.index("def session_of")], "regex_and_name_ok", "exec"), ns)  # repo source text
REPORT, PERIOD_RX, NOT_EVENT, name_tokens, name_ok = ns["REPORT"], ns["PERIOD_RX"], ns["NOT_EVENT"], ns["name_tokens"], ns["name_ok"]
cls = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results", "classes.csv"))
toks = {str(s): name_tokens(n) for s, n in zip(cls.symbol, cls.name)}
kind = dict(zip(cls.symbol.astype(str), cls.kind.astype(str)))
R["headline"] = R.headline.fillna("").astype(str)
R["is_res"] = [bool(REPORT.search(h) and PERIOD_RX.search(h) and not NOT_EVENT.search(h)) for h in R.headline]
R["named"] = [name_ok(h, s, toks.get(s, [])) for h, s in zip(R.headline, R.symbol)]

# ---------------------------------------------------------------- attach (own loop, per session)
att = []
for s, (a, b) in W.items():
    x = R[(R.et >= a) & (R.et < b) & ~R.pre_live_stamp & ~R.bf_id].copy()
    x["session"] = s
    d0 = pd.Timestamp(s)
    x["lt0930"] = x.et < d0 + pd.Timedelta("9h30m"); x["lt0910"] = x.et < d0 + pd.Timedelta("9h10m")
    x["lt0900"] = x.et < d0 + pd.Timedelta("9h"); x["eve"] = x.et < d0
    x["age_min_at_0950"] = (b - x.et).dt.total_seconds() / 60
    att.append(x)
A = pd.concat(att, ignore_index=True)
assert not A.duplicated(["id", "session"]).any() and A.id.is_unique          # an item belongs to one window only
A["late_id"] = A.id.isin(late_ids)

U = pd.concat([pd.read_parquet(f"{SCR}/universe10_dev.parquet"), pd.read_parquet(f"{SCR}/locked/universe10_holdout.parquet")], ignore_index=True)
U["session"] = U.session.astype(str); U["symbol"] = U.symbol.astype(str)
g = A.groupby(["session", "symbol"])
agg = pd.DataFrame({"n_all": g.size(), "n_0930": g.lt0930.sum(), "n_0910": g.lt0910.sum(), "n_0900": g.lt0900.sum(), "n_eve": g.eve.sum(),
                    "n_res": g.is_res.sum(), "n_named": g.named.sum(), "n_late_id": g.late_id.sum(),
                    "n_named_res": (A.named & A.is_res).groupby([A.session, A.symbol]).sum(),
                    "last_stamp": g.et.max(), "first_stamp": g.et.min()})
k = pd.MultiIndex.from_frame(U[["session", "symbol"]])
F = U[["session", "symbol", "block10"]].copy()
for c in agg.columns:
    F[c] = agg[c].reindex(k).to_numpy()
for c in [c for c in agg.columns if c.startswith("n_")]:
    F[c] = F[c].fillna(0).astype(int)
F.to_parquet(f"{SCR}/skl/own_news_flags.parquet", index=False)
A_el = A.merge(U[["session", "symbol", "block10"]], on=["session", "symbol"])
A_el.drop(columns=["symbols"]).to_parquet(f"{SCR}/skl/own_news_attached_eligible.parquet", index=False)

# ---------------------------------------------------------------- compare with the builder's flags
cmpd = {"hl_any": F.n_all > 0, "hl_strict": F.n_0930 > 0, "hl_res": F.n_res > 0, "hl_other": (F.n_all > 0) & (F.n_res == 0),
        "hl_open": (F.n_all - F.n_0930) > 0, "hl_on": None, "hl_pm": None}
d4 = pd.to_datetime(A.session) + pd.Timedelta("4h")
on = (A.et < d4).groupby([A.session, A.symbol]).sum().reindex(k).fillna(0).to_numpy()
pm = ((A.et >= d4) & A.lt0930).groupby([A.session, A.symbol]).sum().reindex(k).fillna(0).to_numpy()
cmpd["hl_on"], cmpd["hl_pm"] = pd.Series(on > 0), pd.Series(pm > 0)
res["flags_vs_builder"] = {c: {"own_rows": int(np.asarray(v).sum()), "builder_rows": int(U[c].sum()),
                               "rows_that_differ": int((np.asarray(v, bool) != U[c].to_numpy(bool)).sum())} for c, v in cmpd.items()}
res["n_items_rows_that_differ"] = int((F.n_all.to_numpy() != U.n_items.to_numpy()).sum())
res["rows_by_block"] = {}
for b in ("dev", "holdout"):
    m = (F.block10 == b)
    res["rows_by_block"][b] = {
        "name_sessions": int(m.sum()), "hl_any": int((F.n_all[m] > 0).sum()), "hl_strict_lt0930": int((F.n_0930[m] > 0).sum()),
        "only_the_0930_batch": int(((F.n_all[m] > 0) & (F.n_0930[m] == 0)).sum()),
        "hl_lt0910": int((F.n_0910[m] > 0).sum()), "hl_lt0900": int((F.n_0900[m] > 0).sum()), "hl_eve": int((F.n_eve[m] > 0).sum()),
        "hl_res": int((F.n_res[m] > 0).sum()), "hl_named": int((F.n_named[m] > 0).sum()),
        "hl_any_but_no_item_names_the_company": int(((F.n_all[m] > 0) & (F.n_named[m] == 0)).sum()),
        "hl_res_named": int((F.n_named_res[m] > 0).sum()),
        "rows_with_a_late_id_item": int((F.n_late_id[m] > 0).sum()),
        "rows_resting_ONLY_on_late_id_items": int(((F.n_all[m] > 0) & (F.n_late_id[m] == F.n_all[m])).sum())}
# stamps of attached items (eligible names)
tod = A_el.et.dt.hour * 60 + A_el.et.dt.minute + A_el.et.dt.second / 60
res["attached_eligible_items"] = {
    "items": int(len(A_el)), "stamped_at_or_after_0950": int((A_el.age_min_at_0950 <= 0).sum()),
    "latest_stamp_time_of_day": str(A_el.et.dt.strftime("%H:%M:%S").where(A_el.et.dt.normalize() == pd.to_datetime(A_el.session)).max()),
    "min_age_min_at_0950": float(A_el.age_min_at_0950.min()),
    "stamped_0930_0949": int((~A_el.lt0930).sum()), "of_which_0930_0935": int((~A_el.lt0930 & (tod < 576)).sum()),
    "stamped_0900_0929": int((A_el.lt0930 & ~A_el.lt0900).sum()), "of_which_0900_0909": int((A_el.lt0910 & ~A_el.lt0900).sum()),
    "backfill_id_or_pre_live_stamp": int((A_el.bf_id | A_el.pre_live_stamp).sum()),
    "late_id_items": int(A_el.late_id.sum()), "named_share": float(A_el.named.mean()),
    "by_kind_of_name": {k_: {"items": int(v.sum()), "named_share": float(A_el.named[v].mean())}
                        for k_, v in ((kk, (A_el.symbol.map(kind).fillna("UNKNOWN") == kk)) for kk in sorted(set(A_el.symbol.map(kind).fillna("UNKNOWN"))))}}
# weekend / holiday windows: items by the day of the stamp relative to the session
lag_days = (pd.to_datetime(A_el.session) - A_el.et.dt.normalize()).dt.days
res["attached_items_by_days_before_session"] = {int(k_): int(v) for k_, v in lag_days.value_counts().sort_index().items()}
# the Thanksgiving gap: items of eligible names stamped 2026-11-25 16:00 .. 2026-11-27 13:00 belong to the unscored half-day
gapm = (R.et >= pd.Timestamp("2026-11-25 16:00")) & (R.et < pd.Timestamp("2026-11-27 13:00"))
el1130 = set(U.symbol[U.session == "2026-11-30"])
res["thanksgiving_gap_items_not_attached_to_1130"] = {"items": int(gapm.sum()), "on_1130_eligible_names": int((gapm & R.symbol.isin(el1130)).sum()),
    "names_1130_with_gap_item_but_hl_any_false": int(len(set(R.symbol[gapm]) & set(F.symbol[(F.session == "2026-11-30") & (F.n_all == 0)])))}

# ---------------------------------------------------------------- the stored forward log (fetched once a day about 16:35-16:45 ET)
lfiles = [f for f in sorted(glob.glob(os.path.join(ROOT, "research", "steady_1201", "newslog", "data", "news_*.csv")))
          if os.path.basename(f)[5:15] <= "2026-12-23"]      # log files after 2026-12-23 are NOT read (reserved forward block)
lg = pd.concat([pd.read_csv(f) for f in lfiles])
lg["et"] = pd.to_datetime(lg.created_at, utc=True).dt.tz_convert(ET).dt.tz_localize(None)
lg["fetched_et"] = pd.to_datetime(lg.fetched_at, utc=True).dt.tz_convert(ET).dt.tz_localize(None)
lg = lg.sort_values("fetched_et").drop_duplicates("id")
lsym = set(lg.symbols.astype(str))
# items of this pull, stamped 00:00 .. 09:50 of a session 2026-12-02..12-23 on a logged symbol: seen by the logger the SAME day?
days = sorted(set(lg.fetched_et.dt.strftime("%Y-%m-%d")) & set(cal))
samefetch = lg.groupby(lg.et.dt.strftime("%Y-%m-%d")).fetched_et.min()
mine = R[(~R.bf_id) & R.symbol.isin(lsym) & (R.et.dt.strftime("%Y-%m-%d").isin([d for d in days if "2026-12-02" <= d <= "2026-12-23"]))
         & ((R.et.dt.hour * 60 + R.et.dt.minute) < 590)].copy()
j = mine.merge(lg[["id", "et", "fetched_et", "headline", "symbols"]], on="id", how="left", suffixes=("", "_log"))
seen_same_day = j.fetched_et.notna() & (j.fetched_et.dt.normalize() == j.et.dt.normalize())
res["forward_log_check"] = {
    "log_items": int(len(lg)), "log_symbols": len(lsym), "log_days_used": [d for d in days if "2026-12-02" <= d <= "2026-12-23"],
    "pull_items_stamped_before_0950_on_logged_symbols": int(len(j)), "seen_by_the_logger_the_same_day": int(seen_same_day.sum()),
    "not_in_the_log_that_day": int((~seen_same_day).sum()),
    "same_stamp": int((j.et == j.et_log).sum()), "same_headline": int((j.headline == j.headline_log.fillna("")).sum()),
    "same_symbol": int((j.symbol == j.symbols_log.astype(str)).sum()),
    "of_those_stamped_0930_0949": int((j.et.dt.hour * 60 + j.et.dt.minute >= 570).sum()),
    "0930_batch_seen_same_day": int((seen_same_day & (j.et.dt.hour * 60 + j.et.dt.minute >= 570)).sum())}
# reverse: logged items stamped before 09:50 that the pull of 2027-01-01 no longer returns (deleted / re-tagged since)
pulled = set(json.load(open(f"{SCR}/news_raw/pulled_symbols.json")))
lgw = lg[(lg.et.dt.strftime("%Y-%m-%d") >= "2026-12-02") & (lg.et.dt.strftime("%Y-%m-%d") <= "2026-12-23") & lg.symbols.astype(str).isin(pulled)]
res["forward_log_check"]["log_items_on_pulled_symbols_1202_1223"] = int(len(lgw))
res["forward_log_check"]["missing_from_the_repull"] = int((~lgw.id.isin(set(R.id))).sum())
# id order of the 09:30 batch: is every attached 09:30-09:35 item's id below the lowest id stamped at/after 09:50 that day?
Lv["day"] = Lv.et.dt.strftime("%Y-%m-%d"); Lv["tod"] = Lv.et.dt.hour * 60 + Lv.et.dt.minute
first_late = Lv[Lv.tod >= 590].groupby("day").id.min()
last_early = Lv[Lv.tod < 570].groupby("day").id.max()
bt = A_el[~A_el.lt0930].copy(); bt["day"] = bt.et.dt.strftime("%Y-%m-%d")
res["batch_0930_id_order"] = {"items": int(len(bt)), "id_below_first_id_stamped_after_0950_same_day": int((bt.id < bt.day.map(first_late)).sum()),
                              "id_above_last_id_stamped_before_0930_same_day": int((bt.id > bt.day.map(last_early)).sum())}
# width by weekday (long weekend windows)
F["wd"] = pd.to_datetime(F.session).dt.dayofweek
res["hl_any_share_by_weekday"] = {int(k_): round(float(v), 4) for k_, v in (F.n_all > 0).groupby(F.wd).mean().items()}
res["hl_eve_share_by_weekday"] = {int(k_): round(float(v), 4) for k_, v in (F.n_eve > 0).groupby(F.wd).mean().items()}
# names with no class row (UNKNOWN) and funds carrying a headline
kk = F.symbol.map(kind).fillna("UNKNOWN")
res["hl_any_rows_by_kind"] = {str(a): {"rows": int(n_), "hl_any": int(h_)} for a, n_, h_ in zip(*[x.tolist() for x in (
    pd.Series(sorted(set(kk))), kk.value_counts().sort_index(), (F.n_all > 0).groupby(kk).sum().sort_index())])}
bad = A_el[A_el.is_res & ~A_el.named & (A_el.block10 == "holdout")][["session", "symbol", "headline"]]
bad.assign(company=bad.symbol.map(dict(zip(cls.symbol.astype(str), cls.name)))).to_csv(os.path.join(OUT, "01_holdout_results_items_not_naming_the_company.csv"), index=False)
A_el[~A_el.named & (A_el.symbol.map(kind) == "STOCK")].assign(company=lambda d: d.symbol.map(dict(zip(cls.symbol.astype(str), cls.name))))[
    ["session", "symbol", "company", "headline"]].sample(200, random_state=7).sort_values(["symbol", "session"]).to_csv(
    os.path.join(OUT, "01_sample_200_items_not_naming_the_company.csv"), index=False)
json.dump(res, open(os.path.join(OUT, "01_news_checks.json"), "w"), indent=1, default=str)
print(json.dumps(res, indent=1, default=str))
