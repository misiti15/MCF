"""BD&I 1128 rule-18 rework of nightly-1124-thin-open-print-guard (PLAN.md). The GAPDEF-1124 live engine
(research/bdi/gapdef_1124/gapdef_live.py) with its two gap configs replaced by TP1 / TP2; family, dedupe and R as there,
window extended to 11-27. Gaps: GAPDEF live_gaps.csv.gz + Alpaca SIP (market-data GET) for the missing symbol-days.
Usage: python tp.py <scratch with <acct>/journal.db>     Educational only - not financial advice."""
import re, sqlite3, sys
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
from mcf.data.priors import _client  # noqa: E402
from alpaca.data.requests import StockBarsRequest  # noqa: E402
from alpaca.data.timeframe import TimeFrame  # noqa: E402
S = Path(sys.argv[1]); TZ = "America/New_York"
ACC = dict(primary="Primary", testing="On Deck", testing2="Testing A", explore1="Testing B", livelab="Testing C", testingd="Testing D",
           testinge="Testing E", testingf="Testing F", gen="Gen", graveyard="Graveyard")
FAM = re.compile(r"^(RW1-gapdn|RW3-gapdn|RW5-heat30-flowsell-rsi5pop-gapdn|RW7-gapdn|RW3S-gapdn|NM-MF3-qqqdn-gapdn|L3-gap-slope-)")


def own(s):
    if s.startswith("L3-gap-slope-fromopen-FD-WB4"): return -3.2
    if s.startswith("L3-"): return -2.6573517322540283
    if s.startswith("RW7-gapdn-bounce-early-short-FD-WB3"): return -0.5
    return 0.0


T = []
for a, nm in ACC.items():
    t = pd.read_sql("select date, symbol, strategy, side, entry_time, entry, stop, shares, pnl_adj from trades where run_id=1 "
                    "and date>='2026-10-23' and date<='2026-11-27' and side=-1 and exit is not null", sqlite3.connect(S / a / "journal.db"))
    t["acct"] = nm; T.append(t[t.strategy.str.match(FAM)])
T = pd.concat(T, ignore_index=True)
T["et"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.tz_convert(TZ); T["em"] = T.et.dt.hour * 60 + T.et.dt.minute
T["R"] = T.pnl_adj / ((T.entry - T.stop).abs() * T.shares).replace(0, np.nan)
T = T.drop_duplicates(["date", "symbol", "strategy", "em"]).reset_index(drop=True)
K0 = pd.read_csv(ROOT / "research/bdi/gapdef_1124/live_gaps.csv.gz")
need = T[["date", "symbol"]].drop_duplicates().merge(K0[["date", "symbol"]], how="left", indicator=True)
need = need[need._merge == "left_only"][["date", "symbol"]]
print(f"family trades {len(T)} (deduped); symbol-days to fetch {len(need)}")
dc = _client(); syms = sorted(need.symbol.unique()); D = []
for i in range(0, len(syms), 200):
    D.append(dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=syms[i:i + 200], timeframe=TimeFrame.Day, start=datetime(2026, 10, 20),
                                                end=datetime(2026, 11, 28), feed="sip", adjustment="raw")).df)
D = pd.concat(D).reset_index(); D["date"] = D.timestamp.dt.tz_convert(TZ).dt.date.astype(str); D = D.sort_values(["symbol", "date"])
D["pc"] = D.groupby("symbol").close.shift(1)
M = []
for d, k in need.groupby("date"):
    a0 = pd.Timestamp(f"{d} 09:30", tz=TZ); ss = sorted(k.symbol.unique())
    for i in range(0, len(ss), 400):
        x = dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=ss[i:i + 400], timeframe=TimeFrame.Minute, start=a0.to_pydatetime(),
                                               end=(a0 + timedelta(minutes=1)).to_pydatetime(), feed="sip")).df
        if len(x):
            x = x.reset_index(); x = x[x.timestamp.dt.tz_convert(TZ) == a0]; x["date"] = d; M.append(x)
