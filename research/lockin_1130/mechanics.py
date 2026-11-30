"""LOCKIN-1130 lock mechanics (PREREG Part 2) applied on one day's base book (engine.base_day output), plus the same
action at a given minute for the random-time control. Every function returns (new R per taken lot, weight per taken lot,
lot-minutes kept) for the lots in T (taken indices sorted by em). Decisions at minute t act at t + 1.
Educational only - not financial advice."""
import numpy as np
from engine import M0, M1


def first_cross(curve, X):
    w = np.flatnonzero(curve >= X - 1e-12)
    return int(w[0]) + M0 if len(w) else None


def lotmin(L, T, xm_new):
    return float(np.sum(np.maximum(xm_new - L.em[T], 0)))


def _be_scan(L, k, t, level=0.0):
    """stop at `level` (after-cost R) active from minute t+1; returns (R, exit minute)."""
    j0 = max(t + 1 - L.em[k], 0); j1 = min(L.xm[k] - L.em[k], L.n[k] - 1)
    if j0 > j1:
        return L.r[k], L.xm[k]
    a = L.adv(k)[j0:j1 + 1]
    h = np.flatnonzero(a <= level)
    if not len(h):
        return L.r[k], L.xm[k]
    j = j0 + int(h[0]); c = L.marks(k)[j]
    return (level if c >= level else c), L.em[k] + j


def act_block(L, T, t):
    """no entries at minutes >= t+1."""
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy()
    cut = L.em[T] >= t + 1
    R[cut] = 0; w[cut] = 0; xm[cut] = L.em[T][cut]
    return R, w, xm


def act_be(L, T, t):
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy()
    for i, k in enumerate(T):
        if L.em[k] <= t < L.xm[k] - 1 and L.mark_at(k, t) > 0:
            R[i], xm[i] = _be_scan(L, k, t, 0.0)
    return R, w, xm


def act_flatten(L, T, t, winners_only=None):
    """flatten open lots at t+1 (winners_only: only lots marked >= that at t); if winners_only is None also block entries."""
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy()
    for i, k in enumerate(T):
        if L.em[k] <= t and L.xm[k] > t + 1:
            if winners_only is not None and L.mark_at(k, t) < winners_only:
                continue
            R[i] = L.mark_at(k, t + 1); xm[i] = t + 1
        elif winners_only is None and L.em[k] >= t + 1:
            R[i] = 0; w[i] = 0; xm[i] = L.em[k]
    return R, w, xm


def L1(L, T, curve, X):
    t = first_cross(curve, X)
    return (act_block(L, T, t) if t is not None else (L.r[T].copy(), np.ones(len(T)), L.xm[T].astype(float))), t


def L2(L, T, curve, X):
    t = first_cross(curve, X)
    return (act_be(L, T, t) if t is not None else (L.r[T].copy(), np.ones(len(T)), L.xm[T].astype(float))), t


def L3_fire(curve, X, frac=0.5):
    armed = False; pk = -np.inf
    for i, v in enumerate(curve):
        pk = max(pk, v)
        if not armed and v >= X - 1e-12:
            armed = True
        if armed and v <= frac * pk + 1e-12:
            return i + M0
    return None


def L3(L, T, curve, X, frac=0.5):
    t = L3_fire(curve, X, frac)
    return (act_flatten(L, T, t) if t is not None else (L.r[T].copy(), np.ones(len(T)), L.xm[T].astype(float))), t


def T1(L, T, curve, clock):
    return act_flatten(L, T, clock, winners_only=0.5), clock


def P1(L, T, curve=None, _=None, trig=0.5):
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy(); touched = 0
    for i, k in enumerate(T):
        c = L.marks(k); j1 = L.xm[k] - L.em[k]
        hit = np.flatnonzero(c[: max(j1, 0)] >= trig)
        if not len(hit):
            continue
        j = int(hit[0]); touched += 1
        v1 = L.r[k] if j + 1 >= j1 else c[min(j + 1, len(c) - 1)]
        v2, x2 = _be_scan(L, k, L.em[k] + j + 1, 0.0) if j + 2 <= j1 else (L.r[k], L.xm[k])
        R[i] = 0.5 * v1 + 0.5 * v2; xm[i] = 0.5 * (L.em[k] + j + 1) + 0.5 * x2
    return (R, w, xm), touched


def _closed_at(L, idx, wts, t):
    s = 0.0
    for k, ww in zip(idx, wts):
        if L.xm[k] <= t:
            s += ww * L.r[k]
    return s


def H1(L, T, curve, X):
    t = first_cross(curve, X)
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy()
    if t is None:
        return (R, w, xm), None
    pre = [k for k in T if L.em[k] <= t]; post = []
    for i, k in enumerate(T):
        if L.em[k] <= t:
            continue
        m = L.em[k]
        banked = _closed_at(L, pre, [1.0] * len(pre), m) + _closed_at(L, post, [1.0] * len(post), m)
        nopen = sum(1 for q in post if L.xm[q] > m)
        if nopen + 1 <= banked:
            post.append(k)
        else:
            R[i] = 0; w[i] = 0; xm[i] = L.em[k]
    return (R, w, xm), t


def H2(L, T, curve=None, _=None, start=600):
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy()
    for i, k in enumerate(T):
        if L.em[k] < start:
            continue
        closed = sum(w[q] * L.r[T[q]] for q in range(i) if L.xm[T[q]] <= L.em[k])
        if not closed > 0:
            w[i] = 0.5; R[i] = 0.5 * L.r[k]
    return (R, w, xm), None


def S1(L, T, curve, X, share=0.8):
    t = first_cross(curve, X)
    R = L.r[T].copy(); w = np.ones(len(T)); xm = L.xm[T].astype(float).copy()
    if t is None:
        return (R, w, xm), None
    kept = np.ones(len(T), bool)
    for i, k in enumerate(T):
        if L.em[k] <= t:
            continue
        m = L.em[k]
        op = [T[q] for q in range(i) if kept[q] and L.xm[T[q]] > m]
        if op:
            same = sum(1 for q in op if L.side[q] == L.side[k])
            if same / len(op) >= share:
                kept[i] = False; R[i] = 0; w[i] = 0; xm[i] = L.em[k]
    return (R, w, xm), t
