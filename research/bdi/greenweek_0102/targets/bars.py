"""GW10 step 2: per-day 1-min bars for traded symbols + SPY/QQQ from the stored packs (Releases bars-2026-12, REST
download, pack deleted after extraction); partial packs (< 380 SPY bars) re-pulled from Alpaca GET for the needed symbols.
Usage: python -I <this> <lots.parquet> <workdir>. Educational only - not financial advice."""
import json, os, subprocess, sys, time, urllib.request, urllib.parse
from pathlib import Path
import pandas as pd
L, W = sys.argv[1], Path(sys.argv[2])
T = pd.read_parquet(L)
assets = dict(l.split() for l in open(W / "assets.txt"))
out = W / "bars"; out.mkdir(exist_ok=True)

def alpaca(syms, day):
    rows, H = [], {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    for i in range(0, len(syms), 100):
        tok = None
        while True:
            q = {"symbols": ",".join(syms[i:i + 100]), "timeframe": "1Min", "start": f"{day}T14:30:00Z",
                 "end": f"{day}T21:00:00Z", "limit": 10000, "feed": "sip", "adjustment": "raw"}
            if tok: q["page_token"] = tok
            req = urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=H)
            d = json.load(urllib.request.urlopen(req, timeout=60))
            for s, bs in (d.get("bars") or {}).items():
                rows += [{"symbol": s, "ts": b["t"], "open": b["o"], "high": b["h"], "low": b["l"], "close": b["c"], "volume": b["v"]} for b in bs]
            tok = d.get("next_page_token")
            if not tok: break
            time.sleep(0.2)
    x = pd.DataFrame(rows); x["ts"] = pd.to_datetime(x.ts, utc=True); return x

for day in sorted(T.date.unique()):
    f = out / f"{day}.parquet"
    if f.exists(): continue
    syms = sorted(set(T[T.date == day].symbol) | {"SPY", "QQQ"})
    p = W / f"1min-{day}.parquet"
    subprocess.run(f"gh api -H 'Accept: application/octet-stream' repos/misiti15/MCF/releases/assets/{assets['1min-'+day+'.parquet']} > {p}", shell=True, check=True)
    m = pd.read_parquet(p); p.unlink()
    m = m[m.symbol.astype(str).isin(syms)].copy(); m["symbol"] = m.symbol.astype(str)
    src = "pack"
    if (m.symbol == "SPY").sum() < 380 and day != "2026-12-24":
        m = alpaca(syms, day); src = "alpaca"
    m.to_parquet(f)
    print(day, src, len(syms), m.symbol.nunique(), (m.symbol == "SPY").sum(), flush=True)
p = W / "1day-2026-12-31.parquet"
subprocess.run(f"gh api -H 'Accept: application/octet-stream' repos/misiti15/MCF/releases/assets/{assets['1day-2026-12-31.parquet']} > {p}", shell=True, check=True)
d = pd.read_parquet(p); p.unlink(); d["symbol"] = d.symbol.astype(str)
d[d.symbol.isin(set(T.symbol) | {"SPY", "QQQ"})].to_parquet(W / "daily.parquet"); print("daily ok")
