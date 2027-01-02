"""WK-10 B step 1: brake events and their pools (TAKEN Live lots in the burst window + brake-SKIPPED what-if lots) from
the 10 journals. Usage: python pool.py <journal_dir> <out_dir>   (journal_dir: journal.db = Testing H, journal-<key>.db).
R: TAKEN = Live, LR8 basis (mcf.costs.with_cost_r); SKIPPED = what-if r_multiple (engine costs) - 0.05R haircut
(mcf.report.c3score.HAIRCUT_R; brake skips carry no quote, so no spread term exists). Educational only - not financial advice."""
import glob, os, sqlite3, sys
import pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.costs import with_cost_r
from mcf.report.c3score import HAIRCUT_R

J, OUT = sys.argv[1], sys.argv[2]
TZ = "America/New_York"
rows, ev = [], []
for f in sorted(glob.glob(J + "/journal*.db")):
    acct = os.path.basename(f)[8:-3] or "primary"
    c = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    s = pd.read_sql("select day,ts,symbol,strategy,side from signals where run_id=1 and reason='burst brake' and day between '2026-11-23' and '2026-12-30'", c)
    if s.empty:
        continue
    s["ts"] = pd.to_datetime(s.ts, utc=True)
    live = with_cost_r(pd.read_sql("select * from trades where run_id=1 and date between '2026-11-23' and '2026-12-30'", c))
    # clock fix (disclosed in NOTES): a skip row carries the bar-evaluation time of its batch, a Live trade row the later order
    # time, so TAKEN lots are matched on the SAME clock = the setup's `submitted` signal rows, joined to trades by broker order id
    sub = pd.read_sql("select day,ts,symbol,strategy,broker_order_id from signals where run_id=1 and status='submitted' and day between '2026-11-23' and '2026-12-30'", c)
    sub["t"] = pd.to_datetime(sub.ts, utc=True)
    live = live.merge(sub[["broker_order_id", "t"]].dropna().drop_duplicates("broker_order_id"), on="broker_order_id", how="left")
    nomatch = int(live.t.isna().sum()); live["t"] = live.t.fillna(pd.to_datetime(live.signal_time.fillna(live.entry_time), utc=True, format="mixed"))
    print(acct, "live lots", len(live), "without a submitted-signal match (own order time used)", nomatch)
    wi = pd.read_sql("select * from trades where run_id=2 and date between '2026-11-23' and '2026-12-30' and meta like '%why=burst brake%'", c)
    wi["t"] = pd.to_datetime(wi.signal_time, utc=True, format="mixed")
    for (stg, day), g in s.groupby(["strategy", "day"]):
        t0, t1 = g.ts.min() - pd.Timedelta(minutes=10), g.ts.max()
        tk = live[(live.strategy == stg) & (live.date == day) & (live.t >= t0) & (live.t <= t1)].sort_values("t")
        sk = wi[(wi.strategy == stg) & (wi.date == day)].sort_values("t").drop_duplicates("symbol")
        sk = sk[~sk.symbol.isin(tk.symbol) & sk.r_multiple.notna()]
        ev.append({"acct": acct, "setup": stg, "day": day, "skip_rows": len(g), "skip_syms": g.symbol.nunique(), "k": len(tk), "n_skipped_usable": len(sk),
                   "first_skip": g.ts.min().tz_convert(TZ).strftime("%H:%M"), "last_skip": g.ts.max().tz_convert(TZ).strftime("%H:%M")})
        for i, (_, r) in enumerate(tk.iterrows()):
            rows.append({"acct": acct, "setup": stg, "day": day, "symbol": r.symbol, "side": r.side, "kind": "taken", "order": i, "r": r.r_multiple, "r_nohc": r.r_multiple})
        for i, (_, r) in enumerate(sk.iterrows()):
            rows.append({"acct": acct, "setup": stg, "day": day, "symbol": r.symbol, "side": r.side, "kind": "skipped", "order": 10000 + i,
                         "r": r.r_multiple - HAIRCUT_R, "r_nohc": r.r_multiple})
P = pd.DataFrame(rows); E = pd.DataFrame(ev)
P.to_csv(f"{OUT}/pool.csv", index=False); E.to_csv(f"{OUT}/events.csv", index=False)
print(len(E), "events;", int((E.k > 0).sum()), "with k>0;", int(((E.k > 0) & (E.n_skipped_usable > 0)).sum()), "scorable; lots", len(P), "symbols", P.symbol.nunique())
print(E.to_string())
