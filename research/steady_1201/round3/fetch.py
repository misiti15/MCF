"""ROUND 3 data: 1-minute SIP bars (Alpaca market data, GET only) the local caches lack.
(1) CHECK tail 2026-11-05..11-27 for vehicles, underlyings, breadth names and the news universe;
(2) full history for leveraged vehicles missing from the caches (TECS LABU FAS FAZ DUST) and VXX pre-2024-09.
The locked block 2024-11-01..2025-02-28 is never requested. Output to $MDATA3 (scratch). Educational only - not financial advice."""
import os, sys
from datetime import datetime
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mcf.data.alpaca_data import fetch_bars, _client
from c3 import VEH, UND, BREADTH, MD

cl = _client()


def save(syms, a, b, path, chunk=40):
    parts = []
    for i in range(0, len(syms), chunk):
        got = fetch_bars(syms[i:i + chunk], a, b, feed="sip", client=cl)
        parts += [x[["open", "high", "low", "close", "volume"]].assign(symbol=s) for s, x in got.items() if len(x)]
        print(path, i, flush=True)
    df = pd.concat(parts).rename_axis("ts").reset_index()
    df["symbol"] = df.symbol.astype("category")
    df.to_parquet(path, index=False); print(path, len(df), df.symbol.nunique(), flush=True)


if __name__ == "__main__":
    os.makedirs(MD, exist_ok=True)
    U = pd.read_csv(os.path.dirname(os.path.abspath(__file__)) + "/../neutral/out/universe_monthly.csv")
    newsu = sorted(set(U[(U.grp == "A") & (U.month >= "2026-10")].sym))
    tail = sorted(set(sum(VEH.values(), []) + list(UND.values()) + ["VXX", "SPY"] + sum(BREADTH.values(), []) + newsu))
    if "tail" in sys.argv:
        save(tail, datetime(2026, 11, 5), datetime(2026, 11, 28), f"{MD}/tail.parquet")
    if "tail2" in sys.argv:   # (B) group-B names of 2026-10/11 not already fetched
        t2 = sorted(set(U[U.month >= "2026-10"].sym) - set(tail))
        save(t2, datetime(2026, 11, 5), datetime(2026, 11, 28), f"{MD}/tail2.parquet")
    if "hist" in sys.argv:
        miss = ["TECS", "LABU", "FAS", "FAZ", "DUST"]
        p1 = f"{MD}/hist1.parquet"; save(miss + ["VXX"], datetime(2022, 10, 1), datetime(2024, 9, 16), p1)
        save(miss, datetime(2024, 9, 16), datetime(2024, 11, 1), f"{MD}/hist2.parquet")
        save(miss, datetime(2025, 3, 1), datetime(2026, 11, 5), f"{MD}/hist3.parquet")
