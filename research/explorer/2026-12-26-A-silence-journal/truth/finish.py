"""Join the 12 per-day files of truth.py into truth.csv.gz (+ raw_hits.csv.gz, checks.json, truth.sha256). usage: finish.py <out dir>. Educational only - not financial advice."""
import sys, glob, json, gzip, hashlib; from pathlib import Path; import pandas as pd
O, H = Path(sys.argv[1]), Path(__file__).resolve().parent
NINE = ["explore1 2026-12-04", "testingf 2026-12-03", "testinge 2026-12-09", "testing 2026-12-10", "testing2 2026-12-11", "gen 2026-12-16", "testingd 2026-12-18", "livelab 2026-12-24", "explore1 2026-12-14"]
CUT = {"testingf 2026-12-03": "12-02 pack ends 12:02", "gen 2026-12-16": "12-15 pack ends 10:43"}
def join(k): x = pd.concat([pd.read_csv(p) for p in sorted(O.glob(k + "_*.csv"))], ignore_index=True); q = x.account + " " + x.date; x.insert(2, "group", ["nine" if v in NINE else "three" for v in q]); return x, q
def save(x, n): (H / n).write_bytes(gzip.compress(x.to_csv(index=False).encode(), 9, mtime=0))
T, q = join("truth"); T["warm_up_note"] = [CUT.get(v, "") for v in q]; save(T, "truth.csv.gz"); X, _ = join("raw"); save(X, "raw_hits.csv.gz")
M = [json.load(open(p)) for p in sorted(O.glob("meta_*.json"))]; assert len(M) == 12
L = pd.read_csv(H.parents[1] / "2026-12-24-A-seat-use/data/signals_arena.csv.gz"); A = pd.read_csv(H.parents[1] / "2026-12-26-A-no-signal-day/t2_trace/missed_days_final.csv"); out = []
for m in M:
    a, d = m["account"], m["date"]; E = pd.read_csv(O / f"emitted_{a}_{d}.csv"); l = L[(L.account == a) & (L.date == d)]; e, v = set(zip(E.setup, E.symbol)), set(zip(l.setup, l.symbol)); t = T[(T.account == a) & (T.date == d)]
    ls = set(m["seats"]) - set(l.setup); out.append(dict(account=a, date=d, seats=len(m["seats"]), silent_in_truth=len(m["silent"]), silent_live=len(ls), silent_differs=sorted(ls ^ set(m["silent"])), lost=len(t), lost_on_silent_seats=int((t.silent_seat == "yes").sum()), by_cause=t.cause.value_counts().to_dict(),
      should_emit=len(e), live=len(v), both=len(e & v), unconfirmed_rows=m["rows_unconfirmed"], sample=m["sample"], hidden_bars=m["hidden_bars"], stale_polls=m["stale_polls"], polls=m["polls"], first_poll=m["first_poll"], mask_errors=m["mask_errors"], no_borrow_dropped=m["no_borrow_dropped"], breadth_max_diff=m["breadth_max_diff"],
      a11=[dict(setup=r.setup, symbol=r.symbol, bar=r.bar_close, a11_cause=r.code[:3], truth=t[(t.setup == r.setup) & (t.symbol == r.symbol)][["bucket_close", "decision_minute", "cause"]].values.tolist()) for r in A[(A.account == a) & (A.date == d)].itertuples()]))
json.dump(out, open(H / "checks.json", "w"), indent=1); (H / "truth.sha256").write_text("".join(f"{hashlib.sha256((H / f).read_bytes()).hexdigest()}  {f}\n" for f in ("truth.csv.gz", "raw_hits.csv.gz", "truth.py")))
print(pd.crosstab([T.group, T.account, T.date], T.cause, margins=True)); print(T.kind.value_counts().to_dict(), T.silent_seat.value_counts().to_dict(), "raw", len(X), X.why.fillna("").value_counts().to_dict(), X.emits.sum()); print(T.duplicated(["account", "date", "setup", "symbol", "bucket_close"]).sum())
for o in out: print(o["account"], o["date"], {k: v for k, v in o.items() if k not in ("account", "date", "a11")})
