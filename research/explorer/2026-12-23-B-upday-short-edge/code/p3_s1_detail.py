"""Part 3 detail (descriptive, no new config): S1 day concentration, tariff-day dependence, and overlap with POOL1222-006. Educational only."""
import sys; from pathlib import Path
import numpy as np, pandas as pd
sys.path[:0] = [str(Path(__file__).parent)]
import p3_new_setups as m            # re-runs the scoring (6 s), same outputs
from common import stats
P, a = m.P, m.a; idx = m.hits["S1_CLIMAX"]; day = m.day[idx]; d = P.days[day]
F = pd.DataFrame(dict(symbol=P.sym_names[P.sym_codes[idx]], date=d, tod=m.tod[idx], daytype=P.daytype[day], row=idx))
for t in m.trades:
    if t.setup.iloc[0] == "S1_CLIMAX":
        g = t.exit.iloc[0]; F[g] = t.r.to_numpy(); F[g + "_ctl"] = t.control.to_numpy()
F["uw"] = a["upper_wick"][idx].astype(float)
F.to_csv(m.SCR / "tmp/s1_all_exits_trades.csv", index=False)
g = F.groupby("date").agg(n=("symbol", "size"), daytype=("daytype", "first"), **{x: (x, "sum") for x in m.GEOMS}, ctl_t05s1=("t05s1_ctl", "mean")).round(2)
print("\n\nDETAIL"); print(g.sort_values("n").to_string())
top2 = F.date.isin(["2025-04-07", "2026-04-02"])
for x in m.GEOMS:
    e = F[x] - F[x + "_ctl"]
    print(x, "ex top2 dates", stats(F[x][~top2], F.date[~top2]), "\n   excess ex 04-07", stats(e[F.date != "2025-04-07"], F.date[F.date != "2025-04-07"]), "\n   excess ex both", stats(e[~top2], F.date[~top2]))
s6 = pd.read_csv(m.SCR / "tmp/finalist_trades.csv"); s6 = s6[s6.setup == "POOL1222-006"]
k = set(zip(s6.symbol, s6.date)); print("S1 symbol-days also in 006:", sum(z in k for z in zip(F.symbol, F.date)), "of", len(F))
for lab, dd in (("006", s6),): print(lab, dd.groupby("date").r.agg(["size", "sum"]).sort_values("size").tail(6))
g.to_csv(m.OUT / "p3_s1_by_day.csv")
b = m.base; b = b[(m.tod[b] >= 950) & (m.tod[b] <= 1100)]
from mcf.research.generator.screen import _cmp
for c, op, v in m.IDEAS["S1_CLIMAX"][2]: print(c, "share of up-tape rows meeting it", _cmp(a[c][b].astype(np.float32), op, np.float32(v)).mean())
