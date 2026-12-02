"""ROUND 3: per-criterion misses table (strict and SOLID) from out/results.json -> out/misses.md.
Educational only - not financial advice."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(HERE + "/out/results.json"))
B_ = lambda v: v is True or v == "True"   # results.json stores numpy bools as strings
L = ["# ROUND 3 misses (per criterion; ✓ met, ✗ missed, n/a no split)", "", "*Educational only — not financial advice.* LIVE-L net R.", ""]
cols = ["t", "green_day", "green_week", "pos_month", "spy_up", "spy_flat", "spy_down", "best_day", "beats_random"]
scol = ["r_pos_t2", "green_day55", "green_week60", "sharpe15"]
L += ["| ID | split | R/trade | t | gd | gw | pm | SR ann | " + " | ".join(cols) + " | strict | " + " | ".join(scol) + " | SOLID |",
      "|" + "---|" * (10 + len(cols) + len(scol)) ]
for n, r in R.items():
    for sp in ("CHECK", "T2", "BHOLD"):
        s = r.get(sp)
        if s is None:
            if n.startswith("B") and sp == "T2":
                L.append(f"| {n} | T2 | n/a (no news before 2026-04-29) |" + " |" * (8 + len(cols) + len(scol)) + " ✗ |")
            continue
        x = s["livel"]
        L.append(f"| {n} | {sp} | {x['r']:+.3f} | {x.get('t')} | {x.get('green_day')} | {x.get('green_week')} | {x.get('pos_month')} | {s['sharpe_ann']} | "
                 + " | ".join("✓" if B_(s["strict"][c]) else "✗" for c in cols) + f" | {"PASS" if B_(s["PASS_split"]) else "fail"} | "
                 + " | ".join("✓" if B_(s["solid"][c]) else "✗" for c in scol) + f" | {"SOLID" if B_(s["SOLID_split"]) else "no"} |")
L += ["", "Overall: " + ", ".join(f"{n} PASS={r['PASS']} SOLID={r['SOLID']}" for n, r in R.items())]
open(HERE + "/out/misses.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
