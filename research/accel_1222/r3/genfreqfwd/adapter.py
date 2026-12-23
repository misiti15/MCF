"""genfreqfwd input adapter: Live run 1 seat-sessions and trades per (setup, date) from the account journals and the
setups/<date>.json rosters. Read-only. Educational only - not financial advice.

Two sources:
  --branches         production: `git show origin/<branch>:journal.db` and `origin/<branch>:setups/<date>.json`
                     (git fetch first, as research/reps2/nightly.py does)
  --journals DIR     local copies named journal.db (primary) / mcf-data-<account>.db; rosters still from git refs
Output: <out>/seat_sessions.csv (setup,date,seated,active,trades,r) and <out>/trades.csv (setup,date,symbol,entry_time,r)
Labels match accel/truth: seat-session = seated in ANY account (Graveyard included); active = any run-1 closed trade
(any account); R = mcf.costs.cost_r_lr8 (LR8 after costs); trades deduped on strategy|symbol|date|entry_time[:16].
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import subprocess
import tempfile
import time

import pandas as pd

BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "gen": "mcf-data-gen",
      "graveyard": "mcf-data-graveyard", "livelab": "mcf-data-livelab", "explore1": "mcf-data-explore1",
      "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge", "testingf": "mcf-data-testingf"}
ACCTS = list(BR)
Q = ("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, shares, "
     "pnl, pnl_adj, r_multiple FROM trades WHERE run_id = 1 AND exit_time IS NOT NULL AND date >= ? AND date <= ?")


def git(repo, *a, binary=False):
    p = subprocess.run(["git", "-C", repo, *a], capture_output=True)
    return p.stdout if binary else p.stdout.decode()


def rosters(repo: str, lo: str, hi: str) -> pd.DataFrame:
    out = []
    for acct, br in BR.items():
        names = git(repo, "ls-tree", "--name-only", f"origin/{br}", "setups/").split()
        for n in names:
            d = n.split("/")[-1][:10]
            if not (lo <= d <= hi):
                continue
            try:
                j = json.loads(git(repo, "show", f"origin/{br}:{n}"))
            except ValueError:
                continue
            for s, v in (j.get("strategies") or {}).items():
                if v.get("enabled"):
                    out.append((s, d, acct))
    return pd.DataFrame(out, columns=["setup", "date", "account"])


def journal_trades(repo: str, journals: str | None, lo: str, hi: str) -> pd.DataFrame:
    parts = []
    for a in ACCTS:
        tmp = None
        if journals:
            path = os.path.join(journals, "journal.db" if a == "primary" else f"mcf-data-{a}.db")
        else:
            raw = git(repo, "show", f"origin/{BR[a]}:journal.db", binary=True)
            if not raw:
                continue
            tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
            tmp.write(raw); tmp.close(); path = tmp.name
        if not os.path.exists(path):
            continue
        con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
        x = pd.read_sql(Q, con, params=(lo, hi + " 99"))
        con.close()
        if tmp:
            os.unlink(tmp.name)
        x["account"] = a
        parts.append(x)
    t = pd.concat(parts, ignore_index=True)
    t["date"] = t["date"].astype(str).str[:10]
    return t[(t.date >= lo) & (t.date <= hi)].reset_index(drop=True)


def build(repo: str, journals: str | None, lo: str, hi: str, out: str) -> dict:
    t0 = time.time()
    from mcf.config import load_config
    from mcf.costs import cost_r_lr8
    t = journal_trades(repo, journals, lo, hi)
    t["r"] = cost_r_lr8(t, load_config()).astype(float)
    t = t[t["r"].notna()]
    t["k"] = t.strategy + "|" + t.symbol + "|" + t.date + "|" + t.entry_time.astype(str).str[:16]
    t["o"] = t.account.map({a: i for i, a in enumerate(ACCTS)})
    t = t.sort_values(["o", "date", "entry_time"], kind="mergesort").drop_duplicates("k")
    t = t.rename(columns={"strategy": "setup"})
    ro = rosters(repo, lo, hi)
    seat = ro.groupby(["setup", "date"]).size().rename("n_acct").reset_index()
    seat["seated"] = 1
    agg = t.groupby(["setup", "date"]).agg(trades=("r", "size"), r=("r", "sum")).reset_index()
    ss = seat.merge(agg, on=["setup", "date"], how="outer")
    ss["seated"] = ss.seated.fillna(1).astype(int)       # traded with no roster row = inferred seat (as truth)
    ss["trades"] = ss.trades.fillna(0).astype(int)
    ss["r"] = ss.r.fillna(0.0).round(4)
    ss["active"] = (ss.trades > 0).astype(int)
    os.makedirs(out, exist_ok=True)
    ss[["setup", "date", "seated", "active", "trades", "r"]].sort_values(["date", "setup"]).to_csv(
        os.path.join(out, "seat_sessions.csv"), index=False)
    t[["setup", "date", "symbol", "entry_time", "r"]].to_csv(os.path.join(out, "trades.csv"), index=False)
    return {"rows": int(len(ss)), "trades": int(len(t)), "dates": [lo, hi], "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--journals")
    ap.add_argument("--branches", action="store_true")
    ap.add_argument("--lo", default="2026-12-22")
    ap.add_argument("--hi", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not (a.journals or a.branches):
        ap.error("--journals or --branches")
    print(json.dumps(build(a.repo, a.journals, a.lo, a.hi, a.out)))
