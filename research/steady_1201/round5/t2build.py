"""T2 (2023-01-03..2024-09-13) trades for round 5 from the 5-minute bars of t2fetch.py (kept in RAM, /dev/shm).

The 2-year frames are not available for T2 and there is no disk for them, so the same pipeline runs in symbol chunks:
  pass A  per symbol: setup_lab.build (the 2-year frame builder's own call) + adv20 -> breadth sums per (date, tod), the
          gap at each symbol-day's first frame row (for gap rank), daily closes (5-day rank, SPY day type), and the
          full frames of SPY / QQQ / VXX / 11 sector ETFs (spy_fo, qqq_fo, qqq_vwap and the market table)
  pass B  per chunk of 40 symbols: rebuild frames, join the context, run bench.run_frame (same signal + walk code as
          FIT / CHECK), with the market table and gap rank from pass A.
Differences vs the 2-year frames (disclosed in REPORT): adv20 from 5-minute close x volume (the 2-year builder uses
1-minute bars); one setup whose mask computes its own universe breadth inside the frame
(pod-thrasher-intraday-breadth-thrust-stocks-long-live) is dropped from T2, because a chunk is not the universe.
Today's lab universe applied to 2023-24 (survivorship: names that delisted before 2024-09 are missing).
    python t2build.py <bars dir> <outdir> [procs]
Educational only - not financial advice."""
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bench  # noqa: E402
from mcf.research.setup_lab import build  # noqa: E402

T2 = ("2023-01-03", "2024-09-13")
CTX_SYMS = ["SPY", "QQQ", "VXX", *bench.SECTORS]
DROP_T2 = {"pod-thrasher-intraday-breadth-thrust-stocks-long-live"}
BARS = None


def frame_of(sym):
    p = BARS / f"{sym}.parquet"
    if not p.exists():
        return None, None
    d5 = pd.read_parquet(p).astype(float)
    if len(d5) < 300:
        return None, None
    day = d5.index.date
    dv = (d5.close * d5.volume).groupby(day).sum()
    dd = pd.DataFrame({"date": dv.index, "close_d": d5.close.groupby(day).last().values,
                       "open_d": d5.open.groupby(day).first().values,
                       "adv20": dv.shift(1).rolling(20, min_periods=5).mean().values})
    x = build({sym: d5}, log=lambda *_: None)
    if x is None or not len(x):
        return None, dd
    x = x.reset_index(names="ts")
    x = x.merge(dd[["date", "adv20"]], on="date", how="left")
    x["adv20"] = x["adv20"].astype("float32")
    tail = d5[d5.index.time >= pd.Timestamp("15:00").time()]
    end = tail.index + pd.Timedelta(minutes=5)
    tl = pd.DataFrame({"symbol": sym, "date": tail.index.date, "tod": end.hour * 100 + end.minute,
                       "high": tail.high.values, "low": tail.low.values, "close": tail.close.values})
    tl = tl[(tl.tod > 1500) & (tl.tod <= 1555)]
    return (x, tl), dd


def in_t2(d):
    s = pd.Series(d).astype(str)
    return ((s >= T2[0]) & (s <= T2[1])).to_numpy()


def pass_a(sym):
    r, dd = frame_of(sym)
    if r is None:
        return sym, None
    x, _ = r
    x = x[in_t2(x.date)]
    vd, fo = x.vwapDistPct.to_numpy(float), x.fromOpen.to_numpy(float)
    agg = pd.DataFrame({"date": x.date.values, "tod": x.tod.values,
                        "sb": np.where(np.isfinite(vd), vd > 0, 0).astype(float), "nb": np.isfinite(vd).astype(float),
                        "so": np.where(np.isfinite(fo), fo > 0, 0).astype(float), "no": np.isfinite(fo).astype(float)})
    first = x.loc[x.groupby("date").tod.transform("min") == x.tod, ["date", "gap"]].assign(symbol=sym)
    dd = dd.assign(symbol=sym)
    keep = x[["symbol", "date", "tod", "close", "vwapDistPct", "fromOpen"]] if sym in CTX_SYMS else None
    return sym, (agg, first, dd, keep)


