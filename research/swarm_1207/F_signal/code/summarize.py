"""Lane F summary tables from library.jsonl -> summary.json (+ stdout). Educational only - not financial advice."""
import json, collections, sys
from pathlib import Path
LANE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
L = [json.loads(l) for l in open(LANE / "library.jsonl")]
cnt = collections.Counter((r["verdict"], r["outcome"]) for r in L)
print("records", len(L), dict(cnt))


def short(w):
    if not w or w.get("hit") is None:
        return {"n": w.get("n") if w else 0}
    sr = w.get("stock_r", {}); ft = w.get("first_touch", {})
    return {"n": w["n"], "days": w["days"], "hit": w["hit"], "base": w["base"], "lift": w["lift"], "z_dm": w["z_dm"],
            "plus1R_first": ft.get("plus1R_first"), "minus1R_first": ft.get("minus1R_first"), "neither": ft.get("neither"),
            "avg_R_lr8": sr.get("avg"), "R_lift_vs_setup": sr.get("lift_vs_setup_avg"), "wo_best_day": sr.get("avg_wo_best_day"),
            "best_day_share": sr.get("best_day_share"), "day_t_R": sr.get("day_t"), "liveL": sr.get("liveL_avg"),
            "opt_same_day_7dte_pays": (w.get("options", {}).get("7dte") or {}).get("pays"),
            "opt_7dte_est_mean_pct": (w.get("options", {}).get("7dte") or {}).get("est_ret_mean_pct")}


S = {"counts": {f"{a}|{b}": v for (a, b), v in cnt.items()}, "n_records": len(L), "rows": []}
for r in L:
    if r["verdict"] == "NOISE" and not (r["outcome"] == "dir1R" and r["t3_pass"]):
        continue
    S["rows"].append({"id": r["pattern_id"], "verdict": r["verdict"], "direction": r.get("direction"), "outcome": r["outcome"],
                      "desc": r["desc"], "live_check": r.get("live_check"), "per_setup": r.get("per_setup"),
                      **{k: short(r["windows"].get(k, {})) for k in ("T3", "T2", "X", "LIVE")}})
for r in L:
    if r["family"] == "SCORE" and r["outcome"] == "hit1R" and r["pattern_id"].endswith("top20|hit1R"):
        S.setdefault("calibration", {})[r["pattern_id"].split("|")[1]] = r["calibration"]
json.dump(S, open(LANE / "summary.json", "w"), indent=1)
for x in S["rows"]:
    X = x["X"]; Lv = x["LIVE"]
    print(f'{x["verdict"][:4]} {x["direction"][:2]} {x["id"]:<45} X n{X.get("n")} hit {X.get("hit")} base {X.get("base")} '
          f'+1R {X.get("plus1R_first")} -1R {X.get("minus1R_first")} R {X.get("avg_R_lr8")} Rlift {X.get("R_lift_vs_setup")} | '
          f'T2 hit {x["T2"].get("hit")} b {x["T2"].get("base")} R {x["T2"].get("avg_R_lr8")} | T3 R {x["T3"].get("avg_R_lr8")} | '
          f'LIVE n{Lv.get("n")} hit {Lv.get("hit")} b {Lv.get("base")} R {Lv.get("avg_R_lr8")} chk {x["live_check"]}')
