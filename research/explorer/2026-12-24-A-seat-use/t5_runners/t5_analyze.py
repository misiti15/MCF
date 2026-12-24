# T5 step 2: late decision polls, seat slope, projection at 25 seats, practical cost. Live. Educational only.
import json, sqlite3, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
R = "/tmp/claude-0/-home-user-MCF/ef11b339-2159-527b-8efb-f9a55db8e490/scratchpad/"
O = R + "tmp_t5/"; S = R + "rb/research/explorer/2026-12-24-A-seat-use/t5_runners/"
AH = list("ABCDEFGH"); HALF = "2026-12-24"; rng = np.random.default_rng(20261224)
p = pd.read_pickle(O + "polls.pkl"); s = pd.read_csv(O + "seats.csv")
p = p[(p.day >= "2026-12-07") & p.acct.isin(AH + ["Gen"])].merge(s, on=["acct", "day"])
end = np.where(p.day == HALF, "12:50:00", "15:50:00")
win = (p.t >= "09:35:00") & (p.t <= end)
nt = p.nxt.dt.strftime("%H:%M:%S")
valid = p.nxt.notna() & ~p.nxt_first & (nt <= end) & (p.D >= 0) & (p.D <= 600)
p["C"] = p.D - p.ms / 1000
A = p[p.acct.isin(AH)]
wA, vA = win[A.index], valid[A.index]
out = {"educational": "Educational only - not financial advice", "source": "Live poll logs, Testing A-H, 12-07..12-24 (14 sessions, 12-24 half day)"}
out["drops"] = {"decision_polls_in_window": int((wA & (A.dec == 1)).sum()), "kept": int((wA & vA & (A.dec == 1)).sum()),
  "dropped_handover_pair": int((wA & (A.dec == 1) & A.nxt_first).sum()),
  "D_gt_600_same_process": int((wA & (A.dec == 1) & ~A.nxt_first & (A.D > 600)).sum()),
  "D_lt_0": int((wA & (A.dec == 1) & ~A.nxt_first & (A.D < 0)).sum()),
  "handover_pairs_that_would_read_as_late": int((wA & (A.dec == 1) & A.nxt_first & (A.D > 200) & (A.D <= 600)).sum()),
  "cold_start_decision_polls_kept": int((wA & vA & (A.dec == 1) & A["first"]).sum())}
k = p[win & valid].copy(); d = k[(k.dec == 1) & k.acct.isin(AH)].copy()

def share(x, c): return round(100 * float((x.D > c).mean()), 3)
def summ(x): return {"polls": len(x), "D_med": round(x.D.median(), 1), "D_p90": round(x.D.quantile(.9), 1), "D_max": float(x.D.max()),
                     "C_med": round(x.C.median(), 1), "fetch_med": round(x.ms.median() / 1000, 1), "late200_n": int((x.D > 200).sum()),
                     "late200_pct": share(x, 200), "gt237_pct": share(x, 237), "gt297_n": int((x.D > 297).sum()), "gt297_pct": share(x, 297)}
def cl(x, fn, B=2000):  # session bootstrap
    days = sorted(x.day.unique()); g = {a: b for a, b in x.groupby("day")}
    v = [fn(pd.concat([g[days[i]] for i in rng.integers(0, len(days), len(days))])) for _ in range(B)]
    return [round(float(np.percentile(v, q)), 3) for q in (2.5, 97.5)]
def late_ci(x, col="D", B=2000):
    g = x.assign(l=x[col] > 200).groupby("day").l.agg(["sum", "size"]).to_numpy(float)
    i = rng.integers(0, len(g), (B, len(g))); v = 100 * g[i, 0].sum(1) / g[i, 1].sum(1)
    return [round(float(np.percentile(v, q)), 2) for q in (2.5, 97.5)]

out["late"] = {}
for nm, x in (("with_1224", d), ("without_1224", d[d.day != HALF])):
    o = {"pooled": summ(x) | {"late200_ci95_session": late_ci(x)}}
    for a in AH: o[a] = summ(x[x.acct == a]) | {"late200_ci95_session": late_ci(x[x.acct == a]), "seats": sorted(map(int, x[x.acct == a].N.unique()))}
    out["late"][nm] = o
