"""Restore data/cache_hist/1Min/<SYM>.parquet (BarStore format) for the lab universe from the repo's per-day release
packs (bars2y-YYYY-MM / bars-YYYY-MM, 1min-<day>.parquet; SIP, RTH, split-adjusted). No Alpaca calls.
The locked block 2024-11-01..2025-02-28 has no packs and is never read (asserted).
Also writes an opening-range side table (09:30-09:50 per symbol-day) used by the ORB-type ideas.
    python restore_cache.py PACKDIR [--buckets 6] [--workers 3]
Educational only - not financial advice."""
import sys, glob, os
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq

ROOT = Path("/home/user/MCF")
OUT = ROOT / "data" / "cache_hist" / "1Min"
ORT = ROOT / "research" / "backlog_rerun_1222" / "data"
LOCK = ("2024-11-01", "2025-02-28")
PACKS = sorted(glob.glob(os.path.join(sys.argv[1], "1min-*.parquet")))
DAYS = [Path(p).stem[5:] for p in PACKS]
assert not any(LOCK[0] <= d <= LOCK[1] for d in DAYS), "locked block pack present"
SYMS = sorted(set(open(ROOT / "research" / "lab_symbols.txt").read().split()))


def bucket(syms):
    parts = []
    for p in PACKS:
        t = pq.read_table(p, filters=[("symbol", "in", syms)]).to_pandas()
        t["symbol"] = t["symbol"].astype(str)
        parts.append(t)
    x = pd.concat(parts, ignore_index=True)
    x["ts"] = x["ts"].dt.tz_convert("America/New_York")
    m = x["ts"].dt.hour * 60 + x["ts"].dt.minute
    x = x[(m >= 570) & (m < 960)]
    x["m"] = m
    orows = []
    for s, g in x.groupby("symbol", sort=False):
        g = g.sort_values("ts").drop_duplicates("ts", keep="last")
        df = g.set_index("ts")[["open", "high", "low", "close", "volume"]].astype(float)
        df.index.name = None
        df.to_parquet(OUT / f"{s.replace('/', '_')}.parquet")
        o = g[g.m < 590]
        if len(o):
            d = o.ts.dt.strftime("%Y-%m-%d")
            gg = o.groupby(d)
            r = pd.DataFrame({"open930": gg.open.first(), "or20_h": gg.high.max(), "or20_l": gg.low.min(),
                              "or20_v": gg.volume.sum(),
                              "or5_h": o[o.m < 575].groupby(d[o.m < 575]).high.max(),
                              "or5_l": o[o.m < 575].groupby(d[o.m < 575]).low.min(),
                              "or15_h": o[o.m < 585].groupby(d[o.m < 585]).high.max(),
                              "or15_l": o[o.m < 585].groupby(d[o.m < 585]).low.min()})
            r.index.name = "date"
            r = r.reset_index(); r.insert(0, "symbol", s)
            orows.append(r)
    return pd.concat(orows) if orows else pd.DataFrame()


def or_from_cache(sym):
    g = pd.read_parquet(OUT / f"{sym}.parquet")
    m = g.index.hour * 60 + g.index.minute
    o = g[m < 590]
    mm = m[m < 590]
    d = pd.Series(o.index.strftime("%Y-%m-%d"), index=o.index)
    gg = o.groupby(d.to_numpy())
    r = pd.DataFrame({"open930": gg.open.first(), "or20_h": gg.high.max(), "or20_l": gg.low.min(), "or20_v": gg.volume.sum(),
                      "or5_h": o[mm < 575].groupby(d[mm < 575].to_numpy()).high.max(),
                      "or5_l": o[mm < 575].groupby(d[mm < 575].to_numpy()).low.min(),
                      "or15_h": o[mm < 585].groupby(d[mm < 585].to_numpy()).high.max(),
                      "or15_l": o[mm < 585].groupby(d[mm < 585].to_numpy()).low.min()})
    r.index.name = "date"
    r = r.reset_index(); r.insert(0, "symbol", sym)
    return r


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); ORT.mkdir(parents=True, exist_ok=True)
    # resumable: symbols whose cache file exists are skipped (a first run with 3 workers x 8 buckets ran out of memory)
    todo = [s for s in SYMS if not (OUT / f"{s.replace('/', '_')}.parquet").exists()]
    nb = max(1, len(todo) // 30)
    bks = [todo[i::nb] for i in range(nb)]
    with Pool(2) as pool:
        pool.map(bucket, bks)
    done = sorted(p.stem for p in OUT.glob("*.parquet"))
    with Pool(4) as pool:
        ors = pool.map(or_from_cache, done)
    o = pd.concat(ors, ignore_index=True)
    assert not o.date.between(*LOCK).any()
    o.to_parquet(ORT / "opening_range.parquet", index=False)
    print("done", len(list(OUT.glob("*.parquet"))), "symbols;", len(o), "OR rows;", DAYS[0], "..", DAYS[-1], len(DAYS), "days")
