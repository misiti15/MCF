"""ROUND 11 shared feature + statistics helpers (no data access). Educational only - not financial advice."""
import numpy as np, pandas as pd
ET = "America/New_York"
PB = [0, 5, 10, 20, 50, 100, 1e12]; PBL = ["<5", "5-10", "10-20", "20-50", "50-100", "100+"]


def daily_feats(dl):
    dl = dl.copy(); dl["date"] = pd.to_datetime(dl.timestamp, utc=True).dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    dl = dl.sort_values(["symbol", "date"]); g = dl.groupby("symbol")
    dl["adv_sh"] = g.volume.transform(lambda v: v.shift(1).rolling(20, min_periods=10).median())
    dl["dv"] = dl.volume * dl.close
    dl["adv_usd"] = dl.groupby("symbol").dv.transform(lambda v: v.shift(1).rolling(20, min_periods=10).median())
    pc = g.close.shift(1)
    tr = np.maximum(dl.high - dl.low, np.maximum((dl.high - pc).abs(), (dl.low - pc).abs()))
    dl["atr_pct"] = (tr / dl.close).groupby(dl.symbol).transform(lambda v: v.shift(1).rolling(14, min_periods=7).mean()) * 100
    dl["gap_pct"] = (dl.open / pc - 1) * 100
    return dl[["symbol", "date", "adv_sh", "adv_usd", "atr_pct", "gap_pct"]]


def minute_feats(m1):
    m1 = m1.copy(); m1["ts"] = pd.to_datetime(m1.timestamp, utc=True)
    lt = m1.ts.dt.tz_convert(ET); mm = lt.dt.hour * 60 + lt.dt.minute
    m1 = m1[mm.between(570, 959)].copy(); m1["date"] = lt[mm.between(570, 959)].dt.strftime("%Y-%m-%d")
    m1 = m1.sort_values(["symbol", "ts"]); k = [m1.symbol, m1.date]
    m1["r"] = np.log(m1.close).groupby(k).diff()
    m1["cumv"] = m1.groupby(["symbol", "date"]).volume.cumsum()
    m1["sig30"] = m1.groupby(["symbol", "date"]).r.transform(lambda v: v.rolling(30, min_periods=10).std()) * 1e4
    return m1[["symbol", "ts", "sig30", "cumv"]]


def attach(df, tcol, dfe, mfe):
    """df: symbol, date, tcol (UTC timestamp of the decision / submission). Adds bar features as of the minute before."""
    t = pd.to_datetime(df[tcol], utc=True, format="mixed")
    lt = t.dt.tz_convert(ET); mins = lt.dt.hour * 60 + lt.dt.minute - 570
    x = df.assign(ts=t.dt.floor("min") - pd.Timedelta(minutes=1), mins=mins.to_numpy())
    x = x.merge(mfe, on=["symbol", "ts"], how="left").merge(dfe, on=["symbol", "date"], how="left")
    x["rvol_pace"] = x.cumv / (x.adv_sh * np.clip(x.mins / 390.0, 1 / 390, 1))
    return x.drop(columns=["ts"])


def inplay(x):
    return (x.px >= 5) & ((x.rvol_pace >= 2) | (x.gap_pct.abs() >= 3))


def boot(x, col, reps=1000, seed=0):
    """(n, days, mean, lo, hi): day-clustered bootstrap 95 % CI of the pooled mean."""
    x = x[[col, "date"]].dropna()
    if len(x) < 5:
        return (len(x), x.date.nunique(), np.nan, np.nan, np.nan)
    d = x.groupby("date")[col].agg(["sum", "count"])
    S, C = d["sum"].to_numpy(), d["count"].to_numpy(); n = len(d)
    rng = np.random.default_rng(seed)
    i = rng.integers(0, n, (reps, n))
    b = S[i].sum(1) / C[i].sum(1)
    return (len(x), n, float(x[col].mean()), *np.percentile(b, [2.5, 97.5]))


def fmt(t, nd=2):
    n, dd, m, lo, hi = t
    if not np.isfinite(m):
        return f"{n} | {dd} | — | —"
    return f"{n} | {dd} | {m:+.{nd}f} | [{lo:+.{nd}f}, {hi:+.{nd}f}]"
