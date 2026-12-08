"""Part 3 FIT screen (C3-WB rule 3): the 26 pre-registered single parts on the E1 live-era lab replay of the FIT
sessions only (2026-10-09..2026-11-17), testing book; pick rule as PREREG.md. Writes fit.json.
Usage: cwd = engine root; WB_CODE=... WBT=... python fit.py POOLDIR OUT.json. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import engine as G
from robust_stats import rstats

FIT_LO, FIT_HI = "2026-10-09", "2026-11-17"


def parts():
    P = G.PARENT
    out = {"PARENT": ("parent", {})}
    for c, nm in (("c2", "macd_hist"), ("c3", "or_high_dist_atr"), ("c4", "upper_wick")):
        v = P[c]
        for k, f in (("t10", 1.10), ("t20", 1.20), ("l10", 0.90), ("l20", 0.80)):
            out[f"{c}_{k}"] = ("threshold", {c: round(v * f, 4)})   # c3 is negative: x1.1 = further below the OR high = tighter
    for v in (0.28, 0.315, 0.385, 0.42):
        out[f"c1_{v}"] = ("breadth", {"c1": v})
    for c in ("c1", "c2", "c3", "c4"):
        out[f"drop_{c}"] = ("drop", {"use": tuple(x for x in P["use"] if x != c)})
    for w in ((1200, 1500), (1300, 1430), (1330, 1500)):
        out[f"win_{w[0]}_{w[1]}"] = ("window", {"w": w})
    for g in ("hold", "t1s1"):
        out[f"exit_{g}"] = ("exit", {"geom": g})
    out["refire30"] = ("refire", {"refire": True, "cooldown": 6})
    return out


def main(pdir, out):
    p = G.load_pool(pdir)
    p = p[(p.date >= FIT_LO) & (p.date <= FIT_HI)].reset_index(drop=True)
    PT = parts()
    T = []
    for k, (grp, ch) in PT.items():
        spec = dict(G.PARENT, **ch)
        e = G.entries(p, spec)
        if len(e):
            T.append(e.assign(var=k))
    t = G.book(G.run(pd.concat(T, ignore_index=True)), G.BOOKED)
    res = {k: dict(group=PT[k][0], change=PT[k][1], **rstats(t[t["var"] == k])) for k in PT}
    par = res["PARENT"]
    nmin = max(8, 0.4 * par["n"])
    q = []
    for k, r in res.items():
        if k == "PARENT" or not r["n"]:
            continue
        ok = r["n"] >= nmin and r["avg"] >= par["avg"] + 0.02 and (r["wo_best"] or -9) >= (par["wo_best"] or -9)
        r["qualifies"] = bool(ok)
        if ok:
            q.append((r["avg"] - par["avg"] + (r["wo_best"] - par["wo_best"]), k))
    q.sort(reverse=True)
    pick = {}
    if q:
        k1 = q[0][1]; pick["WB1"] = k1
        k2 = next((k for _, k in q[1:] if res[k]["group"] != res[k1]["group"]), None)
        if k2:
            spec = dict(G.PARENT, **PT[k1][1]); spec.update(PT[k2][1])
            e = G.entries(p, spec)
            tc = G.book(G.run(e.assign(var="COMBO")), G.BOOKED)
            rc = rstats(tc); res["COMBO_" + k1 + "+" + k2] = dict(group="combo", **rc)
            beats = rc["n"] and all(rc["avg"] > res[k]["avg"] and (rc["wo_best"] or -9) >= (res[k]["wo_best"] or -9) for k in (k1, k2))
            pick["WB2"] = [k1, k2] if beats else k2
    json.dump({"engine": "E1 live-era lab replay (WB-TOP30 engine), FIT sessions 2026-10-09..2026-11-17, ARENA U2 testing book",
               "nmin": nmin, "results": res, "ranked": q, "pick": pick}, open(out, "w"), indent=1, default=str)
    for k, r in res.items():
        print(f"{k:22s} n={r['n']:4d} avg={r['avg']} wo={r['wo_best']} t={r['day_t']} q={r.get('qualifies')}")
    print("PICK", pick)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
