"""Part 1b: per-setup cutoff remedy, picked on fit 10-06..11-20, scored once on check 11-21..12-16 (Live, LR8)."""
import sys, numpy as np, pandas as pd
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code")
from mcf.analytics.robust import day_t
t = pd.read_pickle(f"{W}/lots_p1.pkl")
FIT, CHK = t.date <= "2026-11-20", t.date >= "2026-11-21"
def st(y):
    d = y.groupby("date").r.agg(["size", "sum", "mean"])
    if not len(d): return None
    bd = d["sum"].idxmax(); n = len(y)
    exb = (y.r.sum() - d.loc[bd, "sum"]) / (n - d.loc[bd, "size"]) if n > d.loc[bd, "size"] else np.nan
    return dict(n=n, days=len(d), avg=y.r.mean(), exb=exb, t=day_t(d["mean"]) if len(d) > 2 else 0.0)
configs = {"C1 day t<=-1.5": -1.5, "C2 day t<=-1.0": -1.0}
out, per = [], []
for name, thr in configs.items():
    chosen = []
    for (s, b), y in t[FIT].groupby(["strategy", "b3"]):
        z = st(y)
        if z and z["days"] >= 10 and z["n"] >= 20 and z["t"] <= thr and z["exb"] < 0:
            chosen.append((s, b))
    imp = wor = 0; dsum = 0.0; deltas = []
    for s, b in chosen:
        c = t[CHK & (t.strategy == s)]
        if not len(c):
            per.append(dict(config=name, setup=s, bucket=b, check_trades=0, check_r_removed=0.0, delta_r=0.0)); continue
        rem = c[c.b3 == b].r.sum(); delta = -rem
        per.append(dict(config=name, setup=s, bucket=b, check_trades=len(c), check_bucket_trades=int((c.b3 == b).sum()),
                        check_r_before=round(c.r.sum(), 2), check_r_after=round(c.r.sum() - rem, 2), delta_r=round(delta, 2)))
        deltas.append(delta)
    d = np.array(deltas)
    out.append(dict(config=name, setups_cut=len(chosen), with_check_trades=int(sum(1 for p in per if p["config"] == name and p["check_trades"] > 0)),
                    improve=int((d > 0).sum()), worsen=int((d < 0).sum()), net_delta_r=round(d.sum(), 1),
                    sum_gains=round(d[d > 0].sum(), 1), sum_losses=round(d[d < 0].sum(), 1)))
pd.DataFrame(out).to_csv(f"{W}/p1_cutoff_oos.csv", index=False); pd.DataFrame(per).to_csv(f"{W}/p1_cutoff_oos_setups.csv", index=False)
print(pd.DataFrame(out).to_string()); print(pd.DataFrame(per).sort_values("delta_r").to_string())
