"""STEADY_1201/model universe: symbols with 1-minute bars in BOTH caches (cache_fresh = T2 era, cache_hist = FIT/CHECK
era), no leveraged/inverse ETFs, price >= $10 in FIT, ranked by median daily dollar volume over FIT days only
(2024-10, 2025-03..09); top 150 plus SPY QQQ IWM DIA and the 10 SPDR sector ETFs. Locked block never read (filter at
load). Usage: python universe.py OUT.json. Educational only - not financial advice."""
import json, re, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads

TZ = "America/New_York"
H = Path("/home/user/MCF/data/cache_hist/1Min"); F = Path("/home/user/MCF/data/cache_fresh/1Min")
CORE = ["SPY", "QQQ", "IWM", "DIA", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]
LEV = re.compile(r"(2x|3x|-2x|-3x|ultra|leveraged|bull |bear |inverse|short |daily .*(bull|bear)|1\.5x|2\.0x)", re.I)


def fit_stats(sym):
    f = pads.field("__index_level_0__")
    flt = ((f >= pd.Timestamp("2024-10-01", tz=TZ)) & (f < pd.Timestamp("2024-11-01", tz=TZ))) | \
          ((f >= pd.Timestamp("2025-03-01", tz=TZ)) & (f < pd.Timestamp("2025-10-01", tz=TZ)))
    try:
        b = pads.dataset(str(H / f"{sym}.parquet"), format="parquet").to_table(filter=flt, columns=["close", "volume", "__index_level_0__"]).to_pandas().reset_index()
    except Exception:
        return sym, np.nan, np.nan, 0
    if len(b) == 0:
        return sym, np.nan, np.nan, 0
    d = pd.DatetimeIndex(b["__index_level_0__"] if "__index_level_0__" in b else b["index"]).tz_convert(TZ).date
    g = pd.DataFrame({"d": d, "dv": b.close * b.volume, "c": b.close}).groupby("d").agg(dv=("dv", "sum"), c=("c", "last"))
    return sym, float(g.dv.median()), float(g.c.median()), len(g)


if __name__ == "__main__":
    both = sorted({p.stem for p in H.glob("*.parquet")} & {p.stem for p in F.glob("*.parquet")})
    u = pd.read_csv("/home/user/MCF/data/universe.csv", usecols=["symbol", "name"]).set_index("symbol").name.fillna("").astype(str)
    both = [s for s in both if not LEV.search(u.get(s, ""))]
    with Pool(4) as p:
        st = pd.DataFrame(p.map(fit_stats, both), columns=["sym", "mdv", "px", "ndays"]).set_index("sym")
    st = st[(st.ndays >= 150) & (st.px >= 10)]
    top = [s for s in st.sort_values("mdv", ascending=False).index if s not in CORE][:150]
    core = [s for s in CORE if s in st.index or s in both]
    out = {"n_both": len(both), "core": core, "top150": top, "symbols": core + top,
           "mdv_musd": {s: round(st.mdv.get(s, np.nan) / 1e6, 1) for s in core + top}}
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(len(both), "in both caches;", len(out["symbols"]), "symbols; 150th mdv $M", out["mdv_musd"][top[-1]])
