"""Part 1.1 (Live): each lot of the setup vs every OTHER setup's short lots on the same date entered within +-15 min
(all accounts, LR8 r). Usage (cwd = repo worktree with data branches fetched): python live_decomp.py OUT.json
Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from robust_stats import rstats
from mcf.report import c20 as C20

P = "GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short"


def main(out):
    t = C20.read_journals("origin")["trades"].copy()
    t["et"] = pd.to_datetime(t.entry_time, utc=True)
    t["date"] = t.date.astype(str)
    me = t[t.strategy == P].copy()
    oth = t[(t.strategy != P) & (t.side < 0)]
    base, nb = [], []
    for i, r in me.iterrows():
        o = oth[(oth.date == r.date) & ((oth.et - r.et).abs() <= pd.Timedelta(minutes=15))]
        base.append(o.r.mean() if len(o) else np.nan); nb.append(len(o))
    me["base"] = base; me["n_base"] = nb; me["excess"] = me.r - me.base
    m = me[me.base.notna()]
    per_day = me.groupby("date").agg(n=("r", "size"), R=("r", "sum"), avg=("r", "mean"), base_avg=("base", "mean"),
                                     excess_avg=("excess", "mean"), base_lots=("n_base", "sum")).round(3)
    res = {"engine": "Live (journals, LR8 r)", "setup": P,
           "record": rstats(me), "record_wo_1120": rstats(me[me.date != "2026-11-20"]),
           "matched_lots": int(len(m)), "setup_R_on_matched": round(float(m.r.sum()), 2),
           "baseline_implied_R": round(float(m.base.sum()), 2), "excess_R": round(float(m.excess.sum()), 2),
           "excess": rstats(m, "excess"), "excess_wo_1120": rstats(m[m.date != "2026-11-20"], "excess"),
           "baseline_share_of_R": round(float(m.base.sum() / m.r.sum()), 3) if m.r.sum() else None,
           "per_day": per_day.reset_index().to_dict("records")}
    # same names: other setups' short lots on the same symbol-day
    sn = t[(t.strategy != P) & (t.side < 0)].merge(me[["date", "symbol"]].drop_duplicates(), on=["date", "symbol"])
    res["same_name_other_short_lots"] = rstats(sn)
    json.dump(res, open(out, "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in res.items() if k != "per_day"}, indent=1, default=str)); print(per_day.to_string())


if __name__ == "__main__":
    main(sys.argv[1])
