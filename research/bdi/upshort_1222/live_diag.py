"""upshort_1222 step 1 (diagnosis): every arena SHORT setup with >= 20 live trades (Graveyard out; GEN kept, tagged),
live R (LR8) split by SPY day type. Day type = SPY return from the 09:50 reference (close of the 09:45-09:50 5-min bar)
to the close (owner anchor rule 2026-11-14); open-to-close shown beside it. Buckets: up > +0.3%, flat, down < -0.3%.
Per bucket: trades, sessions, avg R, avg R w/o best day (best session inside the bucket), day-clustered t.
Then: what the up-day shorts that work have in common (relative weakness vs SPY at entry, gap, time, prior 5-day
return, day volume, price, ETF vs stock).
    python research/bdi/upshort_1222/live_diag.py <scratch>    -> live_by_daytype.csv, live_features.txt (this folder)
Educational only - not financial advice."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

S = Path(sys.argv[1]); OUT = Path(__file__).resolve().parent
TZ = "America/New_York"
T = pd.read_parquet(S / "trades.parquet")
D = pd.read_parquet(S / "daily.parquet")
D["date"] = pd.to_datetime(D["timestamp"], utc=True).dt.tz_convert(TZ).dt.strftime("%Y-%m-%d")
D = D.sort_values(["symbol", "date"])
g = D.groupby("symbol")
D["pc"] = g.close.shift(1)
D["c5"] = g.close.shift(6)
D["v20"] = g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).mean())
D["gap"] = (D.open / D.pc - 1) * 100
D["o2c"] = (D.close / D.open - 1) * 100
D["p5"] = (D.pc / D.c5 - 1) * 100
D["rvol"] = D.volume / D.v20
M = pd.read_parquet(S / "idx_5m.parquet")
M["ts"] = pd.to_datetime(M["timestamp"], utc=True).dt.tz_convert(TZ)
M["date"] = M.ts.dt.strftime("%Y-%m-%d"); M["tod"] = M.ts.dt.hour * 100 + M.ts.dt.minute
M = M[(M.tod >= 930) & (M.tod < 1600)]
ref = M[M.tod == 945].set_index(["symbol", "date"]).close
cls = M[M.tod == 1555].set_index(["symbol", "date"]).close
spyD = D[D.symbol == "SPY"].set_index("date")
qqqD = D[D.symbol == "QQQ"].set_index("date")
days = sorted(T.date.unique())
DT = pd.DataFrame({"date": days})
DT["spy950c"] = [(cls.get(("SPY", d)) / ref.get(("SPY", d)) - 1) * 100 if ("SPY", d) in ref.index else np.nan for d in days]
DT["qqq950c"] = [(cls.get(("QQQ", d)) / ref.get(("QQQ", d)) - 1) * 100 if ("QQQ", d) in ref.index else np.nan for d in days]
DT["spy_o2c"] = DT.date.map(spyD.o2c)
DT["spy_c2c"] = DT.date.map((spyD.close / spyD.pc - 1) * 100)
DT["bucket"] = np.select([DT.spy950c > 0.3, DT.spy950c < -0.3], ["up", "down"], "flat")
DT["bucket_o2c"] = np.select([DT.spy_o2c > 0.3, DT.spy_o2c < -0.3], ["up", "down"], "flat")
DT.round(3).to_csv(OUT / "live_daytypes.csv", index=False)
print(DT.bucket.value_counts().to_dict(), "o2c:", DT.bucket_o2c.value_counts().to_dict())

T = T.merge(DT, on="date", how="left")
key = D.set_index(["symbol", "date"])
T = T.join(key[["open", "gap", "o2c", "p5", "rvol"]], on=["symbol", "date"])
# SPY price at entry: close of the last completed 5-min bar before the entry minute
sp = M[M.symbol == "SPY"].set_index("ts").close.sort_index()
et = T.entry_time.dt.floor("5min") - pd.Timedelta(minutes=5)
T["spy_at"] = sp.reindex(pd.DatetimeIndex(et)).to_numpy()
T["spy_open"] = T.date.map(spyD.open)
T["fo_sym"] = (T.entry / T.open - 1) * 100
T["fo_spy"] = (T.spy_at / T.spy_open - 1) * 100
T["rs_entry"] = T.fo_sym - T.fo_spy
T["rs_day"] = T.o2c - T.spy_o2c
T["tod"] = T.entry_time.dt.hour * 100 + T.entry_time.dt.minute
T.to_parquet(S / "trades_feat.parquet")


def dstat(d):
    r = d.r_multiple
    if len(r) == 0:
        return dict(n=0)
    day = d.groupby("date").r_multiple.sum()
    dn = d.groupby("date").size()
    best = day.idxmax()
    wo = d[d.date != best].r_multiple
    mu = r.mean()
    se = np.sqrt(((day - dn * mu) ** 2).sum()) / len(r)
    return dict(n=len(r), sess=int(day.size), avg=round(mu, 3), wo_best=round(wo.mean(), 3) if len(wo) else np.nan,
                t=round(mu / se, 2) if se > 0 else np.nan, tot=round(r.sum(), 1))


sh = T[T.side < 0]
rows = []
for s, d in sh.groupby("strategy"):
    if len(d) < 20:
        continue
    row = dict(setup=s, acct=",".join(sorted(set(d.acct))), gen=s.upper().startswith("GEN"), **{f"all_{k}": v for k, v in dstat(d).items()})
    for b in ("up", "flat", "down"):
        row.update({f"{b}_{k}": v for k, v in dstat(d[d.bucket == b]).items()})
    row.update({f"upo2c_{k}": v for k, v in dstat(d[d.bucket_o2c == "up"]).items()})
    rows.append(row)
R = pd.DataFrame(rows).sort_values("up_avg", ascending=False)
R.to_csv(OUT / "live_by_daytype.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300)
cols = ["setup", "acct", "all_n", "all_avg", "all_wo_best", "up_n", "up_sess", "up_avg", "up_wo_best", "up_t", "flat_n", "flat_avg",
        "down_n", "down_avg", "upo2c_n", "upo2c_avg"]
print("short setups >= 20 trades:", len(R), " non-GEN:", int((~R.gen).sum()))
ok = R[(R.up_n >= 10)]
print("with >= 10 up-day trades:", len(ok), " up avg > 0:", int((ok.up_avg > 0).sum()), " up avg > 0 and w/o best > 0:",
      int(((ok.up_avg > 0) & (ok.up_wo_best > 0)).sum()))
nok = ok[~ok.gen]
print("non-GEN with >= 10 up-day trades:", len(nok), " up avg > 0:", int((nok.up_avg > 0).sum()), " both > 0:",
      int(((nok.up_avg > 0) & (nok.up_wo_best > 0)).sum()))
print(ok[cols].head(25).to_string(index=False))
print("...bottom 8"); print(ok[cols].tail(8).to_string(index=False))

# features: up-day shorts
lines = []
u = sh[sh.bucket == "up"].copy()
lines.append(f"ALL arena shorts on SPY-up days (09:50->close > +0.3%): {dstat(u)}; on flat {dstat(sh[sh.bucket=='flat'])}; down {dstat(sh[sh.bucket=='down'])}")
etf = set(pd.read_csv("/home/user/MCF/data/universe.csv").query("name.str.contains('ETF|Trust|Fund|ProShares|Direxion|2X|3X|Daily', case=False)", engine="python").symbol)
u["etf"] = u.symbol.isin(etf)
for nm, bins, labels in (
        ("rs_entry (sym from-open minus SPY from-open at entry, %)", [-99, -3, -1.5, -0.5, 0, 0.5, 1.5, 3, 99], None),
        ("gap %", [-99, -4, -1.5, -0.3, 0.3, 1.5, 4, 99], None),
        ("entry tod", [0, 1000, 1030, 1130, 1300, 1430, 1600], None),
        ("p5 prior 5-day return %", [-99, -8, -3, 0, 3, 8, 99], None),
        ("rvol (day vol / 20d avg, ex-post)", [0, 0.8, 1.2, 2, 4, 999], None),
        ("rs_day (sym o2c - SPY o2c, ex-post)", [-99, -3, -1, 0, 1, 3, 99], None),
        ("entry price", [0, 10, 25, 75, 200, 1e6], None)):
    c = {"rs_entry (sym from-open minus SPY from-open at entry, %)": "rs_entry", "gap %": "gap", "entry tod": "tod",
         "p5 prior 5-day return %": "p5", "rvol (day vol / 20d avg, ex-post)": "rvol", "rs_day (sym o2c - SPY o2c, ex-post)": "rs_day",
         "entry price": "entry"}[nm]
    lines.append(f"\n== {nm}: up days  |  all other days")
    oth = sh[sh.bucket != "up"]
    for lab, a in u.groupby(pd.cut(u[c], bins), observed=True):
        b = oth[pd.cut(oth[c], bins) == lab]
        lines.append(f"  {str(lab):>18}  UP {dstat(a)}   |   OTHER {dstat(b)}")
lines.append(f"\n== ETF vs stock, up days: ETF {dstat(u[u.etf])}  stock {dstat(u[~u.etf])}")
lines.append(f"== non-GEN only, up days: {dstat(u[~u.strategy.str.upper().str.startswith('GEN')])}")
txt = "\n".join(lines)
(OUT / "live_features.txt").write_text("Educational only - not financial advice. Live arena shorts 10-06..12-21, LR8 R, deduped.\n" + txt + "\n")
print(txt)
