"""(4) ekcache2 test, one phase per process (persistent cache survives between phases). Educational only.
args: tree cache_dir phase out_prefix ; phase in cold|ref|warm|edit|cached_after|ref_after"""
import json, os, sys, time


def main():
    tree, cache, phase, pre = sys.argv[1:5]
    sys.path.insert(0, tree); sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
    from pathlib import Path
    import numpy as np
    root = Path(tree)
    if phase == "edit":
        edits = {"research/ultimate_1119/modules/ULT-22_symbols.json": "json_drop_first",
                 "research/ultimate_1119/round5/hunt_volume/H5V_symbols.json": "json_drop_first",
                 "research/ultimate_1119/modules/ULT-26_symbols.json": "json_drop_first",
                 "research/ultimate_1119/modules/ULT-32_symbols.json": "json_drop_first",
                 "research/bdi/cwt/live/cwt_live_lib.py": "append_comment"}
        done = {}
        for rel, how in edits.items():
            p = root / rel
            if how == "append_comment":
                p.write_text(p.read_text() + "\n# computestack cache-key test edit\n"); done[rel] = how; continue
            d = json.loads(p.read_text())
            if isinstance(d, list):
                d = d[1:]
            elif isinstance(d, dict):
                k = next((k for k, v in d.items() if isinstance(v, list) and v), None)
                d = dict(d); d[k] = d[k][1:]; done[rel] = f"{how} key={k}"
            p.write_text(json.dumps(d)); done.setdefault(rel, how)
        json.dump(done, open(pre + "edit.json", "w"), indent=1); print(done); return
    import ekcache2 as K
    from mcf.research.generator import data as D
    M = ("2025-06", "2026-03")
    class _FP:      # light symbol-day map from the month frames (every (symbol, date) of both months), memory-light
        pass
    lib = __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
    import pandas as pd
    pairs = []
    for m in M:
        f = lib.load_month(m, columns=["symbol", "date", "tod"], context=False)
        pairs.append(pd.DataFrame({"s": f["symbol"].astype(str).to_numpy(), "d": f["date"].astype(str).to_numpy()}).drop_duplicates())
        del f
    u = pd.concat(pairs).drop_duplicates().sort_values(["s", "d"]).reset_index(drop=True)
    P = _FP(); P.sd = np.arange(len(u), dtype=np.int64)
    sc, sn = pd.factorize(u["s"]); dc, dn = pd.factorize(u["d"])
    P.sym_codes, P.sym_names = sc, np.asarray(sn, dtype=object); P.day, P.days = dc, np.asarray(dn, dtype=object)
    t = time.time()
    if phase.startswith("ref"):
        keys, sk = K.reference(P, M, root); st = None
    else:
        keys, sk, st = K.cached(P, M, root, cache)
    dt = time.time() - t
    np.savez(pre + phase + ".npz", **{k: v for k, v in keys.items()})
    json.dump({"phase": phase, "s": round(dt, 1), "skipped": sk, "stats": st, "n_setups": len(keys),
               "n_keys": int(sum(len(v) for v in keys.values())), "loadavg": os.getloadavg()}, open(pre + phase + ".json", "w"), indent=1)
    print(phase, round(dt, 1), st and {k: v for k, v in st.items() if k != "missed"})


if __name__ == "__main__":
    main()
