"""ROUND 4 data: 1-minute SIP bars (Alpaca market data, GET only; keys from the environment, never written) the local
caches lack: (1) CHECK tail 2026-11-05..11-27 for every universe / context / cross-asset ticker; (2) cross-asset
history (VXX UVXY TLT GLD HYG UUP) for the T2 era 2022-10..2024-09-13; (3) HYG and UUP for the FIT/CHECK era
(not in cache_hist). The locked block 2024-11-01..2025-02-28 is never requested. Output: $R4DATA (scratch).
Usage: python fetch.py universe.json. Educational only - not financial advice."""
import json, os, sys
from datetime import datetime
import pandas as pd
from mcf.data.alpaca_data import fetch_bars, _client

MD = os.environ.get("R4DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r4data")
cl = _client()


def save(syms, a, b, path, chunk=40):
    assert not (a < datetime(2025, 3, 1) and b > datetime(2024, 11, 1)), "locked block request"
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
    U = json.load(open(sys.argv[1]))
    allsyms = U["stocks"] + U["index"] + U["sectors"] + U["xasset"]
    if not os.path.exists(f"{MD}/xa_t2.parquet"):
        save(U["xasset"], datetime(2022, 10, 1), datetime(2024, 9, 16), f"{MD}/xa_t2.parquet")
    if not os.path.exists(f"{MD}/xa_fit1.parquet"):
        save(["HYG", "UUP"], datetime(2024, 9, 16), datetime(2024, 11, 1), f"{MD}/xa_fit1.parquet")
    if not os.path.exists(f"{MD}/xa_hist.parquet"):
        save(["HYG", "UUP"], datetime(2025, 3, 1), datetime(2026, 11, 5), f"{MD}/xa_hist.parquet")
    if not os.path.exists(f"{MD}/tail.parquet"):
        save(allsyms, datetime(2026, 11, 5), datetime(2026, 11, 28, 6), f"{MD}/tail.parquet")
