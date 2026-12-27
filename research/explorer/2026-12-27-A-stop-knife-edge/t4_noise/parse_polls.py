"""A16 T4: raw poll logs -> per poll x setup: the lots held, age of the oldest price behind V, job starts. Educational only - not financial advice.
usage: python parse_polls.py <data dir> <cache dir>   (cache goes outside the study folder)"""
import glob, gzip, json, sys
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
D, O = Path(sys.argv[1]), Path(sys.argv[2])
AC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in "testing testing2 explore1 livelab testingd testinge testingf gen".split()}}
mn = lambda h: int(h[:2]) * 60 + int(h[-2:])
def one(x):
    a, d = x; L, P = [], []
    for f in sorted(glob.glob(str(D / AC[a] / "polls" / d / "*.jsonl.gz"))):
        for l in gzip.open(f, "rt"):
            try: p = json.loads(l)
            except Exception: continue
            m = p.get("mtm") or {}; lm = mn(p["lm"]); late = {s: lm - mn(k) for k, v in (p.get("late") or {}).items() for s in v}
            P.append((a, d, p["t"], p["lm"], p.get("lms") == 0.0))          # lms = 0: first poll of a new job
            by = {}
            for sy, k, side, entry, last, r, left in m.get("pos") or []: by.setdefault(k, []).append((sy, left, late.get(sy, 0), r))
            L += [(a, d, p["t"], k, "|".join(sorted(f"{z[0]}:{z[1]}" for z in v)), max(z[2] for z in v), sum(z[2] > 0 for z in v),
                   json.dumps([[z[0], z[3]] for z in v])) for k, v in by.items()]
    return L, P
if __name__ == "__main__":
    J = [(a, Path(q).name) for a, b in AC.items() for q in sorted(glob.glob(str(D / b / "polls/2026-12-*"))) if "2026-12-02" <= Path(q).name <= "2026-12-24"]
    with Pool(3) as p: R = p.map(one, J, chunksize=3)
    T = lambda f: pd.to_datetime(f.date + " " + f.t).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    l = pd.DataFrame([r for x in R for r in x[0]], columns="account date t setup lots age nlate marks".split()); l["t"] = T(l); l.to_parquet(O / "lots.parquet")
    q = pd.DataFrame([r for x in R for r in x[1]], columns="account date t lm start".split()); q["t"] = T(q); q.to_parquet(O / "pollx.parquet"); print(len(l), len(q), q.start.sum())
