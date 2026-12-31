"""KQ-10: 2 Alpaca data GETs (SIP, keys from the environment, never printed), market closed:
 (1) SPY 1-minute bars for a session whose Live bar pack is not published yet (2026-12-31) -> <packdir>/1min-<d>.parquet
     holding SPY only (same columns as a pack, so build_panel.add_madj reads it; betas come from PRIOR sessions anyway);
 (2) SPY daily bars, unadjusted, 2026-10-01..2026-12-31 -> <run>/data/spy_daily.csv (prior close for the 09:50 day tag).
usage: python fetch_spy.py <packdir> <out spy_daily.csv> [<session date without a pack> ...]
Educational only - not financial advice."""
import os, sys
import pandas as pd, requests

H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
U = "https://data.alpaca.markets/v2/stocks/SPY/bars"
packdir, out, days = sys.argv[1], sys.argv[2], sys.argv[3:]
for d in days:
    assert d >= "2026-10-06", d
    r = requests.get(U, headers=H, timeout=30, params=dict(timeframe="1Min", start=d + "T14:30:00Z", end=d + "T21:00:00Z", feed="sip", adjustment="split", limit=1000))
    r.raise_for_status(); b = pd.DataFrame(r.json()["bars"])
    p = pd.DataFrame({"symbol": pd.Categorical(["SPY"] * len(b)), "ts": pd.to_datetime(b.t, utc=True).astype("datetime64[us, UTC]"),
                      "open": b.o.astype(float), "high": b.h.astype(float), "low": b.l.astype(float), "close": b.c.astype(float), "volume": b.v.astype("int64")})
    p.to_parquet(os.path.join(packdir, f"1min-{d}.parquet")); print("SPY-only pack written", d, len(p), "bars")
r = requests.get(U, headers=H, timeout=30, params=dict(timeframe="1Day", start="2026-10-01", end="2026-12-31", feed="sip", adjustment="raw", limit=1000))
r.raise_for_status(); b = pd.DataFrame(r.json()["bars"])
pd.DataFrame({"date": b.t.str[:10], "open": b.o, "high": b.h, "low": b.l, "close": b.c}).to_csv(out, index=False); print("daily rows", len(b))
