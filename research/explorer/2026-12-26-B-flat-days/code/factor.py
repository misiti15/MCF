"""B14: raw / split-adjusted daily close per symbol-day, so one cent a share is charged on the shares of that day. Two ranges; the locked block is never requested. Alpaca GET only.
B14_DATA=<scratch> python factor.py. Educational only - not financial advice."""
import os
from pathlib import Path
import pandas as pd, requests
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
ROOT = Path(__file__).resolve().parents[4]; SYM = open(ROOT / "research/lab_symbols.txt").read().split(); D = Path(os.environ["B14_DATA"])
def pull(adj, a, b):
    assert not (a <= "2025-02-28" and b >= "2024-11-01"); r = []
    for i in range(0, len(SYM), 200):
        tok = None
        while True:
            p = dict(symbols=",".join(SYM[i:i + 200]), timeframe="1Day", start=a, end=b, limit=10000, feed="sip", adjustment=adj, page_token=tok)
            q = requests.get("https://data.alpaca.markets/v2/stocks/bars", headers=H, timeout=60, params={k: v for k, v in p.items() if v}); q.raise_for_status(); j = q.json()
            r += [(s, b_["t"][:10], b_["c"]) for s, v in j["bars"].items() for b_ in v]; tok = j.get("next_page_token")
            if not tok: break
    return pd.DataFrame(r, columns=["symbol", "date", adj]).set_index(["symbol", "date"])[adj]
z = [pd.concat([pull(k, a, b) for k in ("raw", "split")], axis=1).dropna() for a, b in (("2020-12-01", "2024-10-31"), ("2025-03-01", "2026-12-23"))]
d = pd.concat(z); d["f"] = d.raw / d.split; d.reset_index()[["symbol", "date", "f"]].to_parquet(D / "factor.parquet"); print(len(d), d.f.describe())
