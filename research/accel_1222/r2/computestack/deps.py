"""(4) Which files does each enabled lab module of the code-branch config actually depend on, when run the way
screen.existing_keys runs it? Dynamic: Python audit hook (open + import) while the module loads and its mask runs on
one sample month; plus static AST imports resolved against sys.modules. Educational only - not financial advice.
args: tree month out.json"""
import ast, json, os, sys, time
tree, month, out = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, tree)
from pathlib import Path
ROOT = Path(tree).resolve()
import numpy as np
import yaml
from mcf.research.generator import screen as S

REC = {"open": set(), "import": set()}
ON = [False]


def hook(ev, args):
    if not ON[0]:
        return
    if ev == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        REC["open"].add(os.path.realpath(os.fsdecode(args[0])) if not isinstance(args[0], int) else str(args[0]))
    elif ev == "import" and args:
        REC["import"].add(str(args[0]))


sys.addaudithook(hook)


def lab_specs():
    accounts = ("primary", "testing", "testing2", "gen", "livelab", "explore1", "testingd", "testinge", "testingf")
    specs = {}
    base = yaml.safe_load((ROOT / "config/default.yaml").read_text())["strategies"]
    for acct in accounts:
        st = dict(base) if acct == "primary" else {}
        f = ROOT / "config" / f"account_{acct}.yaml"
        if acct != "primary":
            if not f.exists():
                continue
            st = (yaml.safe_load(f.read_text()) or {}).get("strategies") or {}
        for k, v in st.items():
            if isinstance(v, dict) and v.get("enabled") and not k.startswith("GEN-"):
                specs.setdefault(k, v)
    return {k: v for k, v in specs.items() if v.get("type") == "lab"}


def static_imports(p):
    names = set()
    try:
        tree_ = ast.parse(Path(p).read_text())
    except Exception:
        return names
    for n in ast.walk(tree_):
        if isinstance(n, ast.Import):
            names |= {a.name.split(".")[0] for a in n.names}
        elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
            names.add(n.module.split(".")[0])
    return names


from mcf.strategies.setups import LabStrategy
lib = __import__("mcf.research.arena.data", fromlist=["_lib"])._lib()
f = lib.load_month(month, context=True)
f["symbol"] = f["symbol"].astype(str)
lab = lab_specs()
DATA = str((ROOT / "research/history2y/data").resolve())
MCF = str(ROOT / "mcf")
res = {}
for name, v in lab.items():
    mp = (ROOT / v["module"]).resolve()
    REC["open"].clear(); REC["import"].clear()
    before = set(sys.modules)
    ON[0] = True
    err = None
    try:
        st = LabStrategy(name, v["module"], window=v.get("window"))
        g = f[f["adv20"].to_numpy(float) >= float(v.get("min_adv") or 0)]
        if st.symbols is not None:
            g = g[g["symbol"].isin(st.symbols)]
        g = g.reset_index(drop=True)
        np.asarray(st.mod.mask(g), bool)
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e}"[:200]
    ON[0] = False
    new_mods = {m: getattr(sys.modules[m], "__file__", None) for m in set(sys.modules) - before}
    # static imports that resolve to already-loaded non-stdlib modules (loaded by an earlier module: sys.modules cache)
    stat = {}
    for nm in static_imports(mp) if mp.exists() else ():
        m = sys.modules.get(nm)
        fl = getattr(m, "__file__", None) if m else None
        if fl and str(Path(fl).resolve()).startswith(str(ROOT)):
            stat[nm] = str(Path(fl).resolve())
    files = set()
    for p in REC["open"]:
        if p.startswith(DATA) or p.startswith(MCF) or not p.startswith(str(ROOT)):
            continue
        files.add(p)
    for m, fl in list(new_mods.items()) + list(stat.items()):
        if fl and str(Path(fl).resolve()).startswith(str(ROOT)) and not str(Path(fl).resolve()).startswith(MCF):
            files.add(str(Path(fl).resolve()))
    files.discard(str(mp))
    outside = sorted(x for x in files if Path(x).parent != mp.parent)
    nonpy_in = sorted(x for x in files if Path(x).parent == mp.parent and not x.endswith(".py"))
    py_in = sorted(x for x in files if Path(x).parent == mp.parent and x.endswith(".py"))
    res[name] = {"module": v["module"], "exists": mp.exists(), "error": err,
                 "deps_same_folder_py": [os.path.relpath(x, ROOT) for x in py_in],
                 "deps_same_folder_nonpy": [os.path.relpath(x, ROOT) for x in nonpy_in],
                 "deps_outside_folder": [os.path.relpath(x, ROOT) for x in outside],
                 "static_imports_resolved": {k: os.path.relpath(x, ROOT) for k, x in stat.items()}}
json.dump({"month": month, "n_lab": len(lab), "setups": res}, open(out, "w"), indent=1)
print(len(lab), sum(1 for r in res.values() if r["deps_outside_folder"]), sum(1 for r in res.values() if r["deps_same_folder_nonpy"]),
      sum(1 for r in res.values() if r["error"]))
