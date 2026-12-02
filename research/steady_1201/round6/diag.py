"""ROUND 6 FIT diagnostic: per feature x hold, pooled Spearman IC and daily-IC t-stat against the forward mid return
(execution quote to execution quote), and the gross edge of the top/bottom 1 % and 10 % tails (sign-aligned, bps)
next to the spread paid and the non-spread cost. FIT only. Every (feature, hold) cell is counted as a config.
Usage: python diag.py PANEL.parquet OUT.csv. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import r6lib as L

FEATS = ["ofi1", "ofi5", "ofi15", "tsi1", "tsi5", "tsi15", "qimb", "qimb5", "micro", "sprst", "vburst", "spy_ofi5",
         "qqq_ofi5", "ret5", "ret15"]

if __name__ == "__main__":
    df = pd.read_parquet(sys.argv[1]); df = df[df.ctx == 0]
    assert not df.date.between("2024-11-01", "2025-02-28").any()
    out = []
    for h in (1, 2) + L.HOLDS:
        d = df[np.isfinite(df[f"g{h}"])]
        w = L.width(d.sig1.to_numpy(), h); c = L.nonspread(d.px.to_numpy(), w, 1)
        spr = d.hs0 + d[f"hs{h}"]
        for f in FEATS:
            x = d[f].astype(float); ok = np.isfinite(x)
            rk = x[ok].rank(); gy = d.loc[ok, f"g{h}"].rank()
            ic = float(np.corrcoef(rk, gy)[0, 1])
            dic = d[ok].assign(_x=x[ok]).groupby("date").apply(lambda z: z._x.corr(z[f"g{h}"], method="spearman"), include_groups=False)
            row = {"h": h, "feat": f, "ic": ic, "dic_mean": float(dic.mean()), "dic_t": float(dic.mean() / dic.std() * np.sqrt(len(dic))),
                   "spread_bps": float(spr.mean()), "nonspread_bps": float(np.mean(c))}
            for q in (0.01, 0.10):
                hi, lo = x[ok].quantile(1 - q), x[ok].quantile(q)
                g = d.loc[ok, f"g{h}"]
                top, bot = g[x[ok] >= hi], g[x[ok] <= lo]
                row[f"top{int(q*100)}"] = float(top.mean()); row[f"bot{int(q*100)}"] = float(bot.mean())
                row[f"ls{int(q*100)}"] = float((top.mean() - bot.mean()) / 2)
                row[f"spr_tail{int(q*100)}"] = float(pd.concat([spr[ok][x[ok] >= hi], spr[ok][x[ok] <= lo]]).mean())
            out.append(row)
    o = pd.DataFrame(out); o.to_csv(sys.argv[2], index=False)
    pd.set_option("display.width", 250)
    print(o.round(3).to_string(index=False))
