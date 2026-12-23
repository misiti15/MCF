import sys, json
sys.path.insert(0, sys.argv[1] + "/lib"); sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import pandas as pd, numpy as np
from mcf.research import shadow_calib as SC, effective as E
import truth
sp = truth.split()["by_setup"]
df = pd.read_csv(sys.argv[1] + "/s1_calibration.csv")
def part(s):
    s2 = s.split(":",1)[-1]
    return "test" if s2 in set(sp["test"]) else ("fit" if s2 in set(sp["fit"]) else "none")
print({k: (len(v) if hasattr(v,'__len__') else v) for k,v in sp.items()})
df["part"] = df.setup.map(part)
cfg = E.load()
out = {}
def agg(d, name):
    a = SC._agg(d)
    a["optimistic"] = E.optimism(a["bias_r"], a["bias_t"], cfg)
    a["tier"], a["weight"] = E.tier(a["match"], a["extra_rate"], a["bias_r"], a["bias_t"], a["days"], a["live_entries"], cfg)
    # daily R corr on setup-days
    x = d[(d.live_entries > 0)]
    a["daily_corr"] = float(np.corrcoef(x.live_r, x.shadow_r)[0,1]) if len(x) > 2 else None
    a["live_r_sum"] = float(d.live_r.sum()); a["shadow_r_sum_comparable"] = float(d.shadow_r.sum())
    out[name] = a
    print(name, {k: (round(v,4) if isinstance(v,float) else v) for k,v in a.items()})
import inspect; print(inspect.signature(E.tier))
for nm, d in [("ALL", df), ("bysetup_fit", df[df.part=="fit"]), ("bysetup_TEST", df[df.part=="test"]),
              ("oot_fit_1117_1201", df[df.day <= "2026-12-01"]), ("oot_TEST_1202_1221", df[df.day >= "2026-12-02"]),
              ("oot_TEST_x_bysetup_TEST", df[(df.day >= "2026-12-02") & (df.part=="test")]),
              ("ex_graveyard_TEST_oot", df[(df.day >= "2026-12-02") & (df.account!="graveyard")])]:
    agg(d, nm)
for acc, d in df[df.day >= "2026-12-02"].groupby("account"): agg(d, "oot_acct_"+acc)
json.dump(out, open(sys.argv[1] + "/s1_summary.json","w"), indent=1, default=str)
