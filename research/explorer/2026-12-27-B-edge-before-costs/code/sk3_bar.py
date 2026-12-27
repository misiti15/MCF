"""B16 skeptic 3: recount verdicts, half-height cost bar, variants summary. POST HOC. Reads results csv only. Educational only - not financial advice."""
from pathlib import Path
import numpy as np, pandas as pd
R = Path(__file__).resolve().parents[1] / "results"; pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)
K = ["ev", "dir", "min"]; m = pd.read_csv(R / "main.csv"); r = pd.read_csv(R / "recent.csv")
print("with placebo:", m.verdict.str[:9].value_counts().to_dict()); m = m[m.ev > 0]; r = r[r.ev > 0]; print("112 cells:", m.verdict.value_counts().to_dict())
x = m.merge(r, on=K, suffixes=("", "_r")); vm, vr = (pd.read_csv(R / f"sk3_variants_{g}.csv") for g in ("old", "new"))
s = np.sign(x.move); same = s == np.sign(x.move_r); print("same sign both periods", same.sum(), "of 112; negative MAIN", (x.move < 0).sum(), "RECENT", (x.move_r < 0).sum())
def rule(k):
    """the study's MAIN survival rule and its RECENT PROMISING conditions with cost x k"""
    c, cd, cr, cdr = x.cost * k, x.cost_day * k, x.cost_r * k, x.cost_day_r * k
    a = (x.t.abs() > x.crit) & (x.move.abs() > cd) & (s * x.trade_avg > c) & (s * x.excess_t >= 2) & (s * x.excess > cd)
    b = a & (s * x.move_r > cdr) & (s * x.trade_avg_r > cr) & (s * x.excess_r > cdr) & (s * x.late_r > cdr); ro = (x[["lo", "hi", "excess_lo", "excess_hi"]].abs().max(axis=1) < cd) & (x.trade_avg.abs() < c); return a, b, ro
for k in (1, .75, .5, .25):
    a, b, ro = rule(k); print(f"cost x{k}: survive MAIN {a.sum()}, of those repeat RECENT {b.sum()}, ruled out {ro.sum()}, undecided {112 - a.sum() - (ro & ~a).sum()}"); print("   ", [f"E{q.ev:02d} {q['dir']} {q['min']}" + ("*" if b[i] else "") for i, q in x[a].iterrows()] if a.sum() < 25 else "")
for bar in (3.5, 7):
    a = same & (x.move.abs() > bar) & (x.move_r.abs() > bar); ev = a & (s * x.trade_avg > bar) & (s * x.trade_avg_r > bar); ex = a & (s * x.excess > bar) & (s * x.excess_r > bar); lt = a & (s * x.late > bar) & (s * x.late_r > bar); al = ev & ex & lt
    print(f"bar {bar}: same sign both periods {a.sum()}, + event average {ev.sum()}, + excess {ex.sum()}, + one bar later {lt.sum()}, all {al.sum()}; |day t|>=2 both {(a & (x.t.abs() >= 2) & (x.t_r.abs() >= 2)).sum()}; luck line both {(a & (x.t.abs() > x.crit) & (x.t_r.abs() > x.crit_r)).sum()}; fades {(a & (s < 0)).sum()}")
    print(x[a][K + ["move", "t", "trade_avg", "excess", "late", "move_r", "t_r", "trade_avg_r", "excess_r", "late_r"]].round(1).to_string() if bar == 3.5 else "")
for n, v in (("MAIN", vm), ("RECENT", vr)):
    p = v.pivot(index=K, columns="test", values="move"); t = v.pivot(index=K, columns="test", values="day_t"); big = p.open.abs() > 3.5; print(n, "cells |open|>3.5:", big.sum()); print(pd.DataFrame({"neg_cells": (p < 0).sum(), "mean_move": p.mean(), "kept_vs_open(big cells)": (p[big].mul(np.sign(p.open[big]), axis=0)).mean() / p.open[big].abs().mean(), "t<=-2": (t <= -2).sum(), "t>=2": (t >= 2).sum()}).round(2).to_string())
    for h in (15, 60): q = p.xs(h, level="min"); print("  ", h, "min mean of 28:", q.mean().round(2).to_dict())
    q = v[(v.ev.isin([5, 10])) & (v["dir"] == "down")]; print(q.pivot(index=K, columns="test", values="move").round(1).to_string()); print(q.pivot(index=K, columns="test", values="day_t").round(1).to_string()); print(q[q.test.isin(["open", "excess", "typ_both"])].pivot(index=K, columns="test", values="event_avg").round(1).to_string())
