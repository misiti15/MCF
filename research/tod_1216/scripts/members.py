import json, sys
import pandas as pd
CODE = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code"
WORK = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
sys.path.insert(0, CODE)
from mcf.report import c20 as C20
from mcf.report.primary_candidates import pit_members
t = pd.read_pickle(f"{WORK}/lots.pkl")
lots = C20.lots_frame(t)
lots = lots[lots["account"] != "graveyard"].reset_index(drop=True)
assign = json.load(open(f"{CODE}/docs/live/assignments.json"))
pc = json.load(open(f"{CODE}/docs/live/primary_candidates.json"))
log = pc.get("membership_log") or []
print([e["after"] for e in log])
pit, how = pit_members(lots, 10, assign, log, start="2026-12-02")
json.dump({"pit": pit, "how": how}, open(f"{WORK}/pit10.json", "w"), indent=1)
for d in sorted(pit):
    print(d, how[d], len(pit[d]))
allm = sorted({s for v in pit.values() for s in v})
print(len(allm)); print("\n".join(allm))
