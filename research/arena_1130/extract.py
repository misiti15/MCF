"""ARENA-1130: live journal extract (run_id=1, closed lots, LR8 R after costs) for every account.
Reads journal.db files copied from the mcf-data* branches into a scratch dir (argv[1]); writes the per-lot table to
argv[2] (scratch parquet/csv, not committed). Identical signals across accounts (setup|symbol|date|entry minute) are
counted once. Research only. Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
ACCTS = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen", "graveyard"]
parts = []
for a in ACCTS:
    con = sqlite3.connect(src / f"{a}.db")
    x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
                    "meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    con.close()
    x["account"] = a
    parts.append(x)
t = pd.concat(parts, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t["r"] = cost_r_lr8(t, load_config()).astype(float)
t = t[t["r"].notna()].copy()
t["et"] = pd.to_datetime(t["entry_time"].astype(str), utc=True, format="mixed")
t["xt"] = pd.to_datetime(t["exit_time"].astype(str), utc=True, format="mixed")
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["et"].dt.strftime("%Y-%m-%d %H:%M")
n0 = len(t)
t = t.drop_duplicates("k")
print("lots", n0, "after dedupe", len(t))
t[["account", "strategy", "symbol", "side", "date", "et", "xt", "r", "exit_reason"]].to_pickle(dst)
print(t.groupby("account").agg(lots=("r", "size"), first=("date", "min"), last=("date", "max")))
