"""GW14 earnings-calendar refresh (research only, GET only). Educational only - not financial advice.

No forward calendar host is reachable from the research container (api.nasdaq.com and Yahoo are blocked), so this
builds a PROJECTED calendar for 2027-01-04..2027-02-27 from data the repo already holds:
  1. Yahoo forward rows already in the snapshot (as of 2026-10-11)                       -> basis "yf_forward"
  2. each symbol's Q4 report one year earlier (2026-01-05..2026-03-26) + 364 days,
     same weekday, same bmo/amc session                                                  -> basis "proj_364"
Fresh eligibility (price, 20-day dollar volume, easy-to-borrow) comes from Alpaca GET (assets + daily bars).
The same projection is back-checked on the three earlier 2026 seasons (never touching 2024-11-01..2025-02-28).
Usage: python build.py <out_dir>
"""
from __future__ import annotations
import json, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
EARN = Path("/home/user/MCF/research/bdi/earnings/data/earnings_yf.parquet")   # = origin/research-data 4b0ffae9 (2026-10-11)
UNIV = Path("/home/user/MCF/data/universe.csv")
META = Path("/home/user/MCF/research/swarm1010/w3_daily/assets_meta.csv")
LOCK = ("2024-11-01", "2025-02-28")
W0, W1 = "2027-01-04", "2027-02-27"
HOL = {"2027-01-01", "2027-01-18", "2027-02-15", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
       "2026-11-26", "2026-12-25", "2026-01-19", "2026-02-16", "2026-01-01"}
SNAP_ASOF = "2026-10-11"


def is_sess(d): return d.weekday() < 5 and d.strftime("%Y-%m-%d") not in HOL
def next_sess(d, strict):
    d = d + pd.Timedelta(days=1) if strict else d
    while not is_sess(d): d += pd.Timedelta(days=1)
    return d
def reaction(date, session):                       # GW7 / ULT-28: bmo -> same session, amc -> next session
    return next_sess(pd.Timestamp(date), session == "amc")


def project(e, src0, src1, shift=364):
    a = e[(e.date >= src0) & (e.date <= src1) & e.session.isin(["bmo", "amc"]) & e.eps_reported.notna()].sort_values("date").drop_duplicates("symbol", keep="last")
    p = a[["symbol", "session"]].copy()
    p["anchor_date"] = a.date.dt.strftime("%Y-%m-%d")
    p["date"] = [next_sess(d + pd.Timedelta(days=shift), False) for d in a.date]
    return p


def backcheck(e):
    """Project a season from the same season one year earlier; compare with what the snapshot records."""
    rows = []
    for name, s0, s1, t0, t1 in [("Apr-Jun 2026", "2025-04-01", "2025-06-26", "2026-03-31", "2026-06-25"),
                                 ("Jul-Sep 2026", "2025-07-01", "2025-09-25", "2026-06-30", "2026-09-24")]:
        assert s0 > LOCK[1]
        p = project(e, s0, s1)
        act = e[(e.date >= pd.Timestamp(t0) - pd.Timedelta(days=45)) & (e.date <= pd.Timestamp(t1) + pd.Timedelta(days=45))
                & e.session.isin(["bmo", "amc"])]
        m = p.merge(act[["symbol", "date", "session"]], on="symbol", suffixes=("_p", "_a"))
        m["diff"] = (m.date_a - m.date_p).dt.days
        m = m.loc[m["diff"].abs().groupby(m.symbol).idxmin()]
        wk_p = m.date_p.dt.to_period("W-SUN"); wk_a = m.date_a.dt.to_period("W-SUN")
        cp, ca = wk_p.value_counts().sort_index(), wk_a.value_counts().sort_index()
        idx = cp.index.union(ca.index); cp, ca = cp.reindex(idx, fill_value=0), ca.reindex(idx, fill_value=0)
        big = ca >= 20
        rows.append(dict(season=name, projected=len(p), matched=len(m), match_pct=round(float(100 * len(m) / len(p)), 1),
                         same_day_pct=round(float(100 * (m["diff"] == 0).mean()), 1),
                         within_2d_pct=round(float(100 * (m["diff"].abs() <= 2).mean()), 1),
                         same_week_pct=round(float(100 * (wk_p == wk_a).mean()), 1),
                         within_7d_pct=round(float(100 * (m["diff"].abs() <= 7).mean()), 1),
                         median_diff_days=float(m["diff"].median()),
                         session_same_pct=round(float(100 * (m.session_p == m.session_a).mean()), 1),
                         weekly_count_abs_err_pct_busy_weeks=round(float(100 * ((cp - ca).abs()[big] / ca[big]).mean()), 1),
                         weekly=[dict(week=str(i.start_time.date()), projected=int(cp[i]), actual=int(ca[i])) for i in idx if max(cp[i], ca[i]) >= 5]))
    return rows