out["Gen_context"] = summ(k[(k.dec == 1) & (k.acct == "Gen")])
ad = d.groupby(["acct", "day"]).agg(N=("N", "first"), lane=("lane", "first"), wl=("n", "median"), polls=("D", "size"), D_med=("D", "median"),
     C=("C", "mean"), C_med=("C", "median"), D_p90=("D", lambda v: v.quantile(.9)), late200=("D", lambda v: int((v > 200).sum())),
     late297=("D", lambda v: int((v > 297).sum())), fetch=("ms", lambda v: v.median() / 1000)).reset_index()
nd = k[k.dec == 0].groupby(["acct", "day"]).C.median().rename("C_nondec").reset_index()
ad = ad.merge(nd, on=["acct", "day"])
ad.round(2).to_csv(S + "account_session.csv", index=False)
print(ad.pivot(index="acct", columns="day", values="late200").to_string())
at25 = d[d.N == 25]
out["observed_at_25"] = {f"{a}": summ(x) | {"sessions": int(x.day.nunique())} for a, x in at25.groupby("acct")}

# slope, two-way fixed effects, poll-weighted
def fit(x, col="N", y="C"):
    a = pd.get_dummies(x.acct).to_numpy(float); t = pd.get_dummies(x.day).to_numpy(float)[:, 1:]
    w = np.sqrt(x.polls.to_numpy(float))[:, None]; X = np.hstack([x[[col]].to_numpy(float), a, t])
    return float(np.linalg.lstsq(X * w, x[y].to_numpy(float) * w[:, 0], rcond=None)[0][0])
def bfit(x, by, B=2000, y="C"):
    ks = x[by].unique(); g = {q: x[x[by] == q] for q in ks}; v = []
    for _ in range(B):
        z = [g[q].assign(**{by: f"{j}"}) for j, q in enumerate(rng.choice(ks, len(ks)))]
        z = pd.concat(z)
        if z.groupby("acct").N.nunique().max() > 1: v.append(fit(z, y=y))
    return [round(float(np.percentile(v, q)), 2) for q in (2.5, 97.5)]
sl = {}
for nm, x in (("main_AH", ad), ("AH_without_1224", ad[ad.day != HALF]), ("without_A_lane", ad[ad.acct != "A"])):
    sl[nm] = {"n": len(x), "s_per_setup": round(fit(x), 2), "ci95_session": bfit(x, "day"), "ci95_account": bfit(x, "acct")}
sl["leave_one_account_out"] = {a: round(fit(ad[ad.acct != a]), 2) for a in AH}
rs = ad.assign(day=ad.day)  # residual spread between runs after account + date
M = ad.C - ad.groupby("acct").C.transform("mean") - ad.groupby("day").C.transform("mean") + ad.C.mean()
sl["acct_day_residual_sd_s"] = round(float(M.std()), 1); sl["within_account_sd_of_N"] = round(float((ad.N - ad.groupby("acct").N.transform("mean")).std()), 2)
sl["corr_decision_vs_nondecision_compute_within_acct"] = round(float(np.corrcoef(ad.C - ad.groupby("acct").C.transform("mean"), ad.C_nondec - ad.groupby("acct").C_nondec.transform("mean"))[0, 1]), 2)
# between accounts: does seat count explain who is slow?
m = ad.groupby("acct")[["N", "C"]].mean(); sl["between_accounts"] = {"mean_seats_and_mean_compute_s": m.round(1).to_dict("index"), "corr": round(float(m.corr().iloc[0, 1]), 2)}
out["slope"] = sl