def pass_b(args):
    syms, outdir, k = args
    SET = [s for s in pd.read_csv(HERE / "out" / "inventory.csv").query("covered").to_dict("records") if s["setup"] not in DROP_T2]
    ctx = pd.read_parquet(Path(outdir) / "t2_context.parquet")
    mkt = pd.read_parquet(Path(outdir) / "t2_market.parquet")
    gr = pd.read_parquet(Path(outdir) / "t2_gaprank.parquet")
    fs, ts = [], []
    for s in syms:
        r, _ = frame_of(s)
        if r is None:
            continue
        fs.append(r[0][in_t2(r[0].date)]); ts.append(r[1][in_t2(r[1].date)])
    if not fs:
        return k, 0, []
    f = pd.concat(fs, ignore_index=True)
    f["symbol"] = f.symbol.astype(str)
    f = f.merge(ctx, on=["date", "tod"], how="left").sort_values(["symbol", "date", "tod"], kind="mergesort")
    o, errs = bench.run_frame(f, pd.concat(ts, ignore_index=True), SET, mkt=mkt, grank=gr)
    if len(o):
        assert (o.date.astype(str) <= "2024-09-13").all()
        o.to_parquet(Path(outdir) / f"t2_tr_{k:03d}.parquet")
    return k, len(o), errs


def _init(b):
    global BARS
    BARS = Path(b)


if __name__ == "__main__":
    bars, out, procs = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 3
    out.mkdir(parents=True, exist_ok=True)
    syms = sorted(p.stem for p in bars.glob("*.parquet"))
    t0 = time.time()
    if not (out / "t2_market.parquet").exists():
        aggs, firsts, dds, keeps = [], [], [], {}
        with Pool(procs, initializer=_init, initargs=(str(bars),)) as p:
            for n, (s, r) in enumerate(p.imap_unordered(pass_a, syms, chunksize=4)):
                if r is not None:
                    a, fi, dd, kp = r
                    aggs.append(a.groupby(["date", "tod"]).sum()); firsts.append(fi); dds.append(dd)
                    if kp is not None:
                        keeps[s] = kp
                    if len(aggs) >= 50:
                        aggs = [pd.concat(aggs).groupby(level=[0, 1]).sum()]
                if n % 200 == 0:
                    print("A", n, round(time.time() - t0), flush=True)
        A = pd.concat(aggs).groupby(level=[0, 1]).sum()
        ctx = pd.DataFrame({"breadth": A.sb / A.nb, "breadth_open": A.so / A.no}).reset_index()
        for c, s, col in (("spy_fo", "SPY", "fromOpen"), ("qqq_fo", "QQQ", "fromOpen"), ("qqq_vwap", "QQQ", "vwapDistPct")):
            ctx = ctx.merge(keeps[s][["date", "tod", col]].rename(columns={col: c}), on=["date", "tod"], how="left")
        ctx.to_parquet(out / "t2_context.parquet")
        g = pd.concat(firsts); g["gap_rank"] = g.groupby("date").gap.rank(pct=True)
        g[["symbol", "date", "gap_rank"]].to_parquet(out / "t2_gaprank.parquet")
        D = pd.concat(dds); D.to_parquet(out / "t2_daily.parquet")
        E = pd.concat(keeps.values(), ignore_index=True)
        bench.market_table(E).to_parquet(out / "t2_market.parquet")
        print("pass A done", round(time.time() - t0), flush=True)
    jobs = [(syms[i:i + 40], str(out), i // 40) for i in range(0, len(syms), 40)
            if not (out / f"t2_tr_{i // 40:03d}.parquet").exists()]
    with Pool(procs, initializer=_init, initargs=(str(bars),)) as p:
        for k, n, errs in p.imap_unordered(pass_b, jobs):
            print("B", k, n, "errs", errs[:3], len(errs), round(time.time() - t0), flush=True)
