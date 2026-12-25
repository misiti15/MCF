"""A8 T4: where the verdict clock leads. Educational only - not financial advice.   python3 run.py [YYYY-MM-DD cut, dry run]
Reads the seat table, the ledger (read only) and T2's frozen k. Refuses dates after 12-11 until T2 is scored (amendment 12)."""
import json, sys
from datetime import date, timedelta
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; ROOT = H.parents[3]; sys.path.insert(0, str(ROOT))
from mcf.report import footrace as F
from mcf.analytics import robust
D = ROOT / "research/explorer/2026-12-24-A-seat-use/data"; T2 = H.parent / "t2_forecast"
LEDGER = next(p for p in (Path("/home/user/MCF/research/ledger.jsonl"), ROOT / "research/ledger.jsonl") if p.exists())
CUT = sys.argv[1] if len(sys.argv) > 1 else "2026-12-24"
if CUT > "2026-12-11" and not (T2 / "results.json").exists(): sys.exit("T2 not scored yet")
kf = json.loads((T2 / "k_frozen.json").read_text()) if (T2 / "k_frozen.json").exists() else {}
K = float(next((kf[x] for x in ("k", "k_frozen", "frozen_k") if x in kf), 10))
SEED, NSIM, HMAX, START = 20261225, 4000, 64, "2026-12-02"
b = pd.read_csv(D / "setup_sessions.csv.gz"); b = b[b.date <= CUT]
t = pd.read_csv(D / "trades.csv.gz").rename(columns={"setup": "strategy"}); t = t[t.date <= CUT]
real = b[b.seat_inferred == 0]
last = real[real.date == real.date.max()]
where = last.groupby("setup").account.agg(lambda x: sorted(set(x))).to_dict()
now = sorted(k for k, a in where.items() if set(a) != {"graveyard"})
days = real.groupby("setup").date.nunique(); trades = t.groupby("strategy").size()
sig = b.groupby("setup").signals.sum(); sig12 = b[b.date >= START].groupby("setup").signals.sum()
days12 = real[real.date >= START].groupby("setup").date.nunique()
S = F.setup_stats(t)
r3 = lambda v, n=3: None if v is None or pd.isna(v) else round(float(v), n)

def sessions_ahead(n): return F.next_sessions(date.fromisoformat(b.date.max()), n)
AHEAD = sessions_ahead(HMAX)
def next_review(d):
    d = date.fromisoformat(d)
    while d.weekday() != 4 or d.isoformat() in F.CLOSED: d += timedelta(days=1)
    return d.isoformat()

# ---- F3 (T2's method, k frozen there), own + family day pool
day = real.groupby(["setup", "date"]).agg(n=("trades", "sum"), fam=("family", "first")).reset_index()
isg = day.setup.str.startswith("GEN-")
day["pool"] = np.where(isg, np.where(day.setup.str.contains("-short"), "GEN-short", "GEN-long"), day.fam)
def f3_cross(s, i):
    own = day[day.setup == s]; o = own.n.values
    rest = day[day.setup != s]; p = rest[rest.pool == own.pool.iloc[0]].n.values
    p = p if len(p) >= 100 else rest.n.values
    v = np.r_[o, p]; w = np.r_[np.ones(len(o)), np.full(len(p), K / len(p))]
    u, inv = np.unique(v, return_inverse=True); a = np.bincount(inv, w)          # equal values can be merged in a Dirichlet
    g = np.random.default_rng([SEED, i]); W = g.dirichlet(a, NSIM)
    x = np.stack([u[np.minimum((g.random(HMAX)[:, None] > c).sum(1), len(u) - 1)] for c in W.cumsum(1)])
    tr = int(S.n.get(s, 0)) + x.cumsum(1); td = int(S.days.get(s, 0)) + (x > 0).cumsum(1)
    ok = ((tr >= F.RETIRE_MIN_TRADES) & (td >= F.RETIRE_MIN_SESSIONS)).mean(0) >= .5
    return AHEAD[int(ok.argmax())] if ok.any() else None

