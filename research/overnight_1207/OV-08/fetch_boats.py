"""OV-08 fetch: Alpaca SIP 30-minute bars (all sessions) for the liquid universe over the X window, locked block never
requested. Educational only - not financial advice. Read-only GET; keys from env, never written."""
import os, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, requests

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
PANEL = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/panel/daily_X.parquet"
LEV = {"TQQQ", "SOXL", "SQQQ", "SOXS", "TSLL", "NVDL", "UVXY", "SPXU", "SPXL", "TNA", "TZA", "LABU", "LABD", "UPRO",
       "FAS", "FAZ", "YINN", "NUGT", "JNUG", "BOIL", "KOLD", "UCO", "SCO", "TMF", "TMV", "MSTU", "MSTX", "CONL", "NVDX",
       "AMDL", "PLTU", "SVIX", "UVIX", "SDS", "SSO", "QLD", "SH", "PSQ", "DPST", "BITX", "ETHU", "SOXX"} - {"SOXX"}
d = pd.read_parquet(PANEL, columns=["symbol", "date", "c", "dv"])
g = d.groupby("symbol", observed=True).agg(dv=("dv", "median"), c=("c", "median"), n=("date", "count"))
g = g[(g.c >= 10) & (g.n >= 400) & ~g.index.isin(LEV)].sort_values("dv", ascending=False)
N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
FEED = "boats"  # Blue Ocean ATS overnight venue (fetch_boats.py); fetch_ext.py uses "sip"
syms = list(g.index[:N]); (OUT / "universe.txt").write_text("\n".join(syms))
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
S = requests.Session(); LK = threading.Lock(); ST = {"req": 0}
# month chunks, skipping the locked block entirely
months = [m for m in pd.period_range("2024-09", "2026-12", freq="M") if not (pd.Period("2024-11") <= m <= pd.Period("2025-02"))]

def rng(m):
    a = max(m.start_time, pd.Timestamp("2024-09-12")); b = min(m.end_time, pd.Timestamp("2026-12-03 23:59"))
    if m == pd.Period("2025-03"):
        a = pd.Timestamp("2025-03-01")
    assert b < pd.Timestamp("2024-11-01") or a > pd.Timestamp("2025-02-28 23:59")
    return a.tz_localize("America/New_York"), b.tz_localize("America/New_York")

def get(p):
    for att in range(40):
        try:
            with LK: ST["req"] += 1
            r = S.get("https://data.alpaca.markets/v2/stocks/bars", headers=H, params=p, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(1 + att); continue
            r.raise_for_status(); return r.json()
        except requests.RequestException:
            time.sleep(1 + att)
    raise RuntimeError("fail")

def job(arg):
    chunk, m = arg
    f = OUT / f"p_{m}_{chunk[0]}.parquet"
    if f.exists():
        return
    a, b = rng(m); rows = []; tok = None
    while True:
        p = dict(symbols=",".join(chunk), timeframe="30Min", start=a.isoformat(), end=b.isoformat(), feed=FEED,
                 adjustment="split", limit=10000)
        if tok: p["page_token"] = tok
        j = get(p)
        for s, bl in (j.get("bars") or {}).items():
            rows += [(s, x["t"], x["o"], x["c"], x["v"], x.get("vw", np.nan)) for x in bl]
        tok = j.get("next_page_token")
        if not tok: break
    D = pd.DataFrame(rows, columns=["sym", "t", "o", "c", "v", "vw"])
    D.to_parquet(f)

jobs = [(syms[i:i + 20], m) for i in range(0, len(syms), 20) for m in months]
t0 = time.time()
with ThreadPoolExecutor(12) as ex:
    for k, _ in enumerate(ex.map(job, jobs)):
        if k % 50 == 0: print(k, len(jobs), ST["req"], round(time.time() - t0), flush=True)
print("done", ST["req"], round(time.time() - t0))
