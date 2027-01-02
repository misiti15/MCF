"""GW17 Part B step 1: enabled type:lab setups in every non-Graveyard account (load_config per MCF_ACCOUNT, asof 2027-01-04).
Writes OUT/setups.json. Run from the code worktree. Educational only - not financial advice."""
import json, os, sys
sys.path.insert(0, ".")
OUT = sys.argv[1]
ACCTS = ["primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf"]
from mcf import config as C
out = {}
for a in ACCTS:
    os.environ["MCF_ACCOUNT"] = a
    cfg = C.load_config(asof="2027-01-04")
    for k, v in (cfg.get("strategies") or {}).items():
        if isinstance(v, dict) and v.get("enabled") and v.get("type") == "lab" and not v.get("archived"):
            d = {kk: v.get(kk) for kk in ("module", "min_adv", "window", "context", "geom", "r_atr_frac", "prefilter", "symbols", "refire", "max_stop_cost_r")}
            d["acct"] = a
            out.setdefault(k, d)
json.dump(out, open(f"{OUT}/setups.json", "w"), indent=1, default=str)
print(len(out))
import collections; print(collections.Counter(str(v.get("context")) for v in out.values()).most_common(8))
print(collections.Counter(str(v.get("geom")) for v in out.values()), collections.Counter(str(v.get("r_atr_frac")) for v in out.values()),
      sum(bool(v.get("prefilter")) for v in out.values()), sum(bool(v.get("symbols")) for v in out.values()))
