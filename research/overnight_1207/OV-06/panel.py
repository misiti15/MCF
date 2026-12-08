"""OV-06 step 1: per symbol-day 09:50 features + 90-minute forward move from the stored 1-minute RTH cache (Alpaca SIP,
the 2-year backtest cache; live-period sessions 2026-10-29..2026-12-03 only, far from the locked block).
    python panel.py OUT.parquet  [CACHE_DIR]. Educational only - not financial advice."""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads, pyarrow as pa
CACHE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min")
LO, D0, D1 = "2026-09-01", "2026-10-29", "2026-12-03"
TZ = "America/New_York"


def one(p):
    try:
        x = pd.read_parquet(p)
    except Exception:
        return None
    x = x[x.index >= pd.Timestamp(LO, tz=TZ)]
    if len(x) < 1000:
        return None
    x.index = x.index.tz_convert(TZ)
    x = x[(x.index.time >= pd.Timestamp("09:30").time()) & (x.index.time < pd.Timestamp("16:00").time())]
    day = x.index.strftime("%Y-%m-%d"); mins = x.index.hour * 60 + x.index.minute - 570
    x = x.assign(day=day, mn=mins, pv=x.close * x.volume)
    g = x.groupby("day")
    dly = pd.DataFrame({"o": g.open.first(), "h": g.high.max(), "l": g.low.min(), "c": g.close.last(), "v": g.volume.sum(),
                        "dv": g.pv.sum()})
    pc = dly.c.shift(1)
    tr = np.maximum(dly.h - dly.l, np.maximum((dly.h - pc).abs(), (dly.l - pc).abs()))
    dly["atr"] = tr.shift(1).rolling(14, min_periods=10).mean()
    dly["adv20"] = dly.dv.shift(1).rolling(20, min_periods=15).mean()
    dly["advsh20"] = dly.v.shift(1).rolling(20, min_periods=15).mean()
    dly["pc"] = pc; dly["prng"] = (dly.h - dly.l).shift(1)
    e = x[x.mn < 20]; ge = e.groupby("day")
    early = pd.DataFrame({"eh": ge.high.max(), "el": ge.low.min(), "ev": ge.volume.sum(), "epv": ge.pv.sum(),
                          "px": ge.close.last(), "nb": ge.size()})
    early["vwap"] = early.epv / early.ev.replace(0, np.nan)
    early["ev_avg20"] = early.ev.shift(1).rolling(20, min_periods=15).mean()
    f = x[(x.mn >= 20) & (x.mn < 110)]; gf = f.groupby("day")
    fwd = pd.DataFrame({"fh": gf.high.max(), "fl": gf.low.min()})
    d = dly.join(early).join(fwd)
    d = d[(d.index >= D0) & (d.index <= D1)]
    d["symbol"] = p.stem
    return d.reset_index().rename(columns={"index": "day"})


if __name__ == "__main__":
    files = sorted(CACHE.glob("*.parquet"))
    with Pool(4) as pool:
        out = [r for r in pool.imap_unordered(one, files, chunksize=8) if r is not None]
    P = pd.concat(out, ignore_index=True)
    assert P.day.min() >= D0 and not ((P.day >= "2024-11-01") & (P.day <= "2025-02-28")).any()
    P.to_parquet(sys.argv[1]); print(len(P), P.symbol.nunique(), P.day.nunique())