# ---- (1) seated setups against the two rules
rows = []
for i, s in enumerate(now):
    dd, n, sg = int(days[s]), int(trades.get(s, 0)), int(sig.get(s, 0)); st = S.loc[s].to_dict() if s in S.index else None
    d12 = int(days12.get(s, 0)); rate = sg / dd
    x = dict(setup=s, accounts="+".join(where[s]), seated_days=dd, trades=n, traded_days=int(st["days"]) if st else 0,
             signals_per_day=r3(rate), signals_per_day_since_1202=r3(sig12.get(s, 0) / d12) if d12 else None,
             ready=dd >= 15 and n >= 30, listed=s in F.ADMITTED_1120, rare=rate < F.RARE_SIG_PER_DAY,
             wb_copy="-WB" in s, wb_young="-WB" in s and dd < 15, in_H="primary" in where[s],
             compass=bool(st and F.compass_exempt(st["n"] / st["days"], st["big_days"], st["big_sum"])))
    x["exit_met"] = bool(st) and F.exit_flag(st, dict(active_days=dd, signals=sg), exempt=x["listed"] or x["wb_young"])
    x["r3_counts_met"] = x["traded_days"] >= 20 and n >= 150
    x["r3_met"] = bool(st) and F.retire_flag(st) and not (x["in_H"] or x["compass"] or s in F.COMPASS_EXEMPT)
    x["r3_counts_p50"] = "met" if x["r3_counts_met"] else (f3_cross(s, i) or "after " + AHEAD[-1])
    x["r3_first_review"] = next_review(AHEAD[0]) if x["r3_counts_met"] else (
        next_review(x["r3_counts_p50"]) if x["r3_counts_p50"][0] == "2" else "after " + AHEAD[-1])
    x["avg_r"], x["wo_best"], x["day_t"] = (r3(st["avg_r"]), r3(st["wo_avg_r"]), r3(st["t_day"], 2)) if st else (None,) * 3
    rows.append(x)
q = pd.DataFrame(rows); CUT == "2026-12-24" and q.to_csv(H / "seated_rules.csv", index=False)
perm = q.listed; rare = q.rare & ~perm; rest = q[~perm & ~rare]
nh = q[~q.in_H & ~q.compass & ~q.setup.isin(F.COMPASS_EXEMPT)]
def bins(c): 
    m = c == "met"; a = c.str.startswith("after"); f = c.where(~m & ~a)
    return dict(met_now=int(m.sum()), by_0108=int((f <= "2027-01-08").sum()), by_0129=int(((f > "2027-01-08") & (f <= "2027-01-29")).sum()),
                by_0331=int((f > "2027-01-29").sum()), after_0331=int(a.sum()))
A = dict(seated=len(q), seated_15d=int((q.seated_days >= 15).sum()), trades_30=int((q.trades >= 30).sum()), ready=int(q.ready.sum()),
    exit_rule=dict(listed=int(perm.sum()), listed_ready=int((perm & q.ready).sum()), listed_names=q[perm].setup.tolist(), rare_any=int(q.rare.sum()),
        rare_not_listed=int(rare.sum()), rare_no_signal_ever=int((rare & (q.signals_per_day == 0)).sum()), rare_under15d=int((rare & (q.seated_days < 15)).sum()),
        rare_with_30_trades=int((q.rare & (q.trades >= 30)).sum()), rare_but_rate_since_1202_at_or_above_half=int((rare & (q.signals_per_day_since_1202 >= .5)).sum()),
        wb_copies=int(q.wb_copy.sum()), wb_young=int(q.wb_young.sum()), wb_young_neither_listed_nor_rare=int((q.wb_young & ~perm & ~rare).sum()),
        coverable=len(rest), coverable_ready=int(rest.ready.sum()), coverable_not_ready=int((~rest.ready).sum()),
        coverable_not_ready_missing=dict(days_only=int(((rest.seated_days < 15) & (rest.trades >= 30)).sum()), trades_only=int(((rest.seated_days >= 15) & (rest.trades < 30)).sum()),
                                         both=int(((rest.seated_days < 15) & (rest.trades < 30)).sum())),
        meets_exit_now=q[q.exit_met].setup.tolist()),
    retire_r3=dict(in_H=int(q.in_H.sum()), compass_cluster=q[q.compass].setup.tolist(), coverable=len(nh), coverable_counts_met=nh[nh.r3_counts_met].setup.tolist(),
        meets_all_now=q[q.r3_met].setup.tolist(), counts_p50_FORECAST_untested=bins(nh.r3_counts_p50), of_ready=bins(nh[nh.ready].r3_counts_p50),
        by_rule_text_active_days_instead=int(((nh.seated_days >= 20) & (nh.trades >= 150)).sum()), first_review_FORECAST=nh.r3_first_review.value_counts().sort_index().to_dict()))

