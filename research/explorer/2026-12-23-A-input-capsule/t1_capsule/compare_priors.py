"""Which symbols' priors differ between two builds (check of a rebuild). usage: compare_priors.py <W> <dirA> <dirB>. Educational only - not financial advice."""
import pickle, sys, os
from pathlib import Path
import numpy as np
W = Path(sys.argv[1]); sys.path.insert(0, str(W / "wt"))
def same(a, b):
    for k, v in vars(a).items():
        w = getattr(b, k)
        if v is None or w is None:
            if v is not w: return False
        elif hasattr(v, "equals"):
            if not v.equals(w): return False
        elif not np.array_equal(np.asarray(v, float), np.asarray(w, float), equal_nan=True): return False
    return True
for f in sorted((W / sys.argv[2]).glob("2026-??-??.pkl")):
    a, b = pickle.loads(f.read_bytes()), pickle.loads((W / sys.argv[3] / f.name).read_bytes()); print(f.stem, len(a), len(b), "differ:", sorted(s for s in set(a) | set(b) if s not in a or s not in b or not same(a[s], b[s])))
