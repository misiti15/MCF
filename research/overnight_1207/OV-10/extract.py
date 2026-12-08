"""OV-09 / OV-10 data pull (research only, read-only `git show` of the mcf-data* journals). Educational only - not
financial advice.

Writes to $OV_SCRATCH (never into the repo):
  live.parquet    closed live lots (run_id=1) of all 10 accounts + orders.entry_ref (decision price) + LR8 R
  whatif.parquet  what-if run trades (runs.kind='whatif') with the skip reason (`why=`) parsed from meta
Identical signals (setup|symbol|date|entry minute) counted once in live.parquet, as in mcf.report.c20.read_journals.
    python extract.py <repo_root_with_origin_refs> <mcf_package_root>
"""
from __future__ import annotations

import os
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

REPO = Path(sys.argv[1])
PKG = Path(sys.argv[2])
sys.path.insert(0, str(PKG))
from mcf.config import load_config            # noqa: E402
from mcf.costs import cost_r_lr8              # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402

OUT = Path(os.environ["OV_SCRATCH"])
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"


def main():
    cfg = load_config()
    tr, wi = [], []
    for acct, br in BRANCHES.items():
        raw = subprocess.run(["git", "-C", str(REPO), "show", f"origin/{br}:journal.db"], capture_output=True).stdout
        if not raw:
            print("no journal", acct)
            continue
        with tempfile.NamedTemporaryFile(suffix=".db", dir=OUT) as f:
            f.write(raw)
            f.flush()
            con = sqlite3.connect(f.name)
            x = pd.read_sql("SELECT t.strategy, t.symbol, t.side, t.date, t.signal_time, t.entry_time, t.exit_time, "
                            "t.entry, t.stop, t.target, t.exit, t.exit_reason, t.meta, t.shares, t.pnl, t.pnl_adj, "
                            "t.r_multiple, t.slip_bps, t.broker_order_id, o.entry_ref FROM trades t LEFT JOIN orders o "
                            "ON o.broker_order_id = t.broker_order_id WHERE t.run_id=1 AND t.exit_time IS NOT NULL", con)
            w = pd.read_sql("SELECT t.strategy, t.symbol, t.side, t.date, t.signal_time, t.entry_time, t.entry, t.stop, "
                            "t.target, t.exit, t.exit_reason, t.r_multiple, t.meta FROM trades t JOIN runs r ON "
                            "t.run_id = r.id WHERE r.kind = 'whatif'", con)
            con.close()
        x["account"] = acct
        w["account"] = acct
        tr.append(x)
        wi.append(w)
        print(acct, len(x), len(w))
    t = pd.concat(tr, ignore_index=True)
    t["date"] = t["date"].astype(str).str[:10]
    t = t[~((t["date"] >= LOCK0) & (t["date"] <= LOCK1))]
    t["r_lr8"] = cost_r_lr8(t, cfg).astype(float)
    t = t[t["r_lr8"].notna()]
    t["entry_time"] = t["entry_time"].astype(str).str[:16]
    t["k"] = t["strategy"] + "|" + t["symbol"] + "|" + t["date"] + "|" + t["entry_time"]
    t = t.drop_duplicates("k").drop(columns="k").reset_index(drop=True)
    t.to_parquet(OUT / "live.parquet")
    w = pd.concat(wi, ignore_index=True)
    w["date"] = w["date"].astype(str).str[:10]
    w = w[~((w["date"] >= LOCK0) & (w["date"] <= LOCK1))]
    w["why"] = w["meta"].fillna("").str.extract(r"why=(.*)$")[0].fillna("")
    w["st"] = w["meta"].fillna("").str.extract(r"status=(\w+)")[0].fillna("")
    w.drop(columns=["meta"]).to_parquet(OUT / "whatif.parquet")
    print("live", len(t), t["date"].min(), t["date"].max(), "whatif", len(w))


if __name__ == "__main__":
    main()
