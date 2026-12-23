"""E2: warm panel, multi-batch (GEN-FILL style, workers=1). One process (code_new tree), old path = the original
evaluate line + uncached existing_keys + no window prebuild, swapped in by attribute. args: tree seeds months|all nspecs out.
Educational only - not financial advice."""
import time; T0 = time.time()

def main():
    global T0
    import os, sys, json
    os.environ.setdefault("NUMBA_NUM_THREADS", "1")
    tree, seeds, months, nspecs, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3], int(sys.argv[4]), sys.argv[5]
    wlist = [int(x) for x in sys.argv[6].split(",")] if len(sys.argv) > 6 else [1]
    bw = int(sys.argv[7]) if len(sys.argv) > 7 else 3
    sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    import harness as H
    from mcf.research.generator import apply as A, screen as S, data as D
    t = time.time()
    P = D.load(workers=bw, months=None if months == "all" else months.split(","), log=lambda m: None)
    load_s = time.time() - t
    NEW = {"spec_first_idx": S.spec_first_idx, "existing_keys": S.existing_keys, "_base_rows": S._base_rows}
    OLD = {"spec_first_idx": lambda P, spec: S.first_rows(P.sd, S.spec_mask_idx(P, spec)),
           "existing_keys": S._existing_keys, "_base_rows": lambda P, w, a: None}
    def set_path(d):
        for k, v in d.items():
            setattr(S, k, v)
    rows = []
    jobs = [(w, s) for w in wlist for s in seeds]
    for i, (workers, seed) in enumerate(jobs):
        order = ("old", "new") if i % 2 == 0 else ("new", "old")
        for path in order:
            set_path(OLD if path == "old" else NEW)
            tm = H.Timer(S, A); tm.install()
            la = H.load_avg()
            t1 = time.time()
            rep = A.run("2026-12-23", n=10, apply=False, n_specs=nspecs, seed=seed, workers=1, screen_workers=workers,
                        panel=P, seeds=False, min_long=5, log=lambda m: None)
            dt = time.time() - t1
            tm.uninstall()
            r = H.summarize(tm, rep, dt); r.update({"seed": seed, "path": path, "loadavg_start": la, "batch_index": i, "screen_workers": workers})
            rows.append(r)
            print(json.dumps({k: r[k] for k in ("seed", "path", "total_s", "stages_s", "n_tier1")}), flush=True)
            json.dump({"load_s": round(load_s, 1), "rows": P.n, "build_workers": bw, "batches": rows}, open(out, "w"))


if __name__ == "__main__":
    main()
