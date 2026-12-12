"""RETIRE-CHECK 1212 diagnosis on the whole live record (LR8 R after costs, identical signals once): where each setup
loses - entry hour, side, SPY day type (close vs 09:30 open: up > +0.3%, down < -0.3%), SPY at 10:00 vs the open,
gap, ATR% (14-day ATR / prior close), ETF vs stock (name heuristic on data/universe.csv), exit reason, account, losers'
cluster (worst days' share of all losses), stop give-back (losers that were >= +0.5R first, journal mfe_r).
Usage: python diag.py LIVE lots.parquet CTXDIR OUT.json. Educational only - not financial advice."""
import json, re, sys
import numpy as np, pandas as pd
LIVE, LOTS, CTX, OUT = sys.argv[1:5]
t = pd.read_parquet(LOTS)
IDS = ["ST4-emadn-long-am-t1s05-FD", "orb20_a", "MF4-h40-open-flowsell", "CWT13-vwapstretch-z075-long"]
d = pd.read_parquet(f"{CTX}/daily.parquet")
d["date"] = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
d = d.sort_values(["symbol", "date"])
d["pc"] = d.groupby("symbol").c.shift()
tr = np.maximum(d.h - d.l, np.maximum((d.h - d.pc).abs(), (d.l - d.pc).abs()))
d["atr14_prev"] = tr.groupby(d.symbol).transform(lambda x: x.rolling(14).mean().shift())
d["gap"] = (d.o / d.pc - 1) * 100; d["atrp"] = d.atr14_prev / d.pc * 100
m = pd.read_parquet(f"{CTX}/spy_1m.parquet")
ts = pd.to_datetime(m.t, utc=True).dt.tz_convert("America/New_York")
m["date"] = ts.dt.strftime("%Y-%m-%d"); m["hm"] = ts.dt.hour * 100 + ts.dt.minute
m = m[(m.hm >= 930) & (m.hm < 1600)]
g = m.groupby("date")
spy = pd.DataFrame({"o": g.apply(lambda x: x[x.hm == 930].o.iloc[0] if (x.hm == 930).any() else x.o.iloc[0]),
                    "c1000": g.apply(lambda x: x[x.hm <= 959].c.iloc[-1]), "cl": g.c.last()})
spy["day"] = (spy.cl / spy.o - 1) * 100; spy["at10"] = (spy.c1000 / spy.o - 1) * 100
u = pd.read_csv(f"{LIVE}/data/universe.csv")
ETF = re.compile(r"\bETF\b|\bETN\b|Fund|Trust|iShares|ProShares|Direxion|SPDR|Leverage|\b[23]X\b|Bull|Bear|Daily|Index|Shares", re.I)
etf = dict(zip(u.symbol, u.name.fillna("").map(lambda s: bool(ETF.search(s)) and "Inc" not in s and "Corp" not in s)))
t = t.merge(d[["symbol", "date", "gap", "atrp"]], on=["symbol", "date"], how="left")
t["spy_day_pct"] = t.date.map(spy.day); t["spy_1000_pct"] = t.date.map(spy.at10)
t["hour"] = (t.tod // 100).astype(int)
t["side_s"] = np.where(t.side.astype(str).str.lower().isin(["long", "buy", "1"]), "long", "short")
t["spy_day"] = pd.cut(t.spy_day_pct, [-99, -0.3, 0.3, 99], labels=["down", "flat", "up"]).astype(str)
t["spy_1000"] = pd.cut(t.spy_1000_pct, [-99, -0.3, 0.3, 99], labels=["< -0.3%", "-0.3..+0.3%", "> +0.3%"]).astype(str)
t["gap_b"] = pd.cut(t.gap, [-99, -2, -0.5, 0.5, 2, 99], labels=["<= -2%", "-2..-0.5%", "flat", "+0.5..+2%", ">= +2%"]).astype(str)
t["atr_b"] = pd.cut(t.atrp, [0, 2, 4, 7, 999], labels=["< 2%", "2-4%", "4-7%", ">= 7%"]).astype(str)
t["etf"] = np.where(t.symbol.map(etf).fillna(False), "ETF", "stock")
t["exit"] = t.exit_reason.astype(str).str.split(":").str[0]


def grp(x, k):
    a = x.groupby(k).r.agg(["size", "mean", "sum"])
    return {str(i): [int(r["size"]), round(float(r["mean"]), 3), round(float(r["sum"]), 2)] for i, r in a.iterrows()}


out = {}
for s in IDS:
    x = t[t.strategy == s]
    day = x.groupby("date").r.sum().sort_values()
    loss = -x.r[x.r < 0].sum()
    worst3 = day.head(3)
    los = x[x.r < 0]
    o = {k: grp(x, c) for k, c in [("hour", "hour"), ("side", "side_s"), ("spy_day", "spy_day"), ("spy_1000", "spy_1000"),
                                    ("gap", "gap_b"), ("atr_pct", "atr_b"), ("etf", "etf"), ("exit", "exit"), ("account", "account")]}
    o["worst_days"] = [[dd, int((x.date == dd).sum()), round(float(v), 2), round(float(spy.day.get(dd, np.nan)), 2)] for dd, v in worst3.items()]
    o["best_days"] = [[dd, int((x.date == dd).sum()), round(float(v), 2)] for dd, v in day.tail(3)[::-1].items()]
    o["worst3_share_of_losses"] = round(float(-worst3.clip(upper=0).sum() / loss), 3) if loss > 0 else None
    o["avg_wo_worst_day"] = round(float(x[x.date != day.index[0]].r.mean()), 3)
    o["losers"] = {"n": int(len(los)), "mfe_ge_05": int((los.mfe_r >= 0.5).sum()), "mfe_ge_1": int((los.mfe_r >= 1).sum()),
                   "stop_n": int((los.exit == "stop").sum())}
    o["top_symbols_loss"] = {k: [int(v[0]), round(float(v[1]), 2)] for k, v in x.groupby("symbol").r.agg(["size", "sum"]).sort_values("sum").head(5).iterrows()}
    out[s] = o
    print("==", s)
    for k in ["hour", "side", "spy_day", "spy_1000", "gap", "atr_pct", "etf", "exit"]:
        print(" ", k, o[k])
    print("  worst", o["worst_days"], "share", o["worst3_share_of_losses"], "w/o worst day", o["avg_wo_worst_day"], o["losers"], o["top_symbols_loss"])
json.dump(out, open(OUT, "w"), indent=1)
t.drop(columns=["meta"]).to_parquet(OUT.replace(".json", "_trades.parquet"))
