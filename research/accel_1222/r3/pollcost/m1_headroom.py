# Seat headroom per runner (Live poll logs, ARENA period 12-02..12-21, lane days excluded) under the 200 s decision-poll
# deadline and the 297 s next-decision limit. Slope from the pre-registered TWFE fit on all days (1.104, CI 0.875-1.328),
# pessimistic = held-out-only slope 4.58. PROJECTION of reps arrivals at 0.110 per seat-week. Educational only.
import pandas as pd, numpy as np, json
k = pd.read_parquet("out/polls_D.parquet"); s = pd.read_csv("out/setups_per_day.csv")
k = k[(k.day >= "2026-12-02") & (k.day <= "2026-12-21")].merge(s, on=["account", "day"])
k = k[(k.n_only == 0) & (k.dec == 1)]
ad = k.groupby(["account", "day"]).agg(med=("D", "median"), p90=("D", lambda x: x.quantile(.9)), N=("n_setups", "first")).reset_index()
acc = ad.groupby("account").agg(N=("N", "median"), med=("med", "median"), p90=("p90", "median")).reset_index()
out = []
for b_name, b in (("pooled_1.104", 1.104), ("pooled_lo_0.875", 0.875), ("pooled_hi_1.328", 1.328), ("holdout_4.58", 4.58)):
    for lim in (200, 297):
        for basis in ("med", "p90"):
            h = ((lim - acc[basis]) / b).clip(lower=0)
            out.append({"slope": b_name, "limit_s": lim, "basis": basis, "headroom_seats_per_runner": h.round(0).tolist(),
                        "sum_headroom": int(h.sum()), "proj_reps_arrivals_per_week": round(float(h.sum() * 0.110), 1)})
R = {"accounts": acc.round(1).to_dict(orient="records"), "headroom": out,
     "note": "PROJECTION, Live poll logs; assumes added seats behave like the account's current mix and that setup supply exists"}
json.dump(R, open("out/m1_headroom.json", "w"), indent=1)
print(acc.round(1)); [print(o["slope"], o["limit_s"], o["basis"], o["sum_headroom"], o["proj_reps_arrivals_per_week"]) for o in out]