def alpaca_elig(syms):
    """Today's easy-to-borrow flag and last close / 20-session dollar volume. GET only."""
    from alpaca.trading.client import TradingClient
    from alpaca.data.historical import StockHistoricalDataClient
    from alpaca.data.requests import StockBarsRequest
    from alpaca.data.timeframe import TimeFrame
    k, s = os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"]
    assets = {a.symbol: a for a in TradingClient(k, s, paper=True).get_all_assets()}
    dc = StockHistoricalDataClient(k, s)
    parts = []
    for i in range(0, len(syms), 200):
        req = StockBarsRequest(symbol_or_symbols=syms[i:i + 200], timeframe=TimeFrame.Day,
                               start=pd.Timestamp("2026-11-25", tz="UTC"), end=pd.Timestamp("2027-01-01", tz="UTC"),
                               feed=os.environ.get("ALPACA_DATA_FEED", "sip"))
        df = dc.get_stock_bars(req).df
        if len(df): parts.append(df.reset_index())
    b = pd.concat(parts, ignore_index=True)
    b["dv"] = b.close * b.volume
    g = b.sort_values("timestamp").groupby("symbol")
    el = pd.DataFrame({"last_close": g.close.last(), "adv20": g.dv.apply(lambda x: x.tail(20).mean()),
                       "last_bar": g.timestamp.last().dt.strftime("%Y-%m-%d")}).reset_index()
    el["etb_now"] = [bool(getattr(assets.get(x), "easy_to_borrow", False)) for x in el.symbol]
    el["shortable_now"] = [bool(getattr(assets.get(x), "shortable", False)) for x in el.symbol]
    el["tradable_now"] = [bool(getattr(assets.get(x), "tradable", False)) for x in el.symbol]
    return el


