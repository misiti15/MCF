"""Step 1: daily bars for every US symbol Alpaca knows, dead ones included -> candidate gap events (prior-day facts only).
Candidate = |open / prior close - 1| >= 4% (all-adjusted), prior raw close >= $5, 20-session mean dollar volume >= $20M, 20 real sessions in a row.
Windows 2016-01-04..2024-10-31 and 2025-03-01..2026-12-23; the locked block is never requested. Usage: EG_DATA=<dir> python s1_daily.py
Educational only - not financial advice."""
import os, re, sys, json
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd, net
D = os.environ["EG_DATA"]; W = [("2016-01-04", "2024-10-31"), ("2025-03-01", "2026-12-23")]; API = "https://paper-api.alpaca.markets/v2/"
def assets():
    a = [x for st in ("active", "inactive") for x in net.get(API + "assets", dict(status=st, asset_class="us_equity"))]
    a = pd.DataFrame(a)[["symbol", "name", "exchange", "status", "easy_to_borrow"]]
    a = a[a.symbol.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")].sort_values("status").drop_duplicates("symbol"); a.to_parquet(D + "/assets.parquet"); return a
def cal():
    c = pd.DataFrame(net.get(API + "calendar", dict(start="2016-01-04", end="2026-12-23")))[["date", "open", "close"]]; c.to_parquet(D + "/cal.parquet"); return c
def df(q):
    r = [(s, x["t"][:10], x["o"], x["h"], x["l"], x["c"], x["v"]) for s, v in q.items() for x in v]
    return pd.DataFrame(r, columns=["sym", "day", "o", "h", "l", "c", "v"])
def job(a):
    i, syms, S = a; f = f"{D}/ev/{i}.parquet"
    if os.path.exists(f): return 0
    out = []
    for s, e in W:
        A = df(net.pages("bars", syms, s, e, timeframe="1Day", adjustment="all"))
        if A.empty: continue
        R = df(net.pages("bars", syms, s, e, timeframe="1Day", adjustment="raw"))[["sym", "day", "o", "c", "v"]].rename(columns=dict(o="ro", c="rc", v="rv"))
        x = A.merge(R, on=["sym", "day"]); x["k"] = x.day.map(S); x = x[x.k.notna()].sort_values(["sym", "k"]); g = x.groupby("sym")
        x["pc"] = g.c.shift(1); x["rpc"] = g.rc.shift(1); x["run"] = x.k - g.k.shift(20)
        tr = np.maximum(x.h, x.pc) - np.minimum(x.l, x.pc); x["atrp"] = tr.groupby(x.sym).transform(lambda q: q.rolling(14).mean().shift(1)) / x.pc
        x["dv"] = x.rc * x.rv; x["adv"] = x.groupby("sym").dv.transform(lambda q: q.rolling(20).mean().shift(1)); x["gap"] = x.o / x.pc - 1
        for n in (1, 2, 5, 20): x[f"p{n}"] = x.pc / g.c.shift(n + 1) - 1
        out.append(x[(x.gap.abs() >= .04) & (x.rpc >= 5) & (x.adv >= 20e6) & (x.run == 20)][["sym", "day", "k", "gap", "pc", "rpc", "ro", "o", "atrp", "adv", "rv", "p1", "p2", "p5", "p20"]])
    (pd.concat(out) if out else pd.DataFrame()).to_parquet(f); return len(syms)
def batch(b):
    with ThreadPoolExecutor(6) as ex: return list(ex.map(job, b))
def run(sy, S, off):
    J = [(off + i // 60, sy[i:i + 60], S) for i in range(0, len(sy), 60)]; print(len(sy), "symbols", len(J), "chunks", flush=True)
    with ProcessPoolExecutor(5) as ex: list(ex.map(batch, [J[i:i + 6] for i in range(0, len(J), 6)]))
    return pd.concat([pd.read_parquet(f"{D}/ev/{i}.parquet") for i, *_ in J])
if __name__ == "__main__":
    """Default: the asset list -> cand.parquet. 'dead': the s0_dead.py tickers -> cand_dead.parquet, minus rows that are an old ticker of a company already in cand (same day, open, volume, prior close)."""
    os.makedirs(D + "/ev", exist_ok=True); a = assets() if not os.path.exists(D + "/assets.parquet") else pd.read_parquet(D + "/assets.parquet"); c = cal(); S = {d: i for i, d in enumerate(c.date)}; K = ["day", "ro", "rv", "rpc"]
    if "dead" in sys.argv:
        dd = pd.read_parquet(D + "/dead.parquet"); E = run(sorted(dd.symbol), S, 10000); n0 = len(E); old = pd.read_parquet(D + "/cand.parquet")[K].assign(dup=1)
        E = E.merge(old, on=K, how="left"); E = E[E.dup.isna()].drop(columns="dup").sort_values(["day", "sym"]).drop_duplicates(K); E["name"], E["exchange"], E["status"], E["easy_to_borrow"] = "", "", "dead", False; E.to_parquet(D + "/cand_dead.parquet")
    else:
        E = run(sorted(a.symbol), S, 0); n0 = len(E); E = E.merge(a, left_on="sym", right_on="symbol").sort_values(["day", "status", "sym"]).drop_duplicates(K); E.drop(columns="symbol").to_parquet(D + "/cand.parquet")
    print("candidates", n0, "->", len(E), "days", E.day.nunique()); print(E.day.str[:4].value_counts().sort_index())
