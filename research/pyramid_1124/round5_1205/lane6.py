"""Round 5 lane 6 (PREREG_ADD2): all 58 WB-TOP30 parents AS-IS on one clean window (T2 or T3), same pipeline.
    cwd = engine root; python lane6.py raw OUTDIR WIN        python lane6.py score OUTDIR WIN [workers]
Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402

ALL = sorted(json.load(open(R.WBT / "blocks_live.json")))
RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30")}

if __name__ == "__main__":
    mode, out, win = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    TT = R.T2 if win == "T2" else R.T3
    if mode == "raw":
        ms = sorted(p.name.split("=", 1)[1] for p in (TT / "data/frames").glob("month=*"))
        for m in ms:
            p = out / f"raw_{win}_{m}.parquet"
            if not p.exists():
                h = R.raw_month(m, ALL, TT / "data", TT / "head.parquet")
                h.to_parquet(p); print(m, len(h), flush=True)
    else:
        nw = int(sys.argv[4]) if len(sys.argv) > 4 else 2
        a, b = RANGE[win]
        H = pd.concat([pd.read_parquet(p) for p in sorted(out.glob(f"raw_{win}_*.parquet"))], ignore_index=True)
        H["setup"] = H.setup.astype(str); H = H[(H.date >= a) & (H.date <= b)]
        R.B.no_locked(H.date.unique())
        H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
        T = []
        for p in ALL:
            t = R.E.build(H[H.setup == p], {"parent": p})
            if len(t):
                T.append(t.assign(var=p))
        T = pd.concat(T, ignore_index=True)
        print(win, "trades to walk", len(T), flush=True)
        books = R.score_trades(T, workers=nw, cache=win)
        pickle.dump(books, open(out / f"books_{win}.pkl", "wb"))
        print("done", len(books), flush=True)
