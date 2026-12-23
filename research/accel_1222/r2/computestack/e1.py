"""E1: production CLI defaults, one cold process, end to end. args: tree seed out.json. Educational only."""
import time; T0 = time.time()

def main():
    global T0
    import os, sys, json
    os.environ.setdefault("NUMBA_NUM_THREADS", "1")
    tree, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    import harness as H
    from mcf.research.generator import apply as A, screen as S, data as D
    la = H.load_avg()
    cap = {}
    _load = D.load
    def load(*a, **k):
        t = time.perf_counter(); P = _load(*a, **k); cap["load_s"] = time.perf_counter() - t; cap["P"] = P; return P
    D.load = load
    tm = H.Timer(S, A); tm.install()
    t1 = time.time()
    bw = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    rep = A.run("2026-12-23", n=10, apply=False, n_specs=3000, seed=seed, workers=bw, screen_workers=S.default_workers(),
                seeds=False, min_long=5, log=lambda m: None)
    t2 = time.time()
    tm.t["panel_load"] = cap["load_s"]
    r = H.summarize(tm, rep, t2 - t1)
    r.update({"tree": os.path.basename(tree), "seed": seed, "process_wall_s": round(t2 - T0, 2), "import_s": round(t1 - T0, 2),
              "loadavg_start": la, "screen_workers": S.default_workers(), "build_workers": bw})
    th = time.time(); r["panel"] = H.panel_hashes(cap["P"]); r["hash_s"] = round(time.time() - th, 1)
    json.dump(r, open(out, "w"))
    print(json.dumps({k: r[k] for k in ("tree", "seed", "process_wall_s", "stages_s", "n_tier1")}))


if __name__ == "__main__":
    main()
