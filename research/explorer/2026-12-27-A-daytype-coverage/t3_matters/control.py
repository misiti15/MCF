"""Independent recount of the statistic (plain pandas), then one positive control [added, config 15] with a hindsight label (sign of SPY after 09:50):
can this test see a driver that is surely there? Never usable for trading: unknown until the close. Educational only - not financial advice."""
import json
from panel import *
R = json.load(open(f"{HERE}/results.json")); T, _ = trades(); day = daily(T); ses, Y, _, _ = panel(day)
q = day[day.groupby(["setup", "side"]).r.transform("count") >= 5].copy(); q["y"] = q.r - q.groupby(["setup", "side"]).r.transform("mean")
z = q[q.date.isin(ses)].groupby(["side", "date"]).y.mean().reset_index(); z["y"] -= z.groupby("side").y.transform("mean"); z["tag"] = z.date.map(tags())
s = z.groupby(["side", "tag"]).y.agg(["mean", "size"]); S1 = float((s["mean"] ** 2 * s["size"]).sum() / (z.y ** 2).sum())
rng = np.random.default_rng(SEED); a = pd.read_csv(f"{HERE}/../build/spy_tags.csv").set_index("date").after_0950_pct[ses].to_numpy()
Po, Ps, Pc = nulls((a > 0).astype(int), 10000, rng); o = S(Po, Y)[0, 0]; h, r = S(Ps, Y)[0], S(Pc, Y)[0]
R["recount_S"] = S1; assert abs(S1 - R["tests"]["1 nine tags (decides B3)"]["S"]) < 1e-5
R["positive_control_hindsight"] = dict(adjusted_share=float((o - h.mean()) / (1 - h.mean())), p_larger=float(max((1 + (h >= o).sum()) / 10001, (1 + (r >= o).sum()) / len(ses))))
R["configs_here"]["further_added_15_positive_control"] = 1
json.dump(R, open(f"{HERE}/results.json", "w"), indent=1); print(S1, R["positive_control_hindsight"])
