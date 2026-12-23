# POST-HOC sensitivity (added after M1 scoring, labelled as such): why is the held-out decision-poll slope 4x design?
import pandas as pd, numpy as np, json, importlib.util, sys, warnings; warnings.filterwarnings("ignore")
sys.argv = ["x"]
O = "out/"
ad = pd.read_csv(O + "acct_day.csv")
src = open("m1_fit.py").read().split("R = {}")[0]
exec(src)          # defines _fit, twfe, boot on the same ad
ad = pd.read_csv(O + "acct_day.csv")
DES, HO = ad.day < "2026-12-08", (ad.day >= "2026-12-08") & (ad.day <= "2026-12-21")
R = {}
for nm, m in (("holdout_no_lane", HO & (ad.n_only == 0)), ("design_no_lane", DES & (ad.n_only == 0)),
              ("all_no_lane", (DES | HO) & (ad.n_only == 0))):
    d = ad[(ad.dec == 1) & m].reset_index(drop=True)
    co, _ = twfe(d, ["N"]); ci = boot(d, ["N"], B=1000)
    R[nm] = {"n": len(d), "N": round(co["N"], 3), "ci": ci["N"]}
# within-account spread of N in each period
for nm, m in (("design", DES), ("holdout", HO)):
    d = ad[(ad.dec == 1) & m]
    R[f"withinacct_sd_N_{nm}"] = round(float(d.groupby("account").N.std().mean()), 2)
    R[f"withinacct_range_N_{nm}"] = d.groupby("account").N.agg(lambda x: int(x.max() - x.min())).to_dict()
print(json.dumps(R, indent=1))
json.dump(R, open(O + "m1_sens.json", "w"), indent=1)
