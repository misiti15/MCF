"""Live truth for the 98 parents and the book-tax inputs. Live lots (journal run 1, LR8, deduped), live signals, live
what-ifs (journal run 2, read-only copies of the journals taken 12-17/12-18). Educational only - not financial advice."""
import json, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
SP = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad")
FV = SP / "fastval"; KA = FV / "r4/knownanswer"
sys.path.insert(0, str(FV / "baseline")); import score_method as SM
sys.path.insert(0, str(KA / "scripts"))
from ka_root import root
LO, HI = "2026-11-17", "2026-12-18"
A = pd.read_parquet(FV / "baseline/_all_live.parquet")
A = A[(A.date >= LO) & (A.date <= HI)].copy()
A["entry_utc"] = SM._utc(A.entry_time)
A = A.drop_duplicates(["setup", "symbol", "entry_utc"]).reset_index(drop=True)
A["family"] = A.setup.map(root)
A.drop(columns=["meta"]).to_parquet(KA / "data/live_lots_window.parquet")
S = pd.read_parquet(KA / "data/live_signals_allsetups.parquet")
S = S[(S.day >= LO) & (S.day <= HI)].copy()
S.to_parquet(KA / "data/live_signals_window.parquet")
# live what-ifs (run 2)
BR = {"mcf-data": "primary", "mcf-data-testing": "testing", "mcf-data-testing2": "testing2", "mcf-data-gen": "gen",
      "mcf-data-livelab": "livelab", "mcf-data-explore1": "explore1", "mcf-data-testingd": "testingd",
      "mcf-data-testinge": "testinge", "mcf-data-testingf": "testingf", "mcf-data-graveyard": "graveyard"}
W = []
for br, acc in BR.items():
    p = SP / ("jcopy" if acc == "graveyard" else "jr") / f"{br}.db"
    c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    w = pd.read_sql(f"select symbol, strategy as setup, side, date, signal_time, entry_time, exit_reason, r_multiple, meta "
                    f"from trades where run_id=2 and date>='{LO}' and date<='{HI}'", c)
    w["account"] = acc
    W.append(w)
    print(acc, len(w), w.date.max() if len(w) else None, flush=True)
W = pd.concat(W, ignore_index=True)
W["why"] = W.meta.fillna("").str.extract(r"why=(.*)$")[0].fillna("")
W.drop(columns=["meta"]).to_parquet(KA / "data/live_whatif_window.parquet")
print(len(A), len(S), len(W))
