"""WK-09 shared loader (read-only). Live = journal run kind paper/live, closed lots, R after costs (journal pnl_adj =
LR8 basis on every row from 2026-11-12; earlier rows re-costed on the same LR8 basis by mcf.costs.with_cost_r, rule 31). What-if = journal run kind 'whatif' (engine R,
r_multiple; skip reason in meta). BASE1 rows out. Locked block 2024-11-01..2025-02-28 never read (all rows >= 2026-11).
    python load.py <dbdir with mcf-data*.db exported by `git show origin/<branch>:journal.db`> <outdir>
Educational only - not financial advice."""
import sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd

BR = {"primary": "mcf-data", "testing": "mcf-data-testing", "testing2": "mcf-data-testing2", "explore1": "mcf-data-explore1",
      "livelab": "mcf-data-livelab", "testingd": "mcf-data-testingd", "testinge": "mcf-data-testinge",
      "testingf": "mcf-data-testingf", "gen": "mcf-data-gen", "graveyard": "mcf-data-graveyard"}
NAME = {"primary": "H", "testing": "G", "testing2": "A", "explore1": "B", "livelab": "C", "testingd": "D", "testinge": "E",
        "testingf": "F", "gen": "Gen", "graveyard": "GY"}
SINCE = "2026-10-01"      # whole Live history (first journal row 2026-10-06)


def load(dbdir, kinds):
    out = []
    for a, b in BR.items():
        c = sqlite3.connect(f"file:{Path(dbdir) / (b + '.db')}?mode=ro", uri=True)
        q = ("SELECT t.* FROM trades t JOIN runs r ON r.id = "
             f"t.run_id WHERE r.kind IN ({','.join('?' * len(kinds))}) AND t.date >= ?")
        t = pd.read_sql(q, c, params=(*kinds, SINCE)); c.close()
        t["acct"] = a
        out.append(t)
    t = pd.concat(out, ignore_index=True)
    t = t[~t.strategy.astype(str).str.startswith("BASE1:")].copy()
    t["date"] = t.date.astype(str).str[:10]
    assert t.date.min() >= "2026-10-01"          # locked block 2024-11..2025-02 is not in the journals
    et = pd.to_datetime(t.entry_time, utc=True, format="mixed", errors="coerce").dt.tz_convert("America/New_York")
    t["em"] = et.dt.hour * 60 + et.dt.minute
    return t


if __name__ == "__main__":
    D, O = sys.argv[1], Path(sys.argv[2]); O.mkdir(parents=True, exist_ok=True)
    L = load(D, ("paper", "live"))
    from mcf.costs import with_cost_r                     # cwd / sys.path = a checkout with mcf/ and config/
    L = L[L.exit_time.notna()].copy()
    L["R"] = pd.to_numeric(with_cost_r(L)["r_multiple"], errors="coerce")
    L = L[L.R.notna()][["id", "acct", "symbol", "strategy", "side", "date", "entry_time", "exit_time", "em", "exit_reason", "R"]]
    L["dup"] = L.duplicated(["strategy", "symbol", "date", "em"], keep="first")   # identical signals counted once
    L.to_parquet(O / "live.parquet")
    Wt = load(D, ("whatif",))
    Wt["why"] = Wt.meta.fillna("").astype(str).str.extract(r"why=(.*)$")[0].fillna("")
    Wt[["id", "acct", "symbol", "strategy", "side", "date", "signal_time", "entry_time", "exit_time", "em", "entry", "stop", "shares", "pnl", "pnl_adj", "r_multiple", "why"]].to_parquet(O / "whatif.parquet")
    print("live", len(L), L.date.min(), L.date.max(), "dups", int(L.dup.sum()), "| whatif", len(Wt))
