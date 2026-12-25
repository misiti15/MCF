"""A10 T1 census + T4 arithmetic. Educational only - not financial advice. Read-only on every source.
python3 -B run.py <trunk checkout> <genx_1205 dir>"""
import collections, glob, importlib.util, json, os, re, sys
import numpy as np, pandas as pd, yaml
TW, GX = sys.argv[1], sys.argv[2]
HERE = os.path.dirname(os.path.abspath(__file__)); RB = os.path.abspath(HERE + "/../../../..")
D = RB + "/research/explorer/2026-12-24-A-seat-use/data/"; TR = RB + "/research/accel_1222/truth/"
sp = importlib.util.spec_from_file_location("robust", TW + "/mcf/analytics/robust.py"); rb = importlib.util.module_from_spec(sp); sp.loader.exec_module(rb)
NEEDD, NEEDT = 15, 30
med = lambda x: dict(n=len(x), median=float(np.median(x)), lo=float(min(x)), hi=float(max(x))) if len(x) else dict(n=0)

# ---------------------------------------------------------------- Live
ss = pd.read_csv(D + "setup_sessions.csv.gz"); tr = pd.read_csv(D + "trades.csv.gz")
SESS = sorted(ss.date.unique()); IX = {d: i for i, d in enumerate(SESS)}; LAST = SESS[-1]
upto = lambda d: sum(s < d for s in SESS)               # sessions strictly before d
between = lambda a, b: upto(b) - upto(a)                 # sessions in [a, b): 0 = same session

# ---------------------------------------------------------------- runs (2-year screen)
files = [(os.path.basename(f)[:-5], f) for f in sorted(glob.glob(TW + "/research/generator/runs/*.json"))]
files += [("GENX-" + f.split("/batch")[-1][:2], f) for f in sorted(glob.glob(GX + "/batch*/run.json"))]
files += [("FILL-" + f[-7:-5], f) for f in sorted(glob.glob(TW + "/research/generator/genfill_1221/batch*.json"))]
assert len(files) == 22
CLEAN = {"valid_sessions_192": "2026-10-07", "valid_sessions_212": "2026-11-04", "valid_sessions_232": "2026-12-03"}
runs, picks = [], []
for b, f in files:
    j = json.load(open(f)); rj = j["rejected_before_screen"]; sd = j.get("seeds") or {}; t = j["top50_finalists"]
    seeds = sd.get("screened") or 0
    big = max((p["screen"] for p in j["picks"]), key=lambda x: x["valid"]["n"])
    vs = round(big["valid"]["n"] / big["per_day_valid"])
    pk = {p["screen"]["key"] for p in j["picks"]}; t1 = [x for x in t if x["tier1"]]
    # trades counted in the screen's validation block on sessions after 10-07 (counts60 = the screened trades per session)
    after = tot = 0
    for p in j["picks"]:
        c = p["screen"].get("counts60"); w = p["screen"].get("recent_window")
        if c and w[1] > "2026-10-07":
            k = 20 if w[1] == "2026-11-04" else 40
            after += sum(c[-k:]); tot += p["screen"]["valid"]["n"]
    runs.append(dict(batch=b, date=j["date"], seed=j["seed"], draws=j["n_tried"] - seeds + sum(rj.values()),
        rej_invalid=rj["invalid"], rej_seen=rj["seen"] + rj["dup"], rej_family=rj["tried_family"], random_screened=j["n_tried"] - seeds,
        seed_variants=sd.get("variants") or 0, seed_screened=seeds, screened=j["n_tried"], rankable=j["n_scored"], tier1=j["n_tier1"],
        t1_in_top50=len(t1), t1_overlap=sum(bool(x["skipped_overlap"]) for x in t1),
        t1_picked=sum(x["key"] in pk for x in t1),
        t1_not_reached=sum(x["key"] not in pk and not x["skipped_overlap"] for x in t1),
        picked=len(pk), picked_not_tier1=sum(not p["screen"]["tier1"] for p in j["picks"]),
        runtime_min=round(j["runtime_s"] / 60, 1), valid_sessions=vs, screen_data_to=CLEAN[f"valid_sessions_{vs}"],
        pick_valid_trades_after_1007=after, pick_valid_trades=tot))
    for p in j["picks"]:
        s = p["screen"]
        picks.append(dict(setup=p["name"], batch=b, gen_date=j["date"], side=p["spec"]["side"], window=p["spec"]["window"], geom=p["spec"]["geom"],
            key=s["key"], tier1=s["tier1"], seeded=bool(s.get("seed")), scr_valid_r=s["valid"]["exp_r"], scr_per_day=s["per_day"], scr_max_overlap=s["max_overlap"]))
