"""Option-chain snapshot (latest quotes = Friday 2026-12-04 close, fetched 2026-12-06) for the A/B/ETF names, expiries
to 2027-02-19: spreads by DTE x delta bucket and the ATM IV term structure (for costs and the model cross-check).
Read-only GET on data.alpaca.markets. Educational only - not financial advice."""
import sys, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
from scipy.special import ndtr
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L, common as C
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
ASOF = dt.date(2026, 12, 4)
j = L.get("https://data.alpaca.markets/v2/stocks/snapshots", {"symbols": ",".join(C.NAMES), "feed": "sip"})
px = {s: v["dailyBar"]["c"] for s, v in j.items() if v and v.get("dailyBar")}

def one(s):
    if s not in px: return []
    w = 0.12 if s in C.ETF else 0.30
    rows, tok = [], None
    while True:
        p = dict(feed="opra", limit=1000, expiration_date_gte="2026-12-04", expiration_date_lte="2027-02-19",
                 strike_price_gte=round(px[s] * (1 - w), 2), strike_price_lte=round(px[s] * (1 + w), 2))
        if tok: p["page_token"] = tok
        jj = L.get(f"https://data.alpaca.markets/v1beta1/options/snapshots/{s}", p)
        for k, v in (jj.get("snapshots") or {}).items():
            q = v.get("latestQuote") or {}
            rows.append((s, k, q.get("bp", np.nan), q.get("ap", np.nan), (v.get("dailyBar") or {}).get("v", 0), v.get("impliedVolatility", np.nan)))
        tok = jj.get("next_page_token")
        if not tok: break
    return rows
R = pd.DataFrame([r for x in L.pmap(one, C.NAMES, 12) for r in x], columns=["under", "sym", "bid", "ask", "vol", "iv_snap"])
P = pd.DataFrame([L.parse_occ(s) for s in R.sym]); R = pd.concat([R, P[["expiry", "call", "strike"]]], axis=1)
R["spot"] = R.under.map(px); R["dte"] = [(e - ASOF).days for e in R.expiry]
R = R[(R.bid > 0) & (R.ask > R.bid)].copy()
R["mid"] = (R.bid + R.ask) / 2; R["spr"] = (R.ask - R.bid) / R.mid * 100
T = (np.maximum(R.dte, 0) + 0.25) / 365.0   # Friday close: expiring-day contracts already settled -> dte>=1 only kept below
R["iv"] = L.iv_vec(R.mid.values, R.spot.values, R.strike.values, T.values, R.call.values)
d1 = (np.log(R.spot / R.strike) + (0.04 + R.iv ** 2 / 2) * T) / (R.iv * np.sqrt(T))
R["absdelta"] = np.where(R.call, ndtr(d1), 1 - ndtr(d1))
R = R[R.dte >= 1]
R.to_parquet(OUT / "snap_20261204.parquet")
print("contracts", len(R), R.groupby("under").size().to_dict(), L.STATS)
