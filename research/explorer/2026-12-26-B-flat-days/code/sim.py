"""B14 Part 3: B13's 5-minute path (label E4) with a mirrored long side and an end bar. Entry = open of bar kc+1 (c+5 min), stop first inside a bar, gaps through fill at the open, target exactly at its level.
Cost as B13: (raw cent + 1 bp) per leg, entry leg x the time-of-day multiple, two more cents on a stop, x3 when |gap| >= 20%, + 1.4 bp fees / borrow + 3 bp on stops (at least as strict as LR8). `python sim.py` = parity check against B13's own function. Educational only - not financial advice."""
import os, sys
from pathlib import Path
import numba, numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from mcf.research.generator.data import _mult
EXITS = {"s25_60m": (.25, 0., 0), "s50_60m": (.5, 0., 0), "s25_1R": (.25, 1., 1), "s50_1R": (.5, 1., 1)}            # stop in daily ATR, target in R, 0 = 60-minute exit / 1 = flat 15:55
@numba.njit(cache=True)
def path2(o, h, l, c, i, t, k0, kend, side, R, cent, tier):
    """o..c [symbol, day, bar]; k0 = entry bar, kend = last bar (exit at its close). Returns gross R, cost R, exit kind (0 time, 1 target, 2 stop)"""
    n = len(i); G = np.full(n, np.nan); C = np.full(n, np.nan); K = np.zeros(n, np.int8); up = R[1]
    for q in range(n):
        a, b, s, r = i[q], t[q], side[q], R[0][q]; e = o[a, b, k0[q]]
        if not (r > 0) or not (e > 0): continue
        stop = e - s * r; tgt = e + s * up[0] * r; x = np.nan; k = 0; last = e
        for j in range(k0[q], kend[q] + 1):
            if not np.isfinite(c[a, b, j]): continue
            lo, hi = l[a, b, j], h[a, b, j]; last = c[a, b, j]
            if (s > 0 and lo <= stop) or (s < 0 and hi >= stop):
                x = min(stop, o[a, b, j]) if s > 0 else max(stop, o[a, b, j]); k = 2; break
            if up[0] > 0 and ((s > 0 and hi >= tgt) or (s < 0 and lo <= tgt)): x = tgt; k = 1; break
        if k == 0: x = last
        u = .01 * cent[q]; G[q] = s * (x - e) / r; m = _mult((570 + 5 * k0[q]) // 60 * 100 + (570 + 5 * k0[q]) % 60)
        xc = 0. if k == 1 else u + x * 1e-4 + (2 * u if k == 2 else 0.); C[q] = tier[q] * ((u + e * 1e-4) * m + xc) / r + e * (1.4e-4 + (3e-4 if k == 2 else 0.)) / r; K[q] = k
    return G, C, K
def run(ev, cube, exit_):
    """ev = rows with i, t (day row in the CUBE), k0, side, atr (split-adjusted $), pf, gap. Returns gross R, cost R, exit kind"""
    f, up, late = EXITS[exit_]; k0 = ev.k0.to_numpy(np.int64); r = (f * ev.atr).to_numpy(np.float64)
    return path2(*[cube[n] for n in "ohlc"], ev.i.to_numpy(np.int64), ev.tc.to_numpy(np.int64), k0, np.full(len(ev), 76) if late else k0 + 11, ev.side.to_numpy(np.int64), (r, np.full(1, up)), (1 / ev.pf).to_numpy(np.float64), np.where(ev.gap.abs() >= .2, 3., 1.))
if __name__ == "__main__":
    os.environ.setdefault("MCF_ROOT", str(Path(__file__).resolve().parents[4])); os.environ.setdefault("B13_DATA", "/tmp"); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "2026-12-26-B-tradable-shorts/code"))
    from build import path
    g = np.random.default_rng(1); N = 20000; w = 50 * np.exp(np.cumsum(g.normal(0, .002, (N, 79)), 1)); o, c = w[:, :-1] * (1 + g.normal(0, .0005, (N, 78))), w[:, 1:]; h, l = np.maximum(o, c) * (1 + abs(g.normal(0, .001, (N, 78)))), np.minimum(o, c) * (1 - abs(g.normal(0, .001, (N, 78))))
    tod = np.tile([(570 + 5 * (b + 1)) // 60 * 100 + (570 + 5 * (b + 1)) % 60 for b in range(78)], N); k0 = g.integers(13, 62, N); R = np.full(N, .5); base = np.arange(N) * 78
    for up, kend in ((1., np.full(N, 76)), (0., k0 + 11)):
        end = np.repeat(base + kend, 78); G, C, K, E = path(o.ravel(), h.ravel(), l.ravel(), c.ravel(), tod, end, base + k0 - 1, R, np.ones(N), np.ones(N), up, 1., 0., True)
        A = path2(o[:, None], h[:, None], l[:, None], c[:, None], np.arange(N), np.zeros(N, int), k0, kend, np.full(N, -1), (R, np.full(1, up)), np.ones(N), np.ones(N)); extra = E * (1.4e-4 + np.where(K == 2, 3e-4, 0)) / R
        print("short: gross diff", np.nanmax(abs(G - A[0])), "kind diff", (K != A[2]).sum(), "cost diff (B13 adds its bps later)", np.nanmax(abs(C + extra - A[1])))
        m = 100 - np.stack([o, l, h, c]); B = path2(*[x[:, None] for x in (m[0], m[1], m[2], m[3])], np.arange(N), np.zeros(N, int), k0, kend, np.ones(N, int), (R, np.full(1, up)), np.ones(N), np.ones(N)); print("long on mirrored prices: gross diff", np.nanmax(abs(B[0] - A[0])), "kind diff", (B[2] != A[2]).sum())
