"""Round 5, T1 legs (2Y + live-era replay) on the WB-TOP30 raw hits: lane T as-is (LIVE-L re-cost), lane 2 parents
as-is + restructured (PREREG section 3), Primary-short proxy book (L3-fromopen + RW3 + RW5 as-is).
    cwd = engine root; python run_t1.py OUTDIR [workers]       Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402
from lanes import LANE_T, LANE2, BOOK, restructure  # noqa: E402

if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    H = R.E.load_hits(("raw",))
    specs = {}
    for p in sorted(set(LANE_T + LANE2 + BOOK)):
        specs[f"{p}||ASIS"] = {"parent": p}
    for p in LANE2:
        specs[f"{p}||RS"] = restructure(p, R.E.INV[p])
    T = []
    for v, sp in specs.items():
        t = R.E.build(H[H.setup == sp["parent"]], sp)
        if len(t):
            T.append(t.assign(var=v))
    T = pd.concat(T, ignore_index=True)
    print("trades to walk", len(T), flush=True)
    books = R.score_trades(T, workers=nw, cache="T1")
    pickle.dump(books, open(out / "t1_books.pkl", "wb"))
    print("done", {k: len(v["L"]) for k, v in books.items()}, flush=True)
