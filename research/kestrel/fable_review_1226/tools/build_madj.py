"""KQ-09 market-adjusted R (report-only measurement, not a hedge). Educational only - not financial advice.

usage: python build_madj.py <lots.parquet from analysis/load.py> <dir of 1min-YYYY-MM-DD.parquet packs> <out.parquet>

Per closed Live lot: mkt_r = side x beta x SPY return (entry minute -> exit minute) x entry / |entry - stop|,
r_adj = r (LR8, after costs) - mkt_r.  Two betas: 1.0, and a point-in-time beta from 5-minute returns of the stock vs
SPY over the PRIOR sessions in the pack store (>= 3 sessions, clipped 0..3, shrunk 50% to 1.0); never the same day.
Entry / exit prices and times are the journal's fills; the stop is the journal's stop column, checked against
r_multiple (rows where |entry-stop| disagrees with pnl/r_multiple by > 20% are dropped and counted).
"""
import sys, glob, os
import numpy as np, pandas as pd

T = pd.read_parquet(sys.argv[1]); T = T[~T.dup].copy()
packs = {os.path.basename(p)[5:15]: p for p in sorted(glob.glob(os.path.join(sys.argv[2], "1min-*.parquet")))}
T = T[T.date.isin(packs)].copy()
T["rps"] = (T.entry - T.stop).abs()
implied = (T.pnl / T.r_multiple / T.shares).abs()
ok = (T.rps > 0) & np.isfinite(implied) & ((T.rps / implied - 1).abs() < 0.2)
ok |= (T.rps > 0) & (T.r_multiple.abs() < 0.05)          # tiny r: the ratio is noise, keep the stop column
print("lots in pack days", len(T), "dropped (stop column disagrees with r_multiple)", int((~ok).sum()))
T = T[ok].copy()
days = sorted(packs); spy = {}; five = {}
want = set(T.symbol)
for d in days:
    b = pd.read_parquet(packs[d], columns=["symbol", "ts", "close"])
    b = b[b.symbol.isin(want | {"SPY"})]
    b["ts"] = b.ts.dt.tz_convert("America/New_York")
    b = b[(b.ts.dt.hour * 60 + b.ts.dt.minute >= 570) & (b.ts.dt.hour < 16)]
    s = b[b.symbol == "SPY"].set_index("ts").close
    spy[d] = s
    w = b.set_index("ts").groupby("symbol", observed=True).close.resample("5min").last().unstack(0)
    five[d] = np.log(w).diff().iloc[1:]
def beta_asof(d):
    prior = [x for x in days if x < d][-10:]
    if len(prior) < 3: return {}
    R = pd.concat([five[x] for x in prior]); m = R["SPY"]; out = {}
    v = m.var()
    for c in R.columns:
        x = R[c]; k = x.notna() & m.notna()
        if k.sum() >= 150: out[c] = float(np.clip(0.5 + 0.5 * np.cov(x[k], m[k])[0, 1] / v, 0, 3))
    return out
rows = []
for d, g in T.groupby("date"):
    s = spy[d]; bt = beta_asof(d)
    e = s.reindex(g.entry_time.dt.floor("min"), method="ffill").values
    x = s.reindex(g.exit_time.dt.floor("min"), method="ffill").values
    sret = x / e - 1
    g = g.assign(spy_ret=sret, beta=g.symbol.map(bt))
    rows.append(g)
T = pd.concat(rows); lev = T.entry / T.rps
T["mkt_r1"] = T.side * T.spy_ret * lev
T["mkt_rb"] = T.side * T.beta.fillna(1.0) * T.spy_ret * lev
T["r_adj1"] = T.r - T.mkt_r1; T["r_adjb"] = T.r - T.mkt_rb
print("beta coverage", round(T.beta.notna().mean(), 3), "median beta", round(T.beta.median(), 2), "spy_ret missing", int(T.spy_ret.isna().sum()))
T = T[T.spy_ret.notna()]
T.to_parquet(sys.argv[3]); print(len(T), T.date.min(), T.date.max())