R = pd.DataFrame(runs); P = pd.DataFrame(picks); assert P.setup.is_unique
names = set(P.setup)

# ---------------------------------------------------------------- never seated: reasons as written in the notes
b10 = "GEN-BATCH-10 (ledger 2026-12-15): below the top 10 by screen score"; bz = "GEN-FILL-1221 SUMMARY: too busy (9.6-35.6 screen signals/day)"
op = "GEN-FILL-1221 SUMMARY: opposite-side crowding > 5% in every eligible account"; si = "GEN-FILL-1221 SUMMARY: similar setup in every account with room"
WHY = {"GEN-261205-25": "SEATFILL-1204 ledger: overlap 0.60 = the owner's stop line", **{f"GEN-261205-{k}": b10 for k in ("02", "09", "10", "12", "15")},
       **{f"GEN-261221-{k}": bz for k in ("03", "12", "15", "17", "19")}, **{f"GEN-261221-{k}": op for k in ("01", "04", "20")},
       **{f"GEN-261221-{k}": si for k in ("06", "10")}, "GEN-261221-05": "GEN-FILL-1221 SUMMARY: long/short mix"}

# ---------------------------------------------------------------- state today (config for session 12-28)
cfg = collections.defaultdict(dict)
for a, f in [("primary", TW + "/config/default.yaml")] + [(os.path.basename(f)[8:-5], f) for f in glob.glob(TW + "/config/account_*.yaml") if "account_primary" not in f]:
    for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
        if k in names: cfg[k][a] = v
def state(k):
    c = cfg.get(k)
    if not c: return "never seated", ""
    on = [a for a, v in c.items() if v.get("enabled") and a != "graveyard"]
    if on: return "testing", ",".join(on)
    g = c.get("graveyard") or {}
    if any("retired" in v for v in c.values()): return "retired", ""
    if any("archived" in v for v in c.values()): return "archived", ""
    return ("graveyard", "graveyard") if g.get("enabled") else ("off", "")

