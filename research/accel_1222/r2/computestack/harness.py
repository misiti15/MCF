"""computestack harness: stage timers + identity digests around mcf.research.generator.apply.run.
Educational only - not financial advice. Engine: Setup Generator 2-year screen (open months only)."""
import hashlib, json, os, time
import numpy as np

STAGES = ("quantile_table", "tried_families", "generate", "screen", "rank", "existing_keys", "pick")


def dig(o) -> str:
    def default(x):
        if isinstance(x, np.ndarray):
            return {"__nd__": str(x.dtype), "sha": hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest(), "n": len(x)}
        if isinstance(x, (np.integer,)):
            return int(x)
        if isinstance(x, (np.floating,)):
            return repr(float(x))
        return str(x)
    return hashlib.sha256(json.dumps(o, sort_keys=True, default=default).encode()).hexdigest()


class Timer:
    def __init__(self, S, A):
        self.S, self.A = S, A
        self.t = {}
        self.cap = {}
        self.depth = 0
        self.orig = {}

    def install(self):
        S = self.S
        for name in STAGES:
            f = getattr(S, name)
            self.orig[name] = f
            setattr(S, name, self._wrap(name, f))
        ev = S.evaluate
        self.orig["evaluate"] = ev
        me = self

        def evaluate(P, spec, keep_keys=False):
            if me.depth:
                return ev(P, spec, keep_keys)
            t = time.perf_counter()
            r = ev(P, spec, keep_keys)
            me.t["prior_eval"] = me.t.get("prior_eval", 0.0) + time.perf_counter() - t
            me.cap.setdefault("prior_eval", []).append(r)
            return r
        S.evaluate = evaluate

    def uninstall(self):
        for k, f in self.orig.items():
            setattr(self.S, k, f)

    def _wrap(self, name, f):
        me = self

        def w(*a, **k):
            me.depth += 1
            t = time.perf_counter()
            try:
                r = f(*a, **k)
            finally:
                me.depth -= 1
            me.t[name] = me.t.get(name, 0.0) + time.perf_counter() - t
            if name in ("screen", "existing_keys", "rank"):
                me.cap[name] = r
            return r
        return w


def summarize(timer, rep, total_s):
    c = timer.cap
    res = c["screen"]
    ranked = c["rank"]
    ek, notc = c["existing_keys"]
    pe = c.get("prior_eval", [])
    d = {
        "per_spec": [dig(x) for x in res],
        "rank_keys": [x["key"] for x in ranked],
        "tier1": sorted(x["key"] for x in ranked if x["tier1"]),
        "ek": {k: dig(v) for k, v in sorted(ek.items())},
        "ek_not_checked": notc,
        "ek_n_keys": int(sum(len(v) for v in ek.values())),
        "prior_eval": [dig(x) for x in pe],
        "report": dig({k: v for k, v in rep.items() if k != "runtime_s"}),
        "picks": [p["name"] for p in rep["picks"]],
    }
    stages = {k: round(v, 2) for k, v in timer.t.items()}
    stages["other"] = round(total_s - sum(timer.t.values()), 2)
    return {"digests": d, "stages_s": stages, "total_s": round(total_s, 2),
            "n_tried": rep["n_tried"], "n_scored": rep["n_scored"], "n_tier1": rep["n_tier1"]}


def panel_hashes(P):
    out = {}
    for k, v in sorted(P.a.items()):
        out["a." + k] = hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
    for k in ("sd", "day", "sym_codes", "split", "day_regime", "slot"):
        out[k] = hashlib.sha256(np.ascontiguousarray(getattr(P, k)).tobytes()).hexdigest()
    for k in ("days", "sym_names"):
        out[k] = hashlib.sha256(json.dumps([str(x) for x in getattr(P, k)]).encode()).hexdigest()
    out["n"] = P.n
    return out


def load_avg():
    return os.getloadavg()
