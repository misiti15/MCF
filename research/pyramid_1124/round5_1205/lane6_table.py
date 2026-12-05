"""Round 5 lane 6 table: 58 WB-TOP30 parents as-is on T2 and T3, HOLDS-BOTH rule (PREREG_ADD2) -> out/lane6_roster.json.
    cwd = engine root; python lane6_table.py OUT.json       Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402
O = Path("/tmp/claude-0/s/804116598332/scratchpad/r5out/l6")
if __name__ == "__main__":
    b2 = pickle.load(open(O / "books_T2.pkl", "rb")); b3 = pickle.load(open(O / "books_T3.pkl", "rb"))
    res = {}
    for k in sorted(set(b2) | set(b3)):
        c2 = R.card(b2, k).get("T2", {}) if k in b2 else {}
        c3 = R.card(b3, k).get("T3", {}) if k in b3 else {}
        pool = pd.concat([b[k]["L"] for b in (b2, b3) if k in b], ignore_index=True)
        pool = pool[np.isin(R.split_of(pool.date), ["T2", "T3"])]
        cp = R.dstats(pool, "rl") if len(pool) else {}
        ok = lambda c: bool(c.get("n", 0) >= 30 and c["avg"] > 0 and c.get("wo_best", -1) > 0 and (c.get("best_share") or 9) < 0.5)
        hb = ok(c2) and ok(c3) and cp.get("day_t", 0) >= 2.0
        res[k] = {"T2": c2, "T3": c3, "pooled": {x: cp.get(x) for x in ("n", "avg", "wo_best", "best_share", "day_t")},
                  "holds_both": hb, "pos_T2": bool(c2.get("avg", -1) > 0), "pos_T3": bool(c3.get("avg", -1) > 0)}
    s = {"setups": len(res), "holds_both": sum(v["holds_both"] for v in res.values()),
         "pos_T2": sum(v["pos_T2"] for v in res.values()), "pos_T3": sum(v["pos_T3"] for v in res.values()),
         "pos_both": sum(v["pos_T2"] and v["pos_T3"] for v in res.values()),
         "pos_T2_lr8": sum((v["T2"].get("lr8") or -1) > 0 for v in res.values()), "pos_T3_lr8": sum((v["T3"].get("lr8") or -1) > 0 for v in res.values()),
         "mean_T2_livel": round(float(np.mean([v["T2"]["avg"] for v in res.values() if v["T2"].get("n")])), 4),
         "mean_T3_livel": round(float(np.mean([v["T3"]["avg"] for v in res.values() if v["T3"].get("n")])), 4)}
    json.dump({"summary": s, "setups": res}, open(sys.argv[1], "w"), indent=1, default=float)
    print(s)
    for k, v in sorted(res.items(), key=lambda kv: -(kv[1]["pooled"].get("avg") or -9)):
        a, b, p = v["T2"], v["T3"], v["pooled"]
        print(f"{k[:58]:58s} T2 {a.get('n',0):5d} {a.get('avg',0):+.3f} wo{a.get('wo_best')} | T3 {b.get('n',0):5d} {b.get('avg',0):+.3f} wo{b.get('wo_best')} | pool {p.get('avg')} t{p.get('day_t')} {'HOLDS' if v['holds_both'] else ''}")