# exploratory: only polls 09:50-15:00 (after 15:00 most entry windows are shut and a poll takes ~12 s, which dilutes the mean slope)
act = d[(d.t >= "09:50:00") & (d.t < "15:00:00")].copy()
ada = act.groupby(["acct", "day"]).agg(N=("N", "first"), polls=("D", "size"), C=("C", "mean")).reset_index()
sl["exploratory_0950_1500_polls"] = {"n": len(ada), "s_per_setup": round(fit(ada), 2), "ci95_session": bfit(ada, "day"), "ci95_account": bfit(ada, "acct")}
out["late_0950_1500_only"] = {"pooled": summ(act)} | {a: summ(act[act.acct == a]) for a in AH}
# projection: every decision poll + slope x (25 - seats)
def proj(sv, kind="add", x=d):
    r = {}; gap = 25 - x.N
    z = x.assign(P=x.D + sv * gap if kind == "add" else x.ms / 1000 + x.C * (1 + sv / x.C.mean() * gap))
    for a in AH:
        v = z[z.acct == a]; r[a] = {"late_pct": round(100 * float((v.P > 200).mean()), 2), "ci95": late_ci(v, "P"), "gt297_pct": round(100 * float((v.P > 297).mean()), 2)}
    r["pooled"] = {"late_pct": round(100 * float((z.P > 200).mean()), 2), "ci95": late_ci(z, "P"), "gt297_pct": round(100 * float((z.P > 297).mean()), 2)}
    return r
out["projection"] = {}
main = sl["main_AH"]["s_per_setup"]
for nm, x in (("with_1224", d), ("without_1224", d[d.day != HALF])):
    out["projection"][nm] = {f"window_slope_{main}": proj(main, x=x), "pollcost_upper_6.38_REQUIRED": proj(6.38, x=x),
        "pollcost_holdout_4.58": proj(4.58, x=x), "pollcost_all_1.10": proj(1.10, x=x), "exploratory_proportional_4.58": proj(4.58, "mult", x)}
sa = sl["exploratory_0950_1500_polls"]["s_per_setup"]
out["projection"]["exploratory_0950_1500"] = {f"slope_{sa}": proj(sa, x=act), "slope_6.38": proj(6.38, x=act)}
lateA = d[(d.acct != "A") | (d.day >= "2026-12-15")]
out["projection"]["exploratory_A_since_1215_cut"] = {f"{v}": proj(v, x=lateA)["A"] for v in (1.10, main, 6.38)}
out["projection"]["mean_extra_setups"] = {a: round(float((25 - d[d.acct == a].N).mean()), 1) for a in AH}

# coverage: decision minutes never polled
miss = []
for (a, day), x in p[p.acct.isin(AH)].groupby(["acct", "day"]):
    have = set(x.lm); last = "12:49" if day == HALF else "15:49"
    for m in pd.date_range(f"{day} 09:34", f"{day} {last}", freq="5min"):
        lm = f"{m:%H:%M}"
        if lm in have: continue
        prev = x[x.ts < m + pd.Timedelta(minutes=1)]
        if not len(prev): why = "late start"
        elif bool(prev.iloc[-1].nxt_first): why = "handover"
        elif prev.iloc[-1].D > 600: why = "runner stall on a non-decision poll"
        elif bool(prev.iloc[-1]["first"]): why = "cold-start poll after handover"
        elif prev.iloc[-1].dec == 0: why = "slow non-decision poll"
        else: why = "slow decision poll (> 297 s)"
        r = prev.iloc[-1] if len(prev) else None
        # last decision poll before the miss
        pdv = prev[prev.dec == 1].D.iloc[-1] if len(prev) and (prev.dec == 1).any() else None
        miss.append((a, day, lm, why, None if r is None else r.t, None if r is None else r.D, None if r is None else int(r.dec), pdv))
miss = pd.DataFrame(miss, columns="acct day lm why last_t last_D last_dec prev_dec_D".split()); miss.to_csv(S + "missed_minutes.csv", index=False)
exp = sum(76 if day != HALF else 40 for _ in AH for day in sorted(d.day.unique()))
out["missed_decision_minutes"] = {"expected": exp, "by_cause": miss.why.value_counts().to_dict(),
   "slow_decision_by_account": miss[miss.why.str.startswith("slow dec")].acct.value_counts().to_dict(), "rows": miss[~miss.why.isin(["late start", "handover"])].astype(str).values.tolist()}
