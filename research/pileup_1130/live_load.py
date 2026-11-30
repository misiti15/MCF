"""PILEUP-1130 live loader: mcf.report.footrace.live_trades (run 1, LR8 R after costs, identical signals once) with the
entry minute kept (for the first-K-lots cap). Read-only `git show` of the mcf-data* journals.
Usage (cwd = repo checkout): PYTHONPATH=. python research/pileup_1130/live_load.py OUT.parquet
Educational only - not financial advice."""
import sqlite3
import subprocess
import sys
import tempfile

import pandas as pd

from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES

cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    raw = subprocess.run(["git", "show", f"origin/{br}:journal.db"], capture_output=True).stdout
    if not raw:
        continue
    with tempfile.NamedTemporaryFile(suffix=".db") as f:
        f.write(raw); f.flush()
        con = sqlite3.connect(f.name)
        x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, entry, stop, target, exit, exit_reason, meta, "
                        "shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
        con.close()
    x["account"] = acct
    parts.append(x)
t = pd.concat(parts, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t["r"] = cost_r_lr8(t, cfg).astype(float)
t = t[t["r"].notna()]
t["entry_time"] = t["entry_time"].astype(str).str[:16]
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"]
t = t.drop_duplicates("k")[["account", "strategy", "symbol", "date", "entry_time", "r"]].reset_index(drop=True)
t.to_parquet(sys.argv[1])
print(len(t), t.date.min(), t.date.max())
