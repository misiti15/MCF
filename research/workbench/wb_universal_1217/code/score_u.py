"""WB-U-1217 copy of wb_top25_1216 score.py (parent + superset raw hits; extra robustness + day-type columns). Score the pre-registered copies (prereg.json) against their parents on the two legs, identical pipeline:
  CHECK = replay of the sessions after the parent's fit half (live check sessions) through the last session on disk;
  2Y    = the open two-year history before the live era: 2024-10-01 .. 2026-10-08, locked block 2024-11-01..2025-02-28
          never read.
CHECK ends 2026-12-16 (last session on disk). Engine labels: CHECK = "Session replay (lab frames)", 2Y = "2-year backtest".
Usage: cwd = engine root (WBT/root); python score.py prereg.json results.json [--parents P1,P2,...]
Resumable per parent (WBT/scored/<parent>.parquet); with --parents only those parents are walked and written to
results.json (the others are left to other runs; partial.py / a run without --parents merges every scored file).
Workers: WB_WORKERS (default 2; do not raise - memory). Educational only - not financial advice."""
import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import evalx as E
import screen_u as SU
SP = E.SP


def robust(t, DT):
    """extra columns: avg R w/o top 2 days, day-clustered t, best-day share, SPY up / flat / down split."""
    if not len(t):
        return dict(wo2=None, day_t=None, daytype=SU.split_stats(t, DT))
    d = t.groupby("date").r.sum().sort_values(ascending=False)
    rest = t[~t.date.isin(d.index[:2])]
    n = len(d)
    tt = float(d.mean() / (d.std(ddof=1) / math.sqrt(n))) if n >= 3 and d.std(ddof=1) > 0 else None
    return dict(wo2=round(float(rest.r.mean()), 4) if len(rest) else None, wo2_total=round(float(rest.r.sum()), 2),
                day_t=round(tt, 2) if tt is not None else None, best_day=str(d.index[0]), daytype=SU.split_stats(t, DT))


def paired(a, b):
    """day-paired difference copy - parent (R per session summed), mean and t."""
    da = a.groupby("date").r.sum() if len(a) else pd.Series(dtype=float)
    db = b.groupby("date").r.sum() if len(b) else pd.Series(dtype=float)
    idx = da.index.union(db.index)
    d = db.reindex(idx, fill_value=0) - da.reindex(idx, fill_value=0)
    if len(d) < 3 or d.std() == 0:
        return dict(days=int(len(d)), mean=round(float(d.mean()), 4) if len(d) else None, t=None)
    return dict(days=int(len(d)), mean=round(float(d.mean()), 4), t=round(float(d.mean() / (d.std(ddof=1) / math.sqrt(len(d)))), 2))


ENGINE = {"CHECK": "Session replay (lab frames)", "2Y": "2-year backtest"}


def main(prereg, out, only=None):
    PR = json.load(open(prereg))
    if only:
        miss = [p for p in only if p not in PR]
        assert not miss, f"not in prereg: {miss}"
        PR = {p: PR[p] for p in only}
    E.set_ctx950()
    DT, _ = SU.daytype()
    H = E.load_hits()
    H = H[H.setup.isin(list(PR) + [p + "::NOGATE" for p in PR])]
    last = H.date.max()
    sd = SP / "scored"; sd.mkdir(exist_ok=True)
    parts = []
    PR = {p: r for p, r in PR.items() if r["copies"]}   # parents without a copy are not scored
    for p, r in PR.items():
        fp = sd / f"{p}.parquet"
        if fp.exists():
            parts.append(pd.read_parquet(fp)); continue
        T = []
        h = H[H.setup.isin([p, p + "::NOGATE"])]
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
        print(p[:44], "trades to walk", len(T), flush=True)
        S1 = E.scored(E.walk_all(T, workers=int(__import__("os").environ.get("WB_WORKERS", "2"))))
        keep = [c for c in ("var", "setup", "symbol", "date", "tod", "side", "entry", "stop", "px", "kind", "xt", "r") if c in S1.columns]
        S1 = S1[keep]; S1.to_parquet(fp); parts.append(S1); del T
    S = pd.concat(parts, ignore_index=True)
    res = {}
    for p, r in PR.items():
        e = {"fit_last": r["fit_last"], "check_last": last, "engine": ENGINE, "legs": {}}
        for leg in ("CHECK", "2Y"):
            par = S[S["var"] == f"{p}||PARENT||{leg}"]
            L = {"PARENT": E.stats(par)}
            L["PARENT"].update(robust(par, DT))
            for c in r["copies"]:
                cp = S[S["var"] == f"{p}||{c['id']}||{leg}"]
                st = E.stats(cp)
                st["verdict"] = E.verdict(L["PARENT"], st)
                st["paired"] = paired(par, cp)
                st.update(robust(cp, DT))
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
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("prereg"); ap.add_argument("out")
    ap.add_argument("--parents", default="", help="comma list of parent ids (default: every parent in prereg.json)")
    a = ap.parse_args()
    main(a.prereg, a.out, [p for p in a.parents.split(",") if p] or None)
