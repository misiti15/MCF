"""A15 build: SPY 1-minute bars 09:30-09:49 + official daily bars -> the 09:50 tag per session (mcf.report.c3score.day_type, unchanged).
GET only; the locked block 2024-11-01..2025-02-28 is never requested. Educational only - not financial advice."""
import os, sys, time, json, urllib.request, urllib.parse
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../.."))
from mcf.report.c3score import day_type
HERE = os.path.dirname(os.path.abspath(__file__))
HD = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
def bars(tf, a, b):
    assert b < "2024-11-01" or a >= "2025-03-01"
    out, tok = [], None
    while True:
        q = dict(symbols="SPY", timeframe=tf, start=a, end=b, limit=10000, feed="sip", adjustment="raw")
        if tok: q["page_token"] = tok
        r = json.load(urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=HD), timeout=60))
        out += r["bars"].get("SPY", []); tok = r.get("next_page_token"); time.sleep(1.1)
        if not tok: return pd.DataFrame(out)
rows = []
HALF = {"2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
for a, b in (("2024-09-16", "2024-10-31T23:59:00Z"), ("2025-03-03", "2026-12-25T00:00:00Z")):
    d = bars("1Day", a, b); d["date"] = pd.to_datetime(d.t).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    m = bars("1Min", a, b); m.index = pd.to_datetime(m.t).dt.tz_convert("America/New_York")
    m = m.rename(columns=dict(o="open", h="high", l="low", c="close")); hm = m.index.hour * 60 + m.index.minute
    m = m[(hm >= 570) & (hm < 960)]; g = dict(list(m.groupby(m.index.strftime("%Y-%m-%d"))))
    pc = None
    for r in d.itertuples():
        x = g.get(r.date)
        if pc and x is not None:
            if r.date in HALF: x = x[x.index.hour < 13]
            e = x[(x.index.hour * 60 + x.index.minute) < 590]; o = float(x.open.iloc[0])
            rows.append(dict(date=r.date, tag=day_type(x, pc), bars_to_0950=len(e), session_bars=len(x), gap_pct=(o / pc - 1) * 100, drift_pct=(e.close.iloc[-1] / o - 1) * 100,
                             range_0950_pct=(e.high.max() / e.low.min() - 1) * 100, after_0950_pct=(x.close.iloc[-1] / e.close.iloc[-1] - 1) * 100, oc_pct=(x.close.iloc[-1] / o - 1) * 100))
        pc = r.c
t = pd.DataFrame(rows).round(4); t.to_csv(f"{HERE}/spy_tags.csv", index=False)
print(len(t), t.tag.nunique(), t[t.session_bars < 385][["date", "session_bars"]].to_string())
