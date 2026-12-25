"""Exit management per account x day x setup, read from the frozen setup blocks through mcf build_strategies (AMENDMENTS 5).
Modules newer than this checkout are taken (read only, git show) from the code branch into the scratch folder.
Writes mgmt.csv.gz. Educational only - not financial advice."""
import json
import os
import subprocess
import sys

import pandas as pd

from mcf.strategies.setups import LOAD_FAILURES, build_strategies

REPO = "/home/user/MCF"
S = "/tmp/claude-0/-home-user-MCF/b03ec55f-b97e-5313-87fe-06ca5bec3d9b/scratchpad"
BRANCH = "origin/claude/intraday-trading-system-witis4"
OUT = os.path.dirname(os.path.abspath(__file__))
K = ["be_at_r", "trail_r", "trail_after_r", "time_stop_min", "time_stop_min_r", "spy_exit_pct", "spy_exit_only_losing"]


def module_path(p):
    if os.path.exists(f"{REPO}/{p}"):
        return p, "checkout"
    q = f"{S}/t2/mods/{p}"
    if not os.path.exists(q):
        os.makedirs(os.path.dirname(q), exist_ok=True)
        open(q, "wb").write(subprocess.run(["git", "-C", REPO, "show", f"{BRANCH}:{p}"], check=True, capture_output=True).stdout)
    return q, "code branch"


def main():
    sys.path.insert(0, f"{S}/t2/mods")
    o = pd.read_csv(f"{OUT}/../build/opps.csv.gz", dtype={"bar_time": str})
    o = o[~o.r_partial_pack]
    rows = []
    for (a, d), g in o.groupby(["account", "date"]):
        cfg = json.load(open(f"{S}/tree/{a}/setups/{d}.json"))
        st, src = {}, {}
        for n in sorted(set(g.setup)):
            b = {**cfg["strategies"][n], "enabled": True}
            if b.get("module"):
                b["module"], src[n] = module_path(b["module"])
            st[n] = b
        built = {s.name: s for s in build_strategies({**cfg, "strategies": st})}
        # two modules need a library that is not here (numba, vw_lib): management is read from the block, and the
        # module's GEOM is checked not to be holdtr (the only geometry that adds a trail in code)
        for n, e in LOAD_FAILURES:
            assert "ModuleNotFoundError" in e, (n, e)
            assert "holdtr" not in open(os.path.join(REPO, st[n]["module"])).read(), n
        for n in st:
            s = built.get(n)
            p = st[n] if s is None else s.params
            rows.append({"account": a, "date": d, "setup": n, "built": s is not None, "cls": type(s).__name__,
                         "module_from": src.get(n, ""), "geom": getattr(s, "geom", ""), **{k: p.get(k) for k in K}})
    m = pd.DataFrame(rows)
    # BEG-GNG sets its 12:00 clock exit per signal (minutes from the poll after the fill bar): rebuilt in yard.py
    m.to_csv(f"{OUT}/mgmt.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    print(len(m), "not built:", m[~m.built].setup.unique(), m.module_from.value_counts().to_dict())
    print(m.drop_duplicates("setup")[["cls", *K]].astype(str).value_counts().to_string())


if __name__ == "__main__":
    main()
