"""SWARM_1207 skeptic: independent per-symbol snapshot builder from raw 1-minute RTH bars.
Own code (does not use the harness panel). Locked block 2024-11-01..2025-02-28 filtered inside the parquet read.
Educational only - not financial advice."""
import sys, os
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.dataset as pads
from multiprocessing import Pool

WIN = {
    "X": ("/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min", "2024-09-16", "2026-12-03"),
    "T2": ("/tmp/claude-0/s/804116598332/scratchpad/bench_cache/t2/cache/1Min", "2023-01-03", "2024-09-13"),
    "T3": ("/tmp/claude-0/s/804116598332/scratchpad/bench_cache/t3/cache/1Min", "2021-01-04", "2022-12-30"),
}
TZ = "America/New_York"
L0 = pd.Timestamp("2024-11-01", tz=TZ); L1 = pd.Timestamp("2025-03-01", tz=TZ)
TODS = {1000: 30, 1030: 60, 1100: 90}       # minute index of decision (bars with index < k are known)
END = 385                                   # bars 0..384 = 09:30..15:54 -> 15:55 price = close of bar 384


def load(p, hi):
    fld = pads.field("__index_level_0__")
    H = pd.Timestamp(hi + " 23:59", tz=TZ)
    t = pads.dataset(p, format="parquet").to_table(filter=((fld < L0) | (fld >= L1)) & (fld < H)).to_pandas()
    if "__index_level_0__" in t.columns:
        t = t.set_index("__index_level_0__")
    if not len(t):
        return t
    t.index = pd.DatetimeIndex(t.index).tz_convert(TZ)
    d = t.index.strftime("%Y-%m-%d")
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any()
    return t


def one(args):
    win, sym = args
    root, lo, hi = WIN[win]
    t = load(f"{root}/{sym}.parquet", hi)
    if not len(t):
        return None
    mi = (t.index.hour - 9) * 60 + t.index.minute - 30
    t = t[(mi >= 0) & (mi < 390)]
    mi = (t.index.hour - 9) * 60 + t.index.minute - 30
    dates = pd.Index(t.index.strftime("%Y-%m-%d"))
    ud = np.array(sorted(dates.unique()))
    di = np.searchsorted(ud, dates)
    D = len(ud)
    M = {}
    for c in ("open", "high", "low", "close", "volume"):
        a = np.full((D, 390), np.nan); a[di, mi] = t[c].to_numpy(float); M[c] = a
    v = np.nan_to_num(M["volume"])
    # daily from 1-min
    o = np.array([r[~np.isnan(r)][0] if (~np.isnan(r)).any() else np.nan for r in M["open"]])
    h = np.nanmax(M["high"], 1); l = np.nanmin(M["low"], 1)
    lastidx = np.array([np.where(~np.isnan(r))[0][-1] if (~np.isnan(r)).any() else -1 for r in M["close"]])
    c = M["close"][np.arange(D), lastidx]
    dd = pd.to_datetime(ud)
    seg = np.r_[0, np.cumsum(np.diff(dd.values).astype("timedelta64[D]").astype(int) > 7)]
    df = pd.DataFrame({"date": ud, "seg": seg, "o": o, "h": h, "l": l, "c": c, "dv": c * v.sum(1)})
    df["pc"] = df.groupby("seg").c.shift(1)
    tr = np.maximum(df.h, df.pc.fillna(df.h)) - np.minimum(df.l, df.pc.fillna(df.l))
    df["tr"] = tr
    df["atr"] = df.groupby("seg").tr.transform(lambda s: s.rolling(14, min_periods=10).mean().shift(1))
    df["adv20"] = df.groupby("seg").dv.transform(lambda s: s.rolling(20, min_periods=10).mean().shift(1))
    cv = np.cumsum(v, 1)
    out = []
    cH = M["high"]; cL = M["low"]; cC = M["close"]
    # forward-fill close for px lookup
    cCf = pd.DataFrame(cC).ffill(axis=1).to_numpy()
    for tod, k in TODS.items():
        px = cCf[:, k - 1]
        rng = np.nanmax(cH[:, :k], 1) - np.nanmin(cL[:, :k], 1)
        fH = np.nanmax(cH[:, k:END], 1); fL = np.nanmin(cL[:, k:END], 1)
        p55 = cCf[:, END - 1]
        cvk = pd.Series(cv[:, k - 1])
        avgcv = cvk.groupby(seg).transform(lambda s: s.rolling(20, min_periods=10).mean().shift(1)).to_numpy()
        # first-touch direction for +-0.5 ATR
        atr = df.atr.to_numpy()
        up_hit = cH[:, k:END] >= (px + 0.5 * atr)[:, None]
        dn_hit = cL[:, k:END] <= (px - 0.5 * atr)[:, None]
        fu = np.where(up_hit.any(1), up_hit.argmax(1), 999); fd = np.where(dn_hit.any(1), dn_hit.argmax(1), 999)
        r = pd.DataFrame({"sym": sym, "date": ud, "tod": tod, "px": px, "atr": atr, "adv20": df.adv20, "o": o,
                          "pc": df.pc, "rng": rng, "fH": fH, "fL": fL, "p55": p55, "rvol": cv[:, k - 1] / avgcv,
                          "fu": fu, "fd": fd, "nbars": (~np.isnan(cC)).sum(1)})
        if tod == 1100:
            r["px10"] = cCf[:, 29]
        out.append(r)
    R = pd.concat(out)
    R = R[(R.date >= lo) & (R.date <= hi)]
    return R


if __name__ == "__main__":
    win = sys.argv[1]
    root = WIN[win][0]
    syms = sorted(p[:-8] for p in os.listdir(root) if p.endswith(".parquet"))
    with Pool(4) as pool:
        parts = [r for r in pool.imap_unordered(one, [(win, s) for s in syms], chunksize=4) if r is not None]
    R = pd.concat(parts, ignore_index=True)
    for col in R.columns:
        if R[col].dtype == "float64":
            R[col] = R[col].astype("float32")
    R.to_parquet(f"/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/skeptic/out/snap_{win}.parquet")
    print(win, len(syms), len(R), R.date.min(), R.date.max())
