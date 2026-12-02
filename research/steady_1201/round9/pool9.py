"""ROUND 9: in-play scores known at 09:45 and the day's pool (names that get full bars and grid quotes).
Scores (cross-sectional percentile ranks within the day's liquid names; names with < 10 traded bars in 09:30-09:45 or
a 09:45 price < $5 are not eligible):
  agap  |open / prior close - 1|            gapz  |gap| / ATR20%
  rv15  volume 09:30-09:45 / ADV20 shares   pm    premarket volume (04:00-09:30) / ADV20 shares
  rx    prior-day range / ATR20             comp  mean rank of agap, gapz, rv15, pm, rx
Pool = union of the top 20 of each score + 10 seeded random eligible names (baseline control, kind 'base').
  python pool9.py SPLIT [frozen] -> R9DATA/inplay_SPLIT.parquet (all eligible names with scores), R9DATA/pool_SPLIT.parquet.
Educational only - not financial advice."""
import sys
import numpy as np, pandas as pd
import r9lib as L
sp = sys.argv[1]
FROZEN = len(sys.argv) > 2 and sys.argv[2] == "frozen"   # CHECK / T2: only the scores the frozen configs use
F = pd.read_parquet(L.DATA / f"dfeat_{sp}.parquet").merge(pd.read_parquet(L.DATA / f"open_{sp}.parquet"), on=["date", "sym"])
F = F[(F.n15 >= 10) & (F.c15 >= 5) & F.o930.notna() & (F.adv_sh > 0)].copy()
F["gap"] = F.o930 / F.pc - 1
F["agap"] = F.gap.abs(); F["gapz"] = F.agap / F.atr_pct
F["rv15"] = F.v15 / F.adv_sh; F["pm"] = F.pmv / F.adv_sh; F["rx"] = F.rng1
SC = ["agap", "gapz", "rv15", "pm", "rx"]
for k in SC:
    F["k_" + k] = F.groupby("date")[k].rank(pct=True)
F["comp"] = F[["k_" + k for k in SC]].mean(axis=1); F["k_comp"] = F.groupby("date").comp.rank(pct=True)
F.to_parquet(L.DATA / f"inplay_{sp}.parquet")
rng = np.random.default_rng({"FIT": 91, "CHECK": 92, "T2": 93}[sp])
pool = []
for d, g in F.groupby("date"):
    sel = set()
    for k in (["agap", "comp"] if FROZEN else SC + ["comp"]):
        sel |= set(g.nlargest(20, "k_" + k).sym)
    base = set(rng.choice(g.sym.to_numpy(), 10, replace=False))
    pool += [(d, s, "inplay") for s in sorted(sel)] + [(d, s, "base") for s in sorted(base - sel)]
P = pd.DataFrame(pool, columns=["date", "sym", "kind"])
P.to_parquet(L.DATA / f"pool_{sp}.parquet")
print(sp, len(F), "eligible", P.groupby("date").size().describe().round(1).to_dict())
