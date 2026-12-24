"""A6 / T2 trade-start cost. usage: python3 trade_start.py <scratch dir with raw/ and db/>   (Educational only - not financial advice)
Source: GitHub Actions API records, Live poll logs, Live journals (run_id 1). Read only. R = after costs, LR8 (mcf.costs)."""
import sys, json, sqlite3, collections, datetime as D, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../../../..")
from mcf import costs as C
from mcf.config import load_config
S = sys.argv[1]; NY = "America/New_York"; rng = np.random.default_rng(20261224); NB = 10000
KEY = dict(primary="H", testing="G", testing2="A", explore1="B", livelab="C", testingd="D", testinge="E", testingf="F", gen="GEN", graveyard="GY")
ACC = list(KEY.values()); TEST = [a for a in ACC if a != "GY"]
sec = lambda t: sum(int(x) * k for x, k in zip(t.split(":"), (3600, 60, 1)))
clk = lambda s: f"{int(s)//3600:02d}:{int(s)//60%60:02d}:{int(s)%60:02d}"
et = lambda s: D.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ") - D.timedelta(hours=5)
sod = lambda s: (lambda x: x.hour*3600 + x.minute*60 + x.second)(et(s))
T0930, T0931, T0950 = sec("09:30:00"), sec("09:31:00"), sec("09:50:00")
q = lambda v, d=2: [round(float(x), d) for x in np.percentile(v, [2.5, 97.5])]

# ---- polls: first poll, decision coverage, gaps
P = collections.defaultdict(list)
for a, d, t, ms, lm, got, n in json.load(open(S + "/raw/polls.json")): P[a, d].append((sec(t), ms, sec(lm + ":00") if lm else None, got))
DAYS = sorted({d for _, d in P}); assert len(DAYS) == 17 and len(P) == 170
GRID = range(T0950, sec("15:45:00") + 1, 300)      # decision times; entries stop at 15:50
START, GAPS, MISSED = {}, [], []
for (a, d), v in P.items():
    v.sort(); f = v[0][0]; seen = {x[2] for x in v}
    dec = {m: next((x[0] for x in v if x[2] == m - 60), None) for m in GRID}   # poll whose newest bar is the decision bar
    miss = [m for m in GRID if dec[m] is None]
    st = [m for m in miss if m < f]
    fd = min(x for x in dec.values() if x is not None)
    START[a, d] = dict(first_poll=clk(f), first_decision_poll=clk(fd), minutes_lost_after_0950=round(max(0, f - T0950) / 60, 1),
                       bars_missed_at_start=[clk(m)[:5] for m in st], bars_missed_later=[clk(m)[:5] for m in miss if m >= f],
                       full=f <= T0931, covered_0950=f <= T0950, covered_095130=f <= T0950 + 90, first_poll_ms=v[0][1])
    GAPS += [(round((y[0]-x[0])/60, 1), a, d, clk(x[0]), clk(y[0])) for x, y in zip(v, v[1:]) if y[0]-x[0] > 600]
    assert v[-1][0] >= sec("15:50:00")            # no account stopped polling early

# ---- runs: cause chain
runs = json.load(open(S + "/raw/runs.json")); jobs = {x["run_id"]: x["jobs"] for x in json.load(open(S + "/raw/jobs.json"))}
def sessions(r):
    out = {}
    for j in jobs.get(r["id"], []):
        if not j["name"].startswith("session ("): continue
        tr = next((x for x in j["steps"] if x[0] == "Trade" and x[1] != "skipped"), None)
        if tr:
            step = {x[0][:12]: x for x in j["steps"]}
            pr = step.get("Pre-market p")
            out[KEY[j["name"][9:-1]]] = dict(start=sod(j["started_at"]), trade=sod(tr[2]), prep=(sod(pr[3]) - sod(pr[2])) if pr and pr[1] == "success" else 0)
    return out
CHAIN = {}
for d in DAYS + ["2026-12-24"]:
    day = [r for r in runs if r["name"] == "trade" and et(r["created_at"]).strftime("%Y-%m-%d") == d]
    r = next(r for r in sorted(day, key=lambda r: r["created_at"]) if len(sessions(r)) == 10); s = sessions(r); c = sod(r["created_at"])
    pre = lambda n: [f"{clk(sod(x['created_at']))}" for x in runs if x["name"] == n and x["event"] == "schedule" and et(x["created_at"]).strftime("%Y-%m-%d") == d and sod(x["created_at"]) < sec("16:00:00")]
    CHAIN[d] = dict(run=r["id"], started_by="our guard" if "github" in r["actor"] else "user dispatch (Claude task or a person)", event=r["event"], created=c,
        job_start=[min(x["start"] for x in s.values()), max(x["start"] for x in s.values())], trade_step=[min(x["trade"] for x in s.values()), max(x["trade"] for x in s.values())],
        prep_s=[min(x["prep"] for x in s.values()), max(x["prep"] for x in s.values())], acc=s, cron_trade=pre("trade"), cron_guard=pre("session-guard"))
