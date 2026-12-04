"""Score the pre-registered copies (prereg.json) against their parents on the two legs, identical pipeline:
  CHECK = replay of the sessions after the parent's fit half (live check sessions) through the last session on disk;
  2Y    = the open two-year history before the live era: 2024-10-01 .. 2026-10-08, locked block 2024-11-01..2025-02-28
          never read.
Usage: cwd = engine root; python score.py prereg.json results.json. Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
SP = E.SP


def paired(a, b):
    """day-paired difference copy - parent (R per session summed), mean and t."""
    da = a.groupby("date").r.sum() if len(a) else pd.Series(dtype=float)
    db = b.groupby("date").r.sum() if len(b) else pd.Series(dtype=float)
    idx = da.index.union(db.index)
    d = db.reindex(idx, fill_value=0) - da.reindex(idx, fill_value=0)
    if len(d) < 3 or d.std() == 0:
        return dict(days=int(len(d)), mean=round(float(d.mean()), 4) if len(d) else None, t=None)
    return dict(days=int(len(d)), mean=round(float(d.mean()), 4), t=round(float(d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))), 2))


def main(prereg, out):
    PR = json.load(open(prereg))
    E.set_ctx950()
    H = E.load_hits()
    last = H.date.max()
    T = []
    for p, r in PR.items():
        h = H[H.setup == p]
        legs = {"CHECK": h[(h.date > r["fit_last"]) & (h.date >= E.LIVE_FIRST)], "2Y": h[h.date < E.LIVE_FIRST]}
        specs = {"PARENT": {"parent": p}}
        for c in r["copies"]:
            specs[c["id"]] = c["spec"]
        for leg, hh in legs.items():
            for k, sp in specs.items():
                t = E.build(hh, sp)
                if len(t):
                    T.append(t.assign(var=f"{p}||{k}||{leg}"))
    T = pd.concat(T, ignore_index=True)
    print("trades to walk", len(T), flush=True)
    T = E.walk_all(T)
    S = E.scored(T)
    S.to_parquet(SP / "scored_trades.parquet")
    res = {}
    for p, r in PR.items():
        e = {"fit_last": r["fit_last"], "check_last": last, "legs": {}}
        for leg in ("CHECK", "2Y"):
            par = S[S["var"] == f"{p}||PARENT||{leg}"]
            L = {"PARENT": E.stats(par)}
            for c in r["copies"]:
                cp = S[S["var"] == f"{p}||{c['id']}||{leg}"]
                st = E.stats(cp)
                st["verdict"] = E.verdict(L["PARENT"], st)
                st["paired"] = paired(par, cp)
                L[c["id"]] = st
            e["legs"][leg] = L
        e["copies"] = {}
        for c in r["copies"]:
            v1, v2 = e["legs"]["CHECK"][c["id"]]["verdict"], e["legs"]["2Y"][c["id"]]["verdict"]
            e["copies"][c["id"]] = "PASS" if (v1 == "PASS" and v2 == "PASS") else f"FAIL (check: {v1}; 2y: {v2})"
        res[p] = e
        print(p[:44], {k: v for k, v in e["copies"].items()}, flush=True)
    json.dump(res, open(out, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
