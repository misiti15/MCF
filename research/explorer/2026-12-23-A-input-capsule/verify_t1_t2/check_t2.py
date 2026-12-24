"""Independent recount of the T2 audit figures (Live, run 1). No import of T2 code. usage: check_t2.py <scratch> <out>
Educational only - not financial advice."""
import json, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); NY = "America/New_York"; R = {}
Q = pd.read_parquet(S / "tables/quotes.parquet"); Q["day"] = Q.t.str[:10]; q = Q[Q.account != "graveyard"].copy(); R["n_all"] = len(Q); R["no_bid_all"] = int(Q.bid.isna().sum()); R["n"] = len(q)
nb = Q[Q.bid.isna()]; R["no_bid_but_fetch_attempted"] = nb[nb.why.str.contains("no quote|two-sided")].why.str[:30].value_counts().to_dict(); R["no_bid_top_reasons"] = nb.why.str.replace(r"[-\d.,]+", "N", regex=True).str[:45].value_counts().head(12).to_dict()
z = q[q.bid.notna()].copy(); z["ft"] = pd.to_datetime(z.qts, utc=True, format="ISO8601") + pd.to_timedelta(z.age_s, unit="s"); z["dt"] = pd.to_datetime(z.t, utc=True, format="ISO8601"); lag = (z.ft - z.dt).dt.total_seconds()
R["quoted_pct"] = round(100 * len(z) / len(q), 2); R["lag"] = [round(float(v), 1) for v in lag.quantile([.1, .5, .9])]; R["age0_pct"] = round(100 * float((z.age_s == 0).mean()), 2)
w = q.why.fillna(""); st = q.status
def cat(s, w):
    if s in ("submitted", "rejected"): return s
    l = w.lower()
    for k, v in (("etb", "ETB"), ("shortable", "ETB"), ("cost filter", "cost"), ("spread", "spread"), ("burst", "burst"), ("halt", "halt"), ("daily", "daily?"), ("latch", "setup stop"), ("setup", "setup?")):
        if k in l: return v
    return "other"
q["cat"] = [cat(a, b) for a, b in zip(st, w)]; R["share"] = (100 * q.cat.value_counts(normalize=True)).round(2).to_dict(); R["share_from_1202"] = (100 * q[q.day >= "2026-12-02"].cat.value_counts(normalize=True)).round(2).to_dict()
R["why_stop_halt"] = q[q.cat.isin(["halt", "daily?", "setup stop", "setup?", "other"])].why.str.replace(r"[-\d.,]+", "N", regex=True).str[:55].value_counts().head(22).to_dict()
# orders.created_at
O = []; pre = n31 = 0; days = set(); part = 0
for a in sorted(set(Q.account)):
    c = sqlite3.connect(f"file:{S}/tables/{a}.db?mode=ro", uri=True)
    if a == "graveyard": continue
    o = pd.read_sql("select o.created_at,s.ts,s.symbol,s.strategy,s.side,s.day,s.status from orders o join signals s on s.broker_order_id=o.broker_order_id where o.run_id=1 and s.run_id=1", c); o["account"] = a; O.append(o)
