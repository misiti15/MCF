"""B17 tests on made-up data. B16_DATA=<any dir> MCF_ROOT=<trunk> python test_b17.py paths|parity|null|labels. Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "2026-12-27-B-edge-before-costs/code")]
import score as C
def one(bars, side=1, stop=1., tgt=np.inf, atr=1., k=9):
    from stops import walk
    o, h, l, c = (np.full((3, 78), np.nan) for _ in range(4))
    o[0, :], h[0, :], l[0, :], c[0, :] = 100, 100, 100, 100; o[1, 0] = 90.
    for j, b in bars.items(): o[0, j], h[0, j], l[0, j], c[0, j] = b
    m = np.full((3, 78), 50.); return walk(o, h, l, c, m, m, np.array([0]), np.array([k]), np.array([side]), np.array([atr]), stop, tgt)[0]
def paths():
    N = (np.nan,) * 4
    assert list(one({})[1:4]) == [100, 77, 0]; r = one({10: (100, 100, 98.9, 99)}); assert list(r[1:4]) == [99, 10, 2]                      # entry bar can stop
    assert one({9: (100, 100, 90, 95)})[3] == 0                                                                                           # decision bar ignored
    assert list(one({12: (98, 98.5, 97, 98)})[1:4]) == [98, 12, 2] and list(one({12: (102, 103, 101.5, 102)}, side=-1)[1:4]) == [102, 12, 2]  # gaps
    assert list(one({12: (102.5, 102.6, 98.5, 99)}, tgt=2.)[1:4]) == [102, 12, 1]; r = one({12: (100, 102.6, 98.5, 99)}, tgt=2.); assert list(r[1:5]) == [99, 12, 2, 1]
    r = one({77: N}); assert r[1] == 90 and r[7] == 1 and r[3] == 2; assert one({77: (98, 98, 98, 98)})[3] == 2; assert np.isnan(one({10: N})[0])
    e = pd.DataFrame(dict(cent=[2.], gap3=[False], k=[20], kH25=[0], kH50=[2], kH100=[0], kT25=[1], kT50=[0], kT100=[0])); c = C.costs(e); assert abs(c["H", "25"][0] - 6.4) < 1e-9 and abs(c["H", "50"][0] - 8.4) < 1e-9 and abs(c["T", "25"][0] - 4.4) < 1e-9 and abs(C.costs(e, "lr8")["H", "50"][0] - 5.4) < 1e-9
    print("paths ok")
def parity():
    """short, hold exit, 0.25 ATR: same exit price as B13's path() in nx mode on random walks (known differences: target order, bar 77, missing prints)"""
    os.environ.setdefault("B13_DATA", os.environ["B16_DATA"]); sys.path.insert(0, str(H.parents[1] / "2026-12-26-B-tradable-shorts/code")); from build import path; from stops import walk
    g = np.random.default_rng(1); n = 4000; s = np.cumsum(g.normal(0, .1, (n, 78, 6)).reshape(n, -1), 1).reshape(n, 78, 6) + 100; o, c, h, l = s[:, :, 0], s[:, :, -1], s.max(2), s.min(2); o[:, 1:] += g.normal(0, .05, (n, 77)); h, l = np.maximum(h, o), np.minimum(l, o); k = g.integers(4, 60, n); m = np.full((n, 78), 50.)
    a = walk(o, h, l, c, m, m, np.arange(n), k, -np.ones(n, np.int64), np.full(n, 2.), .25, np.inf); tod = np.tile([(570 + 5 * (j + 1)) // 60 * 100 + (570 + 5 * (j + 1)) % 60 for j in range(78)], n); ent = np.arange(n) * 78 + k; f = lambda x: x.ravel().astype(float)
    G, _, K, E = path(f(o), f(h), f(l), f(c), tod, np.arange(n) * 78 + 76, ent, np.full(n, .5), np.ones(n), np.ones(n), 0., 1., 0., True) if False else path(f(o), f(h), f(l), f(c), tod, np.repeat(np.arange(n) * 78 + 76, 78), ent, np.full(n, .5), np.ones(n), np.ones(n), 0., 1., 0., True)
    x = K == 2; assert ((a[:, 3] == 2) >= x).all() and np.allclose((a[x, 0] - a[x, 1]) / .5, G[x]) and np.allclose(a[:, 0], E); y = ~x & (a[:, 3] == 0); assert np.allclose(a[y, 1], o[y, 77]); print("parity ok", x.sum(), "stops,", int(((a[:, 3] == 2) & ~x).sum()), "extra stops at the 15:55 open")
def fake(seed, plant=0., T=500, clump=False):
    """made-up trades with no stop effect (martingale paths, cost 0) unless planted (bp, wide stops)"""
    g = np.random.default_rng(seed); n = 24000; w = g.exponential(1, T) if clump else np.ones(T); d = g.choice(T, n, p=w / w.sum()); src = g.choice([0, 1, 2], n, p=[.6, .1, .3]).astype("i1"); fam = np.where(src == 0, g.choice([11, 10, 131, 151, 100, 60], n), np.where(src == 1, g.integers(0, 4, n), 0)); st = np.where(src == 1, 1, g.choice([-1, 1], n)); e = pd.DataFrame(dict(d=d, src=src, fam=fam, style=st, side=np.where(src == 0, st * np.where(fam % 10, 1, -1), st), k=g.integers(3, 60, n), atrbp=g.uniform(150, 500, n), cent=0., gap3=False)); mk = g.normal(0, .3 / 60 ** .5, (T, 60))[d]          # shared market shocks, fresh every step (a constant daily drift would be real momentum, not a null)
    st_ = np.cumsum(g.normal(0, .12, (n, 60)) + mk * e.side.to_numpy()[:, None], 1).astype("f4")
    for s, a in C.TAG.items():
        hit = st_ <= -a; i = np.where(hit.any(1), hit.argmax(1), 59); r = st_[np.arange(n), i]
        for x in C.X: e[f"g{x}{s}"] = r * e.atrbp + (plant if s != "25" else 0); e[f"h{x}{s}"] = e[f"g{x}{s}"]; e[f"k{x}{s}"] = np.where(hit.any(1), 2, 0)
    lab = C.prep(e, np.array(["a", "b", "c", "d"])); return e, T, lab, g.random(T) > .5
def run(seed, **kw):
    e, T, lab, up = fake(seed, **kw); W = C.draws(T, seed); C.CO = {k: np.zeros(len(e)) for k in [(x, s) for x in C.X for s in C.TAG]}; o, pk = C.table(e, T, C.CO, W, up, lab); a = C.answer(pk); t = o[o.eligible & (o.c >= 100) & (o.stop > .25)]; return (t.effect_t.abs() > t.crit_B).any(), (t.day_t > t.crit_R).any(), (a.price_bp.abs() > a.crit * a.se).any(), a
def null():
    from multiprocessing import Pool
    from functools import partial
    C.NB = 500
    with Pool(4) as p:
        for cl in (False, True): r = p.map(partial(run, clump=cl), range(120)); print("clumped" if cl else "even", "false alarms: any stop effect %.1f%%, any net R %.1f%%, any overall row %.1f%%" % tuple(100 * np.mean([q[j] for q in r]) for j in range(3)))
        r = p.map(partial(run, plant=15.), range(200, 212)); print("planted +15 bp found overall:", np.mean([(q[3][q[3].what == "events"].lo > 0).all() for q in r]))
def labels():
    from types import SimpleNamespace as S
    f = lambda lo, hi, a=1., b=1., c=1.: C.label(S(what="events", lo=lo, hi=hi, price_nospy=a, up_days=b, down_days=c)); assert f(1, 5) == "BETTER" and f(.5, 1.5) == "BETTER, too small to matter" and f(-1, 1) == "NO MATERIAL DIFFERENCE" and f(-1, 5) == "UNCLEAR" and f(-5, -1) == "WORSE" and f(1, 5, c=-1) == "UNCLEAR"
    base = dict(netR=.1, day_eq=.1, wo_best=.1, best_share=.1, effect_bp=5, dR=.1, up_days=.1, down_days=.1, vs_random=.1, p_effect=.01, exit="H", stop=1.); o = pd.DataFrame([base | dict(c=110, p=.001), base | dict(c=131, p=.04), base | dict(c=150, p=.03, netR=-.1), base | dict(c=10003, p=.001)]); q = C.confirm(o, [dict(c=c, exit="H", stop=1.) for c in (110, 131, 150, 10003)]).set_index("c").label; assert dict(q) == {110: "PASS", 131: "PROMISING", 150: "DID NOT REPEAT"}, dict(q); print("labels ok")
if __name__ == "__main__": globals()[sys.argv[1]]()
