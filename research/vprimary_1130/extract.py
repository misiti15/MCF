"""VPRIMARY-1130 live extract (read-only `git show` of the mcf-data* branches; no API calls).
Every non-Graveyard account (Primary, On Deck, Testing A-F incl. Explore 1 / Live Lab, Gen), run 1 closed lots,
2026-10-23..2026-11-27, LR8 R after costs (mcf.costs.cost_r_lr8). Identical signals in two accounts
(setup|symbol|date|entry minute, footrace.live_trades key) are kept once (first account in AC order, Primary first).
Usage: python extract.py WORK  -> WORK/lots.parquet. Educational only - not financial advice."""
import json, os, sqlite3, subprocess, sys
import numpy as np, pandas as pd
from mcf.config import load_config
from mcf.costs import cost_r_lr8

WORK = sys.argv[1]; GIT = "/home/user/MCF"
AC = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "explore1": "mcf-data-explore1",
      "livelab": "mcf-data-livelab", "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge",
      "testingf": "mcf-data-testingf", "gen": "mcf-data-gen"}
LO, HI = "2026-10-23", "2026-11-27"


def journal(a):
    fn = f"{WORK}/j_{a}.db"
    open(fn, "wb").write(subprocess.run(["git", "-C", GIT, "show", f"origin/{AC[a]}:journal.db"], capture_output=True).stdout)
    con = sqlite3.connect(fn)
    x = pd.read_sql("SELECT id, strategy, symbol, side, date, entry_time, exit_time, entry, stop, target, exit, exit_reason, meta, "
                    "shares, pnl, pnl_adj, r_multiple, mfe_r, mae_r FROM trades WHERE run_id=1 AND exit_time IS NOT NULL", con)
    con.close(); os.remove(fn)
    x["date"] = x.date.astype(str).str[:10]
    x = x[(x.date >= LO) & (x.date <= HI)].reset_index(drop=True)
    x["r"] = cost_r_lr8(x, load_config()).astype(float)
    x["acct"] = a
    return x


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    J = pd.concat([journal(a) for a in AC], ignore_index=True)
    J = J[J.r.notna() & (J.entry - J.stop).abs().gt(0)].copy()
    et = pd.to_datetime(J.entry_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    xt = pd.to_datetime(J.exit_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
    J["em"] = (et.dt.hour * 60 + et.dt.minute + et.dt.second / 60).astype(float)
    J["xm"] = (xt.dt.hour * 60 + xt.dt.minute + xt.dt.second / 60).astype(float)
    # decision bar from the order id / info (Rule 21: decision bar, not the fill minute); fallback entry minute
    def dbar(m):
        try:
            i = json.loads(m or "{}").get("info") or {}
            bt = i.get("bar_time")
            if bt:
                t = pd.Timestamp(bt)
                t = t.tz_convert("America/New_York") if t.tzinfo else t
                return t.hour * 60 + t.minute
        except Exception:
            pass
        return np.nan
    J["dm"] = [dbar(m) for m in J.meta]
    J["k"] = J.strategy + "|" + J.symbol + "|" + J.date + "|" + J.entry_time.astype(str).str[:16]
    n0 = len(J); J = J.drop_duplicates("k").reset_index(drop=True)
    J["side"] = J.side.astype(int)
    J = J.drop(columns=["meta"])
    J.to_parquet(f"{WORK}/lots.parquet", index=False)
    print("rows", n0, "dedup", len(J), "dup removed", n0 - len(J))
    print(J.groupby("acct").agg(n=("r", "size"), R=("r", "sum"), days=("date", "nunique"), setups=("strategy", "nunique")).round(1).to_string())
    print("decision bar found", J.dm.notna().mean().round(3))
