"""nightlye2e part 2: K4 (ekcache) true-staleness test, one phase per process. Educational only - not financial advice.
args: tree cache_dir phase outdir. Engine: 2-year screen (generator overlap check), sample months 2025-06, 2026-03."""
import json, os, sys, time
import numpy as np

M = ("2025-06", "2026-03")
SYN = {"ZZ-G1-pyarrow-literal-long": "research/nightlye2e_test/g1/G1.py",
       "ZZ-G2-pyarrow-dynamic-long": "research/nightlye2e_test/g2/G2.py"}
G1 = '''"""synthetic test module (nightlye2e): reads a parquet through pyarrow with a LITERAL file name."""
from pathlib import Path
import numpy as np, pandas as pd
_P = Path(__file__).resolve().parents[1] / "data1" / "g1_syms.parquet"
SYMS = set(pd.read_parquet(_P)["symbol"].astype(str))
SIDE = "long"
GEOM = "t1s1"
def mask(df):
    return np.isin(df["symbol"].astype(str).to_numpy(), list(SYMS)) & (df["tod"].to_numpy() >= 1000)
'''
G2 = '''"""synthetic test module (nightlye2e): reads a parquet through pyarrow with a DYNAMIC path (no literal)."""
from pathlib import Path
import numpy as np, pandas as pd
_P = Path(__file__).resolve().parents[1] / "data2" / "".join(["g2_syms", ".par", "quet"])
SYMS = set(pd.read_parquet(_P)["symbol"].astype(str))
SIDE = "long"
GEOM = "t1s1"
def mask(df):
    return np.isin(df["symbol"].astype(str).to_numpy(), list(SYMS)) & (df["tod"].to_numpy() >= 1000)
'''


class _P:
    pass


def load_map(out):
    z = np.load(os.path.join(out, "map.npz"), allow_pickle=False)
    P = _P(); P.sd = z["sd"]; P.sym_codes = z["sym_codes"]; P.day = z["day"]
    P.sym_names = z["sym_names"].astype(object); P.days = z["days"].astype(object)
    return P


def unlink_copy(p):
    b = p.read_bytes(); p.unlink(); p.write_bytes(b)


