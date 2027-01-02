"""GW4 step 1: closed Live lots (run 1), A-H accounts (no Graveyard), 12-02..12-31, gross (raw r_multiple) and net
(LR8 cost_r_lr8) R, plus the signal's decision spread_bps and stop_cost_r. Read-only (git show of the state branches).
GW12 copy of GW4 load.py (keeps meta). Usage: python load.py REPO_ROOT OUT.parquet [START END]. Educational only - not financial advice."""
import os, sys, json, sqlite3, subprocess, tempfile
import pandas as pd
ROOT, OUT = sys.argv[1], sys.argv[2]
START, END = (sys.argv[3], sys.argv[4]) if len(sys.argv) > 4 else ("2026-12-02", "2026-12-31")
sys.path.insert(0, ROOT)
from mcf.config import load_config
from mcf.costs import cost_r_lr8
from mcf.research.shadow_calib import BRANCHES
cfg = load_config()
T = []
for acct, br in BRANCHES.items():
    if acct == "graveyard":
        continue
    raw = subprocess.run(["git", "-C", "/home/user/MCF", "show", f"origin/{br}:journal.db"], capture_output=True).stdout
    with tempfile.NamedTemporaryFile(suffix=".db", dir=os.path.dirname(OUT)) as f:
        f.write(raw); f.flush(); del raw
        con = sqlite3.connect(f.name)
        x = pd.read_sql("SELECT strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, "
                        "meta, shares, pnl, pnl_adj, r_multiple, broker_order_id FROM trades WHERE run_id=1 AND exit_time IS NOT NULL "
                        f"AND date >= '{START}' AND date <= '{END}'", con)
        s = pd.read_sql("SELECT broker_order_id, info FROM signals WHERE run_id=1 AND status='submitted' AND broker_order_id IS NOT NULL "
                        f"AND day >= '{START}'", con)
        con.close()
    def g(v, k):
        try: return json.loads(v).get(k)
        except Exception: return None
    s["spread_bps"] = s["info"].map(lambda v: g(v, "spread_bps"))
    s["stop_cost_r"] = s["info"].map(lambda v: g(v, "stop_cost_r"))
    s = s.drop(columns="info").drop_duplicates("broker_order_id")
    x = x.merge(s, on="broker_order_id", how="left"); x["account"] = acct
    T.append(x); print(acct, len(x), flush=True)
t = pd.concat(T, ignore_index=True)
t["date"] = t["date"].astype(str).str[:10]
t["net"] = cost_r_lr8(t, cfg).astype(float)
t["gross"] = pd.to_numeric(t["r_multiple"], errors="coerce").astype(float)
t["k"] = t.strategy + "|" + t.symbol + "|" + t.date + "|" + t.entry_time.astype(str).str[:16] + "|" + t.account
t = t.drop_duplicates("k")
t.to_parquet(OUT)
print(len(t), "lots", t.date.nunique(), "days; gross", round(t.gross.sum(), 1), "net", round(t.net.sum(), 1),
      "cost", round((t.gross - t.net).sum(), 1), "spread logged", round(t.spread_bps.notna().mean(), 3),
      "stop_cost_r logged", round(t.stop_cost_r.notna().mean(), 3))
