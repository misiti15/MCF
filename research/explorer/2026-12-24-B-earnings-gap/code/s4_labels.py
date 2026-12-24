"""Step 4, outcome-blind labels: corporate-action ex-dates, and the earnings label per gap event (PREREG V5 / V6 definition).
Writes corp.parquet, earn.parquet. Usage: EG_DATA=<dir> python s4_labels.py. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd, net
D = os.environ["EG_DATA"]; ROOT = os.path.dirname(os.path.abspath(__file__)) + "/../../../.."
T = pd.read_parquet(D + "/signals.parquet"); T = T[(T.rv15 >= 3) & (T.hold | T.fail)]; L = pd.read_parquet(D + "/cal.parquet").date.tolist(); PREV = dict(zip(L[1:], L[:-1]))
def corp():
    out = []; W = [(f"{y}-{a}", f"{y}-{b}") for y in range(2016, 2027) for a, b in (("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30"), ("10-01", "12-31"))]
    for a, b in W:
        if "2024-10-01" == a: b = "2024-10-31"
        if a == "2025-01-01": a = "2025-03-01"
        p = dict(types="spin_off,forward_split,reverse_split,unit_split,stock_dividend", start=a, end=b, limit=1000)
        while True:
            j = net.get("https://data.alpaca.markets/v1/corporate-actions", p)
            for k, v in j["corporate_actions"].items():
                for x in v:
                    for s in {x.get("symbol"), x.get("source_symbol"), x.get("new_symbol"), x.get("old_symbol")} - {None}: out.append((s, x.get("ex_date"), k))
            p["page_token"] = j.get("next_page_token")
            if not p["page_token"]: break
    return pd.DataFrame(out, columns=["sym", "day", "what"]).drop_duplicates(["sym", "day"])
def cal():
    """One table: source, sym, date, when (pre / post / mid / none)."""
    n = pd.read_parquet(D + "/earnings_cal.parquet"); n = pd.DataFrame(dict(src="nasdaq", sym=n.symbol, date=n.date.dt.strftime("%Y-%m-%d"), when=n.time.map({"time-pre-market": "pre", "time-after-hours": "post"}).fillna("none")))
    y = pd.read_parquet(D + "/earnings_yf.parquet"); y = pd.DataFrame(dict(src="yahoo", sym=y.symbol, date=pd.to_datetime(y.date).dt.strftime("%Y-%m-%d"), when=y.session.map({"bmo": "pre", "amc": "post", "dmh": "mid"}).fillna("none")))
    w = pd.read_csv(ROOT + "/research/earnings_cal_1222/earnings_calendar.csv"); t = pd.to_datetime(w.event_ts_et)
    w = pd.DataFrame(dict(src="news", sym=w.symbol, date=t.dt.strftime("%Y-%m-%d"), when=w.timing.map({"BMO": "pre", "AMC": "post", "INTRADAY": "mid"}).fillna("post")))
    c = pd.concat([y, n, w]); assert not c.date.between("2024-11-01", "2025-02-28").any(), "locked"; return c
if __name__ == "__main__":
    if not os.path.exists(D + "/corp.parquet"): corp().to_parquet(D + "/corp.parquet")
    c = cal(); G = {k: g for k, g in c.groupby("sym")}; R = []
    for d, s in zip(T.day, T.sym):
        g = G.get(s); lab, src = "unknown", ""
        if g is not None:
            p = PREV[d]; near = g[(g.date <= d) & (g.date >= p)]                       # weekend dates between the two sessions count as after the earlier close
            ok = near[((near.date == d) & near.when.isin(["pre", "none"])) | ((near.date == p) & near.when.isin(["post", "none"])) | ((near.date > p) & (near.date < d))]
            timed = near[near.when != "none"]
            if len(timed): ok = ok[ok.when != "none"]                                  # a timed report beats an untimed row for the same event
            if len(ok): lab, src = "earnings", ok.src.iloc[0]
            else:
                a, b = str((pd.Timestamp(d) - pd.Timedelta(days=120)).date()), str((pd.Timestamp(d) + pd.Timedelta(days=120)).date())
                for q, h in g.groupby("src"):
                    if ((h.date >= a) & (h.date < d)).any() and ((h.date > d) & (h.date <= b)).any() and not len(near): lab, src = "not", q
        R.append((d, s, lab, src))
    E = pd.DataFrame(R, columns=["day", "sym", "earn", "earn_src"]); E.to_parquet(D + "/earn.parquet"); v = T.merge(E, on=["day", "sym"]); v = v[(v.rv15 >= 5) & v.hold]
    print("corp rows", len(pd.read_parquet(D + "/corp.parquet"))); print(pd.crosstab(v.day.str[:4], v.earn))
