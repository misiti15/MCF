"""B15 plan critic: how much of `fill` is the price move inside the exit minute? PRE rows only. Re-splits each PRE lot with the exit read at the first close AFTER the fill (a real stopping time) instead of the last close before it.
Educational only - not financial advice."""
import os
from pathlib import Path
import numpy as np, pandas as pd
import lib15
from multiprocessing import Pool
S = Path(os.environ["B15"]); NY = "America/New_York"
def day(a):
    d, y = a; b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts", "close"]); b = b[b.symbol.isin(set(y.symbol) | {"SPY"})]; t = b.ts.dt.tz_convert(NY); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]
    C = b.pivot(index="m", columns="symbol", values="close").reindex(range(390)).ffill(); A = C.to_numpy(); j = C.columns.get_indexer(y.symbol); sp = C.columns.get_loc("SPY"); mx = np.clip((y["xs"] // 60).astype(int).to_numpy(), 1, 389); me = (y.es // 60).astype(int).to_numpy()
    k = me >= 1; own0 = A[np.maximum(me - 1, 0), j]; y = y.assign(own_x=np.where(k, y.w * (A[mx, j] - A[mx - 1, j]) / own0, np.nan), mkt_x=np.where(k, y.w * y.beta * (A[mx, sp] - A[mx - 1, sp]) / A[np.maximum(me - 1, 0), sp], np.nan)); return y
if __name__ == "__main__":
    x = lib15.load(); x = x[~x.arena]
    with Pool(2) as p: x = pd.concat(p.map(day, list(x.groupby("date"))))
    x = x[x.own_x.notna()]; x["pick_mkt_adj"] = x.own_x - x.mkt_x; x["fill1"] = x["fill"] - x.own_x; x["trading1"] = x.trading - x.own_x; x["pick1"] = x.pick + x.pick_mkt_adj; out = []
    for s in (1, -1):
        for nm, q in [("ALL", x[x.side == s]), ("ALL no 11-25", x[(x.side == s) & (x.date != "2026-11-25")])] + [(k, g) for k, g in x[x.side == s].groupby("exit_reason") if len(g) >= 100]:
            for c in ("own_x", "pick", "pick1", "fill", "fill1", "trading", "trading1"): out.append(dict(side=s, exit=nm, part=c, **lib15.stat(q[c], q.date)))
    o = pd.DataFrame(out); o.to_csv(lib15.RES / "a0_edge_pre.csv", index=False); print(o[["side", "exit", "part", "n", "days", "avg", "se", "wo_best", "best_share", "day_t"]].round(4).to_string())
