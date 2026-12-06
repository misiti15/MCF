"""A2 liquidity map: option-chain snapshot (12-04 closing quotes) for every live-traded symbol (>= 3 live trades, price >= $5).
Read-only GET on data.alpaca.markets. Output: contracts parquet + per-name summary. Educational only - not financial advice."""
import sys, datetime as dt
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import idlib as L
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
T = pd.read_parquet(sys.argv[2])
vc = T[T.entry >= 5].symbol.value_counts()
syms = sorted(set(vc[vc >= 3].index) | {"SPY", "QQQ", "IWM", "DIA"})
print("symbols", len(syms), flush=True)
ASOF = dt.date(2026, 12, 4)
# spot = 12-04 close (daily bar)
px = {}
for i in range(0, len(syms), 200):
    j = L.get("https://data.alpaca.markets/v2/stocks/snapshots", {"symbols": ",".join(syms[i:i + 200]), "feed": "sip"})
    for s, v in j.items():
        b = (v or {}).get("dailyBar") or {}
        if b.get("c"):
            px[s] = (b["c"], b.get("v", 0) * b.get("vw", b["c"]))
print("spots", len(px), flush=True)

def one(s):
    if s not in px:
        return None
    spot = px[s][0]
    rows, tok = [], None
    while True:
        p = dict(feed="opra", limit=1000, expiration_date_gte="2026-12-05", expiration_date_lte="2027-01-08",
                 strike_price_gte=round(spot * 0.95, 2), strike_price_lte=round(spot * 1.05, 2))
        if tok: p["page_token"] = tok
        try:
            j = L.get(f"https://data.alpaca.markets/v1beta1/options/snapshots/{s}", p)
        except Exception:
            return None
        for k, v in (j.get("snapshots") or {}).items():
            q = v.get("latestQuote") or {}; d = v.get("dailyBar") or {}
            rows.append((s, k, q.get("bp", np.nan), q.get("ap", np.nan), q.get("bs", 0), q.get("as", 0), d.get("v", 0)))
        tok = j.get("next_page_token")
        if not tok: break
    return rows
res = L.pmap(one, syms, 16)
R = pd.DataFrame([r for x in res if x for r in x], columns=["under", "sym", "bid", "ask", "bsz", "asz", "vol"])
P = pd.DataFrame([L.parse_occ(s) for s in R.sym]); R = pd.concat([R, P[["expiry", "call", "strike"]]], axis=1)
R["spot"] = R.under.map(lambda u: px[u][0]); R["dvol_stock"] = R.under.map(lambda u: px[u][1])
R["dte"] = [(e - ASOF).days for e in R.expiry]
R["mid"] = (R.bid + R.ask) / 2
R = R[(R.bid > 0) & (R.ask > R.bid)]
R["spr"] = (R.ask - R.bid) / R.mid * 100
T_ = np.maximum(R.dte, 0.5) / 365.0
R["iv"] = L.iv_vec(R.mid.values, R.spot.values, R.strike.values, T_.values, R.call.values)
from scipy.special import ndtr
d1 = (np.log(R.spot / R.strike) + (0.04 + R.iv ** 2 / 2) * T_) / (R.iv * np.sqrt(T_))
R["delta"] = np.where(R.call, ndtr(d1), ndtr(d1) - 1)
R.to_parquet(OUT / "snap_contracts_20261204.parquet")
print("contracts", len(R), "names", R.under.nunique(), L.STATS, flush=True)
