"""GY-REVIEW 1219 pre-registration from screen.json (before any CHECK / 2-year / T3 / T2 scoring). Educational only - not financial advice."""
import json, sys
WBT, OUT = sys.argv[1], sys.argv[2]
S = json.load(open(f"{WBT}/screen.json")); split = json.load(open(f"{WBT}/split.json"))
NAMES = {"NS5-sma50-flush-oversold-long": "Big Loser Flush Buy",
         "CWT13-vwapstretch-z075-short": "Stretched Above VWAP Fade (far)",
         "NM-RWR1-exh150-gapdn-spyup-pm-short": "Afternoon Exhaustion Short, Gap-Down, SPY Up (near-miss)",
         "GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short": "Generated: Late-AM Gap-Up Failed-Break Short",
         "GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long": "Generated: PM New-Low Buy (strong mkt)",
         "GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short": "Generated: Open Oversold Below-VWAP Short"}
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
        PR[p] = dict(role=v["role"], fit_last=v["fit_last"], proven=False, parent_fit=None, n_configs=1, copies=[], name=p)
json.dump(PR, open(OUT, "w"), indent=1, default=str)
print("configs", sum(v["n_configs"] for v in PR.values()), "copies", sum(len(v["copies"]) for v in PR.values()))
