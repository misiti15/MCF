"""Prototype V2 'fused': one numba pass per spec over the cached (window, min_adv) rows. Every condition is checked
per row on the exact float32 value of the stored float16 (65536-entry lookup table, NaN -> comparison False as numpy),
threshold float32(float16(v)) as the original; the first passing row of each symbol-day is emitted and the rest of
that symbol-day is skipped. Returns the same ascending first-row idx as first_rows(sd, spec_mask_idx(...)).
Educational only - not financial advice."""
import numba
import numpy as np
from mcf.research.generator import screen as S
from mcf.research.generator.spec import CONTEXT
from fastscreen import _base, prebuild as _pb1

LUT = np.arange(65536, dtype=np.uint16).view(np.float16).astype(np.float32)
OPS = {"<=": 0, "<": 1, ">=": 2, ">": 3, "==": 4}

@numba.njit(cache=True)
def _pass(v, op, th):
    if op == 0:
        return v <= th
    if op == 1:
        return v < th
    if op == 2:
        return v >= th
    if op == 3:
        return v > th
    return v == th

@numba.njit(cache=True)
def _kernel(base, sd, cols, ops, ths, lut):
    n = base.shape[0]
    out = np.empty(n, np.int64)
    m = 0
    nc = len(cols)
    skip_sd = -1
    for q in range(n):
        i = base[q]
        s = sd[i]
        if s == skip_sd:
            continue
        ok = True
        for c in range(nc):
            if not _pass(lut[cols[c][i]], ops[c], ths[c]):
                ok = False
                break
        if ok:
            out[m] = i
            m += 1
            skip_sd = s
    return out[:m]

_COLS = {}

def _u16(P, name):
    a = P.a[name]
    return a.view(np.uint16)

def spec_mask_idx(P, spec):
    base = _base(P, spec.window, spec.min_adv)
    # order: context first, then stock conditions in spec order (order does not change an AND; kept as original)
    cs = [c for c in spec.conds if c[0] in CONTEXT] + [c for c in spec.conds if c[0] not in CONTEXT]
    cols = tuple(P.a[c[0]].view(np.uint16) for c in cs)
    ops = np.array([OPS[c[1]] for c in cs], np.int64)
    ths = np.array([np.float32(np.float16(c[2])) for c in cs], np.float32)
    return _kernel(base, P.sd, cols, ops, ths, LUT)

def prebuild(P):
    _pb1(P)

def install():
    S.spec_mask_idx = spec_mask_idx
