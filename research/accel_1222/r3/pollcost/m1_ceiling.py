# Seat ceiling per runner from the Live poll logs: account-day median / p90 decision-poll busy time D vs seated N
# (pooled across accounts, date-cluster bootstrap). Educational only.
import pandas as pd, numpy as np, json
k = pd.read_parquet("out/polls_D.parquet"); s = pd.read_csv("out/setups_per_day.csv")
k = k[(k.day <= "2026-12-21")].merge(s, on=["account", "day"])
d = k[k.dec == 1]
ad = d.groupby(["account", "day"]).agg(med=("D", "median"), p90=("D", lambda x: x.quantile(.9)), N=("n_setups", "first"),
                                       n_only=("n_only", "first"), polls=("D", "size"),
                                       skip297=("D", lambda x: (x > 297).mean()), gt200=("D", lambda x: (x > 200).mean())).reset_index()
ad = ad[ad.n_only == 0]          # testing2 lane days carry extra shadow scans: kept out of the live-seat line
R = {}
rng = np.random.default_rng(20261223)
days = ad.day.unique()
for y in ("med", "p90"):
    b = np.polyfit(ad.N, ad[y], 1)
    bs = []
    for _ in range(2000):
        idx = np.concatenate([np.where(ad.day == x)[0] for x in rng.choice(days, len(days))])
        bs.append(np.polyfit(ad.N.iloc[idx], ad[y].iloc[idx], 1))
    bs = np.array(bs)
    out = {"slope": round(b[0], 3), "intercept": round(b[1], 1),
           "slope_ci": [round(np.percentile(bs[:, 0], q), 3) for q in (2.5, 97.5)],
           "intercept_ci": [round(np.percentile(bs[:, 1], q), 1) for q in (2.5, 97.5)]}
    for lim in (200, 297):
        nm = (lim - bs[:, 1]) / bs[:, 0]
        out[f"N_at_{lim}"] = round((lim - b[1]) / b[0], 0)
        out[f"N_at_{lim}_ci"] = [round(np.percentile(nm, q), 0) for q in (2.5, 97.5)]
    R[y] = out
    print(y, out)
R["max_N_observed"] = int(ad.N.max())
R["acct_days"] = len(ad)
R["share_dec_polls_gt297_at_N_ge60"] = round(float((d[d.n_setups >= 60].D > 297).mean()), 4)
R["share_dec_polls_gt200_at_N_ge60"] = round(float((d[d.n_setups >= 60].D > 200).mean()), 4)
lane = k[(k.account == "testing2") & (k.n_only > 0) & (k.dec == 1)]
R["testing2_lane_days_dec_D_median"] = float(lane.D.median()) if len(lane) else None
print(R)
json.dump(R, open("out/m1_ceiling.json", "w"), indent=1)
