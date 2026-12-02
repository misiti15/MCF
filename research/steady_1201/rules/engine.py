"""STEADY-1201 rules: numba evaluation of one combo on one block's rows. Educational only - not financial advice."""
import numpy as np
from numba import njit


@njit(cache=True)
def run(lo, hi, mlo, mhi, R, XB, date, sym, k, allowed, dmap, nd, want_idx):
    S = np.zeros(nd); N = np.zeros(nd, np.int64)
    idx = np.empty(len(R) if want_idx else 1, np.int64); ni = 0
    cs = -1; cd = -1; nxt = -1
    for i in range(len(R)):
        if (lo[i] & mlo) != mlo or (hi[i] & mhi) != mhi or not allowed[i]:
            continue
        if sym[i] != cs or date[i] != cd:
            cs = sym[i]; cd = date[i]; nxt = -1
        if k[i] < nxt:
            continue
        r = R[i]
        if r != r:
            continue
        d = dmap[date[i]]
        S[d] += r; N[d] += 1; nxt = XB[i]
        if want_idx:
            idx[ni] = i; ni += 1
    return S, N, idx[:ni]


def stats(S, N):
    n = N.sum()
    if n < 3:
        return dict(n=int(n), avg=np.nan, t=np.nan, tpd=n / len(S), green=0.0)
    m = S.sum() / n
    e = S - m * N
    se = np.sqrt((e ** 2).sum()) / n
    # numerical guard (bug fix after run 1): with trades on a single day e == 0 up to rounding and t exploded to 1e16
    ok = (N > 0).sum() >= 2 and se > 1e-9 * max(1.0, abs(m))
    return dict(n=int(n), avg=float(m), t=float(m / se) if ok else np.nan, tpd=float(n / len(S)),
                green=float((S > 0).mean()))