# ---------------------------------------------------------------- per setup
rows = []
SG = {k: g.sort_values("date") for k, g in ss[ss.setup.isin(names)].groupby("setup")}; TG = {k: g for k, g in tr[tr.setup.isin(names)].groupby("setup")}
for p in P.to_dict("records"):
    k = p["setup"]; r = dict(p); g = SG.get(k); st, sa = state(k); r["state_1228"], r["state_account"] = st, sa
    r["never_seated_reason"] = "" if g is not None else WHY.get(k[:13], "no note found")
    if g is not None:
        r["seat_date"], r["seat_account"] = g.date.iat[0], g.account.iat[0]
        dd = g.groupby("date").agg(tr=("trades", "sum"), sg=("signals", "sum")); act = list(dd.index)
        r["active_days"] = len(act); r["active_days_testing"] = int(g[g.account != "graveyard"].date.nunique()); r["last_seat"] = act[-1]
        gy = g[g.account == "graveyard"].date; r["first_gy"] = gy.iat[0] if len(gy) else ""
        r["sessions_possible"] = len(SESS) - IX[act[0]]
        sig = dd[(dd.sg > 0) | (dd.tr > 0)]; tdays = dd[dd.tr > 0]
        r["signals"] = int(dd.sg.sum()); r["first_signal"] = sig.index[0] if len(sig) else ""; r["first_trade"] = tdays.index[0] if len(tdays) else ""
        r["traded_days"], r["trades"] = len(tdays), int(dd.tr.sum())
        ct = dd.tr.cumsum(); hit = ct[ct >= NEEDT]; r["d15"] = act[NEEDD - 1] if len(act) >= NEEDD else ""; r["t30"] = hit.index[0] if len(hit) else ""
        r["clock_date"] = max(r["d15"], r["t30"]) if r["d15"] and r["t30"] else ""
        cum = np.arange(1, len(act) + 1); tc = (dd.tr > 0).cumsum(); h2 = dd.index[(tc.values >= NEEDD) & (ct.values >= NEEDT)]
        r["clock_date_traded15"] = h2[0] if len(h2) else ""
        r["seat_days_to_clock"] = act.index(r["clock_date"]) + 1 if r["clock_date"] else np.nan
        r["age_group"] = "reached" if r["clock_date"] else "too early" if r["sessions_possible"] < NEEDD else "old enough, not reached"
    if k in TG:
        t = TG[k]; dd = rb.by_day([[d, len(x), x.r.sum()] for d, x in t.groupby("date")]); tot = t.r.sum(); n = len(t); best = max(v[1] for v in dd.values())
        r.update(live_total_r=round(tot, 3), live_avg_r=round(tot / n, 4), live_wo_best=rb.wo_top_days(dd, 1), live_wo_top2=rb.wo_top_days(dd, 2),
                 best_day_share=round(best / tot, 3) if tot > 0 else np.nan, day_t=rb.day_t_daily(dd), trades_file_n=n)
    rows.append(r)
C = pd.DataFrame(rows).round(4)
C["judged"] = C.clock_date.fillna("") != ""; C["seated"] = C.seat_date.notna()
el = lambda a, b: [between(x, y) if isinstance(x, str) and x and isinstance(y, str) and y else np.nan for x, y in zip(C[a], C[b])]
for n, a, b in (("el_gen_seat", "gen_date", "seat_date"), ("el_seat_signal", "seat_date", "first_signal"), ("el_signal_trade", "first_signal", "first_trade"),
                ("el_trade_clock", "first_trade", "clock_date"), ("el_seat_clock", "seat_date", "clock_date"), ("el_gen_clock", "gen_date", "clock_date")): C[n] = el(a, b)
C.to_csv(HERE + "/per_setup.csv", index=False)

# ---------------------------------------------------------------- funnel
def funnel(r, c):
    s = c[c.seated]; old = s[s.sessions_possible >= NEEDD]
    has = lambda x, k: int((x[k].fillna("") != "").sum()); z = lambda k: int(r[k].sum())
    st = [("draw -> legal", z("draws"), z("draws") - z("rej_invalid")), ("legal -> not seen / new family", z("draws") - z("rej_invalid"), z("random_screened")),
          ("screened (random + lab seeds) -> rankable", z("screened"), z("rankable")), ("rankable -> tier 1", z("rankable"), z("tier1")),
          ("tier 1 -> not stopped by overlap", z("tier1"), z("tier1") - z("t1_overlap")), ("not stopped -> picked (batch size)", z("tier1") - z("t1_overlap"), z("t1_picked")),
          ("all picks (tier 1 or not) -> seated", len(c), len(s)), ("seated -> first signal", len(s), has(s, "first_signal")),
          ("first signal -> first trade", has(s, "first_signal"), has(s, "first_trade")),
          ("OLD ENOUGH only: seated -> first trade", len(old), has(old, "first_trade")), ("OLD ENOUGH only: first trade -> 15 active days + 30 trades", has(old, "first_trade"), int(old.judged.sum()))]
    o = [dict(stage=a, n_in=i, n_out=k, lost=i - k, share_lost=round(1 - k / i, 4) if i else None) for a, i, k in st]
    return dict(stages=o, picked_not_tier1=z("picked_not_tier1"), too_early=int((s.age_group == "too early").sum()), judged=int(s.judged.sum()),
                judged_state=s[s.judged].state_1228.value_counts().to_dict(), not_reached_old_state=s[s.age_group == "old enough, not reached"].state_1228.value_counts().to_dict(),
                too_early_state=s[s.age_group == "too early"].state_1228.value_counts().to_dict())
