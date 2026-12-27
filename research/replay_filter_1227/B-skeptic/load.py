"""Swarm B skeptic: load Live (run kind paper) trades from origin/mcf-data* journals, LR8 R, dates >= 2026-09-01."""
import sqlite3, subprocess, sys, tempfile
import pandas as pd
ROOT = "/home/user/MCF"; sys.path.insert(0, ROOT)
from mcf.costs import cost_r_lr8, _report_cfg
from mcf.research.shadow_calib import BRANCHES
cfg = _report_cfg(); out = []
for acct, br in BRANCHES.items():
    try:
        raw = subprocess.run(["git", "-C", ROOT, "show", f"origin/{br}:journal.db"], capture_output=True, check=True).stdout
    except subprocess.CalledProcessError:
        print("miss", br); continue
    with tempfile.NamedTemporaryFile(suffix=".db") as f:
        f.write(raw); f.flush(); con = sqlite3.connect(f.name)
        runs = pd.read_sql("SELECT id, kind FROM runs", con)
        ids = runs.loc[runs.kind == "paper", "id"].tolist()
        if not ids: continue
        t = pd.read_sql("SELECT * FROM trades WHERE run_id=? AND exit_time IS NOT NULL AND date>='2026-09-01'", con, params=[int(min(ids))])
        con.close()
    if not len(t): continue
    t = t.reset_index(drop=True)
    t["r"] = cost_r_lr8(t, cfg).astype(float); t["account"] = acct
    out.append(t[["account", "strategy", "date", "side", "r"]]); print(acct, len(t))
df = pd.concat(out, ignore_index=True); df["date"] = df.date.astype(str).str[:10]
df.to_parquet(sys.argv[1]); print(len(df), df.date.min(), df.date.max())
