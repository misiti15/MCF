"""Task lists from an input root's frozen setups. usage: make_tasks.py ROOT OUT.json parents|all DAY...
parents = fastval's 96 runnable parents (CAL16 + hold-out); all = every enabled non-Graveyard setup. Educational only."""
import glob, json, sys
from pathlib import Path
import pandas as pd
FV = Path("/tmp/claude-0/-home-user-MCF/eb9fdbf1-da90-55f4-a89d-075c91a83b7d/scratchpad/rb/research/fastval_1222/r4/knownanswer/out")
R, out, pop, days = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]
par = {**{x: "CAL" for x in pd.read_csv(FV / "per_setup_KA_CAL_parents.csv").setup}, **{x: "HOLD" for x in pd.read_csv(FV / "per_setup_KA_HOLD_parents.csv").setup}}
T = []
for d in days:
    for f in sorted((R / d / "setups").glob("*.json")):
        if f.stem == "graveyard":
            continue
        for n, v in json.loads(f.read_text())["strategies"].items():
            if (v or {}).get("enabled") and (pop == "all" or n in par):
                T.append([n, f.stem, d])
json.dump(T, open(out, "w")); json.dump(par, open(Path(__file__).resolve().parents[1] / "data/parents.json", "w"), indent=0)
D = pd.DataFrame(T, columns=["setup", "acc", "day"]); print(len(T), D.groupby("day").size().to_dict(), "dup setup-days", int(D.duplicated(["setup", "day"]).sum()))
