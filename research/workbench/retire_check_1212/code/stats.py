"""RETIRE-CHECK 1212: live record per setup (whole record, before / from 12-02, per account period), last 10 traded
sessions, and the rule checks (RETIRE-R3, FOOTRACE-EXIT, GY-LIFE archive 1-5, Compass exemption). Stats via
mcf.report.footrace.setup_stats (the code the Friday review uses). Active sessions from the setup snapshots
(setups/<date>.json enabled) of every state branch (ACTIVE json). Usage: python stats.py LIVE lots.parquet active.json OUT.json
Educational only - not financial advice."""
import json, sys
import pandas as pd
LIVE, LOTS, ACT, OUT = sys.argv[1:5]
sys.path.insert(0, LIVE)
from mcf.report.footrace import setup_stats, compass_exempt, EXIT_MIN_DAYS, EXIT_MIN_TRADES, EXIT_MAX_T, RARE_SIG_PER_DAY  # noqa
t = pd.read_parquet(LOTS); act = json.load(open(ACT))
reps = json.load(open(f"{LIVE}/docs/live/arena_reps.json"))["setups"]
IDS = ["ST4-emadn-long-am-t1s05-FD", "orb20_a", "MF4-h40-open-flowsell", "CWT13-vwapstretch-z075-long"]
ARENA_FROM = "2026-12-02"


def st(x):
    if not len(x):
        return {"n": 0}
    s = setup_stats(x.assign(strategy="x")).iloc[0].to_dict()
    out = {k: (round(float(v), 4) if isinstance(v, float) else v) for k, v in s.items()}
    out["first"], out["last"] = x.date.min(), x.date.max()
    return out


res = {}
for s in IDS:
    x = t[t.strategy == s].copy()
    A = act.get(s, {}); alld = sorted({d for v in A.values() for d in v})
    w = st(x)
    # account periods in time order
    per = []
    for a, g in sorted(x.groupby("account"), key=lambda kv: kv[1].date.min()):
        per.append({"account": a, "active_days": len(A.get(a, [])), "active_from": (A.get(a) or [None])[0], "active_to": (A.get(a) or [None])[-1], **st(g)})
    for a, d in A.items():
        if a not in set(x.account):
            per.append({"account": a, "active_days": len(d), "active_from": d[0], "active_to": d[-1], "n": 0})
    pre, post = x[x.date < ARENA_FROM], x[x.date >= ARENA_FROM]
    day = x.groupby("date").r.agg(["size", "sum"]).sort_index()
    last10 = day.tail(10).copy(); last10["cum"] = last10["sum"].cumsum()
    act_last10 = [d for d in alld][-10:]
    dsum = x.groupby("date").r.sum()
    gy = x[x.account == "graveyard"]
    gst = st(gy)
    gy_active = len(A.get("graveyard", []))
    rp = reps.get(s, {})
    tps = w["n"] / max(1, w["days"])
    comp = compass_exempt(tps, int(w["big_days"]), float(w["big_sum"]))
    r3 = {"active_sessions>=20 (traded sessions)": [w["days"], w["days"] >= 20],
          "trades>=150": [w["n"], w["n"] >= 150],
          "avgR_wo_best<=-0.10": [round(w["wo_avg_r"], 3), w["wo_avg_r"] <= -0.10],
          "last10_R<=0": [round(w["last10_r"], 1), w["last10_r"] <= 0]}
    sig_day = (rp.get("signals") or 0) / max(1, rp.get("active_days") or 1)
    fe = {"active_days>=15": [rp.get("active_days"), (rp.get("active_days") or 0) >= EXIT_MIN_DAYS],
          "trades>=30": [w["n"], w["n"] >= EXIT_MIN_TRADES],
          "not rare (signals/active day >= %s)" % RARE_SIG_PER_DAY: [round(sig_day, 2), sig_day >= RARE_SIG_PER_DAY],
          "avgR<=0": [round(w["avg_r"], 3), w["avg_r"] <= 0], "avgR_wo_best<=0": [round(w["wo_avg_r"], 3), w["wo_avg_r"] <= 0],
          "day_t<=%s" % EXIT_MAX_T: [round(w["t_day"], 2), w["t_day"] <= EXIT_MAX_T]}
    gyc = {"1 GY trades>=100": [gst.get("n", 0), gst.get("n", 0) >= 100],
           "1 GY active sessions>=10 (traded / enabled)": [f"{gst.get('days', 0)} / {gy_active}", gst.get("days", 0) >= 10],
           "2 GY avgR<=-0.05": [gst.get("avg_r"), gst.get("n", 0) > 0 and gst["avg_r"] <= -0.05],
           "2 GY avgR_wo_best<=0": [gst.get("wo_avg_r"), gst.get("n", 0) > 0 and gst["wo_avg_r"] <= 0],
           "3 whole trades>=150": [w["n"], w["n"] >= 150],
           "3 whole avgR_wo_best<=-0.05": [round(w["wo_avg_r"], 3), w["wo_avg_r"] <= -0.05],
           "4 last10_R<=0": [round(w["last10_r"], 1), w["last10_r"] <= 0]}
    res[s] = {"whole": w, "active_days": len(alld), "arena_reps": rp, "periods": per, "pre_1202": st(pre), "from_1202": st(post),
              "graveyard": gst, "graveyard_active_days": gy_active,
              "last10": [[d, int(r["size"]), round(float(r["sum"]), 2), round(float(r["cum"]), 2)] for d, r in last10.iterrows()],
              "last10_total": round(float(last10["sum"].sum()), 2),
              "last10_active": [[d, int(day["size"].get(d, 0)), round(float(dsum.get(d, 0.0)), 2)] for d in act_last10],
              "last10_active_total": round(float(sum(dsum.get(d, 0.0) for d in act_last10)), 2),
              "compass": {"trades_per_session": round(tps, 2), "big_days": int(w["big_days"]), "big_sum": round(float(w["big_sum"]), 1), "exempt": comp},
              "RETIRE_R3": {"checks": r3, "meets": all(v[1] for v in r3.values()) and not comp},
              "FOOTRACE_EXIT": {"checks": fe, "meets": all(v[1] for v in fe.values())},
              "GY_ARCHIVE": {"checks": gyc, "meets_1_4": all(v[1] for v in gyc.values()) and not comp}}
    print(s, "n", w["n"], "days", w["days"], "act", len(alld), "R", round(w["total_r"], 1), "avg", round(w["avg_r"], 3), "wo", round(w["wo_avg_r"], 3),
          "share", w["best_share"], "t", round(w["t_day"], 2), "wo2", w["wo2_avg_r"], "last10", round(w["last10_r"], 1),
          "| R3", res[s]["RETIRE_R3"]["meets"], "FE", res[s]["FOOTRACE_EXIT"]["meets"], "GY1-4", res[s]["GY_ARCHIVE"]["meets_1_4"], "compass", comp)
json.dump(res, open(OUT, "w"), indent=1, default=str)
