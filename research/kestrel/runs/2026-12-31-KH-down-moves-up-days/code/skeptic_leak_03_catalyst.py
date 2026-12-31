# Educational only — not financial advice
"""KH-06 leak skeptic, step 3: were the catalyst facts (F1 own earnings, bad-earnings mark, F3 headline) knowable at
09:50?  HOLDOUT bar study (2-year history bars to 2026-10-05 + Live session bars from 2026-10-06); the holdout has
been scored, so everything here is POST-HOC and counted.  No Alpaca / MarcoFlow request; stored files only.

Attack: research/earnings_cal_1222/build_calendar.py keeps ONE headline per 45-day cluster and picks the session
with the biggest FULL-DAY volume ratio (known at 16:00).  I rebuild a decision-time mark from the raw headlines:
F1c = any results headline (the calendar's own regexes and name match, imported unchanged) stamped in
[prior pack session 16:00, 09:50); F1first = the same, only if no results headline of that name in the 45 days before.
"""
import json, math, os, sys
import numpy as np, pandas as pd

S = "/home/user/kh06-scratch"
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(RUN, "..", "..", "..", ".."))
OUT = f"{RUN}/skeptic_leak"
sys.path.insert(0, os.path.join(ROOT, "research", "earnings_cal_1222"))
import build_calendar as BC  # noqa: E402  (regexes + name match only)


