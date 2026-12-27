"""B16 skeptic 3: Holm test of E10 DOWN under lower bars, with B14 plunges out; higher bars; up / down and event-average split of the reversal. POST HOC. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent)); import score
RES = score.RES; K = ["ev", "dir", "min"]; e = score.load("new", "RECENT"); cal = sorted(e.date.unique()); O = []
for tag, g in (("all", e), ("no_plunge", e[~(e.plunge > 0)])):
    g = g[(g.ev == 10) & (g.dir == -1)]
    for h in (60, 120):
        r = dict(test=tag, min=h, n=len(g))
        for a, c in (("move", "h"), ("excess", "x"), ("late", "d")):
            y = score.days(g, f"{c}{h}")[(10, -1)].reindex(cal).to_numpy(); m, t, n = score.ts(y); r |= {a: m, a + "_t": t, "days": n}
            if a == "move": q = np.sort(-y[np.isfinite(y)])[::-1]; r |= dict(p=score.boot_p(y, -1), wo_best=-q[1:].mean(), best_share=q[0] / q.sum(), event_avg=g[f"h{h}"].mean(), cost=g.cost.mean())
        O.append(r)
o = pd.DataFrame(O).round(4); o.to_csv(RES / "sk3_lowbar_e10.csv", index=False); print(o.T.to_string())
m = pd.read_csv(RES / "main.csv"); m = m[m.ev > 0]; s = np.sign(m.move)
for k in (1, 1.25, 1.5, 2): 
    c, cd = m.cost * k, m.cost_day * k; a = (m.t.abs() > m.crit) & (m.move.abs() > cd) & (s * m.trade_avg > c) & (s * m.excess_t >= 2) & (s * m.excess > cd); ro = (m[["lo", "hi", "excess_lo", "excess_hi"]].abs().max(axis=1) < cd) & (m.trade_avg.abs() < c); print("bar x", k, "survive", a.sum(), "ruled out", ro.sum(), "undecided", 112 - a.sum() - (ro & ~a).sum())
for f in ("old", "new"):
    v = pd.read_csv(RES / f"sk3_variants_{f}.csv"); v = v[v["min"] == 60]; print(f, "60 min, mean of 14 cells\n", v.pivot_table(index="test", columns="dir", values=["move", "event_avg"]).round(2).to_string())
    print(v[v.test == "open"].event_avg.pipe(lambda x: (x < 0).sum()), "of 28 event averages negative")
