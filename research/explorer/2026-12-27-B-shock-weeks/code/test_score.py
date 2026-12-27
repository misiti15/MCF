"""Planted-data checks of score.tests. Educational only - not financial advice."""
import numpy as np, pandas as pd, score
g = np.random.default_rng(0); n = 400; NB = 39
def day(plant):
    """flat prices except the planted jumps {(stock mask, bar): return at that bar's open->close}"""
    c = np.full((n, NB), 100.); o = c.copy(); 
    for k, b, r in plant: c[k, b:] *= 1 + r; o[k, b + 1:] *= 1 + r
    return o, c
e = pd.DataFrame(dict(beta=np.ones(n), braw=np.linspace(.1, 2, n), rc=100., etb=True, prev=np.linspace(-.05, .05, n), prevm=0., gap=np.linspace(-.05, .05, n), gapm=0.)); I = np.full((2, NB), 100.)
lo = np.arange(n) < 40; hi = np.arange(n) >= 360; T = score.T
# the 40 weakest until 11:00 bounce 1% at noon; the 40 strongest fall 1% at noon
o, c = day([(lo, 5, -.02), (hi, 5, .02), (lo, 15, .01), (hi, 15, -.01)]); r = score.tests(o, c, e, (I, I)); assert abs(r["S1"][0] - .01) < 1e-9 and r["S1"][1] > 0 and r["S1"][2] > 0, r["S1"]
# S5 follows: strongest by 15:00 rise 1% at 15:20, weakest fall 1%
o, c = day([(lo, 5, -.02), (hi, 5, .02), (hi, 35, .01), (lo, 35, -.01)]); r = score.tests(o, c, e, (I, I)); assert abs(r["S5"][0] - .01) < 1e-9 and abs(r["S5"][1] - .01) < 1e-9 and abs(r["S5"][2] - .01) < 1e-9, r["S5"]
# S2, S3, S4 use the ranking known before 10:00: low names +1% at 10:00 bar
o, c = day([(lo, 3, .01)]); r = score.tests(o, c, e, (I, I)); assert all(abs(r[k][1] - .01) < 1e-9 and abs(r[k][2]) < 1e-9 for k in ("S2", "S3", "S4")), r
# a move in the 15:50 bar (after the exit) or before the entry changes nothing
o, c = day([(lo, 38, .05), (hi, 2, .05)]); r = score.tests(o, c, e, (I, I)); assert abs(r["S2"][0]) < 1e-9 and abs(r["S4"][0]) < 1e-9
# index: +1% by 11:00 then +1% at noon -> I1 sees both after 10:00, I2 follows
m = np.full((2, NB), 100.); mo = m.copy(); m[:, 5:] *= 1.01; mo[:, 6:] *= 1.01; m[:, 15:] *= 1.01; mo[:, 16:] *= 1.01; o, c = day([]); r = score.tests(o, c, e, (mo, m)); assert abs(r["I1"][0] - .0201) < 1e-9 and abs(r["I2"][0] - .01) < 1e-9 and abs(r["I3"][0]) < 1e-9
# a stock that moves only with SPY (beta 1) has no hedged return
o, c = day([(np.ones(n, bool), 5, .01), (np.ones(n, bool), 15, .01)]); r = score.tests(o, c, e, (mo, m)); assert max(abs(r[k][0]) for k in ("S1", "S2", "S3", "S4", "S5")) < 1e-9
print("score tests ok; cost example", {k: round(v[3], 2) for k, v in r.items()})
