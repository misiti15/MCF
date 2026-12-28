"""owner_1228 pre-registration from screen.json (before any CHECK / 2-year scoring). Research ids only: nothing is
deployed by this study. Usage: python prereg.py WBT OUT.json setup_names.yaml. Educational only - not financial advice."""
import json, sys, yaml
WBT, OUT = sys.argv[1], sys.argv[2]
S = json.load(open(f"{WBT}/screen.json")); split = json.load(open(f"{WBT}/split.json"))
_N = yaml.safe_load(open(sys.argv[3]))
# research copy ids: ST7's WB1 already exists (live since 11-17) -> its new copies are WB2 / WB3
FIRST = {"ST7-rsi50dn-long-pm-t1s1-FD": 2}
PR = {}
for p, s in S.items():
    menu = {r["pid"]: r for r in s["menu"]}
    copies = []
    for i, pid in enumerate(s["picks"][:2], FIRST.get(p, 1)):
        r = menu[pid]; sp = {"parent": p}; sp.update(r["delta"])
        copies.append(dict(id=f"{p}-WB{i}", pid=pid, text=r["txt"], spec=sp, fit=r["stats"], parts=[pid],
                           display_name=f"{_N[p]['name']} — WB{i}: {r['txt']}"))
    PR[p] = dict(role=split[p]["role"], fit_last=s["fit_last"], proven=s["proven"], parent_fit=s["parent_fit"], n_configs=s["n_configs"],
                 skipped_parts=s.get("skipped_parts") or [], copies=copies, name=_N[p]["name"])
json.dump(PR, open(OUT, "w"), indent=1, default=str)
print("configs", sum(v["n_configs"] for v in PR.values()), "copies", sum(len(v["copies"]) for v in PR.values()))
for p, v in PR.items():
    for c in v["copies"]: print(c["id"], "|", c["text"], "|", c["spec"], c["fit"]["n"], c["fit"]["avg"], c["fit"]["wo"])
