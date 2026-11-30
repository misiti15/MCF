"""PILEUP-1130: effect of a uniform per-setup daily lot cap (first K lots by entry time) on each setup's record, live
(non-Graveyard, 10-23..11-27) and bench T2 (raw solo signals). Per setup: avg R per lot capped vs uncapped, and total R.
Proposal analysis only. Usage: python research/pileup_1130/capfx.py LIVE_ET.parquet TRADES_T2.parquet ETB.parquet OUTDIR
Educational only - not financial advice."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "research/pileup_1130"); sys.path.insert(0, "research/ultimate_1119/top10")
import wf  # noqa: E402
import bench10 as B  # noqa: E402

t = pd.read_parquet(sys.argv[1]); out = sys.argv[4]
t = t[(t.account != "graveyard") & (t.date >= "2026-10-23") & (t.date <= "2026-11-27")]
live = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r})
b = B.add_r(pd.read_parquet(sys.argv[2])); etb = pd.read_parquet(sys.argv[3]).rate
b = b[(b.date >= "2023-01-03") & (b.date <= "2024-09-13")]; B.no_locked(b.date.unique())
b = b[(b.entry >= 5.0) & ((b.side > 0) | b.symbol.map(etb).fillna(0).ge(0.9))]
bench = pd.DataFrame({"setup": b.setup, "date": b.date.astype(str), "ord": b.em, "r": b.r})
rows = []
for tag, x in (("live", live), ("bench_T2", bench)):
    x = x.sort_values(["setup", "date", "ord"], kind="mergesort")
    base = x.groupby("setup").r.agg(["size", "sum", "mean"])
    base = base[base["size"] >= 20]
    for k in (5, 10, 20, 30):
        y = wf.capk(x, k).groupby("setup").r.agg(["size", "sum", "mean"]).reindex(base.index)
        d = y["mean"] - base["mean"]
        touched = y["size"] < base["size"]
        rows.append(dict(data=tag, cap=k, setups=len(base), touched=int(touched.sum()),
                         better=int((d[touched] > 0.005).sum()), worse=int((d[touched] < -0.005).sum()),
                         median_change_touched=round(float(d[touched].median()), 3) if touched.any() else 0.0,
                         worst_change=round(float(d.min()), 3), best_change=round(float(d.max()), 3),
                         lots_kept=round(float(y["size"].sum() / base["size"].sum()), 3),
                         R_before=round(float(base["sum"].sum()), 1), R_after=round(float(y["sum"].sum()), 1),
                         rpl_before=round(float(base["sum"].sum() / base["size"].sum()), 3),
                         rpl_after=round(float(y["sum"].sum() / y["size"].sum()), 3)))
C = pd.DataFrame(rows)
open(f"{out}/cap_effect.csv", "w").write("# " + wf.NOTE + " uniform per-setup daily cap effect (capfx.py), setups >= 20 lots.\n" + C.to_csv(index=False))
pd.set_option("display.width", 220)
print(C.to_string(index=False))
