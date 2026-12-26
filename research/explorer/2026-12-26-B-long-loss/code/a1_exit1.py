"""B15 S-check: the same split with the exit read at the first 1-minute close at or AFTER the exit fill (row xs//60 + 1) for own stock, SPY and the peers. Uses build.one unchanged with xs + 60 s; entry side identical. Labelled sensitivity, not a test. Source: Live. Writes results/a1_exit1_lots.csv (lot + parts).
Educational only - not financial advice."""
import sys
from multiprocessing import Pool
import pandas as pd
import build, lib15
def day(a):
    d, y = a; z = build.one((d, y.assign(xs=y["xs"] + 60))); z["market1"] = z.w * z.beta * z.ret_spy; z["group1"] = z.w * z.ret_sim - z.market1; z["pick1"] = z.w * (z.ret_own - z.ret_sim); z["fill1"] = z.gross - z.w * z.ret_own; z["trading1"] = z["fill1"] - z.cost
    return z[["lot", "market1", "group1", "pick1", "fill1", "trading1"]]
if __name__ == "__main__":
    x = lib15.load(); sys.stdout.flush()
    with Pool(3) as p: o = pd.concat(p.map(day, list(x.groupby("date")), chunksize=1))
    m = x.merge(o, on="lot"); print(len(x), len(o), "missing", int(o.isna().any(axis=1).sum()), "identity max", (m.market1 + m.group1 + m.pick1 + m.trading1 - m.r).abs().max()); o.round(6).to_csv(lib15.RES / "a1_exit1_lots.csv", index=False)
