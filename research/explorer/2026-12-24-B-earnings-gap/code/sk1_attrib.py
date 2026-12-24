"""Skeptic 1: split the rebuild-vs-lead difference into its causes, and stress V1 costs (after the fact, 1-minute event backtest). Run after sk1_rebuild.py. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
from sk1_rebuild import stats
D = os.environ["EG_DATA"]; RES = os.path.dirname(os.path.abspath(__file__)) + "/../results/"
M = pd.read_parquet(D + "/sk1_trades.parquet"); L = pd.concat([pd.read_parquet(D + "/trades.parquet").query("hold and rv15>=3"), pd.read_parquet(D + "/trades_v9.parquet")])
j = M.merge(L[["day", "sym", "cost", "net", "R", "s10", "s15", "s10_miss", "s15_miss"]].rename(columns=dict(cost="cL", net="nL", R="RL")), on=["day", "sym"]); j = j[j.block != "OLD"]
print("GOOG rows:", M[M.sym.isin(["GOOG"])][["day", "sym", "hold", "rv", "block", "R", "gross"]].to_string())
def cost(x, s1, s2):                                      # my formula on any spreads
    st = x.kind != "time"; r = x.exit / x.entry
    old = np.where(st, np.maximum(x.s1000, x.s1555), x.s1555) / 2 * r + x.s1000 * np.where(x.ssr, 1, .5); new = np.where(st, np.maximum(s1, s2), s2) / 2 * r + s1 * np.where(x.ssr, 1, .5); return x.cost - old + new
j["cS"] = cost(j, j.s10, j.s15); j["RS"] = (j.gross - j.cS) / j.w; S = []
for nm, x in (("V1", j[j.hold & (j.rv >= 5)]), ("V2", j[j.hold]), ("V9", j[~j.hold & (j.rv >= 5)])):
    m = lambda c: x.groupby("day")[c].mean().mean(); print(f"{nm}: lead {m('RL'):.5f} mine {m('R'):.5f} mine with lead's fill for missing quotes {m('RS'):.5f} | missing 10:00 {x.s10_miss.sum()} 15:55 {x.s15_miss.sum()} either {(x.s10_miss | x.s15_miss).sum()} of {len(x)}")
    print("  biggest trade differences"); print(x.assign(d=x.R - x.RL).sort_values("d", key=abs, ascending=False).head(4)[["day", "sym", "side", "kind", "gross", "cost", "cL", "w", "R", "RL", "miss"]].round(2).to_string())
v = j[j.hold & (j.rv >= 5)]; ok = v[~v.miss]; S.append(stats(ok, "V1 only trades with both quotes")); z = v.copy(); mi = z.miss
for f in (0, .5):                                          # missing-quote trades: spread set to 0 / half the group value
    y = v.copy(); a = np.where(v.s10_miss, v.s10 * f, v.s10); b = np.where(v.s15_miss, v.s15 * f, v.s15); y["net"] = y.gross - cost(v, a, b); y["R"] = y.net / y.w; S.append(stats(y, f"V1 missing spreads x{f}"))
y = v.copy(); y["net"] = y.gross; y["R"] = y.gross / y.w; S.append(stats(y, "V1 no costs at all")); y = v.copy(); y["net"] = y.gross - cost(v, v.s10 * .5, v.s15 * .5); y["R"] = y.net / y.w; S.append(stats(y, "V1 half the measured spread"))
print("2018-10..: missing by year", v.groupby(v.day.str[:4]).miss.mean().round(3).to_dict()); print("missing trades avg gross bp", v[v.miss].gross.mean().round(1), "others", v[~v.miss].gross.mean().round(1))
S = pd.DataFrame(S); S.to_csv(RES + "sk1_stress.csv", index=False); print(S.round(4).to_string())
