# Second pass: B by session, drift by delay, thin-name decisions, earlier account-days at >= 25 seats. Educational only - not financial advice.
import json, sqlite3
from pathlib import Path
import numpy as np, pandas as pd
S = Path("/tmp/claude-0/-home-user-MCF/ef11b339-2159-527b-8efb-f9a55db8e490/scratchpad"); H = Path(__file__).parent
K = pd.read_pickle(S/"tmp_verify_t5/k.pkl"); R = json.loads((H/"results.json").read_text()); X = {}
y = K.assign(P=K.D + 6.38*(25-K.N))
for a in "ABFH":
    g = y[y.a == a]; v = {d: round(100*float((g[g.d != d].P > 200).mean()), 3) for d in sorted(g.d.unique())}
    X[a] = dict(by_day_late={d: int(n) for d, n in (g.P > 200).groupby(g.d).sum().items()}, leave_one_day_out_pct=[min(v.values()), max(v.values())], w0_1217=v["2026-12-17"])
R["slope6.38_leave_one_session_out"] = X
g = y[(y.a == "B") & ~y.d.isin(["2026-12-17", "2026-12-24"])]; R["B_6.38_without_1217_and_1224_pct"] = round(100*float((g.P > 200).mean()), 3)
b = K[(K.a == "B") & (K.N == 25)]; R["B_at_25"] = dict(sessions=b.d.nunique(), late_pct=round(100*float((b.D > 200).mean()), 2), day_medians=b.groupby("d").D.median().to_dict())
q = pd.read_csv(S/"rb/research/accel_1222/r3/pollcost/out/acct_day.csv"); q = q[q.dec == 1]
nm = dict(primary="H", testing="G", testing2="A", explore1="B", livelab="C", testingd="D", testinge="E", testingf="F")
q["a"] = q.account.map(nm); e = q[q.a.notna() & (q.day < "2026-12-02")]
R["exploratory_earlier_days_before_ARENA_at_22_plus_seats"] = {a: dict(days=len(v), N=[int(v.N.min()), int(v.N.max())], mean_D=round(float(np.average(v.D, weights=v.polls)), 1), first=v.day.min(), last=v.day.max()) for a, v in e[e.N >= 22].groupby("a")}
R["mean_D_12-07_on"] = K.groupby("a").D.mean().round(1).to_dict()
rows = []
for a, k in dict((v, u) for u, v in nm.items()).items():
    c = sqlite3.connect(f"file:{S/'data/tree'/k/'journal.db'}?mode=ro", uri=True)
    t = pd.read_sql("""select s.day d, s.ts, o.created_at ca, s.side, s.ref_price ref, s.stop, (select t.entry from trades t where t.run_id=1 and t.broker_order_id=o.broker_order_id limit 1) entry
      from orders o join signals s on s.broker_order_id=o.broker_order_id and s.run_id=1 where o.run_id=1 and s.status='submitted' and s.day>='2026-12-07' group by o.broker_order_id""", c); t["a"] = a; rows.append(t)
t = pd.concat(rows); ts = pd.to_datetime(t.ts, utc=True, format="mixed").dt.tz_convert("America/New_York"); ca = pd.to_datetime(t.ca, utc=True, format="mixed")
t["min"] = ts.dt.hour*60 + ts.dt.minute; t["delay"] = (ca - ts.dt.floor("1min")).dt.total_seconds(); t["dec"] = t["min"] % 5 == 0
t["dr"] = (t.side*(t.entry-t.ref)/(t.ref-t.stop).abs()).clip(-1, 1)
z = t[t.dec & t.dr.notna()]
R["drift"] = {str(i): [len(v), round(float(v.dr.mean()), 4)] for i, v in z.groupby(pd.cut(z.delay, [0, 60, 120, 200, 600]))}
z = z[z.delay > 200]; R["drift_over200"] = dict(by_account=z.a.value_counts().to_dict(), days=z.d.value_counts().to_dict())
# thin names: orders placed on the poll right after a decision poll, by whether the next minute was polled
nd = t[~t.dec]; key = nd.groupby(["a", "d", "min"]).size()
def hit(r): return int(key.get((r.a, r.d, r.t//60 + 1), 0))
k = K.assign(h=[hit(r) for r in K.itertuples()]); s = k.D < 57
k = k[(k.t >= 35400) & (k.t < 54000)]; s = k.D < 57
R["thin_name_orders_1min_after_decision"] = dict(next_minute_polled=[int(k[s].h.sum()), int(s.sum())], next_minute_skipped=[int(k[~s].h.sum()), int((~s).sum())], nondec_by_minute_offset=(nd["min"] % 5).value_counts().to_dict())
R["configs_scored"] = dict(planned_replicated=2, extra=9, total=11, list=["window slope", "6.38", "1.10", "4.58", "7.4", "slope without A", "crossing slope per account", "6.38 leave one session out", "drift by delay", "earlier account-days at 22+ seats", "thin-name decisions"])
(H/"results.json").write_text(json.dumps(R, indent=1, default=str))
for q in list(R)[-10:]: print(q, json.dumps(R[q], default=str))
