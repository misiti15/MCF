"""ROUND 4 tables from out/results.json: per-config results and per-criterion misses (strict and SOLID), plus a
deflated-Sharpe style note (expected max Sharpe of N null trials). Usage: python tables.py > out/tables.md.
Educational only - not financial advice."""
import json, math
import numpy as np
R = json.load(open("out/results.json"))
f = lambda v, p=3: "n/a" if v is None else (f"{v:.{p}f}" if isinstance(v, float) else str(v))
pc = lambda v: "n/a" if v is None else f"{100 * v:.0f}%"
print("| Config | Split | n | Trades/day | R/trade (LIVE) | t | Gross | Cost | R LR8+spr | Green days | Green weeks | Months + | Sharpe | Up / Down / Flat | Best-day share | R w/o best | Long share | R long / short | Random mean / p95 | Strict | SOLID |")
print("|" + "---|" * 21)
for k, v in R.items():
    c, sp = k.split("|"); s = v["stats"]; s2 = v["lr8s"]
    print(f"| {c} | {sp} | {s['n']} | {f(s.get('tpd'), 1)} | {f(s.get('r'))} | {f(s.get('t'), 2)} | {f(s.get('gross'))} | {f(s.get('cost'))} | {f(s2.get('r'))} | "
          f"{pc(s.get('green_days'))} | {pc(s.get('green_weeks'))} | {pc(s.get('pos_months'))} | {f(s.get('sharpe'), 2)} | "
          f"{f(s.get('up'))} / {f(s.get('down'))} / {f(s.get('flat'))} | {f(s.get('best_share'), 2) if s.get('best_share') is not None else 'n/a (total<0)'} | {f(s.get('r_wo_best'))} | "
          f"{pc(s.get('long_share'))} | {f(s.get('r_L'))} / {f(s.get('r_S'))} | {f(v['ctrl_mean'])} / {f(v['ctrl_p95'])} | "
          f"{sum(not x for x in v['strict'].values())}/7 missed | {sum(not x for x in v['solid'].values())}/5 missed |")
print("\n### Per-criterion misses (X = missed)\n")
keys = list(next(iter(R.values()))["strict"].keys()); sk = list(next(iter(R.values()))["solid"].keys())
print("| Config | Split | " + " | ".join(keys) + " | SOLID: " + " | ".join(sk) + " |")
print("|" + "---|" * (2 + len(keys) + len(sk)))
for k, v in R.items():
    c, sp = k.split("|")
    print(f"| {c} | {sp} | " + " | ".join("ok" if v["strict"][x] else "X" for x in keys) + " | " + " | ".join("ok" if v["solid"][x] else "X" for x in sk) + " |")
N = 3068981
emax = math.sqrt(2 * math.log(N))
print(f"\nDeflated-Sharpe note: with about {N:,} cumulative configurations, the expected maximum of N null t-stats is about {emax:.1f};"
      " a registered config would need t well above that before trial count is ignored. Here the registered set is 5,"
      " chosen from 754 FIT cells this round; Bonferroni over 5 x 2 splits needs t >= 2.58.")
