"""ROUND 11 (cost audit) step 1: READ-ONLY pull of the data-key paper account's (Primary) closed orders (nested legs)
and FILL activities since 2026-10-06. GET only; never places, replaces or cancels orders. Prints no secrets.
Usage: python pull11.py OUTDIR.  Educational only - not financial advice."""
import os, sys, time
import pandas as pd, requests

OUT = sys.argv[1]
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
P = "https://paper-api.alpaca.markets/v2"
KEYS = ("id", "client_order_id", "symbol", "side", "type", "order_class", "status", "qty", "filled_qty", "filled_avg_price",
        "limit_price", "stop_price", "submitted_at", "filled_at", "created_at", "time_in_force", "position_intent")


def get(url, params):
    assert url.startswith(P) and ("/orders" in url or "/account/activities" in url)
    for a in range(5):
        r = requests.get(url, headers=H, params=params, timeout=30)
        if r.status_code == 429:
            time.sleep(2 + a); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("rate limited")


rows, until = [], "2026-12-02T00:00:00Z"
while True:
    j = get(f"{P}/orders", {"status": "closed", "limit": 500, "nested": "true", "after": "2026-10-05T00:00:00Z",
                            "until": until, "direction": "desc"})
    if not j: break
    for o in j:
        for x in [o] + (o.get("legs") or []):
            rows.append({k: x.get(k) for k in KEYS} | {"parent": o["id"], "is_leg": x is not o})
    nu = j[-1]["submitted_at"] or j[-1]["created_at"]
    if nu == until: break
    until = nu
o = pd.DataFrame(rows).drop_duplicates("id")
o.to_parquet(f"{OUT}/orders.parquet")
acts, tok = [], None
while True:
    p = {"activity_types": "FILL", "after": "2026-10-05T00:00:00Z", "direction": "desc", "page_size": 100}
    if tok: p["page_token"] = tok
    g = get(f"{P}/account/activities", p)
    acts += g
    if len(g) < 100: break
    tok = g[-1]["id"]
a = pd.DataFrame(acts)
a.to_parquet(f"{OUT}/fills.parquet")
f = o[o.status == "filled"]
print(len(o), "orders;", len(f), "filled;", len(a), "fill activities;", f.symbol.nunique(), "symbols")
print(f.groupby(["type", "is_leg"]).size())