def day_t(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else 0.0


def nw_t(x, L=5):
    x = np.asarray(x, float); x = x[np.isfinite(x)]; n = len(x)
    e = x - x.mean(); v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def robust(v):
    v = pd.Series(v).dropna().sort_index(); s = v.sort_values(ascending=False); tot = v.sum()
    return dict(sessions=int(len(v)), avg=round(float(v.mean()), 3), wo_best=round(float(s.iloc[1:].mean()), 3),
                wo_top2=round(float(s.iloc[2:].mean()), 3), wo_worst=round(float(s.iloc[:-1].mean()), 3),
                best_share=round(float(s.iloc[0] / tot), 3) if tot > 0 else None, day_t=round(day_t(v), 2), carry_t=round(nw_t(v.values), 2))


def b1(df, mark, min_marks=3):
    g = df[df[mark]].groupby("session")
    n = g.size(); k = n[n >= min_marks].index
    v = 100 * (g.y_dn950.sum() - g.y_up950.sum()) / n
    r = robust(v.reindex(k)); r["marks"] = int(df[mark].sum()); r["marks_in_sessions"] = int(n.reindex(k).sum())
    x = df[df[mark]]
    r["in_D25_pct"] = round(100 * x.y_dn950.mean(), 2); r["in_U25_pct"] = round(100 * x.y_up950.mean(), 2)
    return r


def prec(df, mark):
    x = df[df[mark]]
    ps = x.groupby("session").y_dn950.mean() * 100
    return dict(n=int(len(x)), sessions=int(x.session.nunique()), in_D25_pct=round(100 * x.y_dn950.mean(), 2),
                in_U25_pct=round(100 * x.y_up950.mean(), 2), base_pct=round(100 * df.y_dn950.mean(), 2),
                per_session=robust(ps - 100 * df.groupby("session").y_dn950.mean().reindex(ps.index)))


def main():
    res = {}
    u = pd.read_parquet(f"{S}/universe06_holdout.parquet", columns=["session", "symbol", "tier", "y_dn950", "y_up950",
                        "prev_close", "c950", "prev_is_lag1", "common", "class_known", "today_volume", "vol_prev", "volm20_prev"])
    c = pd.read_parquet(f"{S}/catalyst06_holdout.parquet")
    df = u.merge(c[["session", "symbol", "F1_950", "f1_ts_950", "earn_bad_950", "earn_good_950", "F3_950", "news_live", "f3_ts_950"]],
                 on=["session", "symbol"], validate="one_to_one")
    assert df.session.min() >= "2026-06-01"
    cal = pd.read_csv(os.path.join(ROOT, "research", "earnings_cal_1222", "earnings_calendar.csv"))
    assert cal.event_ts_et.min() >= "2026-04-29"
    cal = cal.drop_duplicates(["symbol", "event_ts_et"])
    df = df.merge(cal[["symbol", "event_ts_et", "timing", "reaction_date", "n_cand_sessions", "picked_by", "vol_confirmed", "react_vol_ratio"]],
                  left_on=["symbol", "f1_ts_950"], right_on=["symbol", "event_ts_et"], how="left")
    f1 = df[df.F1_950]
    res["calendar"] = {"events": int(len(cal)), "events_multi_candidate": int((cal.n_cand_sessions > 1).sum()),
                       "picked_by": cal.picked_by.str.split("+").str[0].value_counts().to_dict(),
                       "F1_rows": int(len(f1)), "F1_rows_joined": int(f1.n_cand_sessions.notna().sum()),
                       "F1_rows_multi_candidate": int((f1.n_cand_sessions > 1).sum()),
                       "F1_rows_vol_confirmed": int((f1.vol_confirmed == True).sum()),  # noqa: E712
                       "F1_rows_reaction_date_is_session": int((f1.reaction_date == f1.session).sum()),
                       "F1_rows_by_timing": f1.timing.value_counts().to_dict()}
    # ---- the calendar's mark, split by how the event day was chosen ----
    df["F1_single"] = df.F1_950 & (df.n_cand_sessions == 1)
    df["F1_multi"] = df.F1_950 & (df.n_cand_sessions > 1)
    df["bad_single"] = df.earn_bad_950 & (df.n_cand_sessions == 1)
    df["bad_multi"] = df.earn_bad_950 & (df.n_cand_sessions > 1)
    res["F1_calendar"] = {k: prec(df, k) for k in ("F1_950", "F1_single", "F1_multi")}
    res["B1_calendar"] = {k: b1(df, k) for k in ("earn_bad_950", "bad_single")}
    res["B1_calendar"]["bad_multi_levels"] = {"n": int(df.bad_multi.sum()), "in_D25_pct": round(100 * df[df.bad_multi].y_dn950.mean(), 2),
                                             "in_U25_pct": round(100 * df[df.bad_multi].y_up950.mean(), 2)}
    # ---- decision-time rebuild from raw headlines ----
    nw = pd.read_parquet(f"{S}/news_all.parquet", columns=["id", "created_at", "updated_at", "symbol", "n_symbols", "headline"])
    assert nw.created_at.min() >= pd.Timestamp("2026-04-29", tz="UTC")
    names = pd.read_csv(os.path.join(ROOT, "research", "explorer", "2026-12-26-B-tradable-shorts", "results", "classes.csv"),
                        usecols=["symbol", "name"]).drop_duplicates("symbol")
    toks = {s: BC.name_tokens(n) for s, n in zip(names.symbol.astype(str), names.name)}
    h = nw.headline.fillna("")
    is_e = np.array([bool(BC.REPORT.search(x) and BC.PERIOD_RX.search(x) and not BC.NOT_EVENT.search(x)) for x in h])
    E = nw[is_e].copy()
    E["ok"] = [s in toks and BC.name_ok(x, s, toks[s]) for x, s in zip(E.headline.fillna(""), E.symbol.astype(str))]
    res["rebuild"] = {"news_items": int(nw.id.nunique()), "n_symbols_values": nw.n_symbols.value_counts().head(4).to_dict(),
                      "results_headlines": int(is_e.sum()), "name_matched": int(E.ok.sum())}
    E = E[E.ok].copy()
    E["ts"] = E.created_at.dt.tz_convert("America/New_York").dt.tz_localize(None)
    E = E.sort_values(["symbol", "ts"])
    E["gap_days"] = E.groupby("symbol").ts.diff().dt.total_seconds() / 86400
    st = pd.read_csv(f"{RUN}/build/sessions.csv", dtype=str)
    packs = sorted(st.session)
    hi = np.array([np.datetime64(f"{s}T09:50:00") for s in packs]); lo = np.array([np.datetime64("1970-01-01")] + [np.datetime64(f"{s}T16:00:00") for s in packs[:-1]])
    t = E.ts.to_numpy().astype("datetime64[s]")
    i = np.searchsorted(hi, t, side="right"); ok = (i < len(hi)); ii = np.minimum(i, len(hi) - 1); ok &= t >= lo[ii]
    E["session"] = np.where(ok, np.array(packs, dtype=object)[ii], "")
    # causal first-in-45-days: the cluster rule of the calendar, applied forward only (a headline starts a cluster when
    # no cluster start lies < 45 days before it)
    first = []
    for s, g in E.groupby("symbol"):
        start = None
        for r in g.itertuples():
            if start is None or (r.ts - start).days >= 45:
                start = r.ts; first.append(True)
            else:
                first.append(False)
    E["first45"] = first
    W = E[E.session != ""]
    k_any = set(zip(W.symbol, W.session)); k_first = set(zip(W[W.first45].symbol, W[W.first45].session))
    key = list(zip(df.symbol, df.session))
    df["F1c"] = [k in k_any for k in key]; df["F1first"] = [k in k_first for k in key]
    df["badc"] = df.F1c & (df.c950 < df.prev_close); df["badfirst"] = df.F1first & (df.c950 < df.prev_close)
    df["goodc"] = df.F1c & (df.c950 > df.prev_close)
    res["rebuild"].update({"F1c_rows": int(df.F1c.sum()), "F1first_rows": int(df.F1first.sum()),
                           "calendar_F1_also_F1c": int((df.F1_950 & df.F1c).sum()), "calendar_F1_not_F1c": int((df.F1_950 & ~df.F1c).sum()),
                           "F1c_not_calendar": int((df.F1c & ~df.F1_950).sum())})
    df["F1c_not_cal"] = df.F1c & ~df.F1_950
    res["F1_decision_time"] = {k: prec(df, k) for k in ("F1c", "F1first", "F1c_not_cal")}
    res["B1_decision_time"] = {k: b1(df, k) for k in ("badc", "badfirst")}
    # volume of the marked session against the name's prior 20-row mean: what the calendar's pick selected on
    with np.errstate(all="ignore"):
        df["vr_today"] = df.today_volume / df.volm20_prev
    res["median_full_day_volume_ratio"] = {k: round(float(df.loc[df[k], "vr_today"].median()), 2) for k in ("F1_950", "F1_single", "F1_multi", "F1c", "F1c_not_cal")}
    # ---- by era (back-filled stamps before 2026-10-19) and tier ----
    for nm, m in (("backfilled_sessions_lt_2026-10-19", ~df.news_live), ("live_ingested_sessions", df.news_live)):
        d = df[m]
        res[nm] = {"sessions": int(d.session.nunique()), "F1_950": prec(d, "F1_950"), "F1c": prec(d, "F1c"), "F1first": prec(d, "F1first"),
                   "B1_cal": b1(d, "earn_bad_950"), "B1_badc": b1(d, "badc"),
                   "F3": prec(d, "F3_950")}
    # ---- stale prior close on sessions that follow an excluded pack ----
    aft = [packs[i + 1] for i, s in enumerate(packs[:-1]) if st.set_index("session").good[s] != "True"]
    d = df[df.session.isin(aft)]
    res["sessions_after_excluded_pack"] = {"sessions": sorted(d.session.unique().tolist()), "rows": int(len(d)), "F1_rows": int(d.F1_950.sum()),
                                           "bad_marks": int(d.earn_bad_950.sum()), "rows_prev_is_lag1_false": int((~d.prev_is_lag1).sum())}
    res["B1_without_those_sessions"] = b1(df[~df.session.isin(aft)], "earn_bad_950")
    # ---- stamps: grid, late arrivals (id order against stamp order), edits ----
    n1 = nw.drop_duplicates("id").sort_values("id")
    ts = n1.created_at
    live = ts >= pd.Timestamp("2026-10-19 01:00", tz="UTC")
    sec = (ts.dt.minute % 30) * 60 + ts.dt.second
    res["stamps"] = {"items": int(len(n1)), "share_within_3min_after_half_hour": round(float((sec <= 180).mean()), 4),
                     "share_updated_ne_created": round(float((n1.updated_at != n1.created_at).mean()), 4)}
    for nm, m in (("backfill_era", ~live), ("live_era", live)):
        x = n1[m]
        cm = x.created_at.cummax().shift()
        late = (cm - x.created_at).dt.total_seconds().fillna(0)
        res["stamps"][nm] = {"items": int(len(x)), "id_min": int(x.id.min()), "id_max": int(x.id.max()),
                             "items_stamped_more_than_30min_before_an_earlier_id": int((late > 1800).sum()),
                             "share": round(float((late > 1800).mean()), 5)}
    # F3 marks whose latest stamp sits in the 09:30..09:49 batch (availability 19-73 s after the stamp: KH-02)
    f3 = df[df.F3_950]
    same = f3.f3_ts_950.str[:10] == f3.session
    res["stamps"]["F3_rows"] = int(len(f3))
    res["stamps"]["F3_latest_stamp_same_day_0930_0949"] = int((same & (f3.f3_ts_950.str[11:16] >= "09:30")).sum())
    res["stamps"]["F3_latest_stamp_same_day_0936_0949"] = int((same & (f3.f3_ts_950.str[11:16] >= "09:36")).sum())
    res["stamps"]["F3_latest_stamp_same_day_0945_0949"] = int((same & (f3.f3_ts_950.str[11:16] >= "09:45")).sum())
    f1s = df[df.F1_950]; same1 = f1s.f1_ts_950.str[:10] == f1s.session
    res["stamps"]["F1_rows_stamp_same_day_0930_0949"] = int((same1 & (f1s.f1_ts_950.str[11:16] >= "09:30")).sum())
    # a mark that needs the 09:30 batch: drop it and re-read precision (is the fact carried by late stamps?)
    df["F3_pre0930"] = df.F3_950 & ~((df.f3_ts_950.str[:10] == df.session) & (df.f3_ts_950.str[11:16] >= "09:30"))
    df["F3_only_0930batch"] = df.F3_950 & ~df.F3_pre0930
    res["F3_split_by_latest_stamp"] = {k: {a: b for a, b in prec(df[df.news_live], k).items() if a != "per_session"} for k in ("F3_950", "F3_pre0930", "F3_only_0930batch")}
    json.dump(res, open(f"{OUT}/03_catalyst.json", "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
