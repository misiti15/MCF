"""Lane B summary: verdict counts, T3 survivors, family table, market-level calendar side note.
Educational only - not financial advice.  -> research/swarm_1207/B_swing/summary.json"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
sys.path.insert(0, str(HERE))
import swarmlib as S  # noqa: E402
import score  # noqa: E402

recs = [json.loads(x) for x in open(HERE / "library.jsonl")]
N = len(recs)
bar = S.deflated_bar(N)


def brief(r):
    o = {"id": r["pattern_id"], "desc": r["desc"], "verdict": r["verdict"], "side": r["side"], "h": r["horizon"]}
    for w in ("T3", "T2", "X"):
        m = r["windows"][w]
        sr = m.get("stock_r") or {}
        op = (m.get("options") or {})
        o[w] = {"n": m.get("n"), "days": m.get("days"), "hit": m.get("hit"), "base": m.get("base"), "lift": m.get("lift"),
                "lift_dm": m.get("lift_dm"), "z_dm": m.get("z_dm"), "mean_atr": m.get("mean_atr"),
                "win_atr": m.get("avg_win_atr"), "loss_atr": m.get("avg_loss_atr"), "R": sr.get("avg"),
                "R_wo_best": sr.get("avg_wo_best_day"), "best_share": sr.get("best_day_share"), "R_day_t": sr.get("day_t"),
                "opt7_pays": (op.get("7dte") or {}).get("pays"), "opt7_ret": (op.get("7dte") or {}).get("est_ret_mean_pct"),
                "opt3_ret": (op.get("3dte") or {}).get("est_ret_mean_pct"), "sub": m.get("x_sub_hit")}
    return o


fam = defaultdict(lambda: Counter())
for r in recs:
    fam[r["family"]][r["verdict"]] += 1
    fam[r["family"]]["t3_pass"] += r["t3_pass"]
    fam[r["family"]]["n"] += 1
t3 = sorted([r for r in recs if r["t3_pass"]], key=lambda r: -r["windows"]["T3"]["z_dm"])
# replication check regardless of T3 (diagnostic only, not a verdict): patterns that pass BOTH T2 and X checks
rep = [r for r in recs if r["t2_check"] and r["x_check"]]
top_t3 = sorted(recs, key=lambda r: -(r["windows"]["T3"].get("z_dm") or -9))[:25]

# market-level side note for calendar families (SPY close-to-close after the event day)
cal = {}
for w in ("T3", "T2", "X"):
    d = score.load(w)
    dd = d.groupby("date").agg(spy=("spy_ret_pct", "first"), tom=("tom_k", "first"), pre=("fomc_pre", "first"),
                               day=("fomc_day", "first")).sort_index()
    for k in (1, 2, 3):
        dd[f"f{k}"] = np.exp(sum(np.log1p(dd.spy.shift(-i)) for i in range(1, k + 1))) - 1
    res = {}
    for nm, m in (("all days", dd.spy.notna()), ("tom-3", dd.tom == 3), ("tom-2", dd.tom == 2), ("tom-1", dd.tom == 1),
                  ("fomc eve", dd.pre == True), ("fomc day", dd.day == True)):  # noqa: E712
        x = dd[m]
        res[nm] = {"days": int(len(x)), **{f"d{k}_up": round(float((x[f"f{k}"] > 0).mean()), 3) for k in (1, 2, 3)},
                   **{f"d{k}_mean_pct": round(float(x[f"f{k}"].mean() * 100), 3) for k in (1, 2, 3)}}
    cal[w] = res

out = {"disclaimer": "Educational only - not financial advice.", "n_patterns": N, "deflated_bar": round(bar, 2),
       "verdicts": Counter(r["verdict"] for r in recs), "t3_pass": len(t3),
       "families": {k: dict(v) for k, v in sorted(fam.items())},
       "t3_survivors": [brief(r) for r in t3], "replicates_T2_and_X_any_T3": [brief(r) for r in rep],
       "top25_T3_z": [brief(r) for r in top_t3], "calendar_market_level_SPY": cal}
json.dump(out, open(HERE / "summary.json", "w"), indent=1, default=str)
print(json.dumps({k: out[k] for k in ("n_patterns", "deflated_bar", "verdicts", "t3_pass", "families")}, indent=0, default=str))

# diagnostic (NOT a verdict, selection uses all three windows): excess R after costs vs a blind same-side hold of every
# universe stock at the same horizon (baseline_R.json), >= +0.05R in T3, T2 and X and > 0 without the best day.
B = json.load(open(HERE / "baseline_R.json"))
watch = []
for r in recs:
    ok, ex = True, {}
    for w in ("T3", "T2", "X"):
        m = r["windows"][w]; sr = m.get("stock_r") or {}
        if (m.get("n") or 0) < 100 or (m.get("days") or 0) < 30 or sr.get("avg") is None:
            ok = False; break
        b = B[f"{w}_{r['horizon']}_{'L' if r['side'] > 0 else 'S'}"]
        ex[w] = round(sr["avg"] - b, 4)
        ok &= ex[w] >= 0.05 and (sr.get("avg_wo_best_day") or -9) - b > 0
    if ok:
        watch.append(brief(r) | {"excess_R_vs_blind_hold": ex})
out["watchlist_excess_R_all3_diagnostic"] = watch
out["baseline_blind_hold_R"] = B
json.dump(out, open(HERE / "summary.json", "w"), indent=1, default=str)
print("watchlist", len(watch))
