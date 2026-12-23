"""Prototype: exact-identity faster generator screen (track compute r1). Educational only - not financial advice.
V1 'winidx': cache row indices per (window, min_adv) once per panel; evaluate the context condition only on those rows
(float16 compare, same threshold np.float16(v)) instead of on all ~30M rows. Same ascending idx -> identical results."""
import numpy as np
from mcf.research.generator import screen as S
from mcf.research.generator.spec import CONTEXT, WINDOWS

def _base(P, window, min_adv):
    c = P.__dict__.setdefault("_winidx", {})
    k = (window, float(min_adv))
    if k not in c:
        lo, hi = WINDOWS[window]
        tod = P.a["tod"]
        c[k] = np.flatnonzero((tod >= lo) & (tod <= hi) & (P.a["adv20"] >= min_adv)).astype(np.int64)
    return c[k]

def prebuild(P):
    from mcf.research.generator.spec import ADV_FLOORS
    for w in WINDOWS:
        for a in ADV_FLOORS:
            _base(P, w, a)

def spec_mask_idx(P, spec):
    idx = _base(P, spec.window, spec.min_adv)
    for c in spec.conds:
        if c[0] in CONTEXT:
            idx = idx[S._cmp(P.a[c[0]][idx], c[1], np.float16(c[2]))]
    for c in spec.conds:
        if c[0] in CONTEXT:
            continue
        idx = idx[S._cmp(P.a[c[0]][idx].astype(np.float32), c[1], np.float32(np.float16(c[2])))]
        if not len(idx):
            break
    return idx

def install():
    S.spec_mask_idx = spec_mask_idx
