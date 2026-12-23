import json, sys
sys.path.insert(0, ".")
from sim import *
ev = V["verdict"].to_dict()
test = set(SP["test"]); allset = set(V.index)
rows = []
for c in CONFIGS:
    S, K, b = run(c, end="2026-12-21")
    a = evaluate(S, K, test, ev, end="2026-12-21")
    a["random"] = random_control(S, K, test, ev, "2026-12-21", amin=c.get("amin", 5), draws=200) if c["kind"] not in ("P0", "P1") else None
    o = evaluate(S, K, allset, ev, end="2026-12-21", start="2026-12-02")
    o["random"] = random_control(S, K, allset, ev, "2026-12-21", start="2026-12-02", amin=c.get("amin", 5), draws=200) if c["kind"] not in ("P0", "P1") else None
    ka = [k for k in K if k[1] >= "2026-12-02"]
    rows.append(dict(name=c["name"], picked=c["name"] == "SH-k8-post", benched_all=b, by_setup_test=a, oot_from_1202=o,
                     kills_by_source={x: sum(1 for k in K if k[3] == x) for x in set(k[3] for k in K)}))
    print(json.dumps(rows[-1]), flush=True)
json.dump(rows, open("score_results.json", "w"), indent=1)
