"""BDI 1202 step 0/COVERAGE: Primary-candidates group (top 10, docs/live/primary_candidates.json 12-01 membership) daily R by
SPY day type (open->close up > +0.25%, down < -0.25%, quiet between) and by SPY gap sign, 10-06..12-02. Live run-1 lots in every
non-Graveyard account, identical signals (setup, symbol, side, entry minute) once; R = pnl_adj / $risk (booked, after costs;
pre-11-12 rows NOT re-costed to LR8 - descriptive, hindsight membership). Usage: python cand_daytype.py <scratch>.
Educational only - not financial advice."""
import json, sqlite3, sys
from datetime import datetime
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.data.priors import _client
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
S = Path(sys.argv[1]); MEM = json.load(open(S / "pc.json"))["membership"]["10"]["members"]
T = []
for a in ("p", "od", "ta", "tb", "tc", "td", "te", "tf", "gen"):
    x = pd.read_sql("select date, symbol, strategy, side, entry_time, entry, stop, shares, pnl_adj from trades where run_id=1 and date>='2026-10-06'",
                    sqlite3.connect(S / a / "journal.db")); T.append(x[x.strategy.isin(MEM)].assign(acct=a))
T = pd.concat(T); T["k"] = pd.to_datetime(T.entry_time, utc=True, format="mixed").dt.floor("min")
T = T.drop_duplicates(["strategy", "symbol", "side", "k"]); T["R"] = T.pnl_adj / ((T.entry - T.stop).abs() * T.shares).replace(0, np.nan)
b = _client().get_stock_bars(StockBarsRequest(symbol_or_symbols=["SPY", "QQQ"], timeframe=TimeFrame.Day, start=datetime(2026, 10, 1),
                             end=datetime(2026, 12, 3), feed="sip")).df
b = b.reset_index(); b["d"] = b.timestamp.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
sp = b[b.symbol == "SPY"].set_index("d"); qq = b[b.symbol == "QQQ"].set_index("d")
oc = (sp.close / sp.open - 1) * 100; gap = (sp.open / sp.close.shift(1) - 1) * 100; qoc = (qq.close / qq.open - 1) * 100
day = T.groupby("date").R.agg(["sum", "size"])
day["oc"] = oc.reindex(day.index); day["gap"] = gap.reindex(day.index); day["qoc"] = qoc.reindex(day.index)
day["type"] = np.where(day.oc > 0.25, "up", np.where(day.oc < -0.25, "down", "quiet"))
day["gtype"] = np.where(day.gap > 0.25, "gap-up", np.where(day.gap < -0.25, "gap-down", "flat-open"))
day["dir"] = np.where(day.gap * day.oc < 0, "reversal", "with-gap")
print(f"members {len(MEM)}, lots {len(T)}, sessions {len(day)}")
for c in ("type", "gtype", "dir"):
    print(day.groupby(c)["sum"].agg(["size", "sum", "mean", lambda x: (x > 0).mean()]).round(2).rename(columns={"<lambda_0>": "green"}).to_string(), "\n")
print(day.groupby(["gtype", "type"])["sum"].agg(["size", "sum", "mean"]).round(2).to_string())
print("\nworst 8 days:\n", day.sort_values("sum").head(8).round(2).to_string())
print("Educational only - not financial advice.")
