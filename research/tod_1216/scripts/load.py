"""Load live run-1 closed lots from the local read-only journal copies, LR8 R (same as mcf.report.c20.read_journals)."""
import sqlite3, sys
import pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code")
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES
JR = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/jr1216"
WORK = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
cfg = load_config()
tr = []
for acct, br in BRANCHES.items():
    con = sqlite3.connect(f"file:{JR}/{br}.db?mode=ro", uri=True)
    x = pd.read_sql("SELECT strategy, symbol, side, date, signal_time, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, "
                    "shares, pnl, pnl_adj, r_multiple, mae_r, mfe_r FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    con.close()
    x["account"] = acct
    tr.append(x)
t = pd.concat(tr, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t["r"] = cost_r_lr8(t, cfg).astype(float)
t = t[t["r"].notna()]
t["entry_time"] = t["entry_time"].astype(str)
t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"].str[:16]
t = t.drop_duplicates("k").drop(columns="k").reset_index(drop=True)
for c in ("entry_time", "exit_time", "signal_time"):
    t[c + "_et"] = pd.to_datetime(t[c], utc=True, format="mixed", errors="coerce").dt.tz_convert("America/New_York").dt.tz_localize(None)
t["gross_r"] = t["side"] * (t["exit"] - t["entry"]) / (t["entry"] - t["stop"]).abs()
t.drop(columns=["meta"]).to_pickle(f"{WORK}/lots.pkl")
print(len(t), t["date"].min(), t["date"].max())
print(t.groupby("account").size())
print(t[t.date>="2026-12-02"].exit_reason.value_counts().head(20))