LATE5 = [d for d in DAYS if not START["H", d]["full"]]; LATE = [d for d in DAYS if not START["H", d]["covered_0950"]]
boot = {(a, d): sec(START[a, d]["first_poll"]) - CHAIN[d]["acc"][a]["trade"] for d in LATE5 for a in ACC}   # Trade step -> first poll (market already open)
B = max(boot.values()); BM = float(np.median(list(boot.values())))
for d, c in CHAIN.items():   # ready = last account able to poll; measured on late days, Trade step + worst boot otherwise
    c["ready_last"] = max(sec(START[a, d]["first_poll"]) for a in ACC) if d in LATE5 else c["trade_step"][1] + B
    c["ready_measured"] = d in LATE5
    c["to_ready_min"] = round((c["ready_last"] - c["created"]) / 60, 2)
    c["slack_0930_min"] = round((T0930 - c["ready_last"]) / 60, 1); c["slack_0950_min"] = round((T0950 - c["ready_last"]) / 60, 1)
lag = np.array([CHAIN[d]["to_ready_min"] for d in DAYS])

# ---- trades
L = []
for a in ACC:
    c = sqlite3.connect(f"file:{S}/db/{a}.db?mode=ro", uri=True)
    x = pd.read_sql("select * from trades where run_id=1 and date between '2026-12-01' and '2026-12-23'", c); x["acct"] = a; L.append(x)
t = pd.concat(L, ignore_index=True); assert t.pnl_adj.notna().all()
t["r"] = C.cost_r_lr8(t, load_config())
z = pd.to_datetime(t.signal_time, utc=True, format="mixed").dt.tz_convert(NY); t["s"] = z.dt.hour*3600 + z.dt.minute*60 + z.dt.second
assert (z.dt.strftime("%Y-%m-%d") == t.date).all() and t.r.notna().all()
chk = t.pnl_adj / ((t.entry - t.stop).abs() * t.shares); assert np.nanmax((chk - t.r).abs()) < 1e-9
BASE = [d for d in DAYS if d >= "2026-12-02" and all(START[a, d]["full"] for a in ACC)]
def tab(d, accts, lo, hi):          # lo/hi per account in seconds
    n = r = 0
    for a in accts:
        k = t[(t.acct == a) & (t.date == d) & (t.s >= lo) & (t.s < hi[a])]; n += len(k); r += k.r.sum()
    return n, r
def near3(d): return [x for x in BASE if x < d][-3:] + [x for x in BASE if x > d][:3]
def stat(V, act, idx):              # V sessions x (n, r); idx bootstrap rows
    V = np.array(V, float); m = V.mean(0) - act; b = V[idx].mean(1) - act; p = V - act
    return dict(trades=round(m[0], 1), trades_ci95=q(b[:, 0], 1), r=round(m[1], 2), r_ci95=q(b[:, 1]), trades_one_day_range=[round(p[:, 0].min(), 1), round(p[:, 0].max(), 1)],
                r_one_day_range=[round(p[:, 1].min(), 2), round(p[:, 1].max(), 2)]), b, p
IDX = rng.integers(0, len(BASE), (NB, len(BASE))); LOST = {}
for grp, ac in dict(testing=TEST, graveyard=["GY"], all10=ACC).items():
    LOST[grp] = {}; tot = collections.defaultdict(lambda: 0)
    for d in LATE:
        fp = {a: sec(START[a, d]["first_poll"]) for a in ac}; e30 = {a: x + 1800 for a, x in fp.items()}
        act = np.array(tab(d, ac, T0950, e30), float); assert tab(d, ac, T0950, fp)[0] == 0
        o = dict(actual_trades=int(act[0]), actual_r=round(act[1], 2))
        for nm, hi, av in (("gross_to_first_poll", fp, np.zeros(2)), ("net_to_first_poll_plus30", e30, act)):
            for bn, bs in (("all", BASE), ("near3", near3(d))):
                V = [tab(x, ac, T0950, hi) for x in bs]; ix = IDX if bn == "all" else rng.integers(0, len(bs), (NB, len(bs)))
                o[f"{nm}/{bn}"], b, p = stat(V, av, ix); o[f"{nm}/{bn}"]["n_sessions"] = len(bs); o[f"{nm}/{bn}"]["baseline_trades"] = int(sum(v[0] for v in V))
                tot[nm, bn, "b"] = tot[nm, bn, "b"] + b; tot[nm, bn, "m"] = tot[nm, bn, "m"] + np.array(V, float).mean(0) - av
                tot[nm, bn, "p"] = tot[nm, bn, "p"] + p[rng.integers(0, len(bs), NB)]
        # [added] scaled to how busy the day was: share of a baseline day's trades that fall before the first poll
        n0 = np.array([tab(x, ac, T0950, fp)[0] for x in BASE], float); n1 = np.array([sum((t.acct.eq(a) & t.date.eq(x)).sum() for a in ac) for x in BASE], float)
        after = sum((t.acct.eq(a) & t.date.eq(d)).sum() for a in ac); sh = n0.sum() / n1.sum(); bs = n0[IDX].sum(1) / n1[IDX].sum(1)
        o["added_scaled_to_day"] = dict(trades_booked_that_day=int(after), share=round(sh, 4), trades=round(after * sh / (1 - sh), 1), ci95=q(after * bs / (1 - bs), 1)); LOST[grp][d] = o
    LOST[grp]["three_sessions"] = {f"{n}/{b}": dict(trades=round(tot[n, b, "m"][0], 1), trades_ci95=q(tot[n, b, "b"][:, 0], 1), r=round(tot[n, b, "m"][1], 2), r_ci95=q(tot[n, b, "b"][:, 1]),
        trades_day_draw95=q(tot[n, b, "p"][:, 0], 1), r_day_draw95=q(tot[n, b, "p"][:, 1])) for n in ("gross_to_first_poll", "net_to_first_poll_plus30") for b in ("all", "near3")}