def main():
    e = pd.read_parquet(EARN)
    assert not e.date.between(*LOCK).any(), "locked-block rows in the snapshot"
    u = pd.read_csv(UNIV); meta = pd.read_csv(META)
    etf = set(meta.loc[meta.is_etf.astype(str).str.lower() == "true", "symbol"])
    have = set(e.symbol)
    # ---- calendar
    fwd = e[(e.date >= W0) & (e.date <= W1)][["symbol", "date", "session", "hour_et"]].copy()
    # Yahoo's future rows were fetched in October (EDT): 16:00 EDT shows as 15:00 EST, so 15:00 = after the close
    fwd.loc[fwd.hour_et.between(15, 15.99), "session"] = "amc"
    fwd = fwd[fwd.session.isin(["bmo", "amc"])].drop(columns="hour_et")
    fwd["basis"] = "yf_forward"; fwd["anchor_date"] = ""
    p = project(e, "2026-01-05", "2026-03-26"); p["basis"] = "proj_364"
    # a symbol that already reported its Oct-Dec-quarter... (off-cycle reporters: the Yahoo Nov/Dec 2026 rows are a
    # different fiscal quarter, so they do not remove a Jan/Feb projection)
    p = p[~p.symbol.isin(fwd.symbol)]
    cal = pd.concat([fwd, p[["symbol", "date", "session", "basis", "anchor_date"]]], ignore_index=True)
    # 3. company-announced dates parsed from Alpaca news (news_dates.csv) override both; names outside the
    #    snapshot are added when they are in data/universe.csv. Session: the release text, else the symbol's usual one.
    nd_path = OUT / "news_dates.csv"
    newscheck = {}
    if nd_path.exists():
        nd = pd.read_csv(nd_path, keep_default_na=False)
        nd = nd[nd.symbol.isin(set(u.symbol))].copy()
        # Alpaca news tickers can be foreign listings that collide with a US symbol (e.g. a London "EOG"): keep a row
        # only when the first word of the universe.csv company name appears in the headline
        nm = dict(zip(u.symbol, u.name.astype(str)))
        def same_company(sym, head):
            w = [x for x in re.sub(r"[^a-z0-9 ]", " ", nm[sym].lower()).split() if x not in ("the", "inc", "corp")]
            h = re.sub(r"[^a-z0-9 ]", " ", head.lower())
            return bool(w) and (w[0] in h.split() or w[0] in h.replace(" ", ""))
        ok = [same_company(sy, hd) for sy, hd in zip(nd.symbol, nd.headline)]
        dropped_names = nd.loc[[not x for x in ok], "symbol"].tolist()
        nd = nd[ok].copy()
        nd["date"] = pd.to_datetime(nd.report_date)
        hist = e[e.session.isin(["bmo", "amc"]) & (e.date >= "2025-03-01") & (e.date <= SNAP_ASOF)]
        usual = hist.groupby("symbol").session.agg(lambda x: x.value_counts().index[0])
        nd["session"] = [sn or usual.get(sy, "unknown") for sy, sn in zip(nd.symbol, nd.session_news)]
        nd["basis"] = "news_announced"; nd["anchor_date"] = nd.announced
        old = cal[cal.symbol.isin(nd.symbol)].merge(nd[["symbol", "date", "session"]], on="symbol", suffixes=("_p", "_n"))
        allp = pd.concat([fwd, p[["symbol", "date", "session", "basis", "anchor_date"]]]).merge(
            nd[["symbol", "date", "session"]], on="symbol", suffixes=("_p", "_n"))
        df_ = (allp.date_n - allp.date_p).dt.days
        wkp, wkn = allp.date_p.dt.to_period("W-SUN"), allp.date_n.dt.to_period("W-SUN")
        known = allp.session_n != "unknown"
        newscheck = dict(news_rows_dropped_name_mismatch=dropped_names, news_names_in_universe=int(len(nd)), news_names_in_snapshot=int(nd.symbol.isin(have).sum()),
                         news_names_new=int((~nd.symbol.isin(have)).sum()), compared=int(len(allp)),
                         same_day_pct=round(float(100 * (df_ == 0).mean()), 1),
                         within_2d_pct=round(float(100 * (df_.abs() <= 2).mean()), 1),
                         same_week_pct=round(float(100 * (wkp == wkn).mean()), 1),
                         within_7d_pct=round(float(100 * (df_.abs() <= 7).mean()), 1),
                         median_diff_days=float(df_.median()),
                         session_stated_in_news=int((nd.session_news != "").sum()),
                         snapshot_names_news_says_in_window_but_projection_missed=int((nd.symbol.isin(have) & ~nd.symbol.isin(allp.symbol)).sum()))
        cal = pd.concat([cal[~cal.symbol.isin(nd.symbol)], nd[["symbol", "date", "session", "basis", "anchor_date"]]], ignore_index=True)
    cal = cal[(cal.date >= W0) & (cal.date <= W1)].copy()
    cal["reaction_day"] = [reaction(d, s) for d, s in zip(cal.date, cal.session)]
    el = alpaca_elig(sorted(cal.symbol.unique()))
    cal = cal.merge(el, on="symbol", how="left").merge(
        u[["symbol", "easy_to_borrow", "tier"]].rename(columns={"easy_to_borrow": "etb_universe_csv"}), on="symbol", how="left")
    cal["etb_now"] = cal.etb_now.fillna(False).astype(bool)
    cal["gw7_eligible"] = (cal.last_close >= 10) & (cal.adv20 >= 30e6)          # GW7: prev close >= $10, ADV >= $30M
    cal["week"] = cal.reaction_day.dt.to_period("W-SUN").apply(lambda x: x.start_time.strftime("%Y-%m-%d"))
    cal["report_date"] = cal.date.dt.strftime("%Y-%m-%d"); cal["reaction_day"] = cal.reaction_day.dt.strftime("%Y-%m-%d")
    cal = cal.sort_values(["reaction_day", "symbol"])
    cols = ["symbol", "report_date", "session", "reaction_day", "week", "basis", "anchor_date", "last_close", "adv20",
            "etb_now", "shortable_now", "etb_universe_csv", "tier", "gw7_eligible"]
    cal[cols].to_csv(OUT / "earnings_cal_2027Q1_projected.csv", index=False, float_format="%.4g")
    # ---- weekly counts
    wk = cal.groupby("week").agg(names=("symbol", "nunique"), bmo=("session", lambda x: int((x == "bmo").sum())),
                                 time_unknown=("session", lambda x: int((x == "unknown").sum())),
                                 news_announced=("basis", lambda x: int((x == "news_announced").sum())),
                                 amc_prior_close=("session", lambda x: int((x == "amc").sum())),
                                 etb=("etb_now", "sum"), gw7_eligible=("gw7_eligible", "sum"),
                                 gw7_eligible_etb=("etb_now", lambda x: int((x & cal.loc[x.index, "gw7_eligible"]).sum())),
                                 yf_forward=("basis", lambda x: int((x == "yf_forward").sum())),
                                 sessions=("reaction_day", "nunique")).reset_index()
    wk["etb"] = wk.etb.astype(int); wk["gw7_eligible"] = wk.gw7_eligible.astype(int)
    wk["exp_bigdn_trades_1p9pct"] = (0.019 * wk.gw7_eligible).round(1)     # GW7: ~1.9% of eligible events trigger EG-BIGDN
    wk.to_csv(OUT / "weekly_counts.csv", index=False)
    # ---- coverage
    stock_univ = u[~u.symbol.isin(etf)]
    cov = dict(snapshot_asof=SNAP_ASOF, snapshot_symbols=len(have), universe_csv=len(u),
               universe_core=int((u.tier == "core").sum()),
               lab_symbols_non_etf=int(len(meta) - len(etf)),
               snapshot_share_of_universe_pct=round(float(100 * u.symbol.isin(have).mean()), 1),
               snapshot_share_of_universe_adv_pct=round(float(100 * u.loc[u.symbol.isin(have), "adv"].sum() / u.adv.sum()), 1),
               snapshot_share_of_core_pct=round(float(100 * u.loc[u.tier == "core", "symbol"].isin(have).mean()), 1),
               univ_adv30m_px10=int(((u.adv >= 30e6) & (u.price >= 10)).sum()),
               univ_adv30m_px10_in_snapshot=int(((u.adv >= 30e6) & (u.price >= 10) & u.symbol.isin(have)).sum()),
               calendar_names=int(cal.symbol.nunique()), yf_forward_rows=int((cal.basis == "yf_forward").sum()),
               projected_rows=int((cal.basis == "proj_364").sum()),
               snapshot_symbols_without_a_row=int(len(have - set(cal.symbol))),
               no_alpaca_bar=int(cal.last_close.isna().sum()))
    res = dict(coverage=cov, news_vs_projection=newscheck, backcheck=backcheck(e), weekly=wk.to_dict("records"))
    (OUT / "summary.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(cov, indent=1)); print(newscheck); print(wk.to_string(index=False))
    for b in res["backcheck"]: print({k: v for k, v in b.items() if k != "weekly"})


if __name__ == "__main__":
    main()
