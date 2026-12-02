"""Per-finalist, per-split table and per-criterion misses from out/results.json -> out/misses.md. Educational only."""
import json, os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(HERE + "/out/results.json"))
L = ["| ID | Split | n | tr/day | gross bps | cost bps | gross R | net R | t | green d | green w | pos m | SPY up/down/flat R | LR8+spr R (t) | side p95 | entry p95 | DSR | overlap | misses |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
f = lambda x, d=3: "n/a" if x is None or (isinstance(x, float) and x != x) else (f"{x:+.{d}f}" if isinstance(x, float) else str(x))
for s in R:
    L.append(f"| {s['id']} | {s['split']} | {s['n']} | {s['tpd']:.2f} | {s['gross_bps']:+.1f} | {s['cost_bps']:.1f} | {f(s['gross_R'])} | {f(s['r'])} | "
             f"{s['t']:.2f} | {s['gd']:.0%} | {s['gw']:.0%} | {s['pm']:.0%} | {f(s.get('spy_up'))} / {f(s.get('spy_down'))} / {f(s.get('spy_flat'))} | "
             f"{f(s['r_lr8s'])} ({s['t_lr8s']:.2f}) | {f(s['ctrl_side_p95'])} | {f(s['ctrl_entry_p95'])} | {s['dsr']['dsr'] if s.get('dsr') else 'n/a'} | {s['overlap_violations']} | "
             f"{'; '.join(s['misses']) if s['split'] != 'FIT' else '(in-sample, not gated)'} |")
open(HERE + "/out/misses.md", "w").write("# STEADY-1201 neutral: finalists x split, LIVE-L (pass bar) — Educational only, not financial advice\n\n" + "\n".join(L) + "\n")
print("\n".join(L[:2] + [l for l in L[2:]]))
