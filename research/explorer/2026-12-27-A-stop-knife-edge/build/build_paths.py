"""A16 build: per testing account x session x setup, the closed / open R at every recorded poll (Live poll logs, `mtm` block), plus Live signals and trades.
usage: PYTHONPATH=<code checkout> python build_paths.py <data dir with mcf-data*/{journal.db,polls}> <out dir>   Educational only - not financial advice.
paths.parquet: account,date,t (UTC),setup,closed,open,nlots,stale | checks.parquet: every signal row | trades.parquet: every Live trade row (run 1)."""
import glob, gzip, json, sqlite3, sys
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
from mcf.config import load_config
from mcf.costs import cost_r_lr8
D, O = Path(sys.argv[1]), Path(sys.argv[2])
AC = {"primary": "mcf-data", **{a: f"mcf-data-{a}" for a in "testing testing2 explore1 livelab testingd testinge testingf gen".split()}}
def one(x):
    a, d = x; rows = []; polls = []; ST = {}
    c = sqlite3.connect(f"file:{D/AC[a]/'journal.db'}?mode=ro", uri=True)
    for ts, k, sym, ref, st in c.execute("select ts,strategy,symbol,ref_price,stop from signals where run_id=1 and day=? and status in ('submitted','dry_run') order by ts", (d,)): ST.setdefault((k, sym), []).append((pd.Timestamp(ts).tz_convert("America/New_York").strftime("%H:%M:%S"), float(st)))
    for f in sorted(glob.glob(str(D / AC[a] / "polls" / d / "*.jsonl.gz"))):
        with gzip.open(f, "rt") as h:
            for l in h:
                try: p = json.loads(l)
                except Exception: continue
                m = p.get("mtm")
                polls.append((a, d, p.get("t"), m is not None, bool(p.get("stale")), Path(f).name))
                if not m: continue
                by = {k: [float(v), 0.0, 0, 0] for k, v in (m.get("rs") or {}).items()}
                for sy, k, side, entry, last, r, left in m.get("pos") or []:
                    q = by.setdefault(k, [0.0, 0.0, 0, 0]); q[2] += 1
                    if r is None or last is None: q[3] += 1; continue
                    # the latch's own mark: price R less a market exit max($0.01, 1 bp) per share; `r` = R of the share still held
                    z = [st for ts, st in ST.get((k, sy), []) if ts <= p['t']]; rps = abs(entry - z[-1]) if z else (abs((last - entry) * side / r) if r else None)
                    q[1] += r - (max(.01, 1e-4 * last) / rps * left if rps else 0.0)
                rows += [(a, d, p["t"], k, *v) for k, v in by.items()]
    return rows, polls
if __name__ == "__main__":
    J = [(a, Path(q).name) for a, b in AC.items() for q in sorted(glob.glob(str(D / b / "polls/2026-12-*"))) if "2026-12-02" <= Path(q).name <= "2026-12-24"]
    with Pool(4) as P: R = P.map(one, J, chunksize=4)
    T = lambda f: pd.to_datetime(f.date + " " + f.t).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    p = pd.DataFrame([r for x in R for r in x[0]], columns="account date t setup closed open nlots unmarked".split()); p["t"] = T(p); p.to_parquet(O / "paths.parquet")
    q = pd.DataFrame([r for x in R for r in x[1]], columns="account date t mtm stale file".split()); q["t"] = T(q); q.to_parquet(O / "polls.parquet")
    S, X, CFG = [], [], load_config()
    for a, b in AC.items():
        c = sqlite3.connect(f"file:{D/b/'journal.db'}?mode=ro", uri=True)
        S.append(pd.read_sql("select * from signals where run_id=1 and day between '2026-12-02' and '2026-12-24'", c).assign(account=a))
        t = pd.read_sql("select * from trades where run_id=1 and date between '2026-12-02' and '2026-12-24'", c).assign(account=a)
        t["r_lr8"] = cost_r_lr8(t, CFG); X.append(t)
    s, x = pd.concat(S), pd.concat(X); s.astype({c: str for c in s if s[c].dtype == object}).to_parquet(O / "signals.parquet"); x.astype({c: str for c in x if x[c].dtype == object}).to_parquet(O / "trades.parquet")
    print(len(p), len(q), len(s), len(x), p.groupby("date").account.nunique().to_dict()); print(s.columns.tolist()); print(x.columns.tolist())
