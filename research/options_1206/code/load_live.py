"""Load live paper trades from the 10 journal copies, normalise timestamps to ET, LR8 cost R. Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES
J = Path(sys.argv[1]); OUT = Path(sys.argv[2])
cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    con = sqlite3.connect(str(J / f"{br}.db"))
    x = pd.read_sql("SELECT t.id, strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, "
                    "exit_reason, shares, pnl, pnl_adj, r_multiple, mae_r, mfe_r FROM trades t JOIN runs r ON r.id=t.run_id "
                    "WHERE r.kind='paper' AND exit_time IS NOT NULL", con)
    con.close(); x["acct"] = acct; parts.append(x)
T = pd.concat(parts, ignore_index=True)
for c in ("signal_time", "entry_time", "exit_time"):
    T[c] = pd.to_datetime(T[c], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["date"] = T.entry_time.dt.strftime("%Y-%m-%d")
T["r_journal"] = T.r_multiple
T["r_lr8"] = cost_r_lr8(T, cfg).astype(float)
print("rows", len(T), T.date.min(), T.date.max())
T["k"] = T.strategy + "|" + T.symbol + "|" + T.date + "|" + T.entry_time.dt.strftime("%H:%M")
print("unique signals", T.k.nunique())
T.to_parquet(OUT)
print(T.groupby("acct").size().to_dict())
