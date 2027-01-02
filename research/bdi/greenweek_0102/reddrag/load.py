"""GW8 reddrag step 1: closed live lots of every account (run 1), LR8 R after costs, identical signals once
(mcf.report.c20.read_journals conventions). Reads local copies of the journals (read-only).
    python load.py <code_root> <dir with j.db, j-<suffix>.db> <out.parquet>
Educational only - not financial advice."""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

CODE, D, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(CODE))
from mcf.config import load_config  # noqa: E402
from mcf.costs import cost_r_lr8  # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

cfg, parts = load_config(), []
for acct, br in BRANCHES.items():
    p = D / ("j.db" if br == "mcf-data" else "j-" + br.replace("mcf-data-", "") + ".db")
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
                    "meta, shares, pnl, pnl_adj, r_multiple FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    con.close()
    x["account"] = acct
    parts.append(x)
t = pd.concat(parts, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t["r"] = cost_r_lr8(t, cfg).astype(float)
t = t[t["r"].notna()]
t["entry_time"] = t["entry_time"].astype(str).str[:16]
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"]
t = t.drop_duplicates("k").drop(columns="k").reset_index(drop=True)
t[["strategy", "symbol", "side", "date", "entry_time", "r", "r_multiple", "account"]].to_parquet(OUT)
print(len(t), t.date.min(), t.date.max(), t.groupby("account").size().to_dict())
