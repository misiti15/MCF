import sys, json
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/wbt/code"); sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/n1204/code")
import wbcore as W
from nextid import used
split = json.load(open("/tmp/claude-0/s/804116598332/scratchpad/wbt/split.json"))
INV = {x["setup"]: x for x in W.inventory()}
def full(pre): return [k for k in INV if k.startswith(pre)][0]
P = {}
nid = {}
def add(pre, spec_extra, text, mech, wave, tier_base=None):
    p = full(pre)
    nid[p] = nid.get(p, used(p)) + 1
    cid = f"{p}-WB{nid[p]}"
    spec = {"parent": p}; spec.update(spec_extra)
    e = P.setdefault(p, {"fit_last": split[p]["fit_last"], "proven": split[p]["proven"], "copies": []})
    e["copies"].append(dict(id=cid, text=text, mechanism=mech, spec=spec, wave=wave, built_on=tier_base))
M1 = "W1-near"
add("GEN-261029-06", {"geom": "t05s1"}, "target 1.0R -> 0.5R (stop 1R unchanged)",
    "FIT-half live (6 sessions, 69 matched trades): 63 of 69 exit at the flatten; winners' MFE median 0.48R, losers' 0.10R. "
    "A late (14:00-15:00) fade rarely travels 1R before the close, so the 1R target is almost never reached and gains drift back by the flatten; "
    "a 0.5R target banks the typical move. Exit-only (proven parent: C3-WB rule 1).", M1)
add("RW5-heat30-flowsell-rsi5pop-gapdn-short-FD", {"gates": [["spy_fo", "<=", 0.0], ["qqq_fo", ">", -1.0]]},
    "WB6 (SPY from open <= 0) + QQQ from open > -1.0%",
    "Builds on Tier B copy WB6 (CHECK -0.024 / 2Y -0.001). FIT-half live trades that pass WB6's gate (61): losers sit on washed-out index days "
    "(QQQ from open median -1.14% vs winners -0.54%): fading a gap-down pop when the index is already down >1% runs into afternoon short covering. "
    "Second change only; 2 changes vs parent.", "W1-tierB", "RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB6")
add("GEN-261022-07", {"gates": [["gap", ">=", 0.0], ["day_range_atr", "<=", 0.8]]},
    "WB1 (gap up only) + day range so far <= 0.8 daily ATR",
    "Builds on Tier B copy WB1 (CHECK -0.192). FIT-half live (12 matched trades, thin): losers had used 0.91 daily ATR of range by entry vs 0.55 for winners - "
    "a morning breakdown short after the day's range is mostly spent has little room left (catalogue G:range, 2Y 3 of 4 improved). Small losing parent "
    "(80 live): WB1's gate + this one = the one threshold step + the WB1 gate (2 changes vs parent).", "W1-tierB", "GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short-WB1")
add("GEN-261028-07", {"r_frac": 0.3125, "gates": [["breadth", "<", 0.5]]},
    "WB2 (R unit x1.25) + breadth < 0.5",
    "Builds on Tier B copy WB2 (both legs negative). FIT-half live (10 matched): losers came with breadth 0.60 (most names up) vs 0.36 for winners - "
    "fading a midday spike while the broad tape is lifting fights the tide. Small losing parent (46 live): one gate step + WB2's exit change.",
    "W1-tierB", "GEN-261028-07-Z12ge1p6-Eff6le0p034-MID-SPYltm0p25-hold-short-WB2")
add("GEN-261022-08", {"gates": [["qqq_fo", "<", 1.0]]}, "QQQ from open < +1.0%",
    "Graveyard promise parent. FIT-half live (53 matched): losers had QQQ from open median +1.35% vs +0.26% for winners - shorting weak names on an up "
    "day works until the index rips; a strong QQQ tape lifts them into the stop. Gate copy (GY-REVIEW: prefer gate copies).", "W1-GY")
add("GEN-261022-08", {"gates": [["adx7", "<=", 35.0]]}, "ADX(7) <= 35",
    "Graveyard promise parent. FIT-half live: losers ADX7 median 48 vs winners 25 - the short fires into a strongly trending (up) name, whose trend "
    "carries it through the stop; low-ADX names mean-revert. Gate copy.", "W1-GY")
# generic remedy LATE1430-L (consultant item 2): every long parent with window end > 14:30
for k, st in INV.items():
    if st["side"] == 1 and st["w_hi"] > 1430:
        add(k, {"window": [st["w_lo"], 1430]}, "LATE1430-L: no new long entries after 14:30 ET (window end -> 1430)",
            "Generic timing remedy (not fitted to a setup): live LONG entries 14:30-15:00 since 11-20 lost -0.49R/lot (182 lots, -88.8R; consultant). "
            "Mechanism claimed: late longs are held to the 15:55 flatten through end-of-day selling with too little time to reach a target. "
            "Same change for every long parent; per-setup effect reported (Remedies rule). Not deployable for CWT12 (closed to new variants).", "W1-LATE1430L")
json.dump(P, open(sys.argv[1], "w"), indent=1)
print(sum(len(v["copies"]) for v in P.values()), "copies on", len(P), "parents")
