import sys, json
sys.path.insert(0, sys.argv[1]); import truth
import numpy as np, pandas as pd
ss, tr = truth.load(); v = truth.verdicts()
out = {}
S = ss[ss.seated == 1].copy()
S["testing"] = S.account != "graveyard"
V = v.set_index("setup")
S["verdict"] = S.setup.map(V.verdict)
S["reps_date"] = S.setup.map(V.reps_met_date)
sessions = sorted(tr.date.unique())
out["sessions"] = len(sessions)
# ---- waste
def waste(df):
    tot = len(df)
    by = df.verdict.value_counts().to_dict()
    bad = df[df.verdict == "BAD"]
    post = bad[bad.date > bad.reps_date]
    return {"seat_sessions": tot, "by_eventual_verdict": by,
            "bad_share": round(by.get("BAD", 0) / tot, 4),
            "bad_after_reps_met": len(post), "bad_after_reps_share": round(len(post) / tot, 4),
            "silent_seat_share": round((df.active == 0).mean(), 4)}
out["waste_testing_accounts"] = waste(S[S.testing])
out["waste_all_incl_graveyard"] = waste(S)
out["waste_testing_arena_period"] = waste(S[S.testing & (S.date >= truth.OOT_CUTOFF)])
T = tr.copy(); T["verdict"] = T.setup.map(V.verdict); T["reps_date"] = T.setup.map(V.reps_met_date)
for lab, x in [("testing_accounts", T[T.account != "graveyard"]), ("all", T)]:
    b = x[x.verdict == "BAD"]; pb = b[b.date > b.reps_date]
    out[f"bad_trades_{lab}"] = {"trades": len(b), "share_of_trades": round(len(b) / len(x), 4), "r": round(b.r.sum(), 1),
                               "after_reps_trades": len(pb), "after_reps_r": round(pb.r.sum(), 1)}
# ---- time to verdict (active sessions and seat-sessions)
def q(s):
    s = s.dropna()
    return {"n": int(len(s)), "median": float(s.median()) if len(s) else None, "q25": float(s.quantile(.25)) if len(s) else None, "q75": float(s.quantile(.75)) if len(s) else None}
ttv = {}
for k in ("GOOD", "BAD", "UNDECIDED"):
    x = v[v.verdict == k]
    ttv[k] = {"active_to_reps": q(x.reps_met_active), "seat_sessions_to_reps": q(x.reps_met_seat_sessions),
              "calendar_sessions_first_seat_to_reps": q(x.apply(lambda r: sum(1 for d in sessions if r.first_seat <= d <= r.reps_met_date) if isinstance(r.reps_met_date, str) else np.nan, axis=1)),
              "active_to_stable_correct_nogate_hindsight": q(x.stable_nogate_active)}
allv = v[v.verdict.isin(["GOOD", "BAD", "UNDECIDED"])]
ttv["ALL_VERDICTED"] = {"seat_sessions_to_reps": q(allv.reps_met_seat_sessions),
                        "calendar_sessions_first_seat_to_reps": q(allv.apply(lambda r: sum(1 for d in sessions if r.first_seat <= d <= r.reps_met_date), axis=1))}
nr = v[v.verdict == "NO_REPS"]
ttv["NO_REPS_still_waiting"] = {"n": len(nr), "seat_sessions_so_far": q(nr.seat_sessions), "active_so_far": q(nr.active),
                                "active_per_seat_session_median": float((nr.active / nr.seat_sessions).median()),
                                "projected_seat_sessions_to_15_active_median": float((15 / (nr.active / nr.seat_sessions).replace(0, np.nan)).median())}
out["time_to_verdict"] = ttv
# ---- naive early read baseline (in-sample, hindsight-free per k, NOT an accelerator): at active session k call BAD if avg<=0 & w/o best<=0
rows = []
lab = v[v.verdict.isin(["GOOD", "BAD", "UNDECIDED"])].set_index("setup").verdict
trs = tr[tr.setup.isin(lab.index)].sort_values(["date", "entry_time"])
for k in (3, 5, 8, 10, 12):
    calls = {}
    for s, g in trs.groupby("setup"):
        days = sorted(g.date.unique())[:k]
        r = truth.record(g[g.date.isin(days)])
        calls[s] = truth.verdict_of(r, 0, 0).iat[0]
    c = pd.Series(calls)
    flag = c == "BAD"
    fin = lab.reindex(c.index)
    rows.append({"k_active": k, "flagged_bad": int(flag.sum()), "eventual_bad": int((fin == "BAD").sum()),
                 "bad_caught": int((flag & (fin == "BAD")).sum()), "recall_bad": round((flag & (fin == "BAD")).sum() / (fin == "BAD").sum(), 3),
                 "nonbad_wrongly_flagged": int((flag & (fin != "BAD")).sum()), "nonbad_total": int((fin != "BAD").sum()),
                 "good_wrongly_flagged": int((flag & (fin == "GOOD")).sum())})
out["naive_early_bad_call_in_sample"] = rows
# ---- throughput
S["week"] = pd.to_datetime(S.date).dt.to_period("W-FRI").astype(str)
first = S[S.testing].groupby("setup").date.min()
reps = v.set_index("setup").reps_met_date.dropna()
wk = lambda d: str(pd.Period(pd.Timestamp(d), "W-FRI"))
thr = pd.DataFrame({"new_setups_seated_testing": first.map(wk).value_counts(),
                    "setups_reaching_reps": reps.map(wk).value_counts(),
                    "seat_sessions_testing": S[S.testing].groupby("week").size(),
                    "sessions": S.groupby("week").date.nunique()}).fillna(0).astype(int).sort_index()
out["throughput_by_week"] = thr.reset_index().rename(columns={"index": "week"}).to_dict("records")
arena = S[S.testing & (S.date >= truth.OOT_CUTOFF)]
out["arena_period"] = {"sessions": int(arena.date.nunique()), "seat_sessions": len(arena),
                       "avg_seated_per_session": round(len(arena) / arena.date.nunique(), 1),
                       "avg_active_per_session": round(arena.active.sum() / arena.date.nunique(), 1),
                       "setups_reaching_reps": int(((reps >= truth.OOT_CUTOFF)).sum()),
                       "setups_reaching_reps_per_week": round(int((reps >= truth.OOT_CUTOFF).sum()) / (arena.date.nunique() / 5), 2),
                       "new_setups_seated": int((first >= truth.OOT_CUTOFF).sum())}
# ---- real-process exit: testing seat-sessions before first Graveyard seat
mv = []
for s, g in S.groupby("setup"):
    gy = g[~g.testing]
    te = g[g.testing]
    if len(gy) and len(te) and te.date.min() < gy.date.min():
        mv.append({"setup": s, "verdict": V.verdict.get(s), "testing_seat_sessions_before_gy": int((te.date < gy.date.min()).sum()),
                   "active_before_gy": int(((te.date < gy.date.min()) & (te.active == 1)).sum())})
mv = pd.DataFrame(mv)
out["moved_to_graveyard"] = {"n": len(mv), "testing_seat_sessions_before": q(mv.testing_seat_sessions_before_gy),
                             "active_before": q(mv.active_before_gy), "by_verdict": mv.verdict.value_counts().to_dict()}
json.dump(out, open(f"{sys.argv[1]}/baseline.json", "w"), indent=1, default=str)
print(json.dumps(out, indent=1, default=str))
