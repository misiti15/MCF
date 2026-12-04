import sys, json
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/wbt/code"); sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/n1204/code")
import wbcore as W
from nextid import used
split = json.load(open("/tmp/claude-0/s/804116598332/scratchpad/wbt/split.json"))
W1 = json.load(open("/tmp/claude-0/s/804116598332/scratchpad/n1204/w1/prereg_w1.json"))
INV = {x["setup"]: x for x in W.inventory()}
def full(pre): return [k for k in INV if k.startswith(pre)][0]
P, nid = {}, {}
def add(pre, spec_extra, text, mech, wave, base=None):
    p = full(pre)
    n0 = max([used(p)] + [int(c["id"].rsplit("-WB", 1)[1]) for c in W1.get(p, {}).get("copies", [])])
    nid[p] = nid.get(p, n0) + 1
    spec = {"parent": p}; spec.update(spec_extra)
    P.setdefault(p, {"fit_last": split[p]["fit_last"], "proven": split[p]["proven"], "copies": []})["copies"].append(
        dict(id=f"{p}-WB{nid[p]}", text=text, mechanism=mech, spec=spec, wave=wave, built_on=base))
add("GEN-261029-07", {"tgt_scale": 0.8}, "target 0.5R -> 0.4R (stop 1R unchanged)",
    "FIT-half live (4 sessions, 39 matched): 29 of 39 exit at the flatten (avg -0.10R), 10 at the 0.5R target; winners' MFE median 0.43R, losers' 0.17R. "
    "Same mechanism as W1 GEN-261029-06-WB2 (a late-window short fade travels less than its target before the close): target set at the winners' "
    "median MFE rounded down to 0.05R. Exit-only (proven parent).", "W2-near")
add("GEN-261029-01", {"gates": [["qqq_fo", ">", 0.5], ["qqq_fo", "<=", 1.0]]}, "WB1 (QQQ from open > +0.5%) + QQQ from open <= +1.0%",
    "Builds on Tier A copy WB1 (CHECK w/o best day -0.136: one-day carried). FIT-half live trades that pass WB1 (30, but only 3 sessions: thin): "
    "losers came with QQQ from open +1.26% vs winners +0.70% (top tercile ~0R) - a late-morning dip buy on an index already up > 1% buys "
    "into a stretched tape that tends to fade into lunch. Graveyard parent: GY-LIFE label 'needs owner yes' unless clean on both legs.",
    "W2-GY", "GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB1")
json.dump(P, open(sys.argv[1], "w"), indent=1)
for p, e in P.items():
    for c in e["copies"]: print(c["id"], c["spec"])
