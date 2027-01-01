# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
"""WMTU-1217 forward shadow (journal-free; rules = WMTU_PREREG.md). Input: <scratch>/min1.parquet (fetch.py: 1-min SIP,
live-universe ADV >= $95M + traded + ETFs) and <scratch>/daily.parquet (daily ATR14). 5-min bars by close time; QQQ % from
its 09:30 open; breadth = share of the liquid list above its own VWAP; weak morning = QQQ at 09:50 <= 0 and its lowest
09:50..11:30 close <= -0.50; T = first 11:30..13:30 bar with QQQ - running low (from 09:50) >= +0.40 and breadth > 0.5;
stock: ADV >= $95M, not SPY/QQQ/IWM, (close - open) / ATR <= -0.30 and below VWAP; long at T's close, stop 0.25 ATR,
1R trail once +1R, flat 15:55, cost 1c + 1 bp per side. Appends hyp WMTU to research/bdi/swings/forward.csv (n 0 on a
non-qualifying session). Usage: python fwd_wmtu.py <scratch> <day>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
S, D = Path(sys.argv[1]), sys.argv[2]; TZ = "America/New_York"
FWD = Path(__file__).resolve().parents[1] / "swings" / "forward.csv"
m = pd.read_parquet(S / "min1.parquet").reset_index(); m["ts"] = pd.to_datetime(m.timestamp, utc=True).dt.tz_convert(TZ)
m = m[m.ts.dt.strftime("%Y-%m-%d") == D]
u = pd.read_csv(S / "universe.csv"); liq = set(u.loc[u.adv >= 95e6, "symbol"].astype(str)) - {"SPY", "QQQ", "IWM"}
d = pd.read_parquet(S / "daily.parquet").reset_index(); d["day"] = pd.to_datetime(d.timestamp, utc=True).dt.tz_convert(TZ).dt.strftime("%Y-%m-%d")
d = d.sort_values(["symbol", "day"]); d["pc"] = d.groupby("symbol").close.shift(1)
d["tr"] = np.maximum(d.high, d.pc) - np.minimum(d.low, d.pc); atr = d[d.day < D].groupby("symbol").tr.apply(lambda s: s.tail(14).mean())
px = m.pivot_table(index="ts", columns="symbol", values="close"); op = m.sort_values("ts").groupby("symbol").open.first()
pv = (m.assign(pv=m.close * m.volume).pivot_table(index="ts", columns="symbol", values="pv").fillna(0).cumsum())
vv = m.pivot_table(index="ts", columns="symbol", values="volume").fillna(0).cumsum(); vwap = pv / vv.replace(0, np.nan)
def at(hhmm):  # 5-min bar closing at hhmm = last 1-min bar starting before it
    t = pd.Timestamp(f"{D} {hhmm[:2]}:{hhmm[2:]}", tz=TZ) - pd.Timedelta(minutes=1); return px.index[px.index <= t][-1]
q = (px["QQQ"] / op["QQQ"] - 1) * 100
grid = [f"{h:02d}{mi:02d}" for h in range(9, 14) for mi in range(0, 60, 5) if "0950" <= f"{h:02d}{mi:02d}" <= "1330"]
qs = pd.Series({g: q[at(g)] for g in grid}); L = [s for s in px.columns if s in liq and s in atr]
q950, low_m = qs["0950"], qs.loc["0950":"1130"].min(); T = None
if q950 <= 0 and low_m <= -0.50:
    rmin = qs.cummin()
    for g in [x for x in grid if x >= "1130"]:
        t = at(g); br = float((px.loc[t, L] > vwap.loc[t, L]).mean())
        if qs[g] - rmin[g] >= 0.40 and br > 0.5: T = (g, t); break
rows = []
if T:
    g, t = T
    for s in L:
        c = px.loc[t, s]; a = atr[s]
        if not (np.isfinite(c) and a > 0 and (c - op[s]) / a <= -0.30 and c < vwap.loc[t, s]): continue
        R1 = 0.25 * a; stop = c - R1; best = c; path = px.loc[t:, s].iloc[1:].dropna(); xp = None
        for ts, p in path.items():
            if p <= stop or ts.strftime("%H%M") >= "1555": xp = p if p > stop else stop; break
            best = max(best, p)
            if best - c >= R1: stop = max(stop, best - R1)
        xp = path.iloc[-1] if xp is None and len(path) else (xp if xp is not None else c)
        cost = 0.02 + 0.0001 * (c + xp); rows.append(dict(symbol=s, R=(xp - c - cost) / R1))
X = pd.DataFrame(rows)
note = (f"QQQ 09:50 {q950:+.2f}%, 09:50-11:30 low {low_m:+.2f}%; " + ("not a weak morning" if not (q950 <= 0 and low_m <= -0.50)
        else ("no turn by 13:30" if T is None else f"T {T[0]}, {len(X)} longs avg {X.R.mean():+.3f}R")))
print(D, note)
F = pd.read_csv(FWD); F = F[~((F.date == D) & (F.hyp == "WMTU"))]
F = pd.concat([F, pd.DataFrame([dict(date=D, hyp="WMTU", n=len(X), avgR=round(X.R.mean(), 4) if len(X) else np.nan, note=note, in_sample=False)])], ignore_index=True)
F.to_csv(FWD, index=False); print("Educational only - not financial advice.")
