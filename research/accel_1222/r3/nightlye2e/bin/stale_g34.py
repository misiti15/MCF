"""nightlye2e part 2 addendum 2B: pyarrow C++ reader guard test (G3 literal, G4 dynamic). args: tree cache phase outdir.
phases: prep34 | change34 | warm2 | warm3 | ref3. Educational only - not financial advice. Engine: 2-year screen."""
import json, os, sys, time
sys.path.insert(1, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import stale as S0

G3 = '''"""synthetic (nightlye2e 2B): pyarrow C++ reader, LITERAL file name."""
from pathlib import Path
import numpy as np, pyarrow.parquet as pq
SYMS = set(pq.read_table(str(Path(__file__).resolve().parents[1] / "data3") + "/" + "g3_syms.parquet").column("symbol").to_pylist())
SIDE = "long"
GEOM = "t1s1"
def mask(df):
    return np.isin(df["symbol"].astype(str).to_numpy(), list(SYMS)) & (df["tod"].to_numpy() >= 1000)
'''
G4 = '''"""synthetic (nightlye2e 2B): pyarrow C++ reader, DYNAMIC path (no literal)."""
from pathlib import Path
import numpy as np, pyarrow.parquet as pq
SYMS = set(pq.read_table(str(Path(__file__).resolve().parents[1] / "data4" / ("g4_syms" + ".par" + "quet"))).column("symbol").to_pylist())
SIDE = "long"
GEOM = "t1s1"
def mask(df):
    return np.isin(df["symbol"].astype(str).to_numpy(), list(SYMS)) & (df["tod"].to_numpy() >= 1000)
'''
SYN34 = {"ZZ-G3-pyarrowcpp-literal-long": "research/nightlye2e_test/g3/G3.py",
         "ZZ-G4-pyarrowcpp-dynamic-long": "research/nightlye2e_test/g4/G4.py"}


def main():
    tree, cache, phase, out = sys.argv[1:5]
    sys.path.insert(0, tree)
    from pathlib import Path
    import pandas as pd
    root = Path(tree); base = root / "research/nightlye2e_test"
    if phase == "prep34":
        for rel, src in (("g3/G3.py", G3), ("g4/G4.py", G4)):
            (base / rel).parent.mkdir(parents=True, exist_ok=True); (base / rel).write_text(src)
        for d, syms in (("data3", ["AAPL", "MSFT", "NVDA"]), ("data4", ["AMD", "TSLA", "META"])):
            (base / d).mkdir(parents=True, exist_ok=True)
            pd.DataFrame({"symbol": syms}).to_parquet(base / d / f"g{d[-1]}_syms.parquet")
        import yaml
        cf = root / "config/account_explore1.yaml"; y = yaml.safe_load(cf.read_text())
        for k, m in SYN34.items():
            y["strategies"][k] = {"enabled": True, "type": "lab", "module": m, "min_adv": 1000000, "window": [1000, 1500]}
        cf.write_text(yaml.safe_dump(y, sort_keys=False)); print("prep34 done"); return
    if phase == "change34":
        pd.DataFrame({"symbol": ["AAPL", "MSFT", "INTC"]}).to_parquet(base / "data3/g3_syms.parquet")
        pd.DataFrame({"symbol": ["AMD", "TSLA", "INTC"]}).to_parquet(base / "data4/g4_syms.parquet")
        print("change34: NVDA->INTC (g3), META->INTC (g4)"); return
    from mcf.research.generator import ekcache as K
    P = S0.load_map(out)
    t = time.time()
    if phase.startswith("ref"):
        keys, sk = K.reference(P, S0.M, root); st = None
    else:
        keys, sk, st = K.cached(P, S0.M, root, cache)
    dt = time.time() - t
    np.savez(os.path.join(out, phase + ".npz"), **keys)
    recs = {}
    import glob
    for f in glob.glob(os.path.join(cache, "*.json")):
        r = json.load(open(f))
        for name, mod in SYN34.items():
            if any(mod in e for e in r.get("executed", [])):
                recs.setdefault(name, []).append({"deps": sorted(r["deps"]), "unresolved": r["unresolved_literals"]})
    json.dump({"phase": phase, "s": round(dt, 1), "skipped": sk, "stats": st and {k: v for k, v in st.items()},
               "n_setups": len(keys), "cache_records_for_G34": recs}, open(os.path.join(out, phase + ".json"), "w"), indent=1)
    print(phase, round(dt, 1), st and {k: v for k, v in st.items() if k != "missed"})


if __name__ == "__main__":
    main()
