"""Step 5: frozen corrections on earlier windows already on disk. Educational only - not financial advice."""
import json, glob, re
import numpy as np, pandas as pd
import common as C
SM = C.SM
R = "/home/user/MCF/research"
def stats(j, a, b):
    o = {"setups": int(len(j))}
    if len(j) >= 3:
        o.update(pearson=float(np.corrcoef(j[a], j[b])[0, 1]), spearman=float(j[a].rank().corr(j[b].rank())),
                 sign_agree=float((np.sign(j[a]) == np.sign(j[b])).mean()), level_bias=float((j[a] - j[b]).mean()),
                 share_optimistic=float((j[a] > j[b]).mean()))
    return o
out = {"note": "Educational only - not financial advice. Older engines / cost bases; frozen -0.036 not refit."}
# (a) replay_cal heldout per-setup table
rows = []
for line in open(R + "/replay_cal/heldout/SCORECARD.md"):
    m = re.match(r"\| (primary|testing|testing2) \| (\S+) \| (\d+) \| (\d+) \| [\d.]+% \| [\d.]+% \| (-?[\d.]+) \| (-?[\d.]+) \|", line)
    if m: rows.append(dict(account=m[1], setup=m[2], live_n=int(m[3]), rep_n=int(m[4]), live=float(m[5]), rep=float(m[6])))
a = pd.DataFrame(rows); a["rep_A"] = a.rep - 0.036
a = a[(a.live_n >= 10) & (a.rep_n >= 10)]
out["a_replaycal_1102_1116"] = {"raw": stats(a, "rep", "live"), "frozen_-0.036": stats(a, "rep_A", "live"),
                                "rows": len(a), "window": "2026-11-02..11-16 (11 sessions), primary/testing/testing2, livecal params_v2, LR8"}
a.to_csv(C.V + "/crosstime_a.csv", index=False)
# (b) preval_1107 asis replays vs live Primary
T = []
for f in sorted(glob.glob(R + "/preval_1107/replays/asis_*.json")):
    d = json.load(open(f))
    for t in d["trades"]:
        T.append(dict(setup=t["strategy"], date=d["date"], r=t["r"]))
T = pd.DataFrame(T)
L = C.live_all(); L = L[(L.account == "primary") & L.date.isin(set(T.date)) & L.setup.isin(set(T.setup))]
g = T.groupby("setup").r.agg(["count", "mean"]).join(L.groupby("setup").r.agg(["count", "mean"]), lsuffix="_rep", rsuffix="_live", how="inner")
g = g[(g.count_rep >= 10) & (g.count_live >= 10)]; g["mean_rep_A"] = g.mean_rep - 0.036
out["b_preval_asis_1023_1106"] = {"raw": stats(g, "mean_rep", "mean_live"), "frozen_-0.036": stats(g, "mean_rep_A", "mean_live"),
                                  "rows": len(g), "window": "2026-10-23..11-06 (11 sessions), Primary book frozen 11-06 vs live Primary (book changed inside window); replay R = that engine's cost basis, live = LR8"}
g.round(4).to_csv(C.V + "/crosstime_b.csv")
json.dump(out, open(C.V + "/crosstime.json", "w"), indent=1)
print(json.dumps(out, indent=1))
