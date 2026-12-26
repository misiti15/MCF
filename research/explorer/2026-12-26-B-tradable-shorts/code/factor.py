"""B13: raw / split-adjusted daily close per symbol-day 2020-12..2024-09, so that one cent per share is charged on the shares of that day. Alpaca GET only. Educational only - not financial advice."""
import os, sys; from pathlib import Path; import pandas as pd, requests
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; ROOT = Path(__file__).resolve().parents[4]; S = open(ROOT / "research/lab_symbols.txt").read().split()
def pull(adj, a, b):
    r = []
    for i in range(0, len(S), 200):
        tok = None
        while True:
            q = requests.get("https://data.alpaca.markets/v2/stocks/bars", headers=H, timeout=60, params={k: v for k, v in dict(symbols=",".join(S[i:i + 200]), timeframe="1Day", start=a, end=b, limit=10000, feed="sip", adjustment=adj, page_token=tok).items() if v}); q.raise_for_status(); j = q.json()
            r += [(s, b["t"][:10], b["c"]) for s, v in j["bars"].items() for b in v]; tok = j.get("next_page_token")
            if not tok: break
    return pd.DataFrame(r, columns=["symbol", "date", adj]).set_index(["symbol", "date"])[adj]
D = Path(os.environ["B13_DATA"])
if sys.argv[1] == "old":
    d = pd.concat([pull(a, "2020-12-01", "2024-09-30") for a in ("raw", "split")], axis=1).dropna(); d["f"] = d.raw / d.split
else:                                                                             # recent packs were adjusted on different dates, so raw close is divided by the pack's own last close (snapped to 1 within 3%); two ranges, the locked block is never requested
    raw = pd.concat([pull("raw", "2024-10-01", "2024-10-31"), pull("raw", "2025-03-01", "2026-12-23")]); c = []
    for x in S:
        p = D / "5Min_new" / f"{x.replace('/', '_')}.parquet"
        if p.exists(): z = pd.read_parquet(p, columns=["ts", "close"]); z["date"] = z.ts.dt.strftime("%Y-%m-%d"); c.append(z.groupby("date").close.last().rename("pack").reset_index().assign(symbol=x))
    d = pd.concat([raw, pd.concat(c).set_index(["symbol", "date"]).pack], axis=1).dropna(); d["f"] = d.raw / d.pack; d.loc[(d.f - 1).abs() < .03, "f"] = 1.
d = d.reset_index()[["symbol", "date", "f"]]; d.to_parquet(D / f"factor_{sys.argv[1]}.parquet"); print(len(d), "rows; factor not 1:", (d.f.sub(1).abs() > .01).mean(), "symbols", d[d.f.sub(1).abs() > .01].symbol.nunique(), d.f.min(), d.f.max())
