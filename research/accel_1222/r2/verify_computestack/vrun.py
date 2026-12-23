import os, sys, time, json, hashlib
os.environ.setdefault("NUMBA_NUM_THREADS", "1")
tree, out = sys.argv[1], sys.argv[2]
months = sys.argv[3].split(",")
sys.path.insert(0, tree)
import numpy as np
from mcf.research.generator import apply as A, screen as S, data as D
def dig(o):
    def df(x):
        if isinstance(x, np.ndarray): return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
        if isinstance(x, np.integer): return int(x)
        if isinstance(x, np.floating): return repr(float(x))
        return str(x)
    return hashlib.sha256(json.dumps(o, sort_keys=True, default=df).encode()).hexdigest()
la = os.getloadavg()
t = time.time(); P = D.load(workers=1, months=months, log=lambda m: None); load_s = time.time() - t
ph = {k: hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest() for k, v in sorted(P.a.items())}
for k in ("sd", "day", "sym_codes", "split"): ph[k] = hashlib.sha256(np.ascontiguousarray(getattr(P, k)).tobytes()).hexdigest()
ph["days"] = dig([str(x) for x in P.days]); ph["sym_names"] = dig([str(x) for x in P.sym_names])
cap = {}; T = {}
S.existing_keys = lambda *a, **k: ({}, [])
for nm in ("screen", "pick", "rank"):
    f = getattr(S, nm)
    def w(*a, _f=f, _n=nm, **k):
        t0 = time.perf_counter(); r = _f(*a, **k); T[_n] = T.get(_n, 0) + time.perf_counter() - t0; cap[_n] = r; return r
    setattr(S, nm, w)
ev = S.evaluate; pe = []
def evw(P_, s, keep_keys=False):
    t0 = time.perf_counter(); r = ev(P_, s, keep_keys)
    if keep_keys: T["prior_eval"] = T.get("prior_eval", 0) + time.perf_counter() - t0; pe.append(r)
    return r
S.evaluate = evw
t = time.time()
rep = A.run("2026-12-23", n=10, apply=False, n_specs=3000, seed=20270107, workers=1, screen_workers=1, panel=P, seeds=False, min_long=5, log=lambda m: None)
run_s = time.time() - t
d = {"per_spec": [dig(x) for x in cap["screen"]], "rank": [x["key"] for x in cap["rank"]], "tier1": sorted(x["key"] for x in cap["rank"] if x["tier1"]),
     "prior_eval": [dig(x) for x in pe], "report": dig({k: v for k, v in rep.items() if k != "runtime_s"}), "picks": [p["name"] for p in rep["picks"]]}
json.dump({"tree": tree, "load_s": load_s, "run_s": run_s, "stages": T, "loadavg": la, "rows": P.n, "panel": ph, "dig": d, "n_tier1": rep["n_tier1"], "n_prior": len(pe)}, open(out, "w"))
print(os.path.basename(tree), "rows", P.n, "load", round(load_s,1), "run", round(run_s,1), {k: round(v,1) for k,v in T.items()}, "tier1", rep["n_tier1"], "prior", len(pe), "load", la)