O = pd.concat(O); O["ca"] = pd.to_datetime(O.created_at, utc=True, format="ISO8601"); R["orders_pre_quote"] = [int((O.day < "2026-11-18").sum()), int(O[O.day < "2026-11-18"].day.nunique()), O.day.min()]
m = z[z.status == "submitted"].merge(O, left_on=["account", "t", "sym", "strat", "side"], right_on=["account", "ts", "symbol", "strategy", "side"]); dl = (m.ca - m.ft).dt.total_seconds(); R["created_minus_fetch"] = dict(n=len(m), q=[round(float(v), 3) for v in dl.quantile([.05, .5, .95, .99])], excl_age0=[round(float(v), 3) for v in dl[m.age_s > 0].quantile([.05, .5, .95, .99])], age0=[round(float(v), 3) for v in dl[m.age_s == 0].quantile([.05, .5, .95, .99])], n_age0=int((m.age_s == 0).sum()), below_0_pct=round(100 * float((dl < 0).mean()), 2))
R["rejected"] = int((st == "rejected").sum()); R["reject_why"] = q[st == "rejected"].why.str[:90].tolist()
# poll clock
P = pd.read_parquet(S / "tables/polls.parquet", columns=["account", "day", "t", "lm", "got", "fresh"]); P["s"] = pd.to_timedelta(P.t).dt.total_seconds(); g = P[P.account != "graveyard"].sort_values(["account", "day", "s"])
J = pd.read_csv(S / "t2_inputs/trade_jobs.csv"); nev = []; five = []; mx = []
for (a, d), x in g.groupby(["account", "day"]):
    if d == "2026-11-27": continue
    lm = {int(v[:2]) * 60 + int(v[3:5]) for v in x.lm}; nev.append(1 - np.mean([k in lm for k in range(590, 950)]))
    five.append(np.mean([k - 1 in lm for k in range(595, 950, 5)])); s = x.s.values; i = np.diff(s); k = int(i.argmax()); mx.append((a, d, float(i[k]), x.t.values[k]))
M = pd.DataFrame(mx, columns=["acc", "day", "gap", "at"]); R["never_newest_pct"] = round(100 * float(np.mean(nev)), 2); R["five_min_first_minute_pct"] = round(100 * float(np.mean(five)), 2)
G = g[(g.day != "2026-11-27")].copy(); G["gap"] = G.groupby(["account", "day"]).s.diff(); k = G[(G.s > 590 * 60) & (G.s < 950 * 60)].gap; R["poll_gap"] = [float(v) for v in k.quantile([.5, .9, .99])]
R["largest_gap_per_accsession"] = dict(n=len(M), q=[float(v) for v in M.gap.quantile([.5, .9, 1])], top=M.sort_values("gap", ascending=False).head(6).values.tolist())
# hand-over gap: from job end/start in the job table
t = J[(J.tconcl == "success")].copy(); t["acc"] = t.name.str.extract(r"\((\w+)\)")[0]; t["day"] = t.jstart.str[:10]; h = []
for (a, d), x in t.sort_values("tstart").groupby(["acc", "day"]):
    if a == "graveyard" or len(x) < 2: continue
    s = P[(P.account == a) & (P.day == d)].s.sort_values().values
    for z0 in x.tstart.values[1:]:
        c = pd.Timestamp(z0).tz_convert(NY); c = c.hour * 3600 + c.minute * 60 + c.second
        if c > 15.8 * 3600: continue
        b = s[s <= c]; f = s[s > c]
        if len(b) and len(f): h.append((a, d, float(f[0] - b[-1])))
H = pd.DataFrame(h, columns=["a", "d", "gap"]); R["handover"] = dict(n=len(H), sessions=int(H.d.nunique()), q=[float(v) for v in H.gap.quantile([.5, .9, 1])], over395=H[H.gap > 395].values.tolist())
# borrow
b = [json.loads(l) for l in __import__("subprocess").run(["git", "-C", "/home/user/MCF", "show", "origin/mcf-data-borrow:borrow/index.jsonl"], capture_output=True, text=True).stdout.splitlines()]; bi = {x["day"]: x["fetched_at_et"] for x in b}; dd = sorted(Q.day.unique()); R["borrow"] = {d: bi.get(d) for d in dd}; R["borrow_missing"] = sum(d not in bi for d in dd); R["borrow_before_open"] = sum(d in bi and bi[d][11:16] < "09:30" for d in dd); R["borrow_after_1300_or_close"] = [bi[d] for d in dd if d in bi and bi[d][11:16] > ("13:00" if d == "2026-11-27" else "16:00")]
print(json.dumps(R, indent=1, default=str)); json.dump(R, open(sys.argv[2], "w"), indent=1, default=str)
