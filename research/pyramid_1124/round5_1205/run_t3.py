"""Round 5 lane 5 (PREREG_ADD1): T3 = 2021-01-04..2022-12-30 re-check of the lane-2 NM-RWN4 restructure (and its as-is parent)
plus the Primary-short proxy book (for correlation / worst days). Same pipeline as run_t2.py.
    cwd = engine root; python run_t3.py raw OUTDIR        python run_t3.py score OUTDIR [workers]
Educational only - not financial advice."""
import pickle, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402
from lanes import BOOK, restructure  # noqa: E402

P = "NM-RWN4-ns2-spyup05-notfri-short"
ALL = [P] + BOOK

if __name__ == "__main__":
    mode, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    if mode == "raw":
        ms = sorted(p.name.split("=", 1)[1] for p in (R.T3 / "data/frames").glob("month=*"))
        for m in ms:
            p = out / f"t3raw_{m}.parquet"
            if not p.exists():
                R.raw_month(m, ALL, R.T3 / "data", R.T3 / "head.parquet").to_parquet(p)
                print(m, flush=True)
    else:
        nw = int(sys.argv[3]) if len(sys.argv) > 3 else 2
        H = pd.concat([pd.read_parquet(p) for p in sorted(out.glob("t3raw_*.parquet"))], ignore_index=True)
        H["setup"] = H.setup.astype(str)
        H = H[(H.date >= "2021-01-04") & (H.date <= "2022-12-30")]
        H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
        specs = {f"{p}||ASIS": {"parent": p} for p in ALL}
        specs[f"{P}||RS"] = restructure(P, R.E.INV[P])
        T = pd.concat([R.E.build(H[H.setup == sp["parent"]], sp).assign(var=v) for v, sp in specs.items()], ignore_index=True)
        print("trades to walk", len(T), flush=True)
        books = R.score_trades(T, workers=nw, cache="T3")
        pickle.dump(books, open(out / "t3_books.pkl", "wb"))
        print("done", {k: len(v["L"]) for k, v in books.items()}, flush=True)
