"""ROUND 4 universe: stocks with 1-minute bars in BOTH caches (cache_fresh = T2 era, cache_hist = FIT/CHECK era),
not ETFs / leveraged products, FIT median price >= $10, ranked by FIT median daily dollar volume (2024-10, 2025-03..09
only); top 300. Context ETFs (index, 11 SPDR sectors) and cross-asset tickers are listed separately.
Locked block never read (filter at load). Usage: python universe.py OUT.json. Educational only - not financial advice."""
import json, re, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads

TZ = "America/New_York"
H = Path("/home/user/MCF/data/cache_hist/1Min"); F = Path("/home/user/MCF/data/cache_fresh/1Min")
INDEX = ["SPY", "QQQ", "IWM", "DIA"]
SECT = ["XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"]
XA = ["VXX", "UVXY", "TLT", "GLD", "HYG", "UUP"]
ETF_WORD = re.compile(r"(etf|fund|trust|shares|ishares|spdr|proshares|direxion|invesco|vanguard|2x|3x|ultra|leveraged|inverse|bull |bear |index)", re.I)


def fit_stats(sym):
    f = pads.field("__index_level_0__")
    flt = ((f >= pd.Timestamp("2024-10-01", tz=TZ)) & (f < pd.Timestamp("2024-11-01", tz=TZ))) | \
          ((f >= pd.Timestamp("2025-03-01", tz=TZ)) & (f < pd.Timestamp("2025-10-01", tz=TZ)))
    try:
        b = pads.dataset(str(H / f"{sym}.parquet"), format="parquet").to_table(filter=flt, columns=["close", "volume", "__index_level_0__"]).to_pandas()
    except Exception:
        return sym, np.nan, np.nan, 0
    if len(b) == 0:
        return sym, np.nan, np.nan, 0
    idx = b["__index_level_0__"] if "__index_level_0__" in b.columns else b.index
    d = pd.DatetimeIndex(idx).tz_convert(TZ).date
    g = pd.DataFrame({"d": d, "dv": (b.close * b.volume).to_numpy(), "c": b.close.to_numpy()}).groupby("d").agg(dv=("dv", "sum"), c=("c", "last"))
    return sym, float(g.dv.median()), float(g.c.median()), len(g)


if __name__ == "__main__":
    both = sorted({p.stem for p in H.glob("*.parquet")} & {p.stem for p in F.glob("*.parquet")})
    u = pd.read_csv("/home/user/MCF/data/universe.csv", usecols=["symbol", "name"]).set_index("symbol").name.fillna("").astype(str)
    stocks = [s for s in both if s not in INDEX + SECT and not ETF_WORD.search(u.get(s, "")) and s in u.index]
    with Pool(4) as p:
        st = pd.DataFrame(p.map(fit_stats, stocks), columns=["sym", "mdv", "px", "ndays"]).set_index("sym")
    st = st[(st.ndays >= 140) & (st.px >= 10)]
    top = list(st.sort_values("mdv", ascending=False).index[:300])
    out = {"n_both": len(both), "n_stock_candidates": len(stocks), "index": INDEX, "sectors": SECT, "xasset": XA,
           "stocks": top, "mdv_musd": {s: round(st.mdv[s] / 1e6, 1) for s in top}, "px": {s: round(st.px[s], 2) for s in top}}
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    print(len(both), "in both;", len(stocks), "stock candidates;", len(top), "chosen; 300th mdv $M", out["mdv_musd"][top[-1]])
