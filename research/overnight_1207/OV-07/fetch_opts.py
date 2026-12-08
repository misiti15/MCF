"""OV-07 fetch: Alpaca OPRA daily option bars for near-the-money (+/-10%), near-term (<= 14 days) contracts of a liquid
universe, generated OCC symbols (Friday expiries). Locked block 2024-11-01..2025-02-28 never requested.
Educational only - not financial advice. Read-only GET; keys from env, never written."""
import os, sys, time, threading, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, requests

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 94
PANEL = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/panel/daily_X.parquet"
LEV = {"TQQQ", "SOXL", "SQQQ", "SOXS", "TSLL", "NVDL"}
L0, L1 = pd.Timestamp("2024-11-01"), pd.Timestamp("2025-02-28")
d = pd.read_parquet(PANEL, columns=["symbol", "date", "c", "dv"])
g = d.groupby("symbol", observed=True).agg(dv=("dv", "median"), c=("c", "median"), n=("date", "count"))
g = g[(g.c >= 10) & (g.n >= 400)].sort_values("dv", ascending=False)
syms = [s for s in g.index[:100] if s not in LEV][:NMAX]
(OUT / "universe.txt").write_text("\n".join(syms))
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
S = requests.Session(); LK = threading.Lock(); ST = {"req": 0}

def ok(a, b):
    a, b = pd.Timestamp(a), pd.Timestamp(b)
    return b < L0 or a > L1

def get(url, p):
    for att in range(40):
        try:
            with LK: ST["req"] += 1
            r = S.get(url, headers=H, params=p, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(1 + att); continue
            r.raise_for_status(); return r.json()
        except requests.RequestException:
            time.sleep(1 + att)
    raise RuntimeError("fail")

# 1) raw daily stock closes (for strikes), two ranges outside the lock
rows = []
for a, b in (("2024-01-15", "2024-10-31"), ("2025-03-01", "2026-12-03")):
    assert ok(a, b)
    for i in range(0, len(syms), 50):
        tok = None
        while True:
            p = dict(symbols=",".join(syms[i:i + 50]), timeframe="1Day", start=a, end=b, feed="sip", adjustment="raw", limit=10000)
            if tok: p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for s, bl in (j.get("bars") or {}).items():
                rows += [(s, x["t"][:10], x["c"]) for x in bl]
            tok = j.get("next_page_token")
            if not tok: break
raw = pd.DataFrame(rows, columns=["sym", "date", "c"]); raw.to_parquet(OUT / "raw_daily.parquet")
raw["date"] = pd.to_datetime(raw.date)

def strikes(spot):
    lo, hi = spot * 0.9, spot * 1.1
    if spot < 25: steps = [0.5]
    elif spot < 200: steps = [1.0, 2.5]
    elif spot < 500: steps = [2.5, 5.0]
    else: steps = [5.0, 10.0]
    ks = set()
    for st in steps:
        ks |= set(np.round(np.arange(np.ceil(lo / st) * st, hi + 1e-9, st), 3))
    return sorted(ks)

def occ(u, e, cp, k):
    return f"{u}{e:%y%m%d}{cp}{int(round(k * 1000)):08d}"

fridays = pd.date_range("2024-02-16", "2026-12-04", freq="W-FRI")
jobs = []
for u in syms:
    r = raw[raw.sym == u].set_index("date").c
    for E in fridays:
        a = E - pd.Timedelta(days=14)
        if not ok(a, E):
            continue
        prev = r[r.index <= a]
        if not len(prev) or (a - prev.index[-1]).days > 5:
            continue
        sy = [occ(u, E, cp, k) for k in strikes(prev.iloc[-1]) for cp in "CP"]
        jobs.append((u, E, a, sy))
print("jobs", len(jobs), "symbols", sum(len(j[3]) for j in jobs), flush=True)

def job(jb):
    u, E, a, sy = jb
    f = OUT / f"o_{u}_{E:%Y%m%d}.parquet"
    if f.exists(): return
    assert ok(a, E)
    out = []
    for i in range(0, len(sy), 100):
        tok = None
        while True:
            p = dict(symbols=",".join(sy[i:i + 100]), timeframe="1Day", start=f"{a:%Y-%m-%d}", end=f"{E:%Y-%m-%d}", limit=10000)
            if tok: p["page_token"] = tok
            j = get("https://data.alpaca.markets/v1beta1/options/bars", p)
            for s, bl in (j.get("bars") or {}).items():
                out += [(s, x["t"][:10], x["c"], x["v"]) for x in bl]
            tok = j.get("next_page_token")
            if not tok: break
    pd.DataFrame(out, columns=["occ", "date", "c", "v"]).to_parquet(f)

t0 = time.time()
with ThreadPoolExecutor(24) as ex:
    for k, _ in enumerate(ex.map(job, jobs)):
        if k % 500 == 0: print(k, len(jobs), ST["req"], round(time.time() - t0), flush=True)
print("done", ST["req"], round(time.time() - t0))
