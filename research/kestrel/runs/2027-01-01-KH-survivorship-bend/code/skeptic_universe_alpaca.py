"""KH-20 skeptic (universe / leak lens), step 1: are the 'dropped' names really gone?
Alpaca GET only (reference + daily bars dated 2026-03-01 or later; nothing near the locked block).
Keys from the environment, never printed.  Cache in /home/user/kh20-scratch/skeptic_universe/ (not in git).
Educational only - not financial advice.
"""
import json, os, sys, time
import pandas as pd, requests

S = "/home/user/kh20-scratch/build"; SC = "/home/user/kh20-scratch/skeptic_universe"
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
NREQ = 0
def get(url, **p):
    global NREQ
    t0 = time.time(); r = requests.get(url, headers=H, params=p, timeout=60); NREQ += 1
    time.sleep(max(0, 1.1 - (time.time() - t0)))
    return r

e = pd.read_csv(f"{S}/entities.csv")
off = e[(e.list_status != "active")].copy()          # 111 off-list + 19 inactive
syms = sorted(off.symbol)
out = {}
cache = f"{SC}/alpaca_ref.json"
if os.path.exists(cache):
    out = json.load(open(cache))
# 1. single-asset lookups for names that matter (ever eligible, or dropped by any rule)
key = sorted(off[(off.n_elig_sessions > 0)].symbol)
out.setdefault("asset", {})
for s in key:
    if s in out["asset"]:
        continue
    r = get(f"https://paper-api.alpaca.markets/v2/assets/{s}")
    j = r.json() if r.status_code == 200 else {}
    out["asset"][s] = {"http": r.status_code, **{k: j.get(k) for k in ("id", "symbol", "name", "status", "exchange", "tradable", "attributes")}}
    json.dump(out, open(cache, "w"))
# 2. corporate actions for every off-list / inactive pack symbol, 2026-03-01 on
if "ca" not in out:
    ca = {}
    for i in range(0, len(syms), 40):
        tok = None
        while True:
            p = dict(symbols=",".join(syms[i:i + 40]), start="2025-03-03", end="2027-01-02", limit=1000)
            if tok: p["page_token"] = tok
            r = get("https://data.alpaca.markets/v1/corporate-actions", **p)
            if r.status_code != 200:
                ca.setdefault("_err", []).append([i, r.status_code, r.text[:200]]); break
            j = r.json()
            for typ, rows in (j.get("corporate_actions") or {}).items():
                ca.setdefault(typ, []).extend(rows)
            tok = j.get("next_page_token")
            if not tok: break
    out["ca"] = ca
    json.dump(out, open(cache, "w"))
# 3. daily bars 2026-03-01.. for the ever-eligible ones (raw and split-adjusted), to see the last trading day
for adj in ("raw", "split"):
    k = f"bars_{adj}"
    if k in out: continue
    bars = {}; tok = None
    while True:
        p = dict(symbols=",".join(key), timeframe="1Day", start="2026-03-01", end="2027-01-01", adjustment=adj, feed="sip", limit=10000)
        if tok: p["page_token"] = tok
        r = get("https://data.alpaca.markets/v2/stocks/bars", **p)
        if r.status_code != 200:
            bars["_err"] = [r.status_code, r.text[:200]]; break
        j = r.json()
        for s, rows in (j.get("bars") or {}).items():
            bars.setdefault(s, []).extend([[b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]] for b in rows])
        tok = j.get("next_page_token")
        if not tok: break
    out[k] = bars
    json.dump(out, open(cache, "w"))
print("alpaca GETs this run:", NREQ)
