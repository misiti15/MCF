"""GW16: SPY 1-min SIP bars (Alpaca GET) 2024-09-16..2026-12-31, locked block 2024-11-01..2025-02-28 EXCLUDED from the
request; per-session ranges. python -I spy.py <workdir>. Educational only - not financial advice."""
import json, os, sys, time, urllib.request, urllib.parse
from pathlib import Path
import pandas as pd
W = Path(sys.argv[1]); f = W / "spy1m.parquet"
if not f.exists():
    H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    rows = []
    for a, b in [("2024-09-16", "2024-10-31"), ("2025-03-01", "2026-12-31")]:
        tok = None
        while True:
            q = {"symbols": "SPY", "timeframe": "1Min", "start": a + "T13:00:00Z", "end": b + "T22:00:00Z", "limit": 10000, "feed": "sip", "adjustment": "raw"}
            if tok: q["page_token"] = tok
            d = json.load(urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=H), timeout=60))
            rows += [{"ts": x["t"], "o": x["o"], "h": x["h"], "l": x["l"], "c": x["c"]} for x in d["bars"].get("SPY", [])]
            tok = d.get("next_page_token")
            if not tok: break
            time.sleep(0.15)
    x = pd.DataFrame(rows); x["ts"] = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York"); x.to_parquet(f)
x = pd.read_parquet(f); x["d"] = x.ts.dt.strftime("%Y-%m-%d"); x["hm"] = x.ts.dt.strftime("%H:%M")
assert not ((x.d >= "2024-11-01") & (x.d <= "2025-02-28")).any()
x = x[(x.hm >= "09:30") & (x.hm <= "15:59")]
rows = []
for d, g in x.groupby("d"):
    if len(g) < 150: continue
    half = g.hm.max() < "14:00"
    end = "12:55" if half else "15:55"
    c949 = g[g.hm <= "09:49"].c.iloc[-1]; a = g[(g.hm >= "09:50") & (g.hm <= end)]; b = g[g.hm <= end]
    o930 = g[g.hm >= "09:30"].o.iloc[0]
    c1300 = g[g.hm <= "12:59"].c.iloc[-1]; cl = b.c.iloc[-1]
    rows.append({"date": d, "half": half, "rng950": (a.h.max() - a.l.min()) / c949 * 100, "rng930": (b.h.max() - b.l.min()) / o930 * 100,
                 "ret950": (cl / c949 - 1) * 100, "ret_pm": (cl / c1300 - 1) * 100, "c949": c949})
R = pd.DataFrame(rows); R.to_csv(W / "spy_days.csv", index=False)
print(len(R), R.tail(3).round(3).to_string())
