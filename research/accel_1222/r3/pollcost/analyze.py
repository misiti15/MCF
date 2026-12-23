# POLLCOST step-2 + M2 analysis (Session replay engine). Educational only - not financial advice.
import json, glob, statistics as S, numpy as np, os
O = "out/"
R = {"engine": "Session replay (mcf/replay/harness.py exact=True), shared 4-core box under other swarms' load"}
def summ(f):
    d = json.load(open(f)); P = d["polls"]
    act = [p for p in P if p["t"] >= "09:50"]           # lab windows open from 09:50
    dec = [p for p in act if p["dec"]]; nd = [p for p in act if not p["dec"]]
    tot = lambda p: p["cpu"] + p.get("cpu_children", 0.0)
    return {"file": os.path.basename(f), "variant": ("p23" if f.endswith("_p23.json") else d["variant"]), "sig_sha": d["sig_sha"], "trades_sha": d["trades_sha"],
            "signals": d["signals_n"], "trades": d["trades_n"], "n_dec": len(dec), "n_nd": len(nd),
            "dec_wall_med": round(S.median(p["wall"] for p in dec), 1), "dec_cpu_parent_med": round(S.median(p["cpu"] for p in dec), 1),
            "dec_cpu_total_med": round(S.median(tot(p) for p in dec), 1),
            "nd_wall_med": round(S.median(p["wall"] for p in nd), 2), "nd_cpu_total_med": round(S.median(tot(p) for p in nd), 2),
            "session_wall_sum": round(sum(p["wall"] for p in P), 1), "session_cpu_total_sum": round(sum(tot(p) for p in P), 1),
            "maxrss_mb": round(d["maxrss_mb"])}
for day in ("2026-12-17", "2026-12-18"):
    rows = [summ(f) for f in sorted(glob.glob(f"{O}ho_{day}_r*.json"))]
    R[day] = {"runs": rows}
    shas = {(r["sig_sha"], r["trades_sha"]) for r in rows}
    R[day]["identical_all_runs"] = len(shas) == 1
    R[day]["n_distinct_streams"] = len(shas)
    for v in ("old", "new", "p23"):
        rr = [r for r in rows if r["variant"] == v]
        if rr:
            R[day][v] = {k: {"median": S.median(r[k] for r in rr), "range": [min(r[k] for r in rr), max(r[k] for r in rr)], "reps": len(rr)}
                         for k in ("dec_wall_med", "dec_cpu_parent_med", "dec_cpu_total_med", "nd_wall_med", "nd_cpu_total_med", "session_wall_sum", "session_cpu_total_sum")}
# N sweep (old code, dev day 12-11, pooled setups, to 10:06): marginal cost per setup on decision / non-decision polls
xs, yd, yn, yw = [], [], [], []
sw = {}
for f in sorted(glob.glob(O + "sweep_old_N*.json")):
    d = json.load(open(f)); n = len(d["setups"])
    for p in d["polls"]:
        if p["t"] < "09:50":
            continue
        (yd if p["dec"] else yn).append((n, p["cpu"], p["wall"]))
    s = summ(f); sw[n] = {k: s[k] for k in ("dec_cpu_total_med", "dec_wall_med", "nd_cpu_total_med", "n_dec")}
R["sweep"] = sw
def slope(v, i, B=2000):
    a = np.array(v, float); b = np.polyfit(a[:, 0], a[:, i], 1)
    rng = np.random.default_rng(20261223); bs = []
    for _ in range(B):
        k = rng.integers(0, len(a), len(a)); bs.append(np.polyfit(a[k, 0], a[k, i], 1)[0])
    return {"slope": round(b[0], 3), "intercept": round(b[1], 1), "ci95_poll_bootstrap": [round(float(np.percentile(bs, q)), 3) for q in (2.5, 97.5)], "n_polls": len(a)}
R["sweep_slope_dec_cpu"] = slope(yd, 1); R["sweep_slope_dec_wall"] = slope(yd, 2); R["sweep_slope_nd_cpu"] = slope(yn, 1)
json.dump(R, open(O + "step2_results.json", "w"), indent=1)
print(json.dumps({k: v for k, v in R.items() if k not in ("2026-12-17", "2026-12-18")}, indent=1))
for day in ("2026-12-17", "2026-12-18"):
    print(day, R[day]["identical_all_runs"], R[day]["n_distinct_streams"], json.dumps({v: R[day].get(v) for v in ("old", "new", "p23")}))
    for r in R[day]["runs"]: print("  ", r)
