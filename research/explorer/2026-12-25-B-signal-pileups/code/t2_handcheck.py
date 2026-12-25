"""B12 hand-check: re-walks every finalist trade from the raw SPY 1-minute file without lib or the engine, prints 5 (-> results/t2_handcheck.csv). Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
RES = Path(__file__).resolve().parents[1] / "results"; D = Path(os.environ["B12_DATA"]); T = pd.read_csv(RES / "t2_trades.csv"); HALF = {"2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
out = []
for rg in ("old", "new"):
    d = pd.read_parquet(D / f"1Min_{rg}/SPY.parquet"); d["date"] = d.ts.astype(str).str[:10]; d["m"] = d.ts.dt.hour * 60 + d.ts.dt.minute; d = d[(d.m >= 570) & (d.m < 960) & ~d.date.isin(HALF)]
    G = {k: g.sort_values("m") for k, g in d.groupby("date")}; days = sorted(G); H = [(G[k].high.max(), G[k].low.min(), G[k].close.iloc[-1]) for k in days]
    tr = [H[0][0] - H[0][1]] + [max(h, H[i][2]) - min(l, H[i][2]) for i, (h, l, _) in enumerate(H[1:])]
    for r in T[T.date.isin(days)].itertuples():
        i = days.index(r.date); R1 = .25 * float(np.mean(tr[i - 14:i])); g = G[r.date]; e = r.minute + 2; x = 955; b = g[(g.m >= e) & (g.m <= x)]; en = float(b.open.iloc[0]); stop = en - r.side * R1; px = why = xm = None
        for m, o, h, l in zip(b.m, b.open, b.high, b.low):
            if m >= x: px, why, xm = o, "time", m; break
            if (l <= stop) if r.side > 0 else (h >= stop): px, why, xm = (o if m > e and r.side * (o - stop) < 0 else stop), "stop", m; break
        sell = px if r.side > 0 else en; cost = en * 1e-4 + (max(.02, 4e-4 * px) if why == "stop" else max(.01, 1e-4 * px)) + sell * 20.6e-6 + .000195 + 2 * .00005
        out.append(dict(setup=r.setup, period=r.period, date=r.date, side=r.side, pile_close=f"{r.minute//60}:{r.minute%60:02d}", entry_min=f"{e//60}:{e%60:02d}", entry=en, one_R=R1, stop=stop, exit_min=f"{xm//60}:{xm%60:02d}", exit=px, why=why, cost=cost, R=(r.side * (px - en) - cost) / R1, table_R=r.R, same_reason=why == r.reason))
O = pd.DataFrame(out); O["diff"] = (O.R - O.table_R).abs(); print("trades", len(O), "largest R gap", O["diff"].max(), "same reason", O.same_reason.all())
c = O[O.setup == "with|any|15:55"]; w = [c[(c.period == "CHECK") & (c.why == y) & (c.side == s)].iloc[7] for y, s in (("stop", 1), ("stop", -1), ("time", 1), ("time", -1))] + [c[(c.period == "FIT") & (c.date == "2022-02-24")].iloc[0]]
P = pd.DataFrame(w).round(4); P.to_csv(RES / "t2_handcheck.csv", index=False); print(P.drop(columns="setup").to_string())
v = P.iloc[0]; g = pd.read_parquet(D / "1Min_old/SPY.parquet"); g = g[g.ts.astype(str).str[:10] == v.date]; hm = g.ts.dt.strftime("%-H:%M"); print(g[hm.isin([v.pile_close, v.entry_min, v.exit_min])][["ts", "open", "high", "low", "close"]])
