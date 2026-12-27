"""A16 T4: how uncertain is the moment the -2R daily stop acts? Live only, no shifted list, no setup result. Educational only - not financial advice.
usage: python noise.py <data dir> <cache dir>   Definitions: ../PREREG.md, ../AMENDMENTS.md rules 1-5, 28, 29."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D, C = Path(sys.argv[1]), Path(sys.argv[2]); O = {}
K = ["account", "date", "setup"]
p = pd.read_parquet(D/"paths.parquet"); q = pd.read_parquet(C/"pollx.parquet"); l = pd.read_parquet(C/"lots.parquet")
s = pd.read_parquet(D/"signals.parquet"); x = pd.read_parquet(D/"trades.parquet"); q0 = pd.read_parquet(D/"polls.parquet")
q = q.merge(q0[["account", "t", "mtm", "stale"]], on=["account", "t"]).sort_values(["account", "t"]).reset_index(drop=True)
A = q.groupby(["account", "date"]); q["i"] = A.cumcount(); q["gap"] = A.t.diff().dt.total_seconds()
et = q.t.dt.tz_convert("America/New_York"); q["sec"] = et.dt.hour*3600 + et.dt.minute*60 + et.dt.second
q["mark_age"] = q.sec - (q.lm.str[:2].astype(int)*60 + q.lm.str[-2:].astype(int) + 1)*60      # seconds since the last completed bar closed
# signals -> poll, reaching checks (amendment rule 2)
s["t"] = pd.to_datetime(s.ts, utc=True, format="ISO8601").dt.floor("s").astype(q.t.dtype)
NO = r"^(?:burst brake|not shortable|split-tape|position mismatch|missed|same setup|shorts disabled|halted|price below minimum|daily loss limit|scaled loss limit|shock-v|before )"
r = s.reason.fillna(""); s["reach"] = ~r.str.contains(NO); s["stop_row"] = r.str.startswith("setup daily loss limit")
s = s.rename(columns={"day": "date", "strategy": "setup"}).merge(q[["account", "t", "i"]], on=["account", "t"])
chk = s[s.reach].groupby(["account", "date", "i"]).size().rename("nchk").reset_index(); q = q.merge(chk, on=["account", "date", "i"], how="left"); q["check"] = q.nchk.notna()
# full grid: a setup missing from the record at a poll has V = 0 (rule 1), from its first record on
p = p.merge(q[["account", "t", "i"]], on=["account", "t"]); first = p.groupby(K).i.min().rename("i0").reset_index()
g = first.merge(q[["account", "date", "t", "i", "gap", "check", "start", "mark_age"]], on=["account", "date"]); g = g[g.i >= g.i0]
g = g.merge(p[K+["i", "closed", "open", "nlots", "unmarked"]], on=K+["i"], how="left").merge(l[K+["t", "lots", "age", "nlate", "marks"]], on=K+["t"], how="left")
g[["closed", "open", "nlots", "unmarked", "age", "nlate"]] = g[["closed", "open", "nlots", "unmarked", "age", "nlate"]].fillna(0); g["lots"] = g.lots.fillna("")
g["AH"] = (g.account != "gen") & (g.date > "2026-12-02"); g["v"] = g.closed + np.where(g.AH, g.open, 0.0)
g = g.sort_values(K+["i"]).reset_index(drop=True); G = g.groupby(K)
for c in ("v", "closed", "nlots", "lots"): g["p_"+c] = G[c].shift()
g["dv"] = g.v - g.p_v; g["same"] = (g.lots == g.p_lots) & ((g.closed - g.p_closed).abs() < 1e-9)
g["hit"] = (g.closed <= -2) | ((g.v <= -2) & g.check); g["lat"] = G.hit.cummax(); g["p_lat"] = G.lat.shift(fill_value=False)
def q_(a):
    a = np.abs(np.asarray(a, float)); a = a[~np.isnan(a)]
    return {"n": len(a), "median": round(float(np.median(a)), 3), "p75": round(float(np.quantile(a, .75)), 3), "p90": round(float(np.quantile(a, .9)), 3), "p95": round(float(np.quantile(a, .95)), 3), "max": round(float(a.max()), 2),
            **{f"over_{c:.2f}": round(float((a > c).mean()), 3) for c in (.1, .25, .5)}} if len(a) else {"n": 0}
def dist(d):
    k = d.groupby(K).dv.apply(lambda a: pd.Series({c: (a.abs() > c).mean() for c in (.1, .25, .5)})).unstack()
    return {**q_(d.dv), "setup_days": len(k), "days": d.date.nunique(), "setup_day_mean_over": {f"{c:.2f}": round(float(k[c].mean()), 3) for c in (.1, .25, .5)}}
# 1. one-poll change near the line (rule 29)
near = g[g.AH & g.p_v.between(-2.5, -1.5)]; m = near[near.gap <= 90]
bk = lambda n: pd.cut(n, [-1, 0, 1, 2, 3, 5, 10, 99], labels=["0", "1", "2", "3", "4-5", "6-10", "11+"])
O["change"] = {"same_lots": dist(m[m.same]), "rest": dist(m[~m.same]), "all": dist(m), "share_same": round(float(m.same.mean()), 3),
  "same_lots_by_open_lots": {str(k): q_(v.dv) for k, v in m[m.same].groupby(bk(m[m.same].p_nlots), observed=True)},
  "all_by_open_lots": {str(k): q_(v.dv) for k, v in m.groupby(bk(m.p_nlots), observed=True)},
  "[added] same_lots, before the stop latched": dist(m[m.same & ~m.p_lat]), "[added] all, before the stop latched": dist(m[~m.p_lat]),
  "[added] any gap, same lots": dist(near[near.same]), "[added] any gap, all": dist(near), "[added] gap over 90s, same lots": dist(near[near.same & (near.gap > 90)]),
  "[added] same lots with at least one open lot": dist(m[m.same & (m.p_nlots > 0)])}
rest = m[~m.same]; kind = np.select([(rest.nlots < rest.p_nlots) & ((rest.closed-rest.p_closed).abs() < 1e-9), (rest.closed-rest.p_closed).abs() >= 1e-9, rest.nlots > rest.p_nlots], ["lot gone, not booked yet", "booking", "new lot"], "other")
O["change"]["[added] rest by cause"] = {k: q_(v.dv) for k, v in rest.groupby(kind)}
gg = g[~g.AH & g.p_v.between(-2.5, -1.5) & (g.gap <= 90)]; O["change"]["[added] closed-R stop (Generator + 12-02)"] = {**q_(gg.dv), "share_unchanged": round(float((gg.dv.abs() < 1e-9).mean()), 3), "when_changed": q_(gg[gg.dv.abs() >= 1e-9].dv)}
# 2. record quality
def qual(d):
    held = d[d.nlots > 0]
    return {"polls": len(d), "unmarked_lot": int((d.unmarked > 0).sum()), "gap_over_90s": round(float((d.gap > 90).mean()), 3), "gap_over_180s": round(float((d.gap > 180).mean()), 3), "gap_median_s": float(d.gap.median()), "gap_p95_s": float(d.gap.quantile(.95)), "gap_max_s": float(d.gap.max()),
            "with_open_lots": len(held), "[added] a_lot_without_a_bar_in_the_last_minute": round(float((held.nlate > 0).mean()), 3), "[added] oldest_price_5min_plus": round(float((held.age >= 5).mean()), 3), "[added] oldest_price_15min_plus": round(float((held.age >= 15).mean()), 3),
            "[added] mark_age_median_s": float(d.mark_age.median()), "[added] mark_age_p95_s": float(d.mark_age.quantile(.95))}
O["quality"] = {"all_account_polls": {"polls": len(q), "stale_verdict": int(q.stale.sum()), "no_mtm": int((~q.mtm).sum()), "gap_median_s": float(q.gap.median()), "gap_p95_s": float(q.gap.quantile(.95)), "gap_max_s": float(q.gap.max()), "gap_over_90s": round(float((q.gap > 90).mean()), 3), "gap_over_180s": round(float((q.gap > 180).mean()), 4), "gap_over_180s_n": int((q.gap > 180).sum()), "polls_with_a_check": round(float(q.check.mean()), 3)},
  "setup_polls_near_line_AH": qual(g[g.AH & g.v.between(-2.5, -1.5)]), "setup_polls_all": qual(g), "table_rows": {"paths": len(p), "unmarked": int((p.unmarked > 0).sum())}}
# 3. waits: crossing -> check -> first refusal
stop = s[s.stop_row].sort_values(["t", "id"]).groupby(K).agg(ref_i=("i", "min"), ref_t=("t", "min"), kind=("reason", "first")).reset_index()
cr = g[g.v <= -2].groupby(K).agg(cr_i=("i", "first"), cr_t=("t", "first"), cr_v=("v", "first"), cr_prev=("p_v", "first"), cr_chk=("check", "first")).reset_index()
la = g[g.hit].groupby(K).agg(la_i=("i", "first"), la_t=("t", "first"), la_v=("v", "first"), la_c=("closed", "first"), la_prev=("p_v", "first"), la_gap=("gap", "first")).reset_index()
# next poll with any reaching check at or after the crossing
ci = {k: v.i.values for k, v in q[q.check].groupby(["account", "date"])}; ti = q.set_index(["account", "date", "i"]).t
cr["ck_i"] = [next(iter(ci.get((a, d), np.array([]))[ci.get((a, d), np.array([])) >= i]), np.nan) for a, d, i in zip(cr.account, cr.date, cr.cr_i)]
cr["ck_t"] = pd.to_datetime([ti[(a, d, int(i))] if i == i else pd.NaT for a, d, i in zip(cr.account, cr.date, cr.ck_i)], utc=True)
w = cr.merge(la, on=K, how="outer").merge(stop, on=K, how="outer"); w["AH"] = (w.account != "gen") & (w.date > "2026-12-02")
w = w.merge(g.groupby(K).v.min().rename("vmin").reset_index(), on=K, how="left")
Q = lambda a: {"n": int(a.notna().sum()), "zero": round(float((a.dropna() <= 0).mean()), 3), "median": round(float(a.median()), 1), "p75": round(float(a.quantile(.75)), 1), "p90": round(float(a.quantile(.9)), 1), "max": round(float(a.max()), 1)}
sec = lambda a: a.dt.total_seconds()
def wait(d):
    r_ = d[d.ref_i.notna() & d.cr_i.notna()]; c_ = d[d.cr_i.notna()]; u = c_[c_.la_i.notna() & (c_.la_i > c_.cr_i)]
    return {"crossed": len(c_), "latched": int(d.la_i.notna().sum()), "crossed_never_latched": int((d.cr_i.notna() & d.la_i.isna()).sum()), "refused_a_signal": int(d.ref_i.notna().sum()), "refused_but_no_recorded_cross_before": int((d.ref_i.notna() & ~(d.cr_i <= d.ref_i)).sum()),
            "cross_to_next_check_s": Q(sec(c_.ck_t-c_.cr_t)), "cross_to_next_check_polls": Q(c_.ck_i-c_.cr_i), "check_at_the_crossing_poll": round(float(c_.cr_chk.mean()), 3), "no_check_left_that_day": int(c_.ck_i.isna().sum()),
            "[added] cross_to_latch_s": Q(sec(c_.la_t-c_.cr_t)), "[added] latched_later_than_crossing_poll": len(u), "[added] V_was_back_above_-2_at_the_next_check": int((c_.la_i.isna() & c_.ck_i.notna() | (c_.la_i > c_.ck_i)).sum()),
            "latch_to_first_refusal_s": Q(sec(r_.ref_t-r_.la_t)), "cross_to_first_refusal_s": Q(sec(r_.ref_t-r_.cr_t)), "cross_to_first_refusal_polls": Q(r_.ref_i-r_.cr_i)}
O["wait"] = {"Testing A-H 12-03..12-24": wait(w[w.AH]), "closed-R stop (Generator + 12-02)": wait(w[~w.AH]), "all": wait(w)}
# 4. overshoot at the fire = latch poll (the stop's own reading) by Live's refusal label
w["over"] = -2 - w.la_v; w["jump"] = w.la_prev - w.la_v; f = w[w.ref_i.notna() & w.la_i.notna()].copy(); f["lab"] = np.where(f.kind.str.contains("open"), "open", "closed")
def ov(d):
    z = d.over; return {"n": len(d), "median": round(float(z.median()), 3), "p25": round(float(z.quantile(.25)), 3), "p75": round(float(z.quantile(.75)), 3), "p90": round(float(z.quantile(.9)), 3), "max": round(float(z.max()), 2), "V_above_-2_when_latched": int((z < 0).sum()), **{f"within_{c:.2f}": round(float((z.abs() <= c).mean()), 3) for c in (.1, .25, .5)}, "last_step_into_the_latch": q_(d.jump)}
O["overshoot"] = {"open fires": ov(f[f.lab == "open"]), "closed fires": ov(f[f.lab == "closed"]), "closed fires, Testing A-H": ov(f[(f.lab == "closed") & f.AH]), "closed fires, Generator + 12-02": ov(f[(f.lab == "closed") & ~f.AH]), "all fires": ov(f), "[added] all latches incl. no refusal": ov(w[w.la_i.notna()])}
# 5. hand-overs
h = q[q.start & (q.i > 0)][["account", "date", "i", "t", "gap"]].rename(columns={"i": "h_i", "t": "h_t", "gap": "h_gap"}); z = f.merge(h, on=["account", "date"], how="left"); y = w.merge(h, on=["account", "date"], how="left")
d_ = lambda a, b: sec(a-b).abs()
lt = y[(y.la_i < y.h_i) & ~(y.ref_i < y.h_i) & y.la_i.notna()].copy()     # stop latched, nothing journaled yet: a new job may forget an open latch
vh = g.set_index(K+["i"]); lt["v_h"] = [vh.v.get((a, d, k, i), np.nan) for a, d, k, i in zip(lt.account, lt.date, lt.setup, lt.h_i)]
lo = g.groupby(K+["i"]).closed.first(); lt["cl"] = [bool((g_.closed[g_.i < i] <= -2).any()) for i, g_ in ((i, G.get_group((a, d, k))) for a, d, k, i in zip(lt.account, lt.date, lt.setup, lt.h_i))]
b = s[s.status == "submitted"].merge(lt[K+["h_i"]], on=K); b = b[b.i >= b.h_i]
O["handover"] = {"account_days": int(q.groupby(["account", "date"]).ngroups), "with_a_mid-session_job_start": len(h), "gap_at_start_s": {"median": float(h.h_gap.median()), "max": float(h.h_gap.max()), "over_180s": int((h.h_gap > 180).sum())}, "ET_first_last": [h.h_t.dt.tz_convert("America/New_York").dt.strftime("%H:%M").min(), h.h_t.dt.tz_convert("America/New_York").dt.strftime("%H:%M").max()],
  "fires": len(z), "fires_on_days_with_one": int(z.h_i.notna().sum()), "latched_before_it": int((z.la_i < z.h_i).sum()), "latched_at_the_first_poll_of_the_new_job": int((z.la_i == z.h_i).sum()), "latched_within_5min_of_it": int((d_(z.la_t, z.h_t) <= 300).sum()),
  "latched_but_nothing_refused_before_it (all latches)": len(lt), "of_those_open_loss_only (a new job must see V <= -2 again)": int((~lt.cl).sum()), "of_those_V_above_-2_at_first_new_poll": int((~lt.cl & ~(lt.v_h <= -2)).sum()), "entries_taken_after_it_in_those": len(b)}
# 6. [added] what V misses: closed lots not booked yet (rule 26) - V recorded vs the trades already closed
x["xt"] = pd.to_datetime(x.exit_time, utc=True, format="ISO8601"); X = {k: v.sort_values("xt") for k, v in x.rename(columns={"strategy": "setup"}).groupby(K)}
nb = g[g.AH & g.v.between(-2.5, -1.5)]; E = []
for k, d in nb.groupby(K):
    t = X.get(k)
    if t is None: continue
    e = t.xt.astype("int64").values; e = e // (1 if t.xt.dtype.unit == "us" else 1000); R = t.r_lr8.values; sy = t.symbol.values
    for ts, c, mk, i in zip(d.t.dt.as_unit("us").astype("int64"), d.closed, d.marks, d.i):
        ix = e <= ts; miss = R[ix].sum() - c; mk = json.loads(mk) if isinstance(mk, str) else []
        if abs(miss) > .02: miss -= sum((z[1] or 0) for z in mk if z[0] in set(sy[ix]) and z[0] not in set(sy[~ix]))   # exited lots still marked
        E.append((k[0], k[1], k[2], i, miss))
E = pd.DataFrame(E, columns=K+["i", "miss"]); far = E[E.miss.abs() > .05]
O["booking_gap [added]"] = {"near_line_polls": len(E), "share_with_V_off_by_over_0.05R": round(len(far)/len(E), 3), "setup_days_with_any": int(far.groupby(K).ngroups), "setup_days": int(E.groupby(K).ngroups), "size_when_off": q_(far.miss), "over_all_near_polls": q_(E.miss), "share_where_true_R_is_lower_than_V": round(float((far.miss < 0).mean()), 3)}
# A-H fires with such a gap at the latch poll or in the two polls before it
fa = f[f.AH].reset_index(drop=True); fk = {(a, d, k, i) for a, d, k, i in zip(far.account, far.date, far.setup, far.i)}
O["booking_gap [added]"]["A-H_fires_with_a_gap_at_the_latch_or_two_polls_before"] = [int(sum(any((a, d, k, i-j) in fk for j in range(3)) for a, d, k, i in zip(fa.account, fa.date, fa.setup, fa.la_i))), len(fa)]
c = O["change"]["same_lots"]; O["rule_29"] = {"p90_over_0.25": c["p90"] > .25, "median_over_0.10": c["median"] > .10, "shifts_too_small": c["p90"] > .25 or c["median"] > .10}
O["rule_29"]["note"] = "passes on the letter; the first group includes polls with no open lot, which cannot move. [added] with a lot open, and before the latch, the 90th percentile is above 0.25R"
O["rule_29"]["[added] near-line polls by lots held, A-H"] = {"no lot": round(float((m[m.same].p_nlots == 0).mean()), 3), "4+": round(float((m[m.same].p_nlots >= 4).mean()), 3)}
O["overshoot"]["[added] A-H fires by lots at the latch"] = {str(k): {"n": len(v), "median_over": round(float(v.over.median()), 3), "median_step": round(float(v.jump.abs().median()), 3), "step_over_0.25": round(float((v.jump.abs() > .25).mean()), 3)} for k, v in (lambda h: h.groupby(bk(h.nlots), observed=True))(f[f.AH].merge(g[K+["i", "nlots"]], left_on=K+["la_i"], right_on=K+["i"]))}
O["configs"] = {"planned": 1, "added": 15}
json.dump(O, open(Path(__file__).with_name("results.json"), "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
f.assign(over=f.over.round(3), la_v=f.la_v.round(3), step=f.jump.round(3), wait_s=sec(f.ck_t-f.cr_t), refuse_s=sec(f.ref_t-f.la_t))[K+["lab", "la_t", "la_v", "over", "step", "la_gap", "wait_s", "refuse_s"]].to_csv(Path(__file__).with_name("fires_t4.csv"), index=False)
print(json.dumps(O, indent=0, default=str))
