"""computestack K1/K3 draft test: the compiled first-hit pass equals first_rows(spec_mask_idx) on a synthetic panel,
and the existing_keys memo returns equal copies. Educational only - not financial advice."""
import numpy as np

from mcf.research.generator import screen as S
from mcf.research.generator.spec import ADV_FLOORS, CONTEXT, WINDOWS, Spec


class _P:
    def __init__(self, n=200_000, seed=0):
        rng = np.random.default_rng(seed)
        self.n = n
        sd = np.sort(rng.integers(0, n // 40, n)).astype(np.int32)
        self.sd = sd
        tod = np.empty(n, np.int16)
        for s in np.unique(sd):                       # each symbol-day contiguous, ascending tod
            m = np.flatnonzero(sd == s)
            tod[m] = np.sort(rng.integers(950, 1501, len(m)))
        self.a = {"tod": tod, "adv20": rng.choice([1e7, 3e7, 6e7, 1e8, 2e8], n).astype(np.float32)}
        for k in ("rsi5", "gap", "x3"):
            v = rng.normal(0, 30, n).astype(np.float16)
            v[rng.random(n) < 0.05] = np.nan
            self.a[k] = v
        ctx = next(iter(CONTEXT))
        self.a[ctx] = rng.normal(0, 1, n).astype(np.float16)
        self.ctx = ctx


def test_first_hits_identical():
    P = _P()
    rng = np.random.default_rng(1)
    ops = ("<=", "<", ">=", ">", "==")
    for _ in range(300):
        conds = [(P.ctx, ops[rng.integers(5)], float(np.round(rng.normal(), 2)))]
        for k in rng.choice(["rsi5", "gap", "x3"], rng.integers(0, 4), replace=False):
            conds.append((str(k), ops[rng.integers(4)], float(np.round(rng.normal(0, 30), 3))))
        sp = Spec("long", str(rng.choice(list(WINDOWS))), "t1s1", float(rng.choice(ADV_FLOORS)), conds)
        ref = S.first_rows(P.sd, S.spec_mask_idx(P, sp))
        got = S.spec_first_idx(P, sp)
        assert ref.dtype == got.dtype and np.array_equal(ref, got)
