"""GY-REVIEW 1205 pre-registration from screen.json (before any CHECK / 2-year / T3 / T2 scoring). Educational only."""
import json, sys
G = sys.argv[1]
S = json.load(open(f"{G}/wbt/screen.json")); split = json.load(open(f"{G}/wbt/split.json"))
NAMES = {"GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long": "Generated: Opening VWAP Cross-Up Buy",
         "MF1-945-flowsell-vwapup": "Early Sellers Above VWAP (09:50-10:30)",
         "GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long": "Generated: Morning RSI-Slope Buy",
         "CWT14-failbrk-pdl-p05-R2A-short": "Failed Prior-Day-Low Break Short (SPY-range regime)",
         "CWT14-failbrk-orl-p05-long": "Failed Opening-Range-Low Break Long (0.05 ATR)",
         "heat_fade_short-FD": "Morning Bounce Fade (all day)"}
PR = {}
for p, s in S.items():
    role = split[p]["role"]
    menu = {r["pid"]: r for r in s["menu"]}
    copies = []
    for i, pid in enumerate(s["picks"][:2], 1):
        r = menu[pid]; sp = {"parent": p}; sp.update(r["delta"])
        copies.append(dict(id=f"{p}-WB{i}", pid=pid, text=r["txt"], spec=sp, fit=r["stats"], parts=[pid],
                           display_name=f"{NAMES[p]} — WB{i}: {r['txt']}"))
    c = s.get("combo")
    if role == "promise" and c and not c.get("rejected"):
        n = len(copies) + 1
        txt = " + ".join(menu[q]["txt"] for q in c["pids"])
        copies.append(dict(id=f"{p}-WB{n}", pid="+".join(c["pids"]), text=txt, spec=c["spec"], fit=c["stats"], parts=c["pids"],
                           display_name=f"{NAMES[p]} — WB{n}: {txt}"))
    PR[p] = dict(role=role, fit_last=s["fit_last"], proven=s["proven"], parent_fit=s["parent_fit"], n_configs=s["n_configs"],
                 combo_screened=bool(c), combo_kept=bool(c and not c.get("rejected") and role == "promise"), copies=copies, name=NAMES[p])
json.dump(PR, open(f"{G}/wbt/prereg.json", "w"), indent=1, default=str)
tot = sum(v["n_configs"] for v in PR.values()); nc = sum(len(v["copies"]) for v in PR.values())
print("configs", tot, "copies", nc)
for p, v in PR.items():
    pf = v["parent_fit"]
    print(p[:45], v["role"], pf["n"], pf["avg"], pf["wo"], [(c["id"][-3:], c["text"], c["fit"]["n"], c["fit"]["avg"], c["fit"]["wo"]) for c in v["copies"]])
