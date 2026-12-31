"""KQ-07 analyst C: world check (same format as PREREG's shared engine check), example-setup table and summary json.
Educational only - not financial advice.  Source: Live (paper run 1), LR8 after costs, DEV sessions idx 0..39 only.
The setup table shows how the tool behaves; it is NOT a verdict on any setup (rule 26)."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import c_core as cc
from forward_test import day_t

P = cc.load_panel()
assert P.session_idx.max() <= cc.DEV_END
dev = cc.dev_series(P)
pools = cc.pools(P, dev)
D = cc.draws(0, 5)
rows = []
for s in dev[:5]:
    x, _ = cc.stream(D, pools[s], "X1", e0=0.0, centre=0.0)      # before centring
    for w in range(5):
        rows.append(dict(series=s, world=w, **{f"t{k+1}": x[w, k] for k in range(5)}, sum_t1_60=x[w].sum()))
pd.DataFrame(rows).to_csv(cc.RES / "c_world_check.csv", index=False, float_format="%.12g")

a = pd.read_csv(cc.RES / "alarms_C.csv")
r = a[(a.alpha == 0.10) & (a.series_type == "X1") & (a.pool == "arena") & (a.repeat == 0) & a.config.isin(["B-ROLL10", "B-ROLLZ10"])]
out = []
for s in sorted(r.setup.unique())[:10]:
    g = P[P.series == s].sort_values("session_idx")
    tot, n = g.sum_r.sum(), g.n_lots.sum()
    o = g.sort_values(["sum_r", "date"], ascending=[False, True])
    b1, b2 = o.iloc[0], o.iloc[:2]
    al = r[r.setup == s]
    out.append(dict(setup=s, pool="arena (DEV, before ARENA)", n_lots=int(n), sessions=len(g), avg_r=tot / n,
                    avg_r_wo_best_day=(tot - b1.sum_r) / (n - b1.n_lots), best_day=b1.date,
                    best_day_share=b1.sum_r / tot if tot > 0 else np.nan, day_t=day_t(g.mean_r),
                    avg_r_wo_top2=(tot - b2.sum_r.sum()) / (n - b2.n_lots.sum()), cfg_changes=int(g.cfg_change.sum()),
                    alarms="; ".join(f"{c} {d}" for c, d in zip(al.config, al.fire_session))))
pd.DataFrame(out).to_csv(cc.RES / "c_setup_examples.csv", index=False, float_format="%.4g")
print(pd.DataFrame(out).round(3).to_string())
