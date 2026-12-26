"""GY-REVIEW 1226 pre-registration (copy of 1219; display names read from config/setup_names.yaml) from screen.json (before any CHECK / 2-year / T3 / T2 scoring). Educational only - not financial advice."""
import json, sys
WBT, OUT = sys.argv[1], sys.argv[2]
S = json.load(open(f"{WBT}/screen.json")); split = json.load(open(f"{WBT}/split.json"))
import yaml
_N = yaml.safe_load(open(sys.argv[3]))  # config/setup_names.yaml (trunk 2026-12-26)
NAMES = {p: _N[p]["name"] for p in S}
PR = {}
for p, s in S.items():
    menu = {r["pid"]: r for r in s["menu"]}
    copies = []
    for i, pid in enumerate(s["picks"][:2], 1):
        r = menu[pid]; sp = {"parent": p}; sp.update(r["delta"])
        copies.append(dict(id=f"{p}-WB{i}", pid=pid, text=r["txt"], spec=sp, fit=r["stats"], parts=[pid],
                           display_name=f"{NAMES[p]} — WB{i}: {r['txt']}"))
    PR[p] = dict(role=split[p]["role"], fit_last=s["fit_last"], proven=s["proven"], parent_fit=s["parent_fit"], n_configs=s["n_configs"],
                 skipped_parts=s.get("skipped_parts") or [], copies=copies, name=NAMES[p])
for p, v in split.items():   # C3-WB (losing parent, 100+ live trades): parent 2-year only, no copies
    if v["role"].endswith("parent-only"):
        PR[p] = dict(role=v["role"], fit_last=v["fit_last"], proven=False, parent_fit=None, n_configs=1, copies=[], name=_N[p]["name"])
json.dump(PR, open(OUT, "w"), indent=1, default=str)
print("configs", sum(v["n_configs"] for v in PR.values()), "copies", sum(len(v["copies"]) for v in PR.values()))