M = pd.concat(M)[["symbol", "date", "open", "high", "low", "close", "volume", "vwap"]].rename(columns={"open": "o930", "vwap": "vw930", "volume": "v930"})
M["vw930"] = M.vw930.where(M.vw930 > 0, (M.high + M.low + M.close) / 3)
K1 = need.merge(D[["symbol", "date", "pc"]], on=["symbol", "date"], how="left").merge(M[["symbol", "date", "o930", "vw930"]], on=["symbol", "date"], how="left")
K1["gap_print"] = (K1.o930 / K1.pc - 1) * 100; K1["gapV"] = (K1.vw930 / K1.pc - 1) * 100
K = pd.concat([K0[["date", "symbol", "gap_print", "gapV"]], K1[["date", "symbol", "gap_print", "gapV"]]])
K.to_csv(HERE / "tp_gaps.csv.gz", index=False, float_format="%.4f")
T = T.merge(K, on=["date", "symbol"], how="left"); T["miss"] = T.gapV.isna() | T.gap_print.isna(); T["own"] = T.strategy.map(own)
ownV = np.where(T.strategy.str.startswith(("L3-", "RW7-gapdn-bounce-early-short-FD-WB3")), T.gapV <= T.own,
                np.where(T.strategy.str.startswith("NM-MF3"), T.gapV <= 0, T.gapV < 0))
keep = {"TP1": T.miss | ~(((T.gap_print < 0) != (T.gapV < 0)) | ((T.gap_print - T.gapV).abs() > 1.0)),
        "TP2": T.miss | ownV}
print(f"missing gaps (kept as is): {int(T.miss.sum())}")
rows, setr = [], []
for c, k in keep.items():
    rm = T[~k]; dd = (-rm.R).groupby(rm.date).sum(); dR = dd.sum()
    ps = T.assign(rm=~k).groupby("strategy").apply(lambda g: pd.Series(dict(n=len(g), removed=int(g.rm.sum()), dR=-g.R[g.rm].sum(),
                                                                         accts=",".join(sorted(g.acct.unique())))), include_groups=False)
    ps = ps[ps.removed > 0].reset_index(); ps["cfg"] = c; setr.append(ps)
    b, w = ps[ps.dR > 0], ps[ps.dR < 0]
    rows.append(dict(cfg=c, removed=len(rm), removed_avgR=round(rm.R.mean(), 3) if len(rm) else None, dR=round(dR, 2),
                     dR_wo_best=round(dR - dd.max(), 2) if len(dd) else 0, best_day=f"{dd.idxmax()[5:]} {dd.max() / dR:.0%}" if dR > 0 else "",
                     sessions_pos=f"{int((dd > 0).sum())}/{len(dd)}", better=f"{len(b)} ({b.dR.sum():+.2f})", worse=f"{len(w)} ({w.dR.sum():+.2f})",
                     largest_worse=round(w.dR.min(), 2) if len(w) else 0, primary=f"{int((rm.acct == 'Primary').sum())} lots {-rm[rm.acct == 'Primary'].R.sum():+.2f}R"))
R = pd.DataFrame(rows); P = pd.concat(setr)
pd.set_option("display.width", 300)
txt = R.to_string(index=False) + "\n\nper setup:\n" + P.sort_values(["cfg", "dR"]).round(3).to_string(index=False)
txt += "\n\nremoved lots (TP1):\n" + T[~keep["TP1"]][["date", "acct", "symbol", "strategy", "gap_print", "gapV", "R"]].round(2).to_string(index=False)[:4000]
R.to_csv(HERE / "tp_results.csv", index=False); P.round(3).to_csv(HERE / "tp_setups.csv", index=False)
(HERE / "tp_out.txt").write_text(txt + "\n\nEducational only - not financial advice.\n"); print(txt[:6000])