J, SE = C[C.judged], C[C.seated]
res = dict(note="Educational only - not financial advice. Stages up to picked: 2-year screen. From seated on: Live, LR8 costs, 2026-10-06..12-24.",
           pooled=funnel(R, C), per_batch={b: funnel(R[R.batch == b], C[C.batch == b]) for b in R.batch}, runs=runs)
EL = ["el_gen_seat", "el_seat_signal", "el_signal_trade", "el_trade_clock", "el_seat_clock", "el_gen_clock"]
res["elapsed"] = dict(run_minutes=med(R.runtime_min), all_that_got_there={e: med(C[e].dropna()) for e in EL}, judged_only={e: med(J[e].dropna()) for e in EL})
res["elapsed_per_batch"] = {b: {e: med(g[e].dropna()) for e in EL} for b, g in C.groupby("batch", sort=False)}
def km(c, by=(15, 20, 25, 30, 35, 40, 45)):                          # share judged by session n since the first seat; the only censoring is today's date
    t = np.array([between(a, b) + 1 if j else q for a, b, j, q in zip(c.seat_date, c.clock_date, c.judged, c.sessions_possible)]); e = c.judged.values
    S, o, mid = 1.0, {}, None
    for n in range(1, 60):
        risk = (t >= n).sum()
        if risk < 5: break
        S *= 1 - ((t == n) & e).sum() / risk
        if mid is None and S <= .5: mid = n
        if n in by: o[str(n)] = dict(share_judged=round(1 - S, 3), at_risk=int(risk))
    return dict(curve=o, session_half_judged=mid)
res["share_judged_by_session"] = dict(all=km(SE), first9=km(SE[SE.gen_date <= "2026-10-29"]), later=km(SE[SE.gen_date > "2026-10-29"]))
# seat-days
inv = lambda x: int(x.sum())
used = SE.active_days.sum(); par = []
for _, x in J.iterrows():
    a = list(SG[x.setup].date.unique()); q = lambda d: a.index(d)
    f15, f30 = q(x.d15), q(x.t30); ft = q(x.first_trade); fs = q(x.first_signal)
    par.append(dict(before_signal=fs, signal_to_trade=ft - fs, trade_to_15days=max(0, f15 - ft) + 1 if f15 >= ft else 1, wait_for_30_trades=max(0, f30 - max(f15, ft)), total=q(x.clock_date) + 1, bind="days" if f15 >= f30 else "trades"))
B = pd.DataFrame(par); assert (B.before_signal + B.signal_to_trade + B.trade_to_15days + B.wait_for_30_trades == B.total).all()
gyd = sum((SG[k].account == "graveyard").sum() for k in SE.setup)
grp = SE.groupby("age_group").active_days.agg(["size", "sum"])
res["seat_days"] = dict(all_gen=int(used), in_testing_and_generator=int(used - gyd), in_graveyard=int(gyd), by_group={k: dict(setups=int(v["size"]), seat_days=int(v["sum"])) for k, v in grp.iterrows()},
    judged_setup_to_clock=med(J.seat_days_to_clock), judged_after_clock=int((J.active_days - J.seat_days_to_clock).sum()), all_seat_days_per_judged=round(used / len(J), 1),
    old_enough_seat_days_per_judged=round(SE[SE.age_group != "too early"].active_days.sum() / len(J), 1),
    split_mean_per_judged=B.drop(columns="bind").mean().round(1).to_dict(), split_sum=B.drop(columns="bind").sum().astype(int).to_dict(), binding=B.bind.value_counts().to_dict(),
    silent_seat_days=int((ss[ss.setup.isin(names)].trades == 0).sum()))
