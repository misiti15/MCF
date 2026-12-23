"""nightlye2e part 3 test: exact incremental panel build. args: tree cache_dir phase out. Educational only."""
import hashlib, json, os, sys, time, copy
import numpy as np
MS = ["2025-07", "2025-09", "2026-04"]


def ahash(d):
    out = {}
    for k, v in sorted(d.items()):
        if v.dtype == object:
            out[k] = ("object", v.shape, hashlib.sha256(json.dumps([str(x) for x in v]).encode()).hexdigest())
        else:
            out[k] = (str(v.dtype), v.shape, hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest())
    return out


def main():
    tree, cache, phase, out = sys.argv[1:5]
    sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    from pathlib import Path
    import panelcache as PC, harness as H
    from mcf.research.generator import data as D
    from mcf.research.generator.spec import PANEL_NAMES
    root = Path(tree)
    res = {"phase": phase, "loadavg": os.getloadavg()}
    if phase == "cold_warm":
        fresh, cached, t = {}, {}, {}
        for m in MS:
            t0 = time.perf_counter(); fresh[m], hit = PC.get_month(m, cache, root, D.build_month, PANEL_NAMES); t[m + "_cold_build_store_s"] = time.perf_counter() - t0
            assert not hit
            t0 = time.perf_counter(); cached[m], hit = PC.get_month(m, cache, root, D.build_month, PANEL_NAMES); t[m + "_warm_load_s"] = time.perf_counter() - t0
            assert hit
        res["times"] = {k: round(v, 2) for k, v in t.items()}
        res["array_diff"] = {m: [k for k in ahash(fresh[m]) if ahash(fresh[m])[k] != ahash(cached[m]).get(k)] + sorted(set(cached[m]) ^ set(fresh[m])) for m in MS}
        res["n_arrays"] = {m: len(fresh[m]) for m in MS}
        pf = H.panel_hashes(D.Panel([copy.deepcopy(fresh[m]) for m in MS], MS))
        pcz = H.panel_hashes(D.Panel([copy.deepcopy(cached[m]) for m in MS], MS))
        res["panel_diff"] = [k for k in pf if pf[k] != pcz.get(k)]; res["n_panel_hashes"] = len(pf)
        json.dump({m: ahash(fresh[m]) for m in MS}, open(out + "fresh_hashes.json", "w"))
        res["cache_bytes"] = sum(p.stat().st_size for p in Path(cache).glob("*.npz"))
    elif phase == "stat_change":
        ref = json.load(open(out + "fresh_hashes.json"))
        p = root / "research/history2y/data/context/month=2025-09.parquet"
        b = p.read_bytes(); p.unlink(); p.write_bytes(b)       # same content, new inode/mtime
        hits, t = {}, {}
        for m in MS:
            t0 = time.perf_counter(); r, hits[m] = PC.get_month(m, cache, root, D.build_month, PANEL_NAMES); t[m] = round(time.perf_counter() - t0, 2)
            h = ahash(r); res.setdefault("array_diff", {})[m] = [k for k in h if [h[k][0], list(h[k][1]), h[k][2]] != ref[m][k]]
        res["hit"] = hits; res["times"] = t
    elif phase == "code_change":
        keys0 = {m: PC.month_key(root, m, PANEL_NAMES) for m in MS}
        f = root / "mcf/research/generator/spec.py"; b = f.read_bytes(); f.unlink(); f.write_bytes(b + b"\n# nightlye2e cache-key test edit\n")
        PC._CS.clear()
        keys1 = {m: PC.month_key(root, m, PANEL_NAMES) for m in MS}
        res["key_changed"] = {m: keys0[m] != keys1[m] for m in MS}
        res["would_hit"] = {m: (Path(cache) / f"{m}-{keys1[m][:24]}.npz").exists() for m in MS}
        f.unlink(); f.write_bytes(b)                            # restore
    json.dump(res, open(out + phase + ".json", "w"), indent=1, default=str); print(json.dumps(res, default=str)[:1500])


if __name__ == "__main__":
    main()
