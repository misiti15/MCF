"""ROUND 4 sector map (no external sector data): each stock is mapped to the SPDR sector ETF whose SPY-residual
15-minute returns correlate best with the stock's SPY-residual 15-minute returns over FIT days only (2024-10,
2025-03..09). Locked block never read. Usage: python sectormap.py universe.json OUT.json. Educational only - not
financial advice."""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as pads

TZ = "America/New_York"; H = Path("/home/user/MCF/data/cache_hist/1Min")


def r15(sym):
    f = pads.field("__index_level_0__")
    flt = ((f >= pd.Timestamp("2024-10-01", tz=TZ)) & (f < pd.Timestamp("2024-11-01", tz=TZ))) | \
          ((f >= pd.Timestamp("2025-03-01", tz=TZ)) & (f < pd.Timestamp("2025-10-01", tz=TZ)))
    b = pads.dataset(str(H / f"{sym}.parquet"), format="parquet").to_table(filter=flt, columns=["close", "__index_level_0__"]).to_pandas()
    idx = pd.DatetimeIndex(b["__index_level_0__"] if "__index_level_0__" in b.columns else b.index).tz_convert(TZ)
    s = pd.Series(b.close.to_numpy(), index=idx)
    s = s[(s.index.hour * 60 + s.index.minute >= 570) & (s.index.hour * 60 + s.index.minute < 960)]
    x = s.resample("15min").last().dropna()
    r = np.log(x).diff()
    r = r[r.index.date == np.r_[[None], r.index.date[:-1]]]   # drop overnight
    return sym, r


if __name__ == "__main__":
    U = json.load(open(sys.argv[1]))
    with Pool(4) as p:
        R = dict(p.map(r15, U["stocks"] + U["sectors"] + ["SPY"]))
    df = pd.DataFrame(R).dropna(how="any", subset=["SPY"] + U["sectors"])
    spy = df["SPY"].to_numpy()
    res = {}
    for s in df.columns:
        y = df[s].to_numpy(); m = np.isfinite(y)
        beta = np.dot(y[m], spy[m]) / np.dot(spy[m], spy[m])
        res[s] = pd.Series(y - beta * spy, index=df.index)
    res = pd.DataFrame(res)
    C = res[U["stocks"]].corrwith if False else None
    out, corr = {}, {}
    for s in U["stocks"]:
        cs = {e: res[s].corr(res[e]) for e in U["sectors"]}
        best = max(cs, key=lambda k: cs[k] if np.isfinite(cs[k]) else -9)
        out[s] = best; corr[s] = round(float(cs[best]), 3)
    json.dump({"map": out, "corr": corr}, open(sys.argv[2], "w"), indent=1)
    print(pd.Series(out).value_counts().to_string()); print("median best corr", np.median(list(corr.values())))