O = SE[SE.age_group == "old enough, not reached"]
res["old_enough_not_reached"] = dict(n=len(O), had_15_days=int((O.active_days >= NEEDD).sum()), had_30_trades=int((O.trades >= NEEDT).sum()), no_trade=int((O.trades == 0).sum()), trades=med(O.trades),
    projected_sessions_to_30_trades_at_own_rate=med([30 * a / t for a, t in zip(O.active_days, O.trades) if t > 0]), graveyard_before_clock=int((O.first_gy != "").sum()))
rest = J[J.first_gy != ""]; res["judged_went_to_graveyard"] = dict(n=len(rest), before_clock=int((rest.first_gy <= rest.clock_date).sum()), after=int((rest.first_gy > rest.clock_date).sum()))
res["states"] = C.state_1228.value_counts().to_dict()
# Live result (Live only), description
def rec(k):
    t = tr[tr.setup.isin(set(k))]; dd = rb.by_day([[d, len(x), x.r.sum()] for d, x in t.groupby("date")]); tot = t.r.sum()
    return dict(setups=int(t.setup.nunique()), trades=len(t), avg_r=round(tot / len(t), 4), wo_best=round(rb.wo_top_days(dd, 1), 4), wo_top2=round(rb.wo_top_days(dd, 2), 4),
        best_day_share=round(max(v[1] for v in dd.values()) / tot, 3) if tot > 0 else None, best_day=max(dd, key=lambda d: dd[d][1]), day_t=round(rb.day_t_daily(dd), 2))
res["live_record"] = dict(all=rec(SE.setup), judged=rec(J.setup), too_early=rec(SE[SE.age_group == "too early"].setup), old_not_reached=rec(O.setup),
    judged_avg_gt0=int((J.live_avg_r > 0).sum()), judged_avg_and_wo_best_gt0=int(((J.live_avg_r > 0) & (J.live_wo_best > 0)).sum()),
    judged_avg_wo_best_gt0_t1=int(((J.live_avg_r > 0) & (J.live_wo_best > 0) & (J.day_t > 1)).sum()), judged_avg_and_wo_best_le0=int(((J.live_avg_r <= 0) & (J.live_wo_best <= 0)).sum()))

# ---------------------------------------------------------------- T4 arithmetic
wk = lambda d: pd.Timestamp(d).strftime("%G-W%V"); W = SE.seat_date.map(wk).value_counts().sort_index(); WJ = J.clock_date.map(wk).value_counts().sort_index()
k9 = res["share_judged_by_session"]; late = SE[SE.seat_date >= "2026-12-07"]; pace = len(late) / 3
free = 45                                                             # empty testing seats on 12-24 (A7 NOTES, Live)
shelf = int((~C.seated).sum()); w40 = k9["first9"]["curve"].get("40", {}).get("share_judged"); lt = k9["later"]["curve"]
t4 = dict(seated_per_week=W.to_dict(), reached_clock_per_week=WJ.to_dict(), pace_per_week_since_1207=round(pace, 1), picks_on_shelf_unseated=shelf,
    longest_stage_judged="first trade -> clock", tier1_per_run=med(R.tier1), tier1_left_not_reached=int(R.t1_not_reached.sum()), picked_per_run=med(R.picked))
t4["whatif_2x_specs"] = dict(extra_runtime_min_per_run=float(R.runtime_min.median()), extra_tier1_per_run_mean=round(R.tier1.mean(), 1), extra_picks_with_same_batch_size=0, extra_judged=0,
    if_batch_size_doubled_too="same as twice the seats: each extra pick needs a seat")
occ = lambda m: round(pace * 5 * m / 5, 0)
t4["whatif_2x_seats"] = dict(now=dict(seated_per_week=round(pace, 1), judged_per_week_eventually={k: round(pace * v["share_judged"], 1) for k, v in k9["all"]["curve"].items()}),
    doubled=dict(seated_per_week=round(2 * pace, 1), judged_per_week_eventually={k: round(2 * pace * v["share_judged"], 1) for k, v in k9["all"]["curve"].items()}),
    standing_seats_needed={f"{m}_sessions_held": dict(now=round(pace * m / 5), doubled=round(2 * pace * m / 5)) for m in (15, 20, 30)},
    free_seats_1224=free, weeks_until_free_seats_full_at_extra_pace=round(free / pace, 1), first_extra_judgement_after_sessions=NEEDD)
