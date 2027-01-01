"""KQ-12 data builder: top up the two SHORT Live-session 1-minute packs (2026-12-02 ends 12:02 ET, 2026-12-15 ends
10:43 ET) so a lot's SPY move over its holding minutes is not read from a stale last bar.
Read-only Alpaca market data (GET /v2/stocks/bars, SIP, split-adjusted: the same call as mcf/replay/store.py
_fetch_bars), only the symbols traded that day (all accounts in lots.parquet) + SPY, regular hours. Keys from env,
never printed or written. The release pack rows are kept as they are; Alpaca rows are appended only for minutes AFTER
the pack's last minute. Output: <out dir>/1min-<day>.parquet (same columns). Prints an overlap check (Alpaca vs pack
close on the shared minutes). Educational only - not financial advice.

usage: python topup_short_packs.py <lots.parquet> <packs dir> <out dir> <day> [<day> ...]
"""
import os, sys, time
import pandas as pd, requests

URL = "https://data.alpaca.markets/v2/stocks/bars"


def fetch(syms, day):
    s = requests.Session()
    s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    rows = []
    for i in range(0, len(syms), 100):
        p = {"symbols": ",".join(syms[i:i + 100]), "timeframe": "1Min", "start": f"{day}T13:00:00Z", "end": f"{day}T21:00:00Z",
             "feed": "sip", "adjustment": "split", "limit": 10000}
        while True:
            wait = 1.0
            for _ in range(8):
                r = s.get(URL, params=p, timeout=60)
                if r.status_code == 429 or r.status_code >= 500:
                    time.sleep(wait); wait = min(wait * 2, 60); continue
                break
            if r.status_code != 200:
                raise RuntimeError(f"market data request failed: HTTP {r.status_code}")
            j = r.json()
            for sym, bars in (j.get("bars") or {}).items():
                rows += [(sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
            if not j.get("next_page_token"):
                break
            p["page_token"] = j["next_page_token"]
    df = pd.DataFrame(rows, columns=["symbol", "ts", "open", "high", "low", "close", "volume"])
    df["ts"] = pd.to_datetime(df["ts"], utc=True).astype("datetime64[us, UTC]")
    et = df.ts.dt.tz_convert("America/New_York"); m = et.dt.hour * 60 + et.dt.minute
    return df[(m >= 570) & (m < 960)]


lots = pd.read_parquet(sys.argv[1], columns=["symbol", "date"])
for day in sys.argv[4:]:
    pack = pd.read_parquet(os.path.join(sys.argv[2], f"1min-{day}.parquet"))
    pack["symbol"] = pack.symbol.astype(str)
    syms = sorted(set(lots[lots.date == day].symbol) | {"SPY"})
    a = fetch(syms, day)
    last = pack.ts.max()
    j = pack.merge(a, on=["symbol", "ts"], suffixes=("", "_a"))
    rel = (j.close_a / j.close - 1).abs()
    add = a[a.ts > last]
    out = pd.concat([pack, add], ignore_index=True).sort_values(["symbol", "ts"])
    out["symbol"] = out.symbol.astype("category")
    out.to_parquet(os.path.join(sys.argv[3], f"1min-{day}.parquet"), compression="zstd", index=False)
    spy = out[out.symbol == "SPY"]
    print(day, "traded symbols + SPY", len(syms), "with Alpaca bars", a.symbol.nunique(), "missing", sorted(set(syms) - set(a.symbol)),
          "| pack last minute (UTC)", last, "| overlap rows", len(j), "max |close diff|", f"{rel.max():.2e}", "rows > 1bp", int((rel > 1e-4).sum()),
          "| rows added", len(add), "| SPY bars now", len(spy), "last", spy.ts.max())
