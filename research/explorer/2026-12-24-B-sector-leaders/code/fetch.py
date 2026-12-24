"""Pull SIP 5-minute ETF bars (raw prices, RTH only) 2016-01..2026-12-23. The locked block 2024-11-01..2025-02-28 is never requested.
GET only; keys from env. Educational only - not financial advice."""
import os, sys, time, requests, pandas as pd
from concurrent.futures import ThreadPoolExecutor
OUT = os.environ["B4_DATA"]
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
CORE = "XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC".split()
IND = "SMH XBI KRE IGV GDX XOP ITB XRT IYT IBB OIH KBE".split()
IDX = "SPY QQQ IWM RSP".split()
PER = [(f"{y}-01-01", f"{y}-12-31") for y in range(2016, 2024)] + [("2024-01-01", "2024-10-31"), ("2025-03-01", "2025-12-31"), ("2026-01-01", "2026-12-23")]
def get(sym, a, b, tf, adj):
    rows, tok = [], None
    while True:
        p = dict(timeframe=tf, start=a + "T00:00:00-05:00", end=b + "T23:59:00-05:00", limit=10000, feed="sip", adjustment=adj)
        if tok: p["page_token"] = tok
        for k in range(8):
            try:
                r = requests.get(f"https://data.alpaca.markets/v2/stocks/{sym}/bars", headers=H, params=p, timeout=60)
                if r.status_code == 200: break
            except requests.RequestException: pass
            time.sleep(2 ** k)
        else: raise RuntimeError((sym, a))
        j = r.json(); rows += j.get("bars") or []; tok = j.get("next_page_token")
        if not tok: break
    return pd.DataFrame(rows)
def job(x):
    sym, a, b = x; f = f"{OUT}/raw/{sym}_{a[:7]}.parquet"
    if os.path.exists(f): return
    d = get(sym, a, b, "5Min", "raw")
    if d.empty: print("empty", sym, a, flush=True); return
    t = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute
    d["date"] = t.dt.strftime("%Y-%m-%d"); d["m"] = m; d["sym"] = sym
    d = d[(m >= 570) & (m < 960)]
    assert not ((d.date >= "2024-11-01") & (d.date <= "2025-02-28")).any()
    d[["sym", "date", "m", "o", "h", "l", "c", "v", "vw"]].to_parquet(f); print("ok", sym, a, len(d), flush=True)
def dj(sym):
    for adj in ("raw", "all"):
        q = pd.concat([get(sym, a, b, "1Day", adj) for a, b in PER]); q["date"] = q.t.str[:10]; q["sym"] = sym
        q[["sym", "date", "o", "h", "l", "c", "v", "vw"]].to_parquet(f"{OUT}/daily/{sym}_{adj}.parquet")
with ThreadPoolExecutor(6) as ex:
    list(ex.map(dj, CORE + IND + IDX)); list(ex.map(job, [(s, a, b) for a, b in PER for s in IDX + CORE + IND]))
print("DONE")