# ---- (2) crossers of the clock 12-02 .. cut
L = [json.loads(l) for l in LEDGER.open()]
def moves(s, after):
    out = []
    for e in L:
        if str(e.get("effective")) <= after or e.get("kind") != "move": continue
        txt = [m for m in (e.get("moves") or []) + (e.get("retired") or []) if isinstance(m, str) and m.startswith(s + ":")]
        pk = [k for k in e.get("patch", {}) if k.startswith(f"strategies.{s}.") or k.startswith(f"strategies.{s} (")]
        if txt or pk: out.append(dict(id=e["id"], effective=e["effective"], text=(txt[0].split("; live")[0].replace(s + ": ", "") if txt else "; ".join(k.replace(f"strategies.{s}", "") + " " + str(e["patch"][k])[:50] for k in pk))[:200]))
    return out
allk = sorted(set(days.index)); cal = sorted(b.date.unique()); cr = []
for s in allk:
    ds = np.sort(real[real.setup == s].date.unique()); ts = np.sort(t[t.strategy == s].date.values)
    if len(ds) < 15 or len(ts) < 30: continue
    c = max(ds[14], ts[29])
    if c < START: continue
    g = t[t.strategy == s]; fr = F.setup_stats(g[g.date <= c]).loc[s]; la = g[g.date > c]
    at = sorted(set(real[(real.setup == s) & (real.date == c)].account)) or sorted(set(real[(real.setup == s) & (real.date <= c)].sort_values("date").account.tail(1)))
    a = where.get(s, []); mv = moves(s, c)
    sg = b[(b.setup == s) & (b.date <= c)].signals.sum(); nd = int((ds <= c).sum())
    dly = robust.by_day(g[g.date <= c].groupby("date").r.agg(["size", "sum"]).reset_index().values.tolist())
    assert abs((robust.wo_top_days(dly) or 0) - (fr.wo2_avg_r if not pd.isna(fr.wo2_avg_r) else 0)) < 1e-9
    l5 = g[g.date <= c].groupby("date").r.sum().tail(5).sum()
    cr.append(dict(setup=s, crossed=c, last_leg="days" if ds[14] > ts[29] else "trades" if ts[29] > ds[14] else "same day", at_crossing="+".join(at),
        n=int(fr.n), traded_days=int(fr.days), avg_r=r3(fr.avg_r), wo_best=r3(fr.wo_avg_r), wo_top2=r3(fr.wo2_avg_r), best_day_share=r3(fr.best_share, 2), day_t=r3(robust.day_t_daily(dly), 2),
        exit_met_at_crossing=bool(F.exit_flag(fr.to_dict(), dict(active_days=nd, signals=sg), exempt=s in F.ADMITTED_1120)),
        floor_met_at_crossing=bool(fr.n >= 40 and fr.total_r / (fr.n + 20) <= -.10 and fr.wo_avg_r < 0 and l5 < 0),
        later_n=len(la), later_days=int(la.date.nunique()), later_avg_r=r3(la.r.mean()) if len(la) else None,
        on_last_day="gone" if not a else "Graveyard" if a == ["graveyard"] else "testing", seat_last_day="+".join(a),
        sessions_since_crossing=sum(d > c for d in cal), moves_after="; ".join(f"{m['effective']} {m['id']}: {m['text']}" for m in mv)))
