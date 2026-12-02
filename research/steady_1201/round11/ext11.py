"""ROUND 11 (cost audit) step 5: the other 9 paper accounts (journals read with git show; no broker keys needed).
On Primary the journal signal_time equals the broker submitted_at (median gap -0.06 s) and entry / exit times and
prices equal the broker filled_at / filled_avg_price exactly, so for every account:
  market entries 10:00-11:30 ET : NBBO at signal_time (submission) and at entry_time (fill)
  market exits (flatten / timestop / spy_exit), single-part : NBBO at exit_time (fill); submission time unknown
  stop exits, single-part : NBBO at exit_time (fill) + the stop price
Alpaca market-data GET only. Usage: python ext11.py DATADIR JOURNAL_DIR.  Educational only - not financial advice."""
import glob, os, sqlite3, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quotes11 as Q  # noqa: E402  (only its helpers; its __main__ body is guarded below)

D, JD = sys.argv[1], sys.argv[2]
rows = []
for fn in sorted(glob.glob(f"{JD}/*.db")):
    acct = os.path.basename(fn)[:-3]
    if acct == "mcf-data":
        continue
    c = sqlite3.connect(fn)
    t = pd.read_sql("SELECT t.symbol, t.strategy, t.side, t.date, t.signal_time, t.entry_time, t.entry, t.stop, t.exit_time, "
                    "t.exit, t.exit_reason, t.shares, t.meta, s.entry_type, s.ref_price FROM trades t LEFT JOIN signals s "
                    "ON s.broker_order_id = t.broker_order_id AND s.run_id = 1 AND s.status = 'submitted' "
                    "WHERE t.run_id = 1 AND t.exit_time IS NOT NULL", c)
    t = t.drop_duplicates(["symbol", "strategy", "date", "entry_time"])
    t["account"] = acct
    rows.append(t)
t = pd.concat(rows, ignore_index=True)
t = t[~t.meta.astype(str).str.contains("exit_parts=")].drop(columns="meta")
h = pd.to_datetime(t.signal_time, utc=True, format="mixed").dt.tz_convert("America/New_York")
mm = h.dt.hour * 60 + h.dt.minute
J = []
for i, r in t.iterrows():
    if 600 <= mm[i] < 690 and (r.entry_type or "market") == "market":
        J.append((i, "e_sub", r.symbol, r.signal_time)); J.append((i, "e_fill", r.symbol, r.entry_time))
    if r.exit_reason in ("flatten", "timestop", "spy_exit", "stop"):
        J.append((i, "x_fill", r.symbol, r.exit_time))
print(len(t), "trades,", len(J), "quote lookups", flush=True)


def run(j):
    i, k, sym, ts = j
    return i, k, Q.prevailing(sym, pd.Timestamp(ts).isoformat())


with ThreadPoolExecutor(10) as ex:
    res = list(ex.map(run, J))
for i, k, v in res:
    t.loc[i, [f"{k}_bid", f"{k}_ask", f"{k}_bs", f"{k}_as", f"{k}_qt"]] = v
t.to_parquet(f"{D}/ext_q.parquet")
print("done", int(t.get("e_sub_bid", pd.Series()).notna().sum()), int(t.get("x_fill_bid", pd.Series()).notna().sum()))
