"""B19 step 1 (copied from B18): daily bars (adjusted + raw) for every US common-stock-like symbol, dead tickers included. Locked block never requested (net.pages refuses).
SW_DATA=<scratch> python s1_daily.py -> daily.parquet. Educational only - not financial advice."""
import os
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import pandas as pd, net
D = os.environ["SW_DATA"]; W = [("2016-01-04", "2024-10-31"), ("2025-03-01", "2026-12-24")]; API = "https://paper-api.alpaca.markets/v2/"
def assets():
    a = pd.DataFrame([x for st in ("active", "inactive") for x in net.get(API + "assets", dict(status=st, asset_class="us_equity"))])[["symbol", "name", "exchange", "status", "easy_to_borrow"]]
    a = a[a.symbol.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")].sort_values("status").drop_duplicates("symbol"); a.to_parquet(D + "/assets.parquet"); return a
def job(a):
    i, syms = a; f = f"{D}/day/{i}.parquet"
    if os.path.exists(f): return 0
    out = []
    for s, e in W:
        z = {}
        for adj in ("all", "raw"):
            r = [(k, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for k, v in net.pages("bars", syms, s, e, timeframe="1Day", adjustment=adj).items() for x in v]
            z[adj] = pd.DataFrame(r, columns=["sym", "day", "o", "h", "l", "c", "v"])
        if len(z["all"]): out.append(z["all"].drop(columns="v").merge(z["raw"][["sym", "day", "c", "v"]].rename(columns=dict(c="rc", v="rv")), on=["sym", "day"]))
    d = pd.concat(out) if out else pd.DataFrame(columns=["sym", "day", "o", "h", "l", "c", "rc", "rv"])
    d = d.sort_values(["sym", "day"]); dv = (d.rc * d.rv).groupby(d.sym).transform(lambda q: q.rolling(20).mean()); d = d[dv.groupby(d.sym).transform("max") >= 3e7]    # names that never reach $30M a day can never be eligible
    d.to_parquet(f); return len(d)
def batch(b):
    with ThreadPoolExecutor(5) as ex: return sum(ex.map(job, b))
if __name__ == "__main__":
    os.makedirs(D + "/day", exist_ok=True); a = assets() if not os.path.exists(D + "/assets.parquet") else pd.read_parquet(D + "/assets.parquet")
    dd = pd.read_parquet(D + "/dead.parquet"); sy = sorted(set(a.symbol) | set(dd.symbol)); J = [(i // 50, sy[i:i + 50]) for i in range(0, len(sy), 50)]; print(len(sy), len(J), flush=True)
    with ProcessPoolExecutor(4) as ex:
        for n, k in enumerate(ex.map(batch, [J[i:i + 5] for i in range(0, len(J), 5)])): print(n, k, flush=True) if n % 10 == 0 else None
    d = pd.concat([pd.read_parquet(f"{D}/day/{i}.parquet") for i, _ in J]); d.to_parquet(D + "/daily.parquet"); print(len(d), d.sym.nunique())
