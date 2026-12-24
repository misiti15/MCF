"""Skeptic 1: trade-by-trade comparison of the independent rebuild with trades.parquet / trades_v9.parquet. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
D = os.environ["EG_DATA"]; RES = os.path.dirname(os.path.abspath(__file__)) + "/../results/"; M = pd.read_parquet(D + "/sk1_trades.parquet"); a = pd.read_parquet(D + "/trades.parquet"); b = pd.read_parquet(D + "/trades_v9.parquet"); out = []
print(a.kind.value_counts().to_dict(), b.kind.value_counts().to_dict())
for nm, x, y in (("V1+V2", M[M.hold], a[a.hold & (a.rv15 >= 3)]), ("V9", M[~M.hold & (M.rv >= 5)], b[b.rv15 >= 5])):
    y = y[~y.kind.isin(["none", "at_stop"])]; j = x.merge(y, on=["day", "sym"], how="outer", suffixes=("", "_y"), indicator="wh"); print(nm, j.wh.value_counts().to_dict())
    print(j[j.wh != "both"][["day", "sym", "wh", "rv", "gap", "kind", "kind_y", "gap_y", "rv15", "block", "block_y"]].to_string()); j = j[j.wh == "both"].copy(); j["dR"] = j.R - j.R_y; j["dcost"] = j.cost - j.cost_y
    for k in ("side", "block"): print(k, "differs", (j[k] != j[k + "_y"]).sum())
    for k in ("entry", "exit", "gross", "w"): print(k, "max abs diff", (j[k] - j[k + "_y"]).abs().max())
    print("cost diff by missing-spread:"); print(j.groupby([j.miss, j.s10_miss | j.s15_miss, j.kind]).dcost.describe().round(4).to_string()); print("ssr differs", (j.ssr != (j.ssr_y & (j.side < 0))).sum())
    z = j[j.dcost.abs() > .05]; z.assign(set=nm)[["set", "day", "sym", "side", "kind", "s1000", "s10", "s1555", "s15", "cost", "cost_y", "R", "R_y", "dR"]].to_csv(D + f"/sk1_diff_{nm[:2]}.csv", index=False); print("rows cost diff >0.05bp", len(z), "of them missing spread", int((z.s10_miss | z.s15_miss).sum()))
    print("mean dR", j.dR.mean(), "max |dR|", j.dR.abs().max()); print(z[~(z.s10_miss | z.s15_miss)][["day", "sym", "side", "kind", "ssr", "ssr_y", "s1000", "s10", "s1555", "s15", "cost", "cost_y", "entry", "exit"]].head(12).to_string())
