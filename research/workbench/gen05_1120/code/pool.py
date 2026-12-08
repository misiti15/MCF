"""GEN05-1120 step 1: per-month feature table of the lab frames (research/history2y), the hit set every variant of this
study is cut from. Rows kept: (a) every bar 12:00-15:00 ET with ADV >= $150M (parts, controls); (b) every bar 09:50-15:00
where all four parent conditions hold (LOO-WIN). Features via the live indicator code (mcf.research.arena.indicators),
the same call the parent module's mask makes. Locked block never read (lib guard + bench10 no_locked).
Usage: cwd = engine root (wbt/root); python pool.py OUTDIR [workers]. Educational only - not financial advice."""
import sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path.cwd(); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/ultimate_1119/top10"))
FEAT = ["macd_hist", "or_high_dist_atr", "upper_wick"]
KEEP = ["symbol", "date", "tod", "close", "atr_d", "adv20", "gap", "breadth_open", "spy_fo", "qqq_fo"]


def job(args):
    month, out = args
    t0 = time.time()
    import bench10 as B
    import research.history2y.lib as lib
    from mcf.research.arena.indicators import compute
    lib.DATA = B.DATA
    f = lib.load_month(month, context=True)
    f = f[[c for c in f.columns if not c.startswith(("win_", "r_long", "r_short"))]]
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    B.no_locked(f["date"].unique())
    x = compute(f, names=FEAT, context=False)
    o = f[KEEP].copy()
    for n in FEAT:  # float32 as the module compares (v cast to float32 there)
        o[n] = x[n].to_numpy(np.float32)
    tod = o.tod.to_numpy(); adv = o.adv20.fillna(0).to_numpy()
    with np.errstate(invalid="ignore"):
        allc = ((o.breadth_open.to_numpy(float) < 0.35) & (o.macd_hist.to_numpy() >= np.float32(0.079))
                & (o.or_high_dist_atr.to_numpy() <= np.float32(-0.38)) & (o.upper_wick.to_numpy() >= np.float32(0.71)))
    keep = (adv >= 150e6) & (o.atr_d.to_numpy(float) > 0) & (((tod >= 1200) & (tod <= 1500)) | allc)
    o = o[keep].reset_index(drop=True)
    for c in ("close", "atr_d", "adv20", "gap", "breadth_open", "spy_fo", "qqq_fo"):
        o[c] = o[c].astype(np.float32 if c != "close" else np.float64)
    o.to_parquet(Path(out) / f"pool_{month}.parquet", compression="zstd")
    return month, len(o), round(time.time() - t0)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    nw = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    import research.history2y.lib as lib
    import bench10 as B
    lib.DATA = B.DATA
    ms = [m for m in lib.months() if m not in B.LOCKED_MONTHS and not (out / f"pool_{m}.parquet").exists()]
    with Pool(nw) as p:
        for r in p.imap_unordered(job, [(m, str(out)) for m in ms]):
            print(r, flush=True)
