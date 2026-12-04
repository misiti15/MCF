"""Full cards (n, avg, w/o best day, w/o top-2 days, best-day share, day t, worst day, total) per leg for parent and copies
from scored/<parent>.parquet, plus verdict (evalx rule) and Tier. Usage: cards.py SCORED_DIR prereg.json out.json"""
import json, math, sys, glob
import pandas as pd, numpy as np
def card(t):
    if t is None or not len(t): return dict(n=0)
    d = t.groupby("date").r.sum(); best = d.idxmax(); top2 = d.nlargest(2).index
    tot = t.r.sum()
    dt = d.mean() / (d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 2 and d.std() > 0 else None
    r = lambda x: None if x is None or (isinstance(x, float) and not np.isfinite(x)) else round(float(x), 4)
    return dict(n=int(len(t)), days=int(len(d)), avg=r(t.r.mean()), wo=r(t[t.date != best].r.mean()) if (t.date != best).any() else None,
                wo2=r(t[~t.date.isin(top2)].r.mean()) if (~t.date.isin(top2)).any() else None,
                best_share=r(d.max() / tot) if tot > 0 else None, day_t=r(dt), worst=r(d.min()), total=r(tot),
                win=r((t.r > 0).mean()))
def verdict(p, c, min_n=10):
    if not c.get("n"): return "FAIL (no trades)"
    if c["n"] < min_n: return f"FAIL (only {c['n']} trades: no evidence)"
    a, b = p["avg"], c["avg"]
    meets = b >= a - 0.01 or (a > 0 and b >= 0.95 * a)
    wo_ok = p.get("wo") is None or c.get("wo") is None or c["wo"] >= p["wo"] - max(0.02, 0.10 * abs(p["wo"]))
    w_ok = c["worst"] >= p["worst"] - max(0.02, 0.10 * abs(p["worst"]))
    return "PASS" if (meets and wo_ok and w_ok) else "FAIL" + ("" if meets else " avgR") + ("" if wo_ok else " w/o-best") + ("" if w_ok else " worst-day")
SD, PR, OUT = sys.argv[1:4]
P = json.load(open(PR)); res = {}
for p, e in P.items():
    S = pd.read_parquet(f"{SD}/{p}.parquet")
    for c in e["copies"]:
        L = {}
        for leg in ("CHECK", "2Y"):
            pa = card(S[S["var"] == f"{p}||PARENT||{leg}"]); co = card(S[S["var"] == f"{p}||{c['id']}||{leg}"])
            L[leg] = dict(parent=pa, copy=co, verdict=verdict(pa, co) if pa.get("n") else "FAIL (parent no trades)")
        ok = all(L[l]["verdict"] == "PASS" for l in L)
        prof = ok and all((L[l]["copy"].get("avg") or -1) > 0 for l in L)
        res[c["id"]] = dict(parent=p, built_on=c.get("built_on"), wave=c.get("wave"), change=c["text"], spec=c["spec"],
                            mechanism=c["mechanism"], legs=L, verdict="PASS" if ok else f"FAIL (check: {L['CHECK']['verdict']}; 2y: {L['2Y']['verdict']})",
                            tier="A" if prof else ("B" if ok else None))
json.dump(res, open(OUT, "w"), indent=1)
for k, v in res.items():
    c, y = v["legs"]["CHECK"], v["legs"]["2Y"]
    f = lambda d: f"{d.get('n')}/{d.get('avg')}/{d.get('wo')}/{d.get('worst')}"
    print(f"{k[-58:]:58s} CHK P {f(c['parent'])} C {f(c['copy'])} | 2Y P {f(y['parent'])} C {f(y['copy'])} | {v['verdict']} {v['tier'] or ''}")