res["t4"] = t4

# ---------------------------------------------------------------- cross-checks
X = {}; bad = lambda m: dict(checked=m[0], disagree=len(m[1]), examples=m[1][:12])
reg = [json.loads(l) for l in open(TW + "/research/generator/registry.jsonl")]; rk = collections.Counter(r["k"] for r in reg); rd = collections.Counter(r["d"] for r in reg)
X["screened_vs_registry_lines"] = {d: [int(n), rd.get(d, 0)] for d, n in R.groupby("date").screened.sum().items() if n != rd.get(d, 0)}
X["registry_duplicate_keys"] = {k: [r["d"] for r in reg if r["k"] == k] for k, v in rk.items() if v > 1}
X["picks_missing_from_registry"] = [a[:13] for a, k in zip(P.setup, P.key) if k not in rk]
nm = {r["name"] for r in reg if "name" in r}; X["registry_named_vs_seated"] = dict(named=len(nm), seated=len(SE), only_registry=sorted(nm - set(SE.setup)), only_live=sorted(set(SE.setup) - nm))
gx = {json.loads(l)["k"] for b in glob.glob(GX + "/batch*/registry.jsonl") for l in open(b)}; X["genx_own_registry"] = dict(keys=len(gx), screened=int(R[R.date == "2026-12-05"].screened.sum()), not_in_trunk_registry=len(gx - set(rk)))
X["tier1_top50_equals_n_tier1"] = bool((R.tier1 == R.t1_in_top50).all())
X["random_screened_is_3000_every_run"] = bool((R.random_screened == 3000).all())
tl = lambda d: C[C.seated].set_index("setup")
Q = C[C.seated].set_index("setup")
X["trades_sessions_file_vs_trades_file"] = bad((len(Q), [k[:13] for k in Q.index if Q.trades[k] != (0 if np.isnan(Q.trades_file_n[k]) else Q.trades_file_n[k])]))
c20 = json.load(open(TW + "/docs/live/c20.json"))["setups"]; X["trades_vs_c20"] = bad((len(Q), [[k[:13], int(Q.trades[k]), c20.get(k, {}).get("n", 0)] for k in Q.index if Q.trades[k] != c20.get(k, {}).get("n", 0)]))
X["traded_days_vs_c20"] = bad((len(Q), [[k[:13], int(Q.traded_days[k]), c20.get(k, {}).get("days", 0)] for k in Q.index if Q.traded_days[k] != c20.get(k, {}).get("days", 0)]))
ar = json.load(open(TW + "/docs/live/arena_reps.json"))["setups"]; cut = "2026-12-18"; o = [[], [], []]
for k in Q.index:
    g = SG[k][SG[k].date <= cut]; a = ar.get(k)
    if not len(g) and a is None: continue
    a = a or dict(active_days=0, traded_days=0, trades=0); v = (g.date.nunique(), g[g.trades > 0].date.nunique(), int(g.trades.sum()))
    for i, m in enumerate(("active_days", "traded_days", "trades")):
        if v[i] != a[m]: o[i].append([k[:13], int(v[i]), a[m]])
