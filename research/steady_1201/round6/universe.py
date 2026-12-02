"""ROUND 6 point-in-time universe, one per split. For each split: all non-ETF names in the local 1-minute cache that
covers the 60 sessions BEFORE the split start (T2 <- 2022-10..12 cache_fresh; FIT <- 2024-06..09-13 cache_fresh;
CHECK <- 2025-07..09 cache_hist); median price >= $20; top 80 by median daily dollar volume; then a quote probe
(Alpaca SIP quotes GET, three 1-minute windows on each of 5 pre-split sessions) measures the median quoted spread in
bps and the 30 tightest are kept. SPY and QQQ are added as context. Survivorship caveat: the caches were built later
and may miss delisted names. Locked block never read. Educational only - not financial advice."""
import json, re, sys, concurrent.futures as cf
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads
sys.path.insert(0, str(Path(__file__).parent))
import tick

TZ = "America/New_York"
HIST = Path("/home/user/MCF/data/cache_hist/1Min"); FRESH = Path("/home/user/MCF/data/cache_fresh/1Min")
ETF_WORD = re.compile(r"(etf|fund|trust|shares|ishares|spdr|proshares|direxion|invesco|vanguard|2x|3x|ultra|leveraged|inverse|bull |bear |index)", re.I)
SPLITS = {"T2": (FRESH, "2022-10-01", "2022-12-31"), "FIT": (FRESH, "2024-06-14", "2024-09-14"),
          "CHECK": (HIST, "2025-07-01", "2025-09-30")}
EXCL = {"SPY", "QQQ", "IWM", "DIA", "VXX", "UVXY", "TLT", "GLD", "HYG", "UUP", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK",
        "XLP", "XLRE", "XLU", "XLV", "XLY", "SQQQ", "TQQQ", "SOXL", "SOXS", "SLV", "EEM", "EFA", "FXI", "KWEB", "XBI",
        "SMH", "ARKK", "GDX", "USO", "TSLL", "NVDL", "IBIT", "BITO"}


def stats(args):
    path, a, b = args
    f = pads.field("__index_level_0__")
    try:
        x = pads.dataset(str(path), format="parquet").to_table(
            filter=(f >= pd.Timestamp(a, tz=TZ)) & (f < pd.Timestamp(b, tz=TZ) + pd.Timedelta(days=1)),
            columns=["close", "volume", "__index_level_0__"]).to_pandas()
    except Exception:
        return path.stem, np.nan, np.nan, 0
    if not len(x):
        return path.stem, np.nan, np.nan, 0
    d = pd.DatetimeIndex(x["__index_level_0__"] if "__index_level_0__" in x else x.index).tz_convert(TZ).date
    g = pd.DataFrame({"d": d, "dv": (x.close * x.volume).to_numpy(), "c": x.close.to_numpy()}).groupby("d").agg(dv=("dv", "sum"), c=("c", "last"))
    return path.stem, float(g.dv.median()), float(g.c.median()), len(g)


def probe(sym, days, ex):
    sp = []
    for d in days:
        for hh in ("11:00", "13:00", "15:00"):
            s = pd.Timestamp(f"{d} {hh}", tz=TZ).tz_convert("UTC")
            q = tick._window(sym, "quotes", s.strftime("%Y-%m-%dT%H:%M:%SZ"), (s + pd.Timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))
            if q:
                v = np.concatenate([z[1] for z in q]); ok = (v[:, 0] > 0) & (v[:, 2] >= v[:, 0])
                v = v[ok]
                if len(v):
                    sp.append(np.median((v[:, 2] - v[:, 0]) / ((v[:, 2] + v[:, 0]) / 2) * 1e4))
    return float(np.median(sp)) if sp else np.nan


if __name__ == "__main__":
    u = pd.read_csv("/home/user/MCF/data/universe.csv", usecols=["symbol", "name"]).set_index("symbol").name.fillna("").astype(str)
    out = {}
    for sp, (P, a, b) in SPLITS.items():
        syms = [p for p in sorted(P.glob("*.parquet")) if p.stem not in EXCL and not ETF_WORD.search(u.get(p.stem, ""))]
        with Pool(4) as pool:
            st = pd.DataFrame(pool.map(stats, [(p, a, b) for p in syms]), columns=["sym", "mdv", "px", "nd"]).set_index("sym")
        st = st[(st.nd >= 40) & (st.px >= 20)].sort_values("mdv", ascending=False).head(80)
        alld = sorted(pd.read_parquet(P / "SPY.parquet", columns=["close"]).loc[a:b].index.tz_convert(TZ).normalize().date)
        alld = sorted(set(alld))
        pdays = [str(alld[i]) for i in np.linspace(5, len(alld) - 2, 5).astype(int)]
        with cf.ThreadPoolExecutor(48) as ex:
            spr = dict(zip(st.index, ex.map(lambda s: probe(s, pdays, ex), st.index)))
        st["spr_bps"] = pd.Series(spr)
        keep = st.dropna().sort_values("spr_bps").head(30)
        out[sp] = {"stocks": list(keep.index), "context": ["SPY", "QQQ"], "window": [a, b], "probe_days": pdays,
                   "spr_bps": keep.spr_bps.round(2).to_dict(), "mdv_musd": (keep.mdv / 1e6).round(0).to_dict(),
                   "px": keep.px.round(1).to_dict(), "pool80_spr_median": float(st.spr_bps.median())}
        print(sp, list(keep.index), keep.spr_bps.round(2).tolist(), flush=True)
    json.dump(out, open(Path(__file__).parent / "out/universe.json", "w"), indent=1)
