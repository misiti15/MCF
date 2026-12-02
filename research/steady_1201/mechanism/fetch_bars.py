"""STEADY-1201 mechanism leg: 1-minute SIP bars (Alpaca market data, GET only) that the local caches lack:
(1) index / sector / leveraged ETFs 2026-11-05..2026-11-27 (CHECK tail), (2) SPY/QQQ/IWM 2018-01-02..2022-09-30 (EARLY).
The locked block 2024-11-01..2025-02-28 is never requested. Scratch output only. Educational only - not financial advice."""
import sys
from datetime import datetime
import pandas as pd
from mcf.data.alpaca_data import fetch_bars

OUT = sys.argv[1]
ETF = "SPY QQQ IWM DIA XLK XLF XLE XLV XLI XLY XLP XLU XLB XLC XLRE SMH XBI KRE TQQQ SQQQ SPXL SPXS UPRO SPXU TNA TZA SOXL SOXS TECL QLD SSO".split()


def save(got, path):
    parts = [b[["open", "high", "low", "close", "volume"]].assign(symbol=s) for s, b in got.items() if len(b)]
    pd.concat(parts).rename_axis("ts").reset_index().to_parquet(path, index=False)
    print(path, sum(len(p) for p in parts), flush=True)


save(fetch_bars(ETF, datetime(2026, 11, 5), datetime(2026, 11, 28), feed="sip"), f"{OUT}/etf_tail.parquet")
for y in range(2018, 2023):
    end = datetime(y + 1, 1, 1) if y < 2022 else datetime(2022, 10, 1)
    save(fetch_bars(["SPY", "QQQ", "IWM"], datetime(y, 1, 1), end, feed="sip"), f"{OUT}/early_{y}.parquet")
