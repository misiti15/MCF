"""Live cross-check (labelled; not a pass leg): the two pre-registered CWT05 gates (SPY from its 09:30 open at the entry
minute > -0.3% / >= 0) applied to the parent's LIVE trades. SPY 1-minute bars: stored cache to 12-03 + ONE single-symbol
GET (SIP, RTH) for 12-04..12-24; keys from env, never logged. spy_fo = (last completed 1-minute close / 09:30 open - 1) x 100,
the lab context definition. Usage: python spy_xcheck.py lots.parquet CACHE_DIR OUT.json. Educational only - not financial advice."""
import json, os, sys
import pandas as pd, requests
LOTS, CACHE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TZ = "America/New_York"
old = pd.read_parquet(f"{CACHE}/SPY.parquet"); old.index = pd.DatetimeIndex(old.index).tz_convert(TZ)
old = old[old.index >= "2026-10-09"][["open", "close"]]
s = requests.Session(); s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
prm = {"symbols": "SPY", "timeframe": "1Min", "start": "2026-12-04T00:00:00Z", "end": "2026-12-25T00:00:00Z", "feed": "sip", "adjustment": "split", "limit": 10000}
rows, nreq = [], 0
while True:
    r = s.get("https://data.alpaca.markets/v2/stocks/bars", params=prm, timeout=60); r.raise_for_status(); nreq += 1
    j = r.json(); rows += (j.get("bars") or {}).get("SPY", [])
    if not j.get("next_page_token"): break
    prm["page_token"] = j["next_page_token"]
new = pd.DataFrame({"open": [x["o"] for x in rows], "close": [x["c"] for x in rows]}, index=pd.DatetimeIndex([x["t"] for x in rows]).tz_convert(TZ))
b = pd.concat([old, new]).sort_index(); b = b[~b.index.duplicated()]
b = b.between_time("09:30", "15:59")
print("requests", nreq, "new bars", len(new), "sessions", new.index.normalize().nunique())
t = pd.read_parquet(LOTS).drop_duplicates(["strategy", "symbol", "date", "entry_et"])
x = t[t.strategy == "CWT05-flush-m075-v3-long"].copy()
def fo(r):
    d = b[b.index.normalize() == pd.Timestamp(r.date, tz=TZ)]
    e = pd.Timestamp(r.entry_et, tz=TZ)
    done = d[d.index < e.floor("min")]          # bars completed before the entry minute
    return round((done.close.iloc[-1] / d.open.iloc[0] - 1) * 100, 3) if len(done) and len(d) else None
x["spy_fo"] = x.apply(fo, axis=1)
def st(g):
    return dict(n=int(len(g)), total=round(float(g.r.sum()), 2), avg=round(float(g.r.mean()), 3) if len(g) else None)
res = {}
for name, lo, hi in [("ALL live 10-12..12-17", "2026-10-12", "2026-12-31"), ("FIT live ..11-10", "2026-10-12", "2026-11-10"),
                     ("CHECK live 11-11..12-17", "2026-11-11", "2026-12-31"), ("after stored bars 12-04..12-17", "2026-12-04", "2026-12-31")]:
    g = x[(x.date >= lo) & (x.date <= hi)]
    res[name] = dict(parent=st(g), WB1_skip_spy_le_m03=st(g[g.spy_fo > -0.3]), WB2_spy_ge_0=st(g[g.spy_fo >= 0]), no_spy=int(g.spy_fo.isna().sum()))
    print(name, res[name])
res["trades"] = x[["date", "symbol", "entry_et", "r", "spy_fo", "exit_reason", "account"]].round(3).to_dict("records")
json.dump(res, open(OUT, "w"), indent=1, default=str)
