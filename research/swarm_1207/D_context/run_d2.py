"""Lane D round 2: market context -> rest-of-day RANGE (D23). Appends to library.jsonl. Educational only - not financial advice."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_d as R  # noqa: E402
import families as F  # noqa: E402

N = F.n_configs_total()
BAR = R.S.deflated_bar(N)
tr = F.range_triggers()
P3 = R.panel("T3", 1000)
med = {}
for m in ("stk", "idx"):
    um = R.umask(m)(P3)
    med[m] = float(((P3.mfe_rod_atr - P3.mae_rod_atr).clip(lower=0))[um].median())
res = {w: {} for w in ("T3", "T2", "X")}
for w in ("T3", "T2", "X"):
    P = R.panel(w, 1000)
    for t in tr:
        Q = R.range_panel(P, med[t["mode"]])
        for s in (1, -1):
            res[w][(t["pid"], s)] = R.eval_win(Q, t["fn"], s, "rod", "dir", t["mode"])
        del Q
    R.drop_cache(w)
recs = []
for t in tr:
    for s in (1, -1):
        wins = {"T3": res["T3"][(t["pid"], s)]}
        if (wins["T3"].get("z_dm") or 0) >= BAR and wins["T3"].get("n", 0) >= 100:
            wins["T2"], wins["X"] = res["T2"][(t["pid"], s)], res["X"][(t["pid"], s)]
        for v in wins.values():
            v.pop("stock_r", None); v.pop("options", None)
        r = R.rec_of(t, s, "rod", wins, pid=f"{t['pid']}_{'wider' if s > 0 else 'narrower'}")
        r["n_tried_lane"] = N
        r.update(R.S.classify(wins, N))
        r["outcome"] = f"range_rod_vs_T3_median:{med[t['mode']]:.3f}"
        r["note"] = ("range outcome: side +1 = rest-of-day range (mfe - mae, own ATR) above the T3 10:00 median, -1 = below; "
                     "stock_r / options removed (a size reading, not a direction trade; relevant to straddle / premium-selling "
                     "structure and sizing)")
        recs.append(r)
        R.S.write_result(r, R.LIB)
        x = wins.get("X", {})
        print(r["pattern_id"], r["verdict"], "T3", wins["T3"].get("n"), wins["T3"].get("hit"), wins["T3"].get("base"), wins["T3"].get("z_dm"),
              "| T2", wins.get("T2", {}).get("hit"), wins.get("T2", {}).get("base"), wins.get("T2", {}).get("z_dm"),
              "| X", x.get("n"), x.get("days"), x.get("hit"), x.get("base"), x.get("z_dm"))
j = json.load(open(HERE / "results.json"))
j["round2"] = {"n_configs_total": N, "bar": BAR, "verdicts": {v: sum(r["verdict"] == v for r in recs) for v in ("RELIABLE", "PROMISING", "NOISE")}}
json.dump(j, open(HERE / "results.json", "w"), indent=1)
