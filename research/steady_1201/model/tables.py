"""STEADY_1201/model report tables from out/results.json (no new scoring). Educational only - not financial advice."""
import json, sys
from pathlib import Path
H = Path(__file__).resolve().parent
r = json.load(open(H / "out/results.json"))
cfgs = list(r["CHECK"]["configs"])
def f(x, p=3):
    return "—" if x is None else (f"{x:.{p}f}" if isinstance(x, float) else str(x))
print("| Config | Split | n | Trades/day | Net R/trade | t | Gross | Cost | Green days | Green weeks | Months + | Up | Down | Flat | Best-day share | Avg w/o best | Random p95 | Bars missed |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for c in cfgs:
    for sp in ("CHECK", "T2"):
        s = r[sp]["configs"][c]
        miss = sum(1 for v in s["bars"].values() if not v)
        print(f"| {c} | {sp} | {s['n']} | {f(s['trades_per_day'],1)} | {f(s['mean'])} | {f(s['t'],1)} | {f(s['gross'])} | {f(s['cost'])} | "
              f"{s['green_days']:.0%} | {s['green_weeks']:.0%} | {s['months_pos']:.0%} | {f(s['up_mean'])} | {f(s['down_mean'])} | {f(s['flat_mean'])} | "
              f"{'n/a (total<0)' if s['best_share'] is None else f(s['best_share'],2)} | {f(s['wo_best'])} | {f(s['ctrl_p95'])} | {miss}/7 |")
print()
rank = sorted(cfgs, key=lambda c: -(r["CHECK"]["configs"][c]["mean"] + r["T2"]["configs"][c]["mean"]) / 2)
print("NEAR-MISS ORDER (avg of CHECK and T2 net R/trade):", rank[:5])
for c in rank[:5]:
    print(f"\n{c}")
    for sp in ("CHECK", "T2"):
        s = r[sp]["configs"][c]
        gaps = {"R/trade": s["mean"], "t short of 2.5": 2.5 - s["t"], "green days short of 60%": 0.60 - s["green_days"],
                "green weeks short of 70%": 0.70 - s["green_weeks"], "months short of 75%": 0.75 - s["months_pos"],
                "worst day-type mean": min(s["up_mean"], s["down_mean"], s["flat_mean"]),
                "vs random p95": s["mean"] - s["ctrl_p95"]}
        print(sp, {k: round(v, 3) for k, v in gaps.items()}, "missed:", [k for k, v in s["bars"].items() if not v])
