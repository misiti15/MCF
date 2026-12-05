"""Round 5: cards for every scored config (lane T, lane 2, lane 1, T3 re-checks) -> out/round5_cards.json + a compact table.
    cwd = engine root; python summarize.py OUTJSON      Educational only - not financial advice."""
import json, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r5lib as R  # noqa: E402
from lanes import LANE_T, LANE2  # noqa: E402

O = Path("/tmp/claude-0/s/804116598332/scratchpad/r5out")
SESS = {"T3": 503, "T2": 427, "FIT": 170, "CHECK": 256, "LIVE": 39}


def merge(*bs):
    out = {}
    for b in bs:
        for k, v in b.items():
            out.setdefault(k, {"L": [], "8": []})
            out[k]["L"].append(v["L"]); out[k]["8"].append(v["8"])
    return {k: {c: pd.concat(v[c], ignore_index=True) for c in v} for k, v in out.items()}


if __name__ == "__main__":
    parts = [pickle.load(open(O / f, "rb")) for f in ("t1_books.pkl", "t2/t2_books.pkl") if (O / f).exists()]
    if (O / "t3/t3_books.pkl").exists():
        parts.append(pickle.load(open(O / "t3/t3_books.pkl", "rb")))
    books = merge(*parts)
    l1 = pickle.load(open(O / "l1/lane1_books.pkl", "rb"))
    books.update({f"BD||{k}": v for k, v in l1.items()})
    cx = json.load(open(O / "cardx_t2.json")) if (O / "cardx_t2.json").exists() else {}
    res = {}
    for k in books:
        c = R.card(books, k, SESS)
        res[k] = {"windows": c}
        nm = k.split("||")
        if k in ("BD||W2", "BD||W1"):
            res[k]["T2_extra"] = cx.get(k.split("||")[1])
        if k == "NM-RWN4-ns2-spyup05-notfri-short||RS":
            res[k]["T2_extra"] = cx.get("NM-RWN4-RS")
        if nm[-1] in ("ASIS", "RS") and nm[0] in LANE_T + LANE2:
            t2 = dict(c.get("T2", {}))
            if res[k].get("T2_extra"):
                t2["rand_pct"] = res[k]["T2_extra"]["rand_pct"]
            y = {w: c.get(w, {}) for w in ("FIT", "CHECK")}
            res[k]["tier"] = R.tier(y, t2)
    json.dump(res, open(sys.argv[1], "w"), indent=1, default=float)
    for k, v in res.items():
        w = v["windows"]
        f = lambda x: "-" if not x or not x.get("n") else f"{x['n']}/{x.get('trades_per_session')}/{x['avg']:+.3f}({x.get('lr8')})/wo{x.get('wo_best')}/bs{x.get('best_share')}/t{x.get('day_t')}"
        print(f"{k[:52]:52s} {v.get('tier','')[:10]:10s} T3 {f(w.get('T3'))} | T2 {f(w.get('T2'))} | FIT {f(w.get('FIT'))} | CHK {f(w.get('CHECK'))} | LIVE {f(w.get('LIVE'))}")
