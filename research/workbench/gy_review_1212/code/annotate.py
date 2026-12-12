"""GY-REVIEW 1212: add the whole live record (all accounts), the C3-WB copy check and the Workbench / step-3 status to the
classification CSV. Usage: python annotate.py LOTS CSV RESULTS.json T3.json T2.json. Educational only."""
import json, sys
import pandas as pd
t = pd.read_parquet(sys.argv[1]); c = pd.read_csv(sys.argv[2]); R = json.load(open(sys.argv[3]))
T3, T2 = json.load(open(sys.argv[4])), json.load(open(sys.argv[5]))
ON_WB = {  # already on the Workbench before this review (research/workbench/: GY 1204 / 1205 rounds, WB-TOP30-1204, 11-16 rounds)
    "GEN-261029-01": "WB-TOP30-1204 comeback (WB1 passed rule; placed)", "GEN-261022-08": "WB-TOP30-1204 comeback (0 of 3 pass)",
    "GEN-261022-01": "WB-TOP30-1204 comeback (0 of 3 pass)", "GEN-261027-03": "WB-TOP30-1204 comeback (WB1/WB2 passed rule)",
    "NS2-sma50break-overbought-short": "WB-TOP30-1204 comeback (0 of 3 pass)", "ST4-emadn-long-am-t1s05-FD": "WB-TOP30-1204 comeback (0 of 2 pass)",
    "RW6G1-ns2-up3-vwap2sd-short-FD": "Workbench 11-16 (WB3 copy in testing since 11-17)", "GEN-261019-01": "GY 1205 (0 of 2 pass)",
    "MF1-945-flowsell-vwapup": "GY 1205 (WB1 rule pass, fails T3/T2)", "GEN-261026-02": "Workbench 11-16 (WB1-WB3)",
    "GEN-261027-08": "Workbench 11-16 (WB1-WB2)", "GEN-261020-07": "GY 1205 step 3 (0 of 2 pass; parent 2-year +0.039)"}
FAMILY = {"RW7-gapdn-bounce-early-short-FD-WB3": "Workbench copy (RW7 family)", "RW1-gapdn-bounce-flowsell-short-FD-WB3": "Workbench copy (RW1 family)",
          "MF2-open-rsimidhi-flowsell-FD-WB3": "Workbench copy (MF2 family; parent retired RETIRE-R3, 217 live trades -48.1R)",
          "L3-gap-slope-fromopen-FD-RQa-1230": "Workbench / RQa copy (L3 family)", "L3-gap-slope-fromopen-FD-WB4": "Workbench copy (L3 family)",
          "NM-ETF-late-dip-di-long-WB4": "Workbench copy (NM-ETF family; parent 63 live trades -1.6R)"}
def key(s):
    for k in ON_WB:
        if s.startswith(k):
            return k
rows = []
for _, r in c.iterrows():
    s = r.setup; x = t[t.strategy == s]
    n, tot = len(x), round(float(x.r.sum()), 1) if len(x) else 0.0
    blocked = n >= 100 and tot < 0
    if s == "MF2-open-rsimidhi-flowsell-FD-WB3":
        blocked = True
    st = ""
    if r.cls == "Promise":
        if key(s):
            st = "already on the Workbench: " + ON_WB[key(s)]
        elif s in R:
            v = R[s]["copies"]
            st = "Workbench 1212: " + "; ".join(f"{k.rsplit('-', 1)[1]} {vv.split(' (')[0]}" for k, vv in v.items()) + " (rule); deploy bar T3/T2: 0 pass"
        elif s == "intraday_momentum":
            st = "new: teardown only (built-in strategy, not a lab module; no new simulator, ENG1-A)"
        elif blocked:
            st = "new: teardown only (C3-WB: losing parent with 100+ live trades, no copies)"
    elif r.cls == "Archive candidate":
        if s in R and R[s]["copies"]:
            st = "step 3: 2 copies, " + "; ".join(f"{k.rsplit('-', 1)[1]} {vv.split(' (')[0]}" for k, vv in R[s]["copies"].items())
        elif s in R:
            st = "step 3: diagnosis + parent 2-year only (C3-WB: no copies)"
        else:
            st = "step 3: " + ON_WB.get(key(s) or "", "")
        p2 = R.get(s, {}).get("legs", {}).get("2Y", {}).get("PARENT", {})
        if s.startswith("GEN-261020-07"):
            p2 = {"avg": 0.039}
        st += "; parent 2-year " + (f"{p2['avg']:+.3f}" if p2.get("avg") is not None else "n/a") + \
              ("  -> archive-ready (owner yes needed)" if (p2.get("avg") or 0) < 0 else "  -> HOLD (parent 2-year positive: archive condition not met)")
    if s in T3:
        st += f"; parent T3/T2 LIVE-L {T3[s]['avg']:+.3f} / {T2[s]['avg']:+.3f}"
    rows.append(dict(live_all_n=n, live_all_R=tot, c3wb_no_copies=bool(blocked), family=FAMILY.get(s, ""), workbench_status=st))
c = pd.concat([c, pd.DataFrame(rows)], axis=1)
c.to_csv(sys.argv[2], index=False)
print(c[c.cls != "Still learning"][["setup", "cls", "live_all_n", "live_all_R", "c3wb_no_copies", "workbench_status"]].to_string(max_colwidth=120))
