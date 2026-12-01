"""ARENA-1201 TOP30: C20 ranking (first 20 lots per setup-day, sum R / (capped lots + 20); boardq_1130 / pileup_1130),
live non-Graveyard lots to 2026-11-30, setups with >= 20 lots, restricted to setups enabled in a non-GY account."""
import os, sys, json
import pandas as pd
sys.path.insert(0, "."); sys.path.insert(0, "research/pileup_1130")
import wf
from mcf.config import load_config
t = pd.read_parquet(sys.argv[1]); t = t[(t.account != "graveyard") & (t.date <= "2026-11-30")]
lots = pd.DataFrame({"setup": t.strategy, "date": t.date, "ord": t.entry_time, "r": t.r}).sort_values(["setup", "date", "ord"])
y = wf.capk(lots, 20)
n = lots.groupby("setup").size(); nc = y.groupby("setup").size(); rc = y.groupby("setup").r.sum()
B = pd.DataFrame({"n": n, "n20": nc, "r20": rc, "C20": rc / (nc + 20), "total_r": lots.groupby("setup").r.sum()})
B = B[B.n >= 20]
home = {}
for a in ["primary","testing","testing2","explore1","livelab","testingd","testinge","testingf","gen","graveyard"]:
    os.environ["MCF_ACCOUNT"] = a
    st = load_config(asof="2026-12-02")["strategies"]
    for k, v in st.items():
        if isinstance(v, dict) and v.get("enabled"): home.setdefault(k, []).append(a)
B["home"] = [",".join(home.get(k, [])) for k in B.index]
B = B.sort_values("C20", ascending=False)
B["rank_all"] = range(1, len(B) + 1)
live = B[[bool(h) and "graveyard" not in h.split(",") for h in B.home]]
print(len(B), "setups >=20 lots;", len(live), "enabled outside GY")
top = live.head(30)
print(top.round(3).to_string())
json.dump({"asof": "2026-11-30", "rank": "C20", "setups": list(top.index),
           "rows": {k: {"rank": i + 1, "c20": round(float(top.loc[k, "C20"]), 4), "lots": int(top.loc[k, "n"]),
                        "home": top.loc[k, "home"]} for i, k in enumerate(top.index)}}, open(sys.argv[2], "w"), indent=1)