PERACC = {d: {a: dict(first_poll=START[a, d]["first_poll"], bars=len(START[a, d]["bars_missed_at_start"]), minutes=START[a, d]["minutes_lost_after_0950"],
          mean_trades_lost=round(np.mean([tab(x, [a], T0950, {a: sec(START[a, d]["first_poll"])})[0] for x in BASE]), 1)) for a in ACC} for d in LATE}
# context: average R of the baseline trades, by window (session-clustered bootstrap)
def avg(mask):
    k = t[mask]; g = k.groupby("date").r.agg(["sum", "size"]).reindex(BASE).fillna(0).to_numpy(); b = g[IDX].sum(1)
    return dict(n=len(k), avg_r=round(k.r.mean(), 3), ci95=q(b[:, 0] / b[:, 1], 3))
bt = t.date.isin(BASE) & t.acct.isin(TEST)
CTX = dict(testing_baseline_all_day=avg(bt), testing_baseline_0950_1000=avg(bt & t.s.between(T0950, sec("09:59:59"))), testing_baseline_0950_1005=avg(bt & t.s.between(T0950, sec("10:04:59"))),
           testing_window_trades_total=int((t.date.ge("2026-12-02") & t.acct.isin(TEST)).sum()), graveyard_window_trades_total=int((t.date.ge("2026-12-02") & t.acct.eq("GY")).sum()))

latest = {f"{m}": clk(T0930 - m_ * 60) for m, m_ in dict(median=np.median(lag), worst_seen=lag.max(), worst_plus_10min_stall=lag.max() + 10).items()}
latest50 = {f"{m}": clk(T0950 - m_ * 60) for m, m_ in dict(median=np.median(lag), worst_seen=lag.max(), worst_plus_10min_stall=lag.max() + 10).items()}
f = lambda c: {**{k: v for k, v in c.items() if k != "acc"}, "created": clk(c["created"]), "ready_last": clk(c["ready_last"]), "job_start": [clk(x) for x in c["job_start"]], "trade_step": [clk(x) for x in c["trade_step"]]}
# where the baseline sits: per session, testing accounts, 09:50 to the 12-03 first poll
G3 = {x: [int(k[0]), round(k[1], 2)] for x in BASE for k in [tab(x, TEST, T0950, {a: sec(START[a, "2026-12-03"]["first_poll"]) for a in TEST})]}
out = dict(baseline_window_1203_testing=G3, note="Educational only - not financial advice. Live. 12-01 is before ARENA (12-02).", late_not_full=LATE5, late_0950=LATE, baseline_sessions=BASE, near3={d: near3(d) for d in LATE},
    starts={f"{d}/{a}": START[a, d] for d in DAYS for a in ACC}, chain={d: f(c) for d, c in CHAIN.items()}, boot_s=dict(min=min(boot.values()), median=BM, max=B, n=len(boot)),
    dispatch_to_ready_min=dict(n=len(lag), min=lag.min(), median=float(np.median(lag)), max=lag.max()), latest_dispatch_0930=latest, latest_dispatch_0950=latest50,
    bars=dict(start_missed=sum(len(x["bars_missed_at_start"]) for x in START.values()), later_missed=sum(len(x["bars_missed_later"]) for x in START.values()), grid=len(GRID) * 170), gaps_over_10min=GAPS, lost=LOST, per_account=PERACC, context=CTX)
json.dump(out, open(HERE + "/results.json", "w"), indent=1, default=float)
for d, c in CHAIN.items(): print(d, {k: v for k, v in f(c).items() if k not in ("run", "event")})
for k in ("late_not_full", "late_0950", "baseline_sessions", "near3", "boot_s", "dispatch_to_ready_min", "latest_dispatch_0930", "latest_dispatch_0950", "bars", "gaps_over_10min", "context"): print(k, out[k])
print({d: sum(START[a, d]["covered_095130"] for a in ACC) for d in LATE}, collections.Counter((d, tuple(START[a, d]["bars_missed_at_start"])) for a in ACC for d in DAYS if START[a, d]["bars_missed_at_start"]))
print(G3)
for g, x in LOST.items():
    for d, y in x.items(): print(g, d); [print("    ", k, v) for k, v in y.items()]
for d in LATE: print(d, PERACC[d])
