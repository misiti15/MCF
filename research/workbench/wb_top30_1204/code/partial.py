"""Interim verdicts from the per-parent scored files written so far (scored/<parent>.parquet), same rules as score.py.
Usage: cwd = engine root; python partial.py prereg.json [prereg2.json ...] OUT.json. Educational only - not financial advice."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
from score import paired
SP = E.SP
res = {}
for pf in sys.argv[1:-1]:
    PR = json.load(open(pf))
    for p, r in PR.items():
        fp = SP / "scored" / f"{p}.parquet"
        if not fp.exists():
            continue
        S = pd.read_parquet(fp)
        e = {"fit_last": r["fit_last"], "legs": {}, "copies": {}}
        for leg in ("CHECK", "2Y"):
            par = S[S["var"] == f"{p}||PARENT||{leg}"]
            L = {"PARENT": E.stats(par)}
            for c in r["copies"]:
                cp = S[S["var"] == f"{p}||{c['id']}||{leg}"]
                st = E.stats(cp); st["verdict"] = E.verdict(L["PARENT"], st); st["paired"] = paired(par, cp); L[c["id"]] = st
            e["legs"][leg] = L
        for c in r["copies"]:
            v1, v2 = e["legs"]["CHECK"][c["id"]]["verdict"], e["legs"]["2Y"][c["id"]]["verdict"]
            e["copies"][c["id"]] = "PASS" if (v1 == "PASS" and v2 == "PASS") else f"FAIL (check: {v1}; 2y: {v2})"
        res[p] = e
json.dump(res, open(sys.argv[-1], "w"), indent=1, default=str)
n = sum(len(v["copies"]) for v in res.values()); ps = [c for v in res.values() for c, x in v["copies"].items() if x == "PASS"]
print(len(res), "parents scored,", n, "copies,", len(ps), "pass:", ps)