X["arena_reps_is_to"] = cut + " (file has no date; its counts match ours cut at this session)"
for i, m in enumerate(("active_days", "traded_days", "trades")): X["to1218_vs_arena_reps_" + m] = bad((len([k for k in Q.index if k in ar]), o[i]))
gl = pd.read_csv(TR + "gen_latency.csv").set_index("setup"); G = [k for k in Q.index if k in gl.index]; nz = lambda x: x if isinstance(x, str) else ""
X["first_seat_vs_gen_latency"] = bad((len(G), [[k[:13], Q.seat_date[k], nz(gl.first_seat[k])] for k in G if Q.seat_date[k] != nz(gl.first_seat[k])]))
X["first_trade_vs_gen_latency"] = bad((len(G), [[k[:13], nz(Q.first_trade[k]), nz(gl.first_active[k])] for k in G if nz(Q.first_trade[k]) != nz(gl.first_active[k]) and nz(Q.first_trade[k]) <= "2026-12-21"]))
X["clock_traded15_vs_gen_latency"] = bad((len(G), [[k[:13], nz(Q.clock_date_traded15[k]), nz(gl.reps_met_date[k])] for k in G if nz(Q.clock_date_traded15[k]) != nz(gl.reps_met_date[k]) and (nz(Q.clock_date_traded15[k]) or "9") <= "2026-12-21"]))
X["clock_defs"] = dict(rule24_enabled_days=int(Q.judged.sum()), traded_days_definition=int((Q.clock_date_traded15 != "").sum()), gen_latency_to_1221_these_setups=int(sum(nz(gl.reps_met_date[k]) != "" for k in G)), testing_only_days_15_and_30_trades_any_account=int(((Q.active_days_testing >= 15) & (Q.trades >= 30)).sum()))
AS = json.load(open(TW + "/docs/live/assignments.json"))["setups"]; dis = []
for k in Q.index:
    a = (AS.get(k) or {}).get("accounts") or []; s = Q.state_1228[k]
    s2 = "testing" if [x for x in a if x != "graveyard"] and len(a) == 1 else "graveyard" if a == ["graveyard"] else "not running"
    if s2 != (s if s in ("testing", "graveyard") else "not running"): dis.append([k[:13], s, a])
X["state_vs_assignments"] = bad((len(Q), dis))
led = {}
for l in open(TW + "/research/ledger.jsonl"):
    j = json.loads(l) if l.strip() else {}
    for m in re.findall(r"GEN-26\d{4}-\d\d[^\s\"',:()]*", json.dumps(j.get("placements") or []) + " ".join(j.get("evidence") or []) + json.dumps(list((j.get("patch") or {})))):
        led.setdefault(m[:13], []).append(j.get("effective") or "")
X["seat_date_vs_first_ledger_effective"] = bad((sum(k[:13] in led for k in Q.index), [[k[:13], Q.seat_date[k], min(led[k[:13]])] for k in Q.index if k[:13] in led and min(led[k[:13]]) != Q.seat_date[k]]))
sa = pd.read_csv(D + "signals_arena.csv.gz", usecols=["date", "setup"]); n1 = sa[sa.setup.isin(names)].groupby("setup").size(); n2 = ss[(ss.date >= "2026-12-02") & ss.setup.isin(names)].groupby("setup").signals.sum(); n2 = n2[n2 > 0]
X["signals_since_1202_two_files"] = bad((len(n2), [[k[:13], int(n1.get(k, 0)), int(n2.get(k, 0))] for k in set(n1.index) | set(n2.index) if n1.get(k, 0) != n2.get(k, 0)]))
lab = {r["date"]: r for r in json.load(open(TW + "/docs/live/generator_lab.json"))["runs"]}; X["runs_vs_generator_lab"] = {b: [int(t), lab[b]["tier1"], int(p), lab[b]["picked"]] for b, t, p in zip(R.batch, R.tier1, R.picked) if b in lab and (t, p) != (lab[b]["tier1"], lab[b]["picked"])}
X["never_seated_without_note"] = [k[:13] for k, r in zip(C.setup, C.never_seated_reason) if r == "no note found"]
res["cross_checks"] = X
S2 = R.groupby("screen_data_to"); res["screen_window"] = {k: dict(runs=list(g.batch), valid_sessions=int(g.valid_sessions.iat[0]), pick_valid_trades=int(g.pick_valid_trades.sum()), of_them_after_1007=int(g.pick_valid_trades_after_1007.sum())) for k, g in S2}
json.dump(res, open(HERE + "/results.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
if __name__ == "__main__": print(json.dumps({k: v for k, v in res.items() if k not in ("per_batch", "runs", "elapsed_per_batch")}, indent=None, default=str).replace('"', ""))
