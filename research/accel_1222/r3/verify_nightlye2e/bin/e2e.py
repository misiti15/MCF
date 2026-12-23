"""nightlye2e: the real generator CLI (mcf.research.generator.__main__.main), one cold process, stage timers + identity
digests. args: tree seed out.json [dev]. Educational only - not financial advice. Engine: 2-year screen."""
import time; T0 = time.time()


def main():
    import os, sys, json
    tree, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    dev = len(sys.argv) > 4 and sys.argv[4] == "dev"
    sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    import harness as H
    from mcf.research.generator import apply as A, screen as S, data as D, __main__ as CLI
    assert os.path.realpath(D.__file__).startswith(os.path.realpath(tree))
    cap = {}
    _load = D.load
    def load(*a, **k):
        if dev:
            k = dict(k); k["months"] = ["2025-07", "2026-03"]; k["workers"] = 1
        t = time.perf_counter(); P = _load(*a, **k); cap["load_s"] = time.perf_counter() - t; cap["P"] = P
        cap["build_workers"] = k.get("workers", a[0] if a else None); return P
    D.load = load
    tm = H.Timer(S, A); tm.install()
    capr = {}
    _run = A.run
    def run(*a, **k):
        capr["kw"] = {x: y for x, y in k.items() if x != "log"}
        r = _run(*a, **k); capr["rep"] = r; return r
    A.run = run; CLI.run = run
    disc = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "inputs", "discovery_latest.json")
    argv = ["run", "--date", "2026-12-23", "--n", "10", "--min-long", "5", "--specs", "1000" if dev else "3000",
            "--seed", str(seed), "--workers", "3", "--screen-workers", "4", "--discovery", disc]
    t1 = time.time()
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        CLI.main(argv)
    t2 = time.time()
    rep = capr["rep"]
    tm.t["panel_load"] = cap["load_s"]
    r = H.summarize(tm, rep, t2 - t1)
    r.update({"tree": os.path.basename(tree), "seed": seed, "process_wall_s": round(t2 - T0, 2), "import_s": round(t1 - T0, 2),
              "argv": argv, "run_kwargs": capr["kw"], "build_workers": cap["build_workers"], "screen_workers": S.default_workers(),
              "cli_stdout_tail": buf.getvalue()[-600:], "seeds_meta": {k: v for k, v in (rep.get("seeds") or {}).items() if k != "skipped"},
              "ek_stats": [{k: v for k, v in s.items() if k != "missed"} for s in getattr(S, "_EK_STATS", [])],
              "ek_missed": [s.get("missed") for s in getattr(S, "_EK_STATS", [])],
              "ek_cache_env": os.environ.get("MCF_GEN_EKCACHE_DIR")})
    import resource
    r["maxrss_self_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    r["maxrss_children_mb"] = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024
    th = time.time(); r["panel"] = H.panel_hashes(cap["P"]); r["hash_s"] = round(time.time() - th, 1)
    json.dump(r, open(out, "w"))
    print(json.dumps({k: r[k] for k in ("tree", "seed", "process_wall_s", "stages_s", "n_tried", "n_tier1")}))


if __name__ == "__main__":
    main()
