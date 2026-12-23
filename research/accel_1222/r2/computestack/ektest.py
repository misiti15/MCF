"""(4) test of ekcache2 on a scratch copy tree (code_t). Educational only - not financial advice.
args: tree cache_dir out.json"""
import json, os, sys, time


def main():
    tree, cache, out = sys.argv[1], sys.argv[2], sys.argv[3]
    sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    from pathlib import Path
    import numpy as np
    import ekcache2 as K
    from mcf.research.generator import data as D
    root = Path(tree)
    M = ("2025-06", "2026-03")
    P = D.load(workers=1, months=list(M), log=lambda *a: None)
    R = {}

    def same(a, b):
        ka, sa = a[0], a[1]; kb, sb = b[0], b[1]
        diff = sorted(k for k in set(ka) | set(kb) if k not in ka or k not in kb or not np.array_equal(ka[k], kb[k]))
        return {"identical": not diff and sa == sb, "setups_differ": diff, "skipped_same": sa == sb}

    t = time.time(); c1 = K.cached(P, M, root, cache); R["cold_fill_s"] = round(time.time() - t, 1); R["cold_stats"] = c1[2]
    t = time.time(); ref = K.reference(P, M, root); R["reference_s"] = round(time.time() - t, 1)
    R["cold_vs_ref"] = same(c1, ref)
    t = time.time(); c2 = K.cached(P, M, root, cache); R["warm_s"] = round(time.time() - t, 1); R["warm_stats"] = c2[2]
    R["warm_vs_ref"] = same(c2, ref)
    R["n_lab"] = len(ref[0]); R["n_skipped"] = len(ref[1]); R["skipped"] = ref[1]
    R["n_keys"] = int(sum(len(v) for v in ref[0].values()))
    # which entries are recorded with which deps (coverage evidence)
    deps = {}
    for f in Path(cache).glob("*.json"):
        r = json.loads(f.read_text())
        deps.setdefault(json.dumps(sorted(r["deps"])), 0)
    # edits on the scratch copy
    edits = {
        "research/ultimate_1119/modules/ULT-22_symbols.json": "json_drop_first",
        "research/ultimate_1119/round5/hunt_volume/H5V_symbols.json": "json_drop_first",
        "research/ultimate_1119/modules/ULT-26_symbols.json": "json_drop_first",
        "research/ultimate_1119/modules/ULT-32_symbols.json": "json_drop_first",
        "research/bdi/cwt/live/cwt_live_lib.py": "append_comment",
    }
    done = {}
    for rel, how in edits.items():
        p = root / rel
        if not p.exists():
            done[rel] = "missing"; continue
        if how == "append_comment":
            p.write_text(p.read_text() + "\n# computestack cache-key test edit\n"); done[rel] = how; continue
        d = json.loads(p.read_text())
        def drop(x):
            if isinstance(x, list) and x:
                return x[1:]
            if isinstance(x, dict):
                k = next((k for k, v in x.items() if isinstance(v, list) and v), None)
                if k is not None:
                    x = dict(x); x[k] = x[k][1:]
            return x
        p.write_text(json.dumps(drop(d))); done[rel] = how
    R["edits"] = done
    t = time.time(); c3 = K.cached(P, M, root, cache); R["after_edit_cached_s"] = round(time.time() - t, 1); R["after_edit_stats"] = c3[2]
    t = time.time(); ref2 = K.reference(P, M, root); R["after_edit_reference_s"] = round(time.time() - t, 1)
    R["after_edit_vs_ref"] = same(c3, ref2)
    R["edit_changed_results"] = same(ref, ref2)["setups_differ"]   # setups a stale cache would have got wrong
    json.dump(R, open(out, "w"), indent=1, default=str)
    print(json.dumps({k: R[k] for k in ("cold_fill_s", "reference_s", "warm_s", "cold_vs_ref", "warm_vs_ref", "after_edit_vs_ref", "edit_changed_results")}, default=str))


if __name__ == "__main__":
    main()