# what follows a poll, by duration
y = d.copy(); y["next_dec_missed"] = [((r.ts.floor("1min") + pd.Timedelta(minutes=4)).strftime("%H:%M") not in LM) for r in y.itertuples()
    for LM in [LMS[(r.acct, r.day)]]] if (LMS := {g: set(v.lm) for g, v in p.groupby(["acct", "day"])}) else None
y["next_first"] = False
b = pd.cut(y.D, [-1, 57, 117, 177, 200, 237, 297, 600])
out["next_decision_missed_by_D"] = {str(i): {"polls": int(len(v)), "missed": int(v.next_dec_missed.sum()), "pct": round(100 * v.next_dec_missed.mean(), 1)} for i, v in y.groupby(b)}

# order delay: signals.ts is the poll START; the order time is orders.created_at. Delay = order time - decision bar close.
sg = []
F = {"H": "primary", "G": "testing", "A": "testing2", "B": "explore1", "C": "livelab", "D": "testingd", "E": "testinge", "F": "testingf"}
for a, f in F.items():
    c = sqlite3.connect(f"file:{R}data/tree/{f}/journal.db?mode=ro", uri=True)
    x = pd.read_sql("""select s.day, s.ts, o.created_at, s.side, s.ref_price, s.stop, t.entry from orders o join signals s on s.broker_order_id=o.broker_order_id and s.run_id=1
        left join trades t on t.broker_order_id=o.broker_order_id and t.run_id=1 where o.run_id=1 and s.day>='2026-12-07' and s.status='submitted'""", c)
    x["acct"] = a; sg.append(x)
sg = pd.concat(sg)
for v in ("ts", "created_at"):
    sg[v] = pd.to_datetime(sg[v], utc=True, format="mixed").dt.tz_convert("America/New_York").dt.tz_localize(None).astype("datetime64[ns]")
sg = sg.drop_duplicates(["acct", "ts", "created_at", "ref_price", "stop"])
q = p[["acct", "day", "ts", "D", "dec", "nxt_first", "N"]].rename(columns={"ts": "pt"}); q["pt"] = q.pt.astype("datetime64[ns]")
sg = pd.merge_asof(sg.sort_values("ts"), q.sort_values("pt"), left_on="ts", right_on="pt", by=["acct", "day"], tolerance=pd.Timedelta(seconds=5), direction="nearest")
out["order_match"] = {"orders": len(sg), "matched_to_a_decision_poll": int((sg.dec == 1).sum())}
sg = sg[sg.dec == 1].copy(); sg["delay"] = (sg.created_at - sg.pt.dt.floor("1min")).dt.total_seconds()
sg["drift"] = sg.side * (sg.entry - sg.ref_price) / (sg.ref_price - sg.stop).abs()   # R paid between decision close and fill
def q3(v): return {"n": len(v), "delay_med": round(v.delay.median(), 1), "p90": round(v.delay.quantile(.9), 1), "max": round(v.delay.max(), 1),
     "gt200_n": int((v.delay > 200).sum()), "gt200_pct": round(100 * float((v.delay > 200).mean()), 2)}
ok = ~sg.nxt_first
out["order_delay_s_after_decision_close"] = {"all": q3(sg), "in_late_polls": q3(sg[ok & (sg.D > 200)]), "in_on_time_polls": q3(sg[ok & (sg.D <= 200)]),
   "by_account": {a: q3(v) for a, v in sg.groupby("acct")}, "A_since_1215": q3(sg[(sg.acct == "A") & (sg.day >= "2026-12-15")])}
z = sg[sg.drift.notna()].copy(); z["dr"] = z.drift.clip(-1, 1)
def dci(v):
    g = v.groupby("day").dr.agg(["sum", "size"]).to_numpy(float); i = rng.integers(0, len(g), (2000, len(g))); w = g[i, 0].sum(1) / g[i, 1].sum(1)
    return [round(float(np.percentile(w, q)), 3) for q in (2.5, 97.5)]