c = pd.DataFrame(cr).sort_values(["crossed", "setup"])
def pooled(names_dates):
    g = pd.concat([t[(t.strategy == s) & (t.date <= d)] for s, d in names_dates]) if len(names_dates) else t.iloc[:0]
    if not len(g): return None
    z = F.setup_stats(g.assign(strategy="all")).loc["all"]
    return dict(setups=len(names_dates), n=int(z.n), days=int(z.days), avg_r=r3(z.avg_r), wo_best=r3(z.wo_avg_r), wo_top2=r3(z.wo2_avg_r), best_day_share=r3(z.best_share, 2), day_t=r3(z.t_day, 2))
def grp(x): return dict(count=len(x), avg_r_above_0=int((x.avg_r > 0).sum()), wo_best_above_0=int((x.wo_best > 0).sum()), wo_top2_above_0=int((x.wo_top2 > 0).sum()),
    day_t_ge_2=int((x.day_t >= 2).sum()), day_t_le_m1p5=int((x.day_t <= -1.5).sum()), one_big_day=int((x.best_day_share >= .5).sum()), exit_met_at_crossing=int(x.exit_met_at_crossing.sum()),
    floor_met_at_crossing=int(x.floor_met_at_crossing.sum()), median_avg_r=r3(x.avg_r.median()), median_day_t=r3(x.day_t.median(), 2), pooled=pooled(list(zip(x.setup, x.crossed))))
tst = c[c.at_crossing != "graveyard"]
B = dict(all=grp(c), crossed_in_testing=grp(tst), crossed_in_graveyard=len(c) - len(tst), last_leg=c.last_leg.value_counts().to_dict(),
    outcome_all=c.on_last_day.value_counts().to_dict(), outcome_testing=tst.on_last_day.value_counts().to_dict(), by_outcome={k: grp(x) for k, x in tst.groupby("on_last_day")},
    without_1125=None, crossed_on=c.crossed.value_counts().sort_index().to_dict())
g = pd.concat([t[(t.strategy == s) & (t.date <= d) & (t.date != "2026-11-25")] for s, d in zip(tst.setup, tst.crossed)])
B["without_1125"] = dict(note="crossed in testing, 11-25 left out", avg_r=r3(g.r.mean()), day_t=r3(robust.day_t(g.groupby("date").r.mean().tolist()), 2), n=len(g))
def route(m):
    m = m.split("; 2026")[0]
    return "FOOTRACE-EXIT" if "FOOTRACE-EXIT" in m else "Graveyard floor" if "floor" in m else "other" if m else "none"
c["route"] = c.moves_after.map(route); left = c[(c.at_crossing != "graveyard") & (c.on_last_day != "testing")]
lag = [sum(a < d < m[:10] for d in cal) for a, m in zip(left.crossed, left.moves_after)]
stay = c[(c.at_crossing != "graveyard") & (c.on_last_day == "testing")]
B["routes_of_those_that_left"] = left.route.value_counts().to_dict()
B["sessions_played_between_crossing_and_leaving"] = dict(median=float(np.median(lag)) if lag else None, max=max(lag, default=None))
B["still_testing_but_moved_from_1228"] = stay[stay.moves_after.str.contains("2026-12-28")].setup.tolist()
B["still_testing_since_crossing_later_days"] = dict(n=int(stay.later_n.sum()), avg_r=r3((stay.later_n * stay.later_avg_r.fillna(0)).sum() / max(1, stay.later_n.sum())))
A["most_seated_days_of_any_seated_setup"] = int(q.seated_days.max())
if CUT != "2026-12-24":
    json.dump(dict(cut=CUT, seated=A, crossers=B), open(H / f"results_cut_{CUT}.json", "w"), indent=1); sys.exit()
c.to_csv(H / "crossers.csv", index=False)
json.dump(dict(note="Educational only - not financial advice", label="Live (LR8 costs in); lines named FORECAST are untested at this range", cut=CUT, k=K, seed=SEED, seated=A, crossers=B,
    configs_tried=0, configs_note="T2 method reused with its frozen k; the rules' own thresholds; no new configuration"), open(H / "results.json", "w"), indent=1)
print(json.dumps(dict(A=A, B=B), indent=1))
