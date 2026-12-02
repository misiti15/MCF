"""STEADY-1201: every pass-bar metric on CHECK and T2 per config (LIVE-L) and which criteria miss, by how much.
Reads out/results.json, writes out/misses.md. Educational only - not financial advice."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(HERE + "/out/results.json"))
L = ["| Config | Split | n | tr/day | gross R | net R | t | green d | green w | pos m | worst SPY-day R | best-day share | ctrl p95 | misses (gap) |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for m, cfgs in R.items():
    for c, r in cfgs.items():
        for sp in ("CHECK", "T2"):
            x = r.get(sp)
            if not x:
                L.append(f"| {c} | {sp} | 0 | | | | | | | | | | | no trades |"); continue
            s = x["livel"]; worst = min(v[1] for v in x["by_spy_day"].values() if v[1] is not None)
            miss = []
            if s.get("t", -99) < 2.5: miss.append(f"t {s.get('t')} (−{2.5 - s.get('t', 0):.2f})")
            if s.get("green_day", 0) < .6: miss.append(f"gd −{(.6 - s['green_day']) * 100:.0f}pt")
            if s.get("green_week", 0) < .7: miss.append(f"gw −{(.7 - s['green_week']) * 100:.0f}pt")
            if s.get("pos_month", 0) < .75: miss.append(f"pm −{(.75 - s['pos_month']) * 100:.0f}pt")
            if worst <= 0: miss.append(f"SPY-day {worst:+.3f}")
            if s.get("best_share") is None or s["best_share"] >= .2: miss.append("best-day n/a (total ≤ 0)" if s.get("best_share") is None else f"best {s['best_share']:.2f}")
            if s["r"] <= x["ctrl_p95"]: miss.append(f"ctrl {s['r']:+.3f} ≤ p95 {x['ctrl_p95']:+.3f}")
            L.append(f"| {c} | {sp} | {s['n']} | {x['trades_per_day']} | {x['gross']:+.3f} | {s['r']:+.3f} | {s.get('t')} | {s.get('green_day')} | {s.get('green_week')} | {s.get('pos_month')} | {worst:+.3f} | {s.get('best_share')} | {x['ctrl_p95']:+.3f} | {'; '.join(miss) or 'none'} |")
open(HERE + "/out/misses.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