out["exploratory_entry_drift_R_by_delay"] = {str(b): {"n": len(v), "mean_R_clipped_1R": round(float(v.dr.mean()), 4), "ci95_session": dci(v), "median_R": round(float(v.drift.median()), 4)}
   for b, v in z.groupby(pd.cut(z.delay, [0, 60, 120, 200, 600])) if len(v)}
pp = p[win & p.acct.isin(AH)]; out["polls_per_full_session_of_375_minutes"] = {a: int(v[v.day != HALF].groupby("day").size().median()) for a, v in pp.groupby("acct")}
# context: Testing A by OPS-POLL period; watchlist size; time of day; clock hour
a = d[d.acct == "A"]
out["testing_A_periods"] = {n: summ(a[(a.day >= lo) & (a.day <= hi)]) | {"lane": sorted(map(int, a[(a.day >= lo) & (a.day <= hi)].lane.unique())), "band_200_215": int(a[(a.day >= lo) & (a.day <= hi)].D.between(200.5, 215).sum())}
   for n, lo, hi in (("before_guard_12-07..12-10", "2026-12-07", "2026-12-10"), ("guard_12-11..12-14", "2026-12-11", "2026-12-14"), ("guard+cut_12-15..12-24", "2026-12-15", HALF))}
out["watchlist"] = {"min": int(d.n.min()), "max": int(d.n.max()), "by_day_median": d.groupby("day").n.median().astype(int).to_dict()}
out["by_hour"] = {h: summ(v) for h, v in d.groupby(d.t.str[:2])}
out["late_rows"] = d[d.D > 200][["acct", "day", "t", "D", "ms", "N", "first"]].astype(str).values.tolist()
out["late_by_acct_day"] = {f"{r.acct} {r.day}": int(r.late200) for r in ad[ad.late200 > 0].itertuples()}
out["n_acct_sessions_with_late"] = int((ad.late200 > 0).sum())
hi = sl["main_AH"]["ci95_account"][1]
out["projection"]["exploratory_account_ci_upper"] = {f"{hi}": proj(hi)}
ok1 = {w: {a: out["projection"][w]["pollcost_upper_6.38_REQUIRED"][a]["late_pct"] <= 1 for a in AH} for w in ("with_1224", "without_1224")}
out["verdict"] = {"bar": "<= 1% late (> 200 s) decision polls at 25 seats in EACH account at slope 6.38", "by_account_carry": ok1, "all_accounts_carry": all(ok1["with_1224"].values()) and all(ok1["without_1224"].values())}
out["configurations"] = {"planned": ["T5 window slope projection", "T5 upper slope 6.38 (required by amendment 38)"],
  "repeat_without_1224": "same two, counted in the study-wide half-day line",
  "exploratory": ["slope leave-one-account-out x8 (includes without A)", "projection 4.58", "projection 1.10", "projection proportional 4.58", "slope + projection 09:50-15:00 polls",
                  "projection 6.38 on 09:50-15:00 polls", "Testing A since 12-15 (3 slopes, 3)", "entry drift by order delay", "projection at account-bootstrap upper slope"], "exploratory_n": 18}
json.dump(out, open(S + "results.json", "w"), indent=1, default=str)
for q in ("drops", "slope", "late_0950_1500_only", "missed_decision_minutes", "next_decision_missed_by_D", "order_match", "order_delay_s_after_decision_close",
          "exploratory_entry_drift_R_by_delay", "polls_per_full_session_of_375_minutes", "observed_at_25", "testing_A_periods"): print(q, json.dumps(out[q], default=str), "\n")
print(out["projection"]["exploratory_account_ci_upper"], out["verdict"])
print(json.dumps({q: out["projection"][q] for q in out["projection"] if q.startswith("explor") or q.startswith("mean")}))
for nm in ("with_1224", "without_1224"):
    print(nm); print(pd.DataFrame({q: {a: v["late_pct"] for a, v in r.items()} for q, r in out["projection"][nm].items()}))
