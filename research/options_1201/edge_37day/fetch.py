"""Fetch daily SIP bars (adjustment=all) for the edge_37day study. Read-only Alpaca market-data GET (no trading
endpoint); keys come from the environment via mcf.replay.store and are never written or logged.
The locked block 2024-11-01..2025-02-28 is never requested: two windows are fetched, before and after it.
Educational only - not financial advice."""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from mcf.replay.store import _get, _session  # noqa: E402

STOCKS = ("AAPL MSFT NVDA AMZN GOOGL META TSLA AVGO JPM V MA UNH XOM JNJ PG HD COST LLY ABBV MRK PEP KO WMT BAC CVX "
          "ORCL AMD NFLX CRM ADBE CSCO INTC QCOM TXN MU AMAT LRCX IBM GE CAT BA DE HON UNP UPS LMT RTX GS MS C WFC AXP "
          "BLK SCHW PFE TMO ABT DHR MDT AMGN GILD ISRG MCD SBUX NKE LOW TGT DIS CMCSA T VZ NEE DUK SO LIN COP SLB BKNG "
          "ACN").split()
ETFS = "SPY QQQ IWM DIA XLK XLF XLE XLV XLY XLP XLI XLU XLB XLRE XLC SMH".split()
AUX = ["VIXY"]
WINDOWS = [("2016-01-01", "2024-10-31"), ("2025-03-01", "2026-11-30")]
LOCK = ("2024-11-01", "2025-02-28")


def get(syms, start, end):
    assert end < LOCK[0] or start > LOCK[1], "window touches locked block"
    sess = _session()
    url = "https://data.alpaca.markets/v2/stocks/bars"
    params = {"symbols": ",".join(syms), "timeframe": "1Day", "start": f"{start}T00:00:00Z",
              "end": f"{end}T23:59:00Z", "feed": "sip", "adjustment": "all", "limit": 10000}
    rows = []
    while True:
        j = _get(sess, url, params)
        for sym, bars in (j.get("bars") or {}).items():
            rows += [(sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        tok = j.get("next_page_token")
        if not tok:
            break
        params["page_token"] = tok
    return pd.DataFrame(rows, columns=["symbol", "ts", "open", "high", "low", "close", "volume"])


if __name__ == "__main__":
    out = Path(sys.argv[1])
    syms = STOCKS + ETFS + AUX
    parts = []
    for a, b in WINDOWS:
        for i in range(0, len(syms), 20):
            parts.append(get(syms[i:i + 20], a, b))
    df = pd.concat(parts)
    df["date"] = pd.to_datetime(df.ts, utc=True).dt.tz_convert("America/New_York").dt.date.astype(str)
    df = df.drop(columns="ts").drop_duplicates(["symbol", "date"]).sort_values(["symbol", "date"])
    assert not ((df.date >= LOCK[0]) & (df.date <= LOCK[1])).any()
    df.to_parquet(out, index=False)
    print(len(df), df.symbol.nunique(), df.date.min(), df.date.max())
