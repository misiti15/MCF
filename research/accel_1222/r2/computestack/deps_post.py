"""Post-process deps json: map __pycache__ pyc -> source; classify deps vs the module folder. Educational only."""
import json, re, sys, os
from pathlib import Path
d = json.load(open(sys.argv[1])); root = Path(sys.argv[2])
out = {}
for k, v in d["setups"].items():
    mdir = Path(v["module"]).parent
    deps = set()
    for x in v["deps_same_folder_py"] + v["deps_same_folder_nonpy"] + v["deps_outside_folder"] + list(v["static_imports_resolved"].values()):
        m = re.match(r"(.*)/__pycache__/(.+)\.cpython-\d+\.pyc$", x)
        if m:
            x = f"{m.group(1)}/{m.group(2)}.py"
        deps.add(x)
    deps.discard(v["module"])
    out[k] = {"module": v["module"], "error": v["error"],
              "same_folder": sorted(x for x in deps if Path(x).parent == mdir),
              "outside_folder": sorted(x for x in deps if Path(x).parent != mdir)}
n = len(out)
nonpy = {k: [x for x in o["same_folder"] if not x.endswith(".py")] for k, o in out.items()}
outside = {k: o["outside_folder"] for k, o in out.items() if o["outside_folder"]}
r1key_miss = {k: [x for x in o["same_folder"] if not x.endswith(".py")] + o["outside_folder"] for k, o in out.items()}
r1key_miss = {k: v for k, v in r1key_miss.items() if v}
# name collisions: same importable name defined in >1 module folder among these setups
names = {}
for o in out.values():
    for f in [o["module"]] + o["same_folder"] + o["outside_folder"]:
        if f.endswith(".py"):
            names.setdefault(Path(f).stem, set()).add(str(Path(f).parent))
folders = {str(Path(o["module"]).parent) for o in out.values()}
coll = {}
for fo in folders:
    for p in (root / fo).glob("*.py"):
        pass
res = {"n_lab": n, "errors": {k: o["error"] for k, o in out.items() if o["error"]},
       "r1_key_misses": r1key_miss, "outside_folder": outside,
       "setups": out}
json.dump(res, open(sys.argv[3], "w"), indent=1)
print("lab", n, "r1-key misses", len(r1key_miss)); [print(" ", k, v) for k, v in r1key_miss.items()]
