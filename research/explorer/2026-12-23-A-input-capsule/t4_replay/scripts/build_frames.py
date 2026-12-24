"""Frame store (setup-independent 5-minute lab frames, ADV >= 20M) + breadth table per session of one input root.
usage: KA_ROOT=... build_frames.py WORKERS DAY...   (fastval build_cache.py, re-pointed)  Educational only - not financial advice."""
import sys, time
from multiprocessing import Pool
import engine as E
import pandas as pd
F, store = E.F, E.store


def frame(b, p):
    from mcf.data.bars import resample
    from mcf.research.heat import heat_frame
    from mcf.research.setup_lab import extra_features
    d5 = resample(b, "5min"); last_end = b.index[-1] + pd.Timedelta(minutes=1); d5 = d5[d5.index + pd.Timedelta(minutes=5) <= last_end]
    if d5.empty:
        return None
    pr5 = getattr(p, "tail5", None)
    hist = d5 if pr5 is None or pr5.empty else pd.concat([pr5, d5])
    f = heat_frame(hist); f["atr_d"] = p.atr
    f = f.join(extra_features(hist, f)).iloc[-len(d5):].copy()
    f["volume"] = d5["volume"].to_numpy(dtype=float)
    f["gap"] = (float(d5["open"].iloc[0]) / p.prev_close - 1) * 100
    f["dist_pdh_atr"] = (p.prev_high - f["close"]) / p.atr
    f["dist_pdl_atr"] = (f["close"] - p.prev_low) / p.atr
    return f


def chunk(a):
    day, syms = a; E.set_day(day); pri = F.full_priors(day); bars = store.load_day(day, syms); parts = []
    for s in syms:
        b = bars.get(s)
        if b is None or b.empty:
            continue
        try:
            f = frame(b, pri[s])
        except Exception:
            continue                                # not in the store: the engine falls back to the live code's own frame
        if f is None:
            continue
        f = f.copy(); f.index.name = "ts"; f = f.reset_index(); f.insert(0, "symbol", s); parts.append(f)
    return pd.concat(parts, ignore_index=True) if parts else None


if __name__ == "__main__":
    n = int(sys.argv[1])
    for day in sys.argv[2:]:
        t = time.time(); E.set_day(day); p = F.CACHE / f"{day}.parquet"
        if not p.exists():
            pri = F.full_priors(day); syms = sorted(s for s, x in pri.items() if x.adv >= 20e6)
            with Pool(n) as pool:
                parts = [x for x in pool.map(chunk, [(day, syms[i::16]) for i in range(16)]) if x is not None]
            df = pd.concat(parts, ignore_index=True)
            for c in df.columns:
                if df[c].dtype == "float64":
                    df[c] = df[c].astype("float32")
            p.parent.mkdir(parents=True, exist_ok=True); df.to_parquet(p, compression="zstd"); print(day, "frames", df.symbol.nunique(), len(df), flush=True)
        F.breadth_table(day)
        print(day, round(time.time() - t, 1), "s", flush=True)
