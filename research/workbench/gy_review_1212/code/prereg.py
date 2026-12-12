"""GY-REVIEW 1212 pre-registration from screen.json (before any CHECK / 2-year / T3 / T2 scoring). Educational only."""
import json, sys
G, OUT = sys.argv[1], sys.argv[2]
S = json.load(open(f"{G}/wbt/screen.json")); split = json.load(open(f"{G}/wbt/split.json"))
NAMES = {"GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long": "Generated: PM Sharp-Drop Buy (in uptrend)",
         "NM-ETF-late-dip-di-long-WB4": "Late-Day ETF Dip Buy — WB4",
         "GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long": "Generated: PM Gap-Up New-Low Buy (SPY up)"}
PR = {}
for p, s in S.items():
    menu = {r["pid"]: r for r in s["menu"]}
    copies = []
    for i, pid in enumerate(s["picks"][:2], 1):
        r = menu[pid]; sp = {"parent": p}; sp.update(r["delta"])
        copies.append(dict(id=f"{p}-WB{i}", pid=pid, text=r["txt"], spec=sp, fit=r["stats"], parts=[pid],
                           display_name=f"{NAMES[p]} — WB{i}: {r['txt']}"))
    PR[p] = dict(role=split[p]["role"], fit_last=s["fit_last"], proven=s["proven"], parent_fit=s["parent_fit"], n_configs=s["n_configs"],
                 copies=copies, name=NAMES[p])
for p, v in split.items():   # archive candidates under C3-WB (losing parent, 100+ live trades): parent 2-year only, no copies
    if v["role"] == "archive-parent-only":
        PR[p] = dict(role=v["role"], fit_last=v["fit_last"], proven=False, parent_fit=None, n_configs=1, copies=[], name=p)
json.dump(PR, open(OUT, "w"), indent=1, default=str)
print("configs", sum(v["n_configs"] for v in PR.values()), "copies", sum(len(v["copies"]) for v in PR.values()))
