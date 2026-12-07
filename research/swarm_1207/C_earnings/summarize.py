"""Lane C summary of library.jsonl -> summary.json (counts, verdicts, best patterns by family). Educational only."""
import json, sys
from pathlib import Path
from collections import Counter
HERE = Path(__file__).resolve().parent
recs = [json.loads(l) for l in open(HERE / "library.jsonl")]
def g(r, w, k):
    x = r["windows"].get(w, {}); v = x.get(k)
    return v
def row(r):
    o = {"id": r["pattern_id"], "verdict": r["verdict"], "side": r["side"], "h": r["horizon"], "desc": r["desc"]}
    for w in ("T3", "T2", "X"):
        x = r["windows"].get(w, {})
        o[w] = {k: x.get(k) for k in ("n", "days", "base", "hit", "lift", "z_dm", "mean_atr", "avg_win_atr", "avg_loss_atr")}
        o[w]["R"] = (x.get("stock_r") or {}).get("avg"); o[w]["R_wo_best"] = (x.get("stock_r") or {}).get("avg_wo_best_day")
        o[w]["best_share"] = (x.get("stock_r") or {}).get("best_day_share")
        op = (x.get("options") or {})
        o[w]["opt"] = {k: (op.get(k) or {}).get("est_ret_mean_pct") for k in ("2dte", "3dte", "7dte")}
    if "layer_vs_parent" in r: o["parent"] = r["layer_vs_parent"]
    return o
out = {"n_patterns": len(recs), "verdicts": Counter(r["verdict"] for r in recs), "by_family": {},
       "t3_pass": [row(r) for r in recs if r["t3_pass"]],
       "x_check_or_t2_check_without_t3": [r["pattern_id"] for r in recs if not r["t3_pass"] and (r["t2_check"] and r["x_check"])],
       "deflated_bar": recs[0]["deflated_bar"] if recs else None}
for r in recs:
    f = out["by_family"].setdefault(r["family"], {"n": 0, "verdicts": Counter(), "top_t3_z": []})
    f["n"] += 1; f["verdicts"][r["verdict"]] += 1
for fam, f in out["by_family"].items():
    rs = sorted([r for r in recs if r["family"] == fam], key=lambda r: -(g(r, "T3", "z_dm") or -99))[:3]
    f["top_t3_z"] = [{"id": r["pattern_id"], **{w: [g(r, w, "n"), g(r, w, "hit"), g(r, w, "base"), g(r, w, "z_dm")] for w in ("T3", "T2", "X")}} for r in rs]
json.dump(out, open(HERE / "summary.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("n_patterns", "verdicts", "deflated_bar")}, default=str))
for fam, f in out["by_family"].items():
    print(fam, f["n"], dict(f["verdicts"]))
    for t in f["top_t3_z"]: print("   ", t)
print("T3 passers:", len(out["t3_pass"]))
for t in out["t3_pass"]: print(t["id"], t["verdict"], {w: (t[w]["n"], t[w]["hit"], t[w]["base"], t[w]["z_dm"], t[w]["R"]) for w in ("T3","T2","X")})
print("T2+X both pass but T3 not:", out["x_check_or_t2_check_without_t3"])

# sign-consistency check (descriptive, NOT a verdict): patterns with day-clustered z >= 1 (or <= -1) in all three
# windows (n >= 100 each), against the rough independent-null expectation 0.159^3 x eligible.
def z(r, w): return r["windows"].get(w, {}).get("z_dm") or 0
def n(r, w): return r["windows"].get(w, {}).get("n") or 0
elig = [r for r in recs if all(n(r, w) >= 100 for w in ("T3", "T2", "X"))]
pos = [r["pattern_id"] for r in elig if all(z(r, w) >= 1 for w in ("T3", "T2", "X"))]
neg = [r["pattern_id"] for r in elig if all(z(r, w) <= -1 for w in ("T3", "T2", "X"))]
json.dump({"note": "descriptive only; verdicts come from swarmlib.classify (all NOISE)", "eligible": len(elig),
           "null_expected_each_sign": round(len(elig) * 0.1587 ** 3, 1), "all3_z_ge_1": pos, "all3_z_le_minus1": neg},
          open(HERE / "consistency.json", "w"), indent=1)
print("consistency", len(elig), len(pos), len(neg))
