"""ROUND 8 FIT conditional diagnostics (FIT only): the base cells split by quoted spread in ticks, queue ahead vs
our size, |S| extremeness and side. Writes out/cond_fit.csv. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r8lib as L
import book8 as B

sim, days = B.load("FIT")
sim["ticks"] = np.round((sim.ap - sim.bp) / 0.01)
rows = []
for cfg in (dict(set="T5", K=5, C=2, H="close", X="P"), dict(set="T5", K=5, C=10, H=30, X="P"), dict(set="F5", K=2, C=5, H=15, X="P"),
            dict(set="T5", K=5, C=2, H=60, X="P")):
    s = sim[(sim.set == cfg["set"]) & sim.ok & (sim.kind == "sig")]
    s = s[np.isfinite(s[f"xb_{cfg['H']}"])]
    T = L.price_trades(s, cfg, "N")
    T["ticks"] = s.ticks.to_numpy(); T["absS"] = np.abs(s.S.to_numpy()); T["rank"] = s["rank"].to_numpy()
    T["qrat"] = np.where(T.side > 0, s.bs.to_numpy(), s.as_.to_numpy()) / s.q.to_numpy()
    for nm, key in (("ticks", pd.cut(T.ticks, [0, 1.5, 3.5, 10.5, 1e9], labels=["1", "2-3", "4-10", ">10"])),
                    ("qrat", pd.qcut(T.qrat, 4, labels=["q1", "q2", "q3", "q4"], duplicates="drop")),
                    ("rank", T["rank"]), ("side", T.side)):
        for k, g in T.groupby(key, observed=True):
            F = g[g.filled]
            rows.append({"cfg": B.cname(cfg), "by": nm, "bucket": str(k), "orders": len(g), "fill": g.filled.mean(),
                         "R": F.R.mean(), "R_adj": F.R_adj.mean(), "mid_filled": F.mid_move.mean(), "mid_all": g.mid_move.mean(),
                         "spread_capt": F.spread.mean(), "cost": F.cost.mean(), "spr_bps": g.spr_bps.mean()})
X = pd.DataFrame(rows); X.to_csv(L.HERE / "out/cond_fit.csv", index=False)
pd.set_option("display.width", 250); print(X.round(3).to_string())
