"""GW17 step 1: Live signals (run 1) + what-if rows + traded lots from every non-Graveyard journal, 12-02..12-31.
Reads journals via `git show` one at a time (read-only). Usage (from the code worktree): python load_live.py SCRATCH.
Writes SCRATCH/sig.parquet, whatif.parquet, lots.parquet. Educational only - not financial advice."""
import os, sqlite3, subprocess, sys
import pandas as pd
sys.path.insert(0, ".")
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES
D = sys.argv[1]
FIRST, LAST = "2026-12-02", "2026-12-31"
cfg = load_config()
S, W, L = [], [], []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    p = os.path.join(D, "j.db")
    with open(p, "wb") as f:
        subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{br}:journal.db"], stdout=f, check=True)
    con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    s = pd.read_sql(f"SELECT day, ts, symbol, strategy, side, ref_price, stop, target, status, reason, info FROM signals "
                    f"WHERE run_id = 1 AND day >= '{FIRST}' AND day <= '{LAST}'", con)
    w = pd.read_sql("SELECT t.* FROM trades t JOIN runs r ON r.id = t.run_id WHERE r.kind = 'whatif' "
                    f"AND t.date >= '{FIRST}' AND t.date <= '{LAST}T99'", con)
    l = pd.read_sql("SELECT t.strategy, t.symbol, t.side, t.date, t.entry_time, t.exit_time, t.entry, t.stop, t.target, t.exit, "
                    "t.exit_reason, t.meta, t.shares, t.pnl, t.pnl_adj, t.r_multiple FROM trades t JOIN runs r ON r.id = t.run_id "
                    "WHERE t.run_id = 1 AND r.kind = 'paper' AND t.exit_time IS NOT NULL", con)
    con.close(); os.remove(p)
    for x in (s, w, l):
        x["acct"] = acct
    S.append(s); W.append(w); L.append(l)
    print(acct, len(s), len(w), len(l), flush=True)
s, w, l = (pd.concat(x, ignore_index=True) for x in (S, W, L))
l["et"] = pd.to_datetime(l["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
l["date"] = l["et"].dt.strftime("%Y-%m-%d")
l = l[(l.date >= FIRST) & (l.date <= LAST)].copy()
l["r"] = cost_r_lr8(l, cfg).astype(float)
l["tod"] = l.et.dt.strftime("%H:%M")
l = l.drop(columns=["et"])
s.to_parquet(f"{D}/sig.parquet"); w.to_parquet(f"{D}/whatif.parquet"); l.to_parquet(f"{D}/lots.parquet")
print(len(s), len(w), len(l), s.status.value_counts().to_dict())
