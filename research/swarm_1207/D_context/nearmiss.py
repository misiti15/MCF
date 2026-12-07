"""Lane D near-miss look (INFORMATION ONLY, does not change any verdict): the best T3 configs that did NOT reach
the deflated bar, one per trigger, scored on T2 and X to see whether any family deserves a fresh pre-registered
test. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run_d as R  # noqa: E402
import families as F  # noqa: E402

lib = [json.loads(l) for l in open(HERE / "library.jsonl")]
trig = {t["pid"]: t for t in F.triggers()}
rows = []
for r in lib:
    if r["family"] in ("D00_size_control", "D22_layers"):
        continue
    t = r["windows"]["T3"]
    if t.get("n", 0) >= 100 and t.get("z_dm") is not None and t["z_dm"] >= 2.5:
        rows.append((t["z_dm"], r))
rows.sort(key=lambda x: -x[0])
seen, pick = set(), []
for z, r in rows:
    pid = r["pattern_id"].rsplit("_s", 1)[0]
    if pid in seen:
        continue
    seen.add(pid); pick.append(r)
out = []
for w in ("T2", "X"):
    for r in pick:
        pid = r["pattern_id"].rsplit("_s", 1)[0]
        t = trig[pid]
        res = R.eval_win(R.panel(w, t["tod"]), t["fn"], r["side"], r["horizon"], "dir", t["mode"])
        r["windows"][w] = res
    R.drop_cache(w)
for r in pick:
    o = {"pattern_id": r["pattern_id"], "desc": r["desc"], "mode": r["mode"], "side": r["side"], "horizon": r["horizon"]}
    for w in ("T3", "T2", "X"):
        v = r["windows"][w]
        o[w] = {k: v.get(k) for k in ("n", "days", "base", "hit", "lift", "z_dm", "mean_atr")}
        o[w]["stock_r_avg"] = (v.get("stock_r") or {}).get("avg")
    o["would_classify_if_T3_had_passed"] = R.S.classify({w: r["windows"][w] for w in ("T3", "T2", "X")}, 1)["verdict"]
    out.append(o)
json.dump({"note": "INFORMATION ONLY: none of these passed the T3 deflated bar (3.75); verdicts stay NOISE. "
           "'would_classify_if_T3_had_passed' uses bar 1.96 (N=1) purely to show whether T2/X agree.", "rows": out},
          open(HERE / "nearmiss.json", "w"), indent=1)
for o in out:
    print(o["pattern_id"], o["mode"], "|", *[f"{w}: n{o[w]['n']} d{o[w]['days']} b{o[w]['base']} h{o[w]['hit']} z{o[w]['z_dm']} R{o[w]['stock_r_avg']}" for w in ("T3", "T2", "X")], o["would_classify_if_T3_had_passed"])
