"""KQ-09 market-adjusted R (report-only measurement, not a hedge). Educational only - not financial advice.

usage: python build_madj.py <lots.parquet from analysis/load.py> <dir of 1min-YYYY-MM-DD.parquet packs> <out.parquet>

Per closed Live lot: mkt_r = side x beta x SPY return (entry minute -> exit minute) x entry / |entry - stop|,
r_adj = r (LR8, after costs) - mkt_r.  Two betas: 1.0, and a point-in-time beta from 5-minute returns of the stock vs
SPY over the PRIOR sessions in the pack store (last 10, >= 3 sessions); never the same day.
Corrected 2026-12-27 (skeptic review of PR #344): the point-in-time beta now comes from mcf.analytics.madj
(point_in_time_beta / lot_betas): shrunk 50% to a PRIOR = signed leverage for known leveraged / inverse ETFs (TQQQ +3,
SQQQ -3, ...; madj.ETF_BETA), else 1.0, bounded -4..+4; a symbol without enough prior bars gets that prior instead of
1.0. Before 12-27 the fit was shrunk to 1.0 and clipped to 0..3, so inverse ETFs got 0 and 3x ETFs ~2.
Entry / exit prices and times are the journal's fills; the stop is the journal's stop column, checked against
r_multiple (rows where |entry-stop| disagrees with pnl/r_multiple by > 20% are dropped and counted).
"""
import sys, glob, os
import numpy as np, pandas as pd
from mcf.analytics.madj import lot_betas, point_in_time_beta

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
rows = []
for d, g in T.groupby("date"):
    s = spy[d]; bt = point_in_time_beta(five, d)
    e = s.reindex(g.entry_time.dt.floor("min"), method="ffill").values
    x = s.reindex(g.exit_time.dt.floor("min"), method="ffill").values
    sret = x / e - 1
    g = g.assign(spy_ret=sret, beta=g.symbol.map(bt), beta_used=lot_betas(g.symbol, bt).values)
    rows.append(g)
T = pd.concat(rows); lev = T.entry / T.rps
T["mkt_r1"] = T.side * T.spy_ret * lev
T["mkt_rb"] = T.side * T.beta_used * T.spy_ret * lev
T["r_adj1"] = T.r - T.mkt_r1; T["r_adjb"] = T.r - T.mkt_rb
print("beta coverage", round(T.beta.notna().mean(), 3), "median beta", round(T.beta.median(), 2), "spy_ret missing", int(T.spy_ret.isna().sum()))
T = T[T.spy_ret.notna()]
T.to_parquet(sys.argv[3]); print(len(T), T.date.min(), T.date.max())
