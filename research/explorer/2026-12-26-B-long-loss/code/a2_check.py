"""B15 S2 follow-up checks: the ARENA group loss by breadth (average stock minus SPY), 12-11, inverse/leveraged ETFs in the pooled result.
Educational only - not financial advice."""
import numpy as np, pandas as pd
from lib15 import load, stat, RES
import a2_defs
x = load(); inv, lev = a2_defs.INV, a2_defs.LEV
x["mg"] = x.market + x.group; ALLR = x; x = x[~x.date.isin(a2_defs.CUT)].copy()
a = x[x.arena & (x.side == 1)]
z = a.symbol.isin(inv | lev)
rows = []
def c(nm, g, col): rows.append(dict(cell=nm, part=col, **stat(g[col], g.date)))
for col in ("r", "mg", "trading", "pick"):
    c("ARENA long without leveraged/inverse ETFs", a[~z], col); c("ARENA long in the two cut-off sessions (split not valid)", ALLR[(ALLR.side == 1) & ALLR.date.isin(a2_defs.CUT)], col)
    for d in ("2026-12-10", "2026-12-11"): c("ARENA long without " + d, a[a.date != d], col)
    c("ARENA long without 12-10 and 12-11", a[~a.date.isin(["2026-12-10", "2026-12-11"])], col)
x["breadth_bp"] = (x.ret_avg - x.ret_spy) * 1e4; x["r_breadth"] = x.w * (x.ret_avg - x.ret_spy); x["r_spy1"] = x.w * x.ret_spy; x["r_sim_vs_avg"] = x.w * (x.ret_sim - x.ret_avg)
for p in (False, True):
    for s in (1, -1):
        for col in ("breadth_bp", "r_spy1", "r_breadth", "r_sim_vs_avg"): c(f"{'ARENA' if p else 'PRE'} {'long' if s == 1 else 'short'}", x[(x.arena == p) & (x.side == s)], col)
D = pd.DataFrame(rows).round(4); D.to_csv(RES / "a2_check.csv", index=False); print(D[["cell", "part", "n", "days", "avg", "t", "day_t", "wo_best", "best_share"]].to_string())
g = x[(x.date == "2026-12-11") & (x.side == 1)]; print("12-11 longs", len(g), g[["ret_spy", "ret_avg", "ret_sim", "ret_own"]].mean().mul(1e4).round(1).to_dict(), "beta med", g.beta.median(), "entry hour", (g.es // 3600).value_counts().to_dict(), "setups", g.groupby("setup").mg.sum().nsmallest(6).round(1).to_dict())
# within-day demeaned: market direction leaning of longs by beta, stop sizes
print(x.groupby(["arena", "side"]).agg(beta=("beta", "median"), w=("w", lambda v: v.abs().median()), atr=("D_atr", "median"), last30=("last30", "median"), so=("since_open", "median"), spys=("spy_since", "mean")).round(4)); print("CELLS", len(rows))