def main():
    tree, cache, phase, out = sys.argv[1:5]
    os.makedirs(out, exist_ok=True)
    sys.path.insert(0, tree)
    from pathlib import Path
    import pandas as pd
    root = Path(tree)
    t = time.time()
    if phase == "prep":
        for rel, src in (("research/nightlye2e_test/g1/G1.py", G1), ("research/nightlye2e_test/g2/G2.py", G2)):
            (root / rel).parent.mkdir(parents=True, exist_ok=True); (root / rel).write_text(src)
        for d, syms in (("data1", ["AAPL", "MSFT", "NVDA"]), ("data2", ["AMD", "TSLA", "META"])):
            (root / "research/nightlye2e_test" / d).mkdir(parents=True, exist_ok=True)
            pd.DataFrame({"symbol": syms}).to_parquet(root / "research/nightlye2e_test" / d / f"g{d[-1]}_syms.parquet")
        import yaml
        cf = root / "config/account_explore1.yaml"
        unlink_copy(cf)
        y = yaml.safe_load(cf.read_text())
        for k, m in SYN.items():
            y["strategies"][k] = {"enabled": True, "type": "lab", "module": m, "min_adv": 1000000, "window": [1000, 1500]}
        cf.write_text(yaml.safe_dump(y, sort_keys=False))
        for rel in ("research/ultimate_1119/modules/ULT-26_symbols.json", "research/ultimate_1119/modules/ULT-22_symbols.json",
                    "research/bdi/cwt/live/cwt_live_lib.py"):
            unlink_copy(root / rel)
        print("prep done"); return
    if phase == "map":
        from mcf.research.generator import data as D
        P = D.load(workers=1, months=list(M), log=lambda m: None)
        np.savez(os.path.join(out, "map.npz"), sd=P.sd, sym_codes=P.sym_codes, day=P.day,
                 sym_names=np.asarray(P.sym_names, dtype=str), days=np.asarray(P.days, dtype=str))
        print("map", P.n, round(time.time() - t, 1)); return
    from mcf.research.generator import ekcache as K
    P = load_map(out)
    if phase == "pick":
        z = np.load(os.path.join(out, "ref0.npz"))
        first = np.flatnonzero(np.r_[True, P.sd[1:] != P.sd[:-1]])
        sd2sym = dict(zip(P.sd[first].tolist(), P.sym_names[P.sym_codes[first]].tolist()))
        pick = {}
        for name in ("ULT-22-wb4-wide-etf-long", "NM1-cwt09-g10-vwaploss-short", "C5-NMW-S-short"):
            c = pd.Series([sd2sym[int(k)] for k in z[name]]).value_counts()
            c = c.sort_index().sort_values(ascending=False, kind="mergesort")
            pick[name] = {"top": c.index[0], "n_top": int(c.iloc[0]), "n_keys": int(len(z[name]))}
        json.dump(pick, open(os.path.join(out, "pick.json"), "w"), indent=1); print(pick); return
    if phase == "edit":
        pick = json.load(open(os.path.join(out, "pick.json")))
        done = {}
        p = root / "research/ultimate_1119/modules/ULT-26_symbols.json"; d = json.loads(p.read_text())
        x = pick["C5-NMW-S-short"]["top"]
        rm = x if x in d["LEV"] else d["LEV"][0]
        d["LEV"] = [s for s in d["LEV"] if s != rm]; p.write_text(json.dumps(d)); done["A_ULT-26_LEV_removed"] = rm
        p = root / "research/ultimate_1119/modules/ULT-22_symbols.json"; d = json.loads(p.read_text())
        x = pick["ULT-22-wb4-wide-etf-long"]["top"]
        if isinstance(d, list):
            assert x in d; d = [s for s in d if s != x]
        else:
            k = next(k for k, v in d.items() if isinstance(v, list) and x in v); d[k] = [s for s in d[k] if s != x]
        p.write_text(json.dumps(d)); done["Aprime_ULT-22_removed"] = x
        p = root / "research/bdi/cwt/live/cwt_live_lib.py"
        y = pick["NM1-cwt09-g10-vwaploss-short"]["top"]
        p.write_text(p.read_text() + f'''

# nightlye2e staleness-test edit (scratch tree only): a7 excludes {y}
_a7_orig = a7


def a7(df, gap, trig):
    return _a7_orig(df, gap, trig) & (df["symbol"].astype(str).to_numpy() != {y!r})
''')
        done["B_cwt_live_lib_a7_excludes"] = y
        pd.DataFrame({"symbol": ["AMD", "TSLA", "INTC"]}).to_parquet(root / "research/nightlye2e_test/data2/g2_syms.parquet")
        done["G2_data_changed"] = "META -> INTC"
        json.dump(done, open(os.path.join(out, "edit.json"), "w"), indent=1); print(done); return
    if phase.startswith("ref"):
        keys, sk = K.reference(P, M, root); st = None
    else:
        keys, sk, st = K.cached(P, M, root, cache)
    dt = time.time() - t
    np.savez(os.path.join(out, phase + ".npz"), **keys)
    deps = {}
    if phase == "cold":     # what the cache recorded for the synthetic + edited setups
        import glob
        for f in glob.glob(os.path.join(cache, "*.json")):
            r = json.load(open(f))
            ex = r.get("executed", [])
            for name, mod in list(SYN.items()) + [("NM1", "NM1-cwt09"), ("C5", "C5-NMW"), ("ULT22", "ULT-22.py")]:
                if any(mod in e for e in ex):
                    deps.setdefault(name, []).append({"deps": sorted(r["deps"]), "unresolved": r["unresolved_literals"]})
    json.dump({"phase": phase, "s": round(dt, 1), "skipped": sk, "stats": st, "n_setups": len(keys), "deps_seen": deps,
               "n_keys": int(sum(len(v) for v in keys.values())), "loadavg": os.getloadavg()},
              open(os.path.join(out, phase + ".json"), "w"), indent=1)
    print(phase, round(dt, 1), st and {k: v for k, v in st.items() if k != "missed"})


if __name__ == "__main__":
    main()
