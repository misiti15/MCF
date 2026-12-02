"""Intraday options study: live spread snapshot of 0-14 DTE near-the-money contracts (read-only GET).
Educational only - not financial advice.  usage: python snap.py OUTDIR"""
import sys, datetime as dt, time
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "data"))
import optdata as od

NAMES = ["SPY", "QQQ", "IWM", "NVDA", "TSLA", "AAPL", "AMZN", "META", "MSFT", "GOOGL", "AMD"]
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
now = pd.Timestamp.now(tz="America/New_York")
j = od._get("/v2/stocks/snapshots", dict(symbols=",".join(NAMES), feed="sip"))
frames = []
for u in NAMES:
    s = j[u]; spot = (s["latestQuote"]["bp"] + s["latestQuote"]["ap"]) / 2 or s["latestTrade"]["p"]
    df = od.chain_snapshot(u, spot, today=now.date(), max_dte=14, band=0.06)
    frames.append(df)
D = pd.concat(frames); D["snap_t"] = now.isoformat()
f = out / f"snap_{now:%Y%m%d_%H%M}.csv.gz"
D.to_csv(f, index=False)
print(f, len(D))
