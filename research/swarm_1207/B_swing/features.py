"""Lane B feature build: harness daily panels + long-lookback point-in-time features (Alpaca SIP daily bars,
split-adjusted, locked block 2024-11-01..2025-02-28 never requested), FINRA short volume (1-day lag), VIX, earnings.
Educational only - not financial advice.
python research/swarm_1207/B_swing/features.py  -> scratch B_swing/feat_<WIN>.parquet"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402

OUT = S.SCR / "B_swing"
LOCK0, LOCK1 = "2024-11-01", "2025-02-28"


def drop_locked(d, col="date"):
    return d[~((d[col] >= LOCK0) & (d[col] <= LOCK1))]


def rsi(c, n):
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def long_feats():
    a = pd.read_parquet(OUT / "alp/daily.parquet")
    a = drop_locked(a).sort_values(["symbol", "date"]).reset_index(drop=True)
    g = a.groupby("symbol", sort=False)
    c = a.c
    out = a[["symbol", "date"]].copy()
    for n in (20, 50, 200):
        out[f"ma{n}_rel"] = c / g.c.transform(lambda s: s.rolling(n, min_periods=int(n * 0.9)).mean()) - 1
    hi = g.c.transform(lambda s: s.rolling(252, min_periods=200).max())
    lo = g.c.transform(lambda s: s.rolling(252, min_periods=200).min())
    out["hi52_rel"] = c / hi - 1
    out["lo52_rel"] = c / lo - 1
    newh = (c >= hi).astype(float).where(hi.notna())
    newl = (c <= lo).astype(float).where(lo.notna())
    out["new52h"] = newh
    out["new52l"] = newl
    prevh = newh.groupby(a.symbol).transform(lambda s: s.shift(1).rolling(60, min_periods=60).max())
    prevl = newl.groupby(a.symbol).transform(lambda s: s.shift(1).rolling(60, min_periods=60).max())
    out["first52h"] = ((newh == 1) & (prevh == 0)).astype(float).where(prevh.notna())
    out["first52l"] = ((newl == 1) & (prevl == 0)).astype(float).where(prevl.notna())
    out["r250"] = g.c.transform(lambda s: s / s.shift(250) - 1)
    out["r1"] = g.c.transform(lambda s: s / s.shift(1) - 1)
    out["r2"] = g.c.transform(lambda s: s / s.shift(2) - 1)
    out["r3"] = g.c.transform(lambda s: s / s.shift(3) - 1)
    out["r5a"] = g.c.transform(lambda s: s / s.shift(5) - 1)
    out["r20a"] = g.c.transform(lambda s: s / s.shift(20) - 1)
    out["rsi2"] = g.c.transform(lambda s: rsi(s, 2))
    out["rsi14"] = g.c.transform(lambda s: rsi(s, 14))
    out["inside"] = ((a.h <= g.h.shift(1)) & (a.l >= g.l.shift(1))).astype(float)
    # week return at Friday (last session of the ISO week): close / last close of the previous week - 1
    dt = pd.to_datetime(a.date)
    wk = dt.dt.strftime("%G-%V")
    a["_wk"] = wk
    lastc = a.groupby(["symbol", "_wk"], sort=False).c.transform("last")
    is_last = a.groupby(["symbol", "_wk"], sort=False).date.transform("max") == a.date
    wl = a[is_last][["symbol", "_wk", "c"]].copy()
    wl["prev_wc"] = wl.groupby("symbol").c.shift(1)
    a = a.merge(wl[["symbol", "_wk", "prev_wc"]], on=["symbol", "_wk"], how="left")
    out["wk_last"] = is_last.to_numpy().astype(float)
    out["wk_ret"] = (a.c / a.prev_wc - 1).to_numpy()
    # 3-day range (h/l) for contraction
    out["h3"] = g.h.transform(lambda s: s.rolling(3).max())
    out["l3"] = g.l.transform(lambda s: s.rolling(3).min())
    out["c_alp"] = c
    return out


def finra():
    fs = []
    for y in range(2020, 2027):
        d = S.finra_short(y)
        d = d.groupby(["symbol", "date"], as_index=False)[["shortvolume", "totalvolume"]].sum()
        fs.append(d)
    f = pd.concat(fs).sort_values(["symbol", "date"])
    f["svr"] = f.shortvolume / f.totalvolume.replace(0, np.nan)
    g = f.groupby("symbol").svr
    f["svr_z"] = (f.svr - g.transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean())) / \
        g.transform(lambda s: s.shift(1).rolling(20, min_periods=15).std())
    # 1-day lag: known at the close of the NEXT session
    f["svr_l1"] = g.shift(1)
    f["svr_z_l1"] = f.groupby("symbol").svr_z.shift(1)
    return f[["symbol", "date", "svr_l1", "svr_z_l1"]]


def vix():
    v = pd.read_parquet(S.SCR / "rd/cboe_vol_indices.parquet")
    v = v[v["index"] == "VIX"].copy()
    v["date"] = pd.to_datetime(v.date).dt.strftime("%Y-%m-%d")
    v = v.sort_values("date")
    v["vix_chg"] = v.close / v.close.shift(1) - 1
    v = drop_locked(v)
    return v[["date", "close", "vix_chg"]].rename(columns={"close": "vix"})


def build():
    lf = long_feats()
    fr = finra()
    vx = vix()
    for w in ("T3", "T2", "X"):
        d = S.load_daily(w)
        d["symbol"] = d.symbol.astype(str)
        d = d.merge(lf, on=["symbol", "date"], how="left").merge(fr, on=["symbol", "date"], how="left") \
             .merge(vx, on="date", how="left")
        # day-of-month position and weekday
        dates = np.sort(d.date.unique())
        ds = pd.Series(pd.to_datetime(dates))
        ym = ds.dt.strftime("%Y-%m")
        rank_from_end = ds.groupby(ym).cumcount(ascending=False) + 1  # 1 = last session of the month in the window
        d = d.merge(pd.DataFrame({"date": dates, "tom_k": rank_from_end.to_numpy()}), on="date", how="left")
        # month must be complete in the window to trust tom_k: drop the window's last month
        d.loc[d.date.str[:7] == dates[-1][:7], "tom_k"] = np.nan
        # cross-sectional ranks (within window universe per date)
        U = S.default_universe(d)
        for col, nm in (("r20a", "rk20"), ("r5a", "rk5")):
            d[nm] = d[col].where(U).groupby(d.date).rank(pct=True)
        d = d.sort_values(["symbol", "date"])
        d["rk20_chg5"] = d.rk20 - d.groupby("symbol").rk20.shift(5)
        # big move in the last 5 / 10 sessions (signed by the largest |ret_atr|)
        for n in (5, 10):
            mx = d.groupby("symbol").ret_atr.transform(lambda s: s.shift(1).rolling(n, min_periods=n).max())
            mn = d.groupby("symbol").ret_atr.transform(lambda s: s.shift(1).rolling(n, min_periods=n).min())
            d[f"bigup{n}"] = (mx >= 2).astype(float).where(mx.notna())
            d[f"bigdn{n}"] = (mn <= -2).astype(float).where(mn.notna())
        d["rng3_atr"] = (d.h3 - d.l3) / d.c_alp * d.c / d.atr_c
        for k in ("ma20", "ma50", "ma200"):
            d[f"{k}_atr"] = d[f"{k}_rel"] * d.c / d.atr_c
        S.no_locked(d.date)
        d.to_parquet(OUT / f"feat_{w}.parquet")
        print(w, d.shape, {k: round(float(d[k].notna().mean()), 3) for k in ("ma200_rel", "rsi2", "svr_l1", "vix", "hi52_rel", "rk20")}, flush=True)


if __name__ == "__main__":
    build()
