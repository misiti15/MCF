"""KQ-02 builder: download the Live-session 1-minute bar packs (GitHub release assets bars-YYYY-MM, read-only) for the
sessions in the journals, and full-session SPY closes for the two short packs (2026-12-02 ends 12:02 ET, 2026-12-15
ends 10:43 ET) with 2 Alpaca data GETs (SIP, keys from the environment, never printed).
usage: python fetch_packs.py <packdir> <repo owner/name> 2026-10-06 2026-10-07 ...   (session dates)
Only sessions from 2026-10-06 are accepted: nothing near the locked block 2024-11-01..2025-02-28 can be asked for.
Educational only - not financial advice."""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import pandas as pd

SHORT = ("2026-12-02", "2026-12-15")


def get(a):
    out, repo, d = a
    assert d >= "2026-10-06", d
    n = f"1min-{d}.parquet"; dest = os.path.join(out, n)
    if os.path.exists(dest):
        return d, 0
    r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "4", "-o", dest + ".tmp",
                        f"https://github.com/{repo}/releases/download/bars-{d[:7]}/{n}"], capture_output=True, text=True)
    if r.returncode == 0:
        os.replace(dest + ".tmp", dest)
    return d, r.returncode


def spy(out, d):
    import requests
    h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    r = requests.get("https://data.alpaca.markets/v2/stocks/SPY/bars", headers=h, timeout=30,
                     params=dict(timeframe="1Min", start=d + "T14:30:00Z", end=d + "T21:00:00Z", feed="sip", adjustment="split", limit=1000))
    r.raise_for_status()
    df = pd.DataFrame(r.json()["bars"])
    pd.DataFrame({"symbol": "SPY", "ts": pd.to_datetime(df.t, utc=True), "close": df.c.astype(float)}).to_parquet(os.path.join(out, f"spy-{d}.parquet"))


if __name__ == "__main__":
    out, repo, days = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        bad = [r for r in ex.map(get, [(out, repo, d) for d in days]) if r[1]]
    print("packs asked", len(days), "failed", bad)
    for d in SHORT:
        if d in days and not os.path.exists(os.path.join(out, f"spy-{d}.parquet")):
            spy(out, d); print("SPY full session fetched", d)
