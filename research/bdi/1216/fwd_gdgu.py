"""GDGU-1216 forward shadow (rule frozen in GDGU_PREREG.md; journal-free): SPY gap >= +0.25%; liquid names (live universe
adv >= $95M, not SPY/QQQ/IWM, live earnings blackout list excluded as in the engine) with gap <= -0.75% that at the 09:50 close
are above their own 09:30 open and below the prior close -> long at the 09:50 close; R = 0.25 x daily ATR14 (prior 14
sessions); holdtr on 1-min bars (stop 1R, trail 1R behind the best high once +1R, flat at the 15:55 close); cost
(1c + 1 bp) x 1.4 per side. Appends hyp GDGU to research/bdi/swings/forward.csv (avgR = mean R per lot).
Usage: python fwd_gdgu.py <scratch> <day> [--in-sample]; <scratch>: min1.parquet, daily.parquet, universe.csv, earn.json.
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); D = sys.argv[2]; INS = "--in-sample" in sys.argv; TZ = "America/New_York"
u = pd.read_csv(S / "universe.csv"); liq = set(u.loc[u.adv >= 95e6, "symbol"].astype(str)) - {"SPY", "QQQ", "IWM"}
EB = set(json.load(open(S / "earn.json"))["symbols"])
d = pd.read_parquet(S / "daily.parquet").reset_index(); d["day"] = pd.to_datetime(d.timestamp, utc=True).dt.tz_convert(TZ).dt.date.astype(str)
d = d.sort_values(["symbol", "day"]); d["pc"] = d.groupby("symbol").close.shift(1)
d["tr"] = np.maximum(d.high, d.pc) - np.minimum(d.low, d.pc); pr = d[d.day < D]
atr = pr.groupby("symbol").tr.apply(lambda s: s.tail(14).mean()); pcl = pr.groupby("symbol").close.last()
m = pd.read_parquet(S / "min1.parquet").reset_index(); m["ts"] = pd.to_datetime(m.timestamp, utc=True).dt.tz_convert(TZ)
m["hm"] = m.ts.dt.hour * 100 + m.ts.dt.minute
sp = m[m.symbol == "SPY"].sort_values("ts"); spy_gap = (sp.open.iloc[0] / pcl["SPY"] - 1) * 100
rows = []
if spy_gap >= 0.25:
    for s, g in m[m.symbol.isin(liq - EB)].groupby("symbol"):
        g = g.sort_values("ts")
        if s not in pcl or s not in atr or not np.isfinite(atr[s]) or g.hm.iloc[0] > 931: continue
        op = g.open.iloc[0]; gap = (op / pcl[s] - 1) * 100
        b = g[g.hm <= 949]
        if gap > -0.75 or b.empty: continue
        e = b.close.iloc[-1]
        if not (e > op and e < pcl[s]): continue
        R = 0.25 * atr[s]; stop = e - R; best = e; x = None
        for h, l, c, hm in g[(g.hm >= 950) & (g.hm <= 1555)][["high", "low", "close", "hm"]].itertuples(index=False):
            if l <= stop: x = stop; break
            best = max(best, h)
            if best >= e + R: stop = max(stop, best - R)
            if hm == 1555: x = c
        if x is None: x = g[g.hm <= 1555].close.iloc[-1]
        cost = 2 * (0.01 + e * 1e-4) * 1.4
        rows.append((s, round(gap, 2), round(e, 2), round((x - e - cost) / R, 3)))
X = pd.DataFrame(rows, columns=["symbol", "gap", "entry", "R"])
print(f"{D}: SPY gap {spy_gap:+.2f}% ({'qualifying' if spy_gap >= 0.25 else 'no trigger'}); signals {len(X)}")
if len(X): print(X.sort_values("R").to_string(index=False)); print(f"n {len(X)} avg {X.R.mean():+.3f} sum {X.R.sum():+.2f}R")
fp = Path(__file__).resolve().parents[1] / "swings" / "forward.csv"; F = pd.read_csv(fp)
row = dict(date=D, hyp="GDGU", n=len(X), avgR=round(float(X.R.mean()), 4) if len(X) else np.nan,
           note=(f"SPY gap {spy_gap:+.2f}%; " + (f"n {len(X)} sum {X.R.sum():+.2f}R ({', '.join(X.symbol)})" if len(X) else "no signal")), in_sample=INS)
F = F[~((F.date == D) & (F.hyp == "GDGU"))]; F = pd.concat([F, pd.DataFrame([row])], ignore_index=True); F.to_csv(fp, index=False)
print("Educational only - not financial advice.")
