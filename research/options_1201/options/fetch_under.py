"""Underlying bars for the options study (read-only Alpaca market-data GET). Educational only - not financial advice.
Usage (repo root): python research/options_1201/options/fetch_under.py <scratch_dir>
Writes <scratch>/u15.parquet (raw 15-min regular-session bars) and <scratch>/ud.parquet (daily, adjustment=all)."""
import sys
import pandas as pd
sys.path.insert(0, "research/options_1201/data")
import optdata as od  # noqa: E402

U = ["SPY", "QQQ", "IWM", "NVDA", "TSLA", "AAPL", "MSFT", "AMZN", "META", "GOOGL", "AMD"]
RANGES = [("2022-10-01", "2024-10-31"), ("2025-03-01", "2026-11-30")]


def bars(tf, adj, s, e):
    od.assert_not_locked(s, e)
    rows, tok = [], None
    while True:
        p = dict(symbols=",".join(U), timeframe=tf, start=s, end=e, feed="sip", adjustment=adj, limit=10000)
        if tok:
            p["page_token"] = tok
        j = od._get("/v2/stocks/bars", p)
        for sym, v in (j.get("bars") or {}).items():
            rows += [dict(symbol=sym, t=b["t"], open=b["o"], high=b["h"], low=b["l"], close=b["c"], vwap=b["vw"], volume=b["v"]) for b in v]
        tok = j.get("next_page_token")
        if not tok:
            return pd.DataFrame(rows)


out = sys.argv[1]
u15 = pd.concat([bars("15Min", "raw", s, e) for s, e in RANGES])
u15["t"] = pd.to_datetime(u15.t).dt.tz_convert("America/New_York")
hm = u15.t.dt.hour * 60 + u15.t.dt.minute
u15 = u15[(hm >= 570) & (hm <= 945)]
u15.to_parquet(f"{out}/u15.parquet")
ud = pd.concat([bars("1Day", "all", s, e) for s, e in RANGES])
ud["date"] = ud.t.str[:10]
ud.drop(columns="t").to_parquet(f"{out}/ud.parquet")
print(len(u15), len(ud))
