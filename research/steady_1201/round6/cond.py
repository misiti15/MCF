"""ROUND 6 FIT conditional gross-edge table: sign-aligned forward mid return (bps) when the NBBO size imbalance is
extreme (|qimb| >= 0.6 / 0.8 / 0.9), split by tick regime (spread at the execution quote = 1 cent vs wider) and hold.
Compares the gross edge with the spread actually paid on those rows. FIT only; each cell counted as a config.
Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
df = pd.read_parquet(sys.argv[1]); df = df[df.ctx == 0]; out = []
assert not df.date.between("2024-11-01", "2025-02-28").any()
df["tick1"] = (df.hs0 * df.px / 1e4 * 2) < 0.0151
for h in (1, 2, 5, 15, 30, 60):
    for tk in (True, False):
        for th in (0.6, 0.8, 0.9):
            d = df[(df.tick1 == tk) & (df.qimb.abs() >= th) & np.isfinite(df[f"g{h}"])]
            s = np.sign(d.qimb)
            g = s * d[f"g{h}"]; paid = np.where(s > 0, d[f"L{h}"], d[f"S{h}"])
            dd = pd.Series(g.to_numpy(), index=d.date).groupby(level=0).mean()
            out.append({"h": h, "tick1": tk, "thr": th, "n": len(d), "share": len(d) / max(1, ((df.tick1 == tk) & np.isfinite(df[f"g{h}"])).sum()),
                        "gross_bps": g.mean(), "gross_t_days": dd.mean() / dd.std() * np.sqrt(len(dd)), "spread_paid_bps": (g - paid).mean(),
                        "after_spread_bps": paid.mean()})
o = pd.DataFrame(out); o.to_csv(sys.argv[2], index=False); print(o.round(3).to_string(index=False))
