import json, sys
sys.path.insert(0, ".")
from sim import *
lab = label_pre()
fit = set(SP["fit"])
rows = []
for c in CONFIGS:
    S, K, b = run(c, end="2026-12-01")
    e = evaluate(S, K, fit, lab, end="2026-12-01")
    e["benched_seat_sessions_all_setups"] = b
    e["random"] = random_control(S, K, fit, lab, "2026-12-01", amin=c.get("amin", 5), draws=100) if c["kind"] not in ("P0", "P1") else None
    e["name"] = c["name"]
    rows.append(e); print(json.dumps(e), flush=True)
json.dump(rows, open("tune_results.json", "w"), indent=1)
