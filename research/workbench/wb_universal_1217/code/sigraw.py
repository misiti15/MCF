"""WB-U-1217 copy of wb_top25_1216 sigraw.py (+ float64 context columns). raw hits per month of the open history (WBT/data: research/history2y frames + this round's 2026-12-04..12-16 frames). Usage: cwd=engine root;
python sigraw.py OUTDIR [workers] [months...]. Locked block never read. Educational only - not financial advice."""
import sys, time
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import wbcore as W
import pandas as pd


def job(args):
    month, out = args
    t0 = time.time()
    import research.history2y.lib as lib
    lib.DATA = W.B.DATA
    inv = W.inventory()
    mods = {st["setup"]: W.load_mod(st["setup"], st["module"]) for st in inv}
    f = lib.load_month(month, context=True)
    f = f[[c for c in f.columns if not c.startswith(("win_", "r_long", "r_short"))]]
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    W.B.no_locked(f["date"].unique())
    fx = W.B.with_head(f, W.B.head_rows_t1(month, f))
    o = W.raw_hits(f, fx, inv, mods)
    # WB-U-1217: exact float64 market-context values of the entry bar (the gate parts compare these, as the module does)
    if len(o):
        c = f[["symbol", "date", "tod", "breadth", "qqq_fo", "spy_fo"]].rename(columns={"breadth": "breadth64", "qqq_fo": "qqq64", "spy_fo": "spy64"})
        c = c.astype({"breadth64": "float64", "qqq64": "float64", "spy64": "float64"})
        o = o.merge(c, on=["symbol", "date", "tod"], how="left")
    o.to_parquet(Path(out) / f"raw_{month}.parquet", compression="zstd")
    return month, len(o), round(time.time() - t0)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    import research.history2y.lib as lib
    lib.DATA = W.B.DATA
    ms = sys.argv[3:] or [m for m in lib.months() if m not in W.B.LOCKED_MONTHS]
    ms = [m for m in ms if not (out / f"raw_{m}.parquet").exists()]
    with Pool(nw) as p:
        for r in p.imap_unordered(job, [(m, str(out)) for m in ms]):
            print(r, flush=True)
