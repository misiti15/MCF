"""Round 5, T2 leg (2023-01-03..2024-09-13, the clean window): raw hits of lane T + lane 2 + the Primary-short proxy book on
the rebuilt T2 lab frames, then build (as-is and lane-2 restructure), 1-minute walk on the T2 cache, LIVE-L / LR8 books.
    cwd = engine root; python run_t2.py raw OUTDIR        python run_t2.py score OUTDIR [workers]
Educational only - not financial advice."""
import pickle, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402
from lanes import LANE_T, LANE2, BOOK, restructure  # noqa: E402

ALL = sorted(set(LANE_T + LANE2 + BOOK))

if __name__ == "__main__":
    mode, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    if mode == "raw":
        ms = sorted(p.name.split("=", 1)[1] for p in (R.T2 / "data/frames").glob("month=*"))
        for m in ms:
            p = out / f"t2raw_{m}.parquet"
            if p.exists():
                continue
            h = R.raw_month(m, ALL, R.T2 / "data", R.T2 / "head.parquet")
            h.to_parquet(p)
            print(m, len(h), flush=True)
    else:
        nw = int(sys.argv[3]) if len(sys.argv) > 3 else 2
        H = pd.concat([pd.read_parquet(p) for p in sorted(out.glob("t2raw_*.parquet"))], ignore_index=True)
        H["setup"] = H.setup.astype(str)
        H = H[(H.date >= "2023-01-03") & (H.date <= "2024-09-13")]
        R.B.no_locked(H.date.unique())
        H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
        specs = {f"{p}||ASIS": {"parent": p} for p in ALL}
        specs.update({f"{p}||RS": restructure(p, R.E.INV[p]) for p in LANE2})
        T = []
        for v, sp in specs.items():
            t = R.E.build(H[H.setup == sp["parent"]], sp)
            if len(t):
                T.append(t.assign(var=v))
        T = pd.concat(T, ignore_index=True)
        print("trades to walk", len(T), flush=True)
        books = R.score_trades(T, workers=nw, cache="T2")
        pickle.dump(books, open(out / "t2_books.pkl", "wb"))
        print("done", {k: len(v["L"]) for k, v in books.items()}, flush=True)
