"""Per-session lab frame store (setup-independent): the whole-session 5-minute lab feature frame of every symbol with
ADV >= 20M, built exactly as LabStrategy.generate builds it (heat_frame + extra_features over prior5 + today's bars,
plus volume / gap / prior-day distances). Built once per session, reused by every setup ever scored on it.
Educational only - not financial advice."""
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import ka_lib as _K
import fs_lib as F
import numpy as np
import pandas as pd

from mcf.replay import store

OUT = F.CACHE
import os
FLOOR = float(os.environ.get("TM_FLOOR", 20e6))


def frame(b, p):
    from mcf.data.bars import resample
    from mcf.research.heat import heat_frame
    from mcf.research.setup_lab import extra_features

    d5 = resample(b, "5min")
    last_end = b.index[-1] + pd.Timedelta(minutes=1)
    d5 = d5[d5.index + pd.Timedelta(minutes=5) <= last_end]
    if d5.empty:
        return None
    pr5 = getattr(p, "tail5", None)
    hist = d5 if pr5 is None or pr5.empty else pd.concat([pr5, d5])
    f = heat_frame(hist)
    f["atr_d"] = p.atr
    f = f.join(extra_features(hist, f)).iloc[-len(d5):].copy()
    f["volume"] = d5["volume"].to_numpy(dtype=float)
    f["gap"] = (float(d5["open"].iloc[0]) / p.prev_close - 1) * 100
    f["dist_pdh_atr"] = (p.prev_high - f["close"]) / p.atr
    f["dist_pdl_atr"] = (f["close"] - p.prev_low) / p.atr
    return f


def build_chunk(args):
    day, syms = args
    pri = F.full_priors(day)
    bars = store.load_day(day, syms)
    parts = []
    for s in syms:
        b = bars.get(s)
        if b is None or b.empty:
            continue
        try:
            f = frame(b, pri[s])
        except Exception:
            continue
        if f is None:
            continue
        f = f.copy()
        f.index.name = "ts"
        f = f.reset_index()
        f.insert(0, "symbol", s)
        parts.append(f)
    return pd.concat(parts, ignore_index=True) if parts else None


def build_day(day, pool):
    p = OUT / f"{day}.parquet"
    if p.exists():
        return 0.0
    t = time.time()
    pri = F.full_priors(day)
    syms = sorted(s for s, x in pri.items() if x.adv >= FLOOR)
    ch = [syms[i::16] for i in range(16)]
    parts = [x for x in pool.map(build_chunk, [(day, c) for c in ch]) if x is not None]
    df = pd.concat(parts, ignore_index=True)
    for c in df.columns:
        if df[c].dtype == "float64":
            df[c] = df[c].astype("float32")
    OUT.mkdir(exist_ok=True)
    df.to_parquet(p, compression="zstd")
    return time.time() - t


if __name__ == "__main__":
    days = sys.argv[1:]
    with Pool(4) as pool:
        for d in days:
            dt = build_day(pd.Timestamp(d).date(), pool)
            print(d, round(dt, 1), "s", flush=True)
