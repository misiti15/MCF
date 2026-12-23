"""E3: numba compile cost of the K1 kernel in a fresh process. args: tree. Educational only."""
import time, os, sys, json
sys.path.insert(0, sys.argv[1])
import numpy as np
t = time.perf_counter()
from mcf.research.generator import screen as S
t_imp = time.perf_counter() - t
from mcf.research.generator.spec import Spec
rng = np.random.default_rng(0)
n = 200000
sd = np.sort(rng.integers(0, 5000, n)).astype(np.int32)
base = np.arange(0, n, 2, dtype=np.int64)
cols4 = tuple(rng.integers(0, 30000, n).astype(np.uint16) for _ in range(4))
out = {"import_s": round(t_imp, 3)}
for k in (1, 2, 3, 4):
    cols = cols4[:k]; ops = np.zeros(k, np.int64); ths = np.full(k, 1.0, np.float32)
    t = time.perf_counter(); S._first_hits(base, sd, cols, ops, ths, S._F16); a = time.perf_counter() - t
    t = time.perf_counter(); S._first_hits(base, sd, cols, ops, ths, S._F16); b = time.perf_counter() - t
    out[f"conds{k}"] = {"first_call_s": round(a, 3), "second_call_s": round(b, 4)}
out["total_first_s"] = round(sum(v["first_call_s"] for k, v in out.items() if k.startswith("conds")), 3)
print(json.dumps(out))
