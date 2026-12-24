"""T4 (primary test, topic A7): fresh live information from filling empty seats. Live paper only, LR8 costs.
Educational only - not financial advice.   python3 t4.py   (reads ../data, ../t3_supply; writes results.json, arrivals.csv here)

F = strict fresh active days of Testing A-H + Gen: setup-days with >= 1 trade in a symbol+side no other of those setups traded that day.
Net rate learned on fit arrivals only (12-07..12-16), several ways, the LOWEST feeds the verdict (AMENDMENTS 24):
  marginal  F(all) - F(all minus one arrival), summed over arrivals (credits a shared new symbol to nobody, charges what it takes from others)
  group     F(all) - F(all minus every fit arrival)
  cohort    the same two for each arrival date alone (= leaving the other cohort out), and dropping one arrival at a time from the pool
"""
import json, os
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H)
AH = "primary testing testing2 explore1 livelab testingd testinge testingf".split()
HALF = "2026-12-24"; rng = np.random.default_rng(20261224); NB = 2000
ss = pd.read_csv(f"{B}/data/setup_sessions.csv.gz"); first = ss.groupby("setup").date.min()
W = ss[(ss.date >= "2026-12-07") & ss.account.isin(AH + ["gen"])]
days = sorted(W.date.unique()); fit = [d for d in days if d <= "2026-12-16"]; hold = [d for d in days if d > "2026-12-16"]
seat = W[W.account.isin(AH)]
arr = first[(first >= "2026-12-07") & first.index.isin(seat.setup)]
C1, C2, C3, C4 = [sorted(arr[arr == d].index) for d in ("2026-12-07", "2026-12-15", "2026-12-17", "2026-12-21")]
FA, HA = C1 + C2, C3 + C4
assert (len(C1), len(C2), len(HA), len(arr)) == (14, 10, 20, 44)
seated = {d: set(g.setup) for d, g in seat.groupby("date")}
assert sum(len(seated[d] & set(FA)) for d in fit) == 132
t = pd.read_csv(f"{B}/data/trades.csv.gz"); t = t[(t.date >= "2026-12-07") & t.account.isin(AH + ["gen"])]
assert (t.entry_time.str[:10] == t.date).all()
t["ts"] = pd.to_datetime(t.entry_time).astype("int64") // 10**9 if str(pd.to_datetime(t.entry_time).dtype) == "datetime64[ns]" else pd.to_datetime(t.entry_time).astype("datetime64[s]").astype("int64")
K = {d: {k: [(int(a), s) for a, s in zip(g.ts, g.setup)] for k, g in x.groupby(["symbol", "side"])} for d, x in t.groupby("date")}
ACC = dict(zip(zip(W.date, W.setup), W.account))

def fresh(d, mode, drop=frozenset()):
    out = set()
    for e in K[d].values():
        e = [x for x in e if x[1] not in drop]
        if mode == "raw": out |= {s for _, s in e}
        elif mode == "strict":
            u = {s for _, s in e}
            if len(u) == 1: out |= u
        else:
            for a, s in e:
                if not any(o != s and b >= a - 600 and b // 60 <= a // 60 for b, o in e): out.add(s)
    return out
FULL = {(d, m): fresh(d, m) for d in days for m in ("raw", "strict", "loose")}
F = lambda d, m, drop=(): len(fresh(d, m, frozenset(drop))) if drop else len(FULL[d, m])

def table(A, ds, m, other=()):
    """per arrival x session: seated, gross fresh, marginal net (with `other` removed from the arena)"""
    n = np.zeros((len(A), len(ds))); g = n.copy(); mg = n.copy()
    for j, d in enumerate(ds):
        base = fresh(d, m, frozenset(other)); act = {s for e in K[d].values() for _, s in e}
        for i, a in enumerate(A):
            if a not in seated[d]: continue
            n[i, j] = 1; g[i, j] = a in base
            if a in act: mg[i, j] = len(base) - F(d, m, set(other) | {a})
    return n, g, mg
def group(A, ds, m, other=()):
    return sum(F(d, m, other) - F(d, m, set(other) | set(A)) for d in ds) / sum(len(seated[d] & set(A)) for d in ds)

def boot(n, x, coh):
    """resample arrivals within cohort and sessions"""
    out = []
    while len(out) < NB:
        wa = np.zeros(n.shape[0])
        for c in coh: wa += np.bincount(rng.choice(c, len(c)), minlength=len(wa))
        ws = np.bincount(rng.integers(n.shape[1], size=n.shape[1]), minlength=n.shape[1])
        den = wa @ n @ ws
        if den > 0: out.append(wa @ x @ ws / den)
    return np.array(out)
ci = lambda v: [round(float(q), 4) for q in np.percentile(v, [2.5, 97.5])]
r4 = lambda x: round(float(x), 4)
i1, i2 = np.arange(14), np.arange(14, 24)
res = {"note": "Live paper, Testing A-H + Setup Generator. Educational only - not financial advice.", "fit_seat_days": 132, "rates": {}}
BOOT = {}
for m in ("raw", "strict", "loose"):
    n, g, mg = table(FA, fit, m); d2 = [d for d in fit if d >= "2026-12-15"]; j2 = [fit.index(d) for d in d2]
    v = {"gross": g.sum() / n.sum(), "net_group": group(FA, fit, m), "net_marginal": mg.sum() / n.sum(),
         "cohort_1207_group": group(C1, fit, m, C2), "cohort_1207_marginal": mg[i1].sum() / n[i1].sum(),
         "cohort_1215_group": group(C2, d2, m, C1), "cohort_1215_marginal": mg[i2].sum() / n[i2].sum(),
         "pool_minus_one_arrival_marginal_min": min((mg.sum() - mg[i].sum()) / (n.sum() - n[i].sum()) for i in range(24)),
         "pool_minus_one_arrival_group_min": min(group([a for a in FA if a != x], fit, m, [x]) for x in FA)}
    b = {"net_marginal": boot(n, mg, [i1, i2]), "cohort_1207_marginal": boot(n[i1], mg[i1], [i1]),
         "cohort_1215_marginal": boot(n[i2][:, j2], mg[i2][:, j2], [np.arange(10)]), "gross": boot(n, g, [i1, i2])}
    BOOT[m] = b
    res["rates"][m] = {"point": {k: r4(x) for k, x in v.items()}, "range95": {k: ci(x) for k, x in b.items()},
        "counts_marginal": [int(mg[i1].sum()), int(mg[i2].sum())], "counts_gross": [int(g[i1].sum()), int(g[i2].sum())],
        "arrivals_with_any": int((g.sum(1) > 0).sum()), "per_session_marginal": dict(zip(fit, [r4(x) for x in mg.sum(0) / n.sum(0)])),
        "copies_marginal": r4(sum(mg[i].sum() for i in range(24) if "-WB" in FA[i]) / sum(n[i].sum() for i in range(24) if "-WB" in FA[i])),
        "picks_marginal": r4(sum(mg[i].sum() for i in range(24) if "-WB" not in FA[i]) / sum(n[i].sum() for i in range(24) if "-WB" not in FA[i]))}
LOWKEY = {m: min((k for k in res["rates"][m]["point"] if k != "gross"), key=lambda k: res["rates"][m]["point"][k]) for m in BOOT}
res["lowest_rate_used"] = {m: [LOWKEY[m], res["rates"][m]["point"][LOWKEY[m]]] for m in BOOT}
# half-day scale: incumbents' (non-arrival) active-day rate, A-H
inc = seat[~seat.setup.isin(arr.index)]; ar = inc.groupby("date").active.mean()
scale = min(1.0, inc[inc.date == HALF].active.mean() / inc[inc.date.isin(hold) & (inc.date != HALF)].active.mean())
SC = np.array([scale if d == HALF else 1.0 for d in hold]); res["scale_1224"] = r4(scale)
SEATS = {"case_i_audit_free": [20, 24, 11, 2, 13, 27], "case_ii_all_empty": [46, 46, 45, 45, 45, 45],
         "supply_cap": [5, 5, 0, 2, 11, 11], "supply_cap_plus_holds": [14, 14, 9, 2, 13, 20]}
by = json.load(open(f"{B}/t3_supply/results.json"))["by_session"]
assert SEATS["supply_cap"] == [by[d]["gate"].get("d1", 0) for d in hold]
assert SEATS["supply_cap_plus_holds"] == [by[d]["gate"].get("d1", 0) + by[d]["gate"].get("d2", 0) for d in hold]
assert SEATS["case_ii_all_empty"] == [25 * 8 - len(seat[seat.date == d]) for d in hold]
actual = {m: np.array([F(d, m) for d in hold], float) for m in BOOT}
ah = {m: np.array([sum(ACC.get((d, s)) in AH for s in FULL[d, m]) for d in hold], float) for m in BOOT}
res["actual_holdout"] = {m: {"A-H+Gen": dict(zip(hold, actual[m].astype(int).tolist())), "total": int(actual[m].sum()), "ex_1224": int(actual[m][:-1].sum()), "A-H_only": int(ah[m].sum())} for m in actual}
def verdict(p, lo): return "PASS" if p >= 10 and lo >= 5 else "PROMISING" if p >= 10 or (p >= 5 and lo > 0) else "FAIL"
def project(m, seats, ix, ratekey, bootkeys):
    e = np.array(seats, float); rate = res["rates"][m]["point"][ratekey]; add = rate * (e * SC)[ix].sum(); a = actual[m][ix].sum()
    los, his = [], []
    for k in bootkeys:
        ps = []
        for r in BOOT[m][k]:
            q = rng.choice(ix, len(ix)); ps.append(100 * r * (e * SC)[q].sum() / actual[m][q].sum())
        l, h = np.percentile(ps, [2.5, 97.5]); los.append(l); his.append(h)
    return {"rate": r4(rate), "seat_days": int(e[ix].sum()), "added": round(add, 2), "added_per_week": round(add / len(ix) * 5, 2), "actual": int(a), "actual_per_week": round(a / len(ix) * 5, 1),
            "pct": round(100 * add / a, 3), "range95_lowest_limit": round(min(los), 3), "range95_highest": round(max(his), 3), "pct_AH_only": round(100 * add / ah[m][ix].sum(), 2)}
IX = {"with_1224": np.arange(6), "ex_1224": np.arange(5)}
BK = ["net_marginal", "cohort_1207_marginal", "cohort_1215_marginal"]
res["projection"] = {c: {m: {w: project(m, SEATS[c], ix, LOWKEY[m], BK) for w, ix in IX.items()} for m in BOOT} for c in SEATS}
P = res["projection"]["case_i_audit_free"]["strict"]
for w in P: P[w]["verdict"] = verdict(P[w]["pct"], P[w]["range95_lowest_limit"])
order = ["FAIL", "PROMISING", "PASS"]; res["VERDICT"] = min((P[w]["verdict"] for w in P), key=order.index)
# the same verdict line under every other reading of the net rate (exploratory; cannot change the verdict)
res["sensitivity_rate_choice_case_i_strict"] = {k: {w: round(100 * x * (np.array(SEATS["case_i_audit_free"]) * SC)[ix].sum() / actual["strict"][ix].sum(), 2) for w, ix in IX.items()} for k, x in res["rates"]["strict"]["point"].items()}
lr = res["rates"]["strict"]["point"][LOWKEY["strict"]]; ei = np.array(SEATS["case_i_audit_free"]) * SC
res["sensitivity_leave_one_holdout_session"] = {hold[j]: round(100 * lr * np.delete(ei, j).sum() / np.delete(actual["strict"], j).sum(), 2) for j in range(6)}
res["break_even_rate_for_10pct"] = {w: r4(.1 * actual["strict"][ix].sum() / ei[ix].sum()) for w, ix in IX.items()}
gx = {d: len(seated[d]) for d in hold}; res["mechanical_line"] = {"AH_seated": sum(gx.values()), "AH_Gen_seated": int(len(W[W.date.isin(hold)])), "free_pct_AH": round(9700 / sum(gx.values()), 2), "free_pct_AH_Gen": round(9700 / len(W[W.date.isin(hold)]), 2)}
# context: incumbent rates, A-H, fit
iseat = sum(len(seated[d] - set(FA)) for d in fit)
res["incumbent_fit_rates_gross_AH"] = {m: r4(sum(len((seated[d] - set(FA)) & FULL[d, m]) for d in fit) / iseat) for m in BOOT}
# direct resampling of real arrivals on real fit days, overlapping the arena and each other
def sim(seats, ix):
    pc, added = [], []
    base = {d: frozenset(FA) for d in fit}; f0 = {d: F(d, "strict", base[d]) for d in fit}
    # precompute key sets for speed: base setups / arrivals per key
    kk = {d: [({s for _, s in e} - set(FA), {s for _, s in e} & set(FA)) for e in K[d].values()] for d in fit}
    bf = {d: fresh(d, "strict", base[d]) for d in fit}
    for _ in range(NB):
        tot = 0
        for j in ix:
            d = fit[rng.integers(8)]; pool = sorted(seated[d] & set(FA)); k = min(seats[j], len(pool))
            if not k: continue
            sub = set(rng.choice(pool, k, replace=False)); u = set()
            for b, a in kk[d]:
                z = b | (a & sub)
                if len(z) == 1: u |= z
            tot += (len(u) - f0[d]) / k * seats[j] * SC[j]
        q = rng.choice(ix, len(ix)); added.append(tot); pc.append(100 * tot / actual["strict"][ix].sum())
    return {"mean_pct": round(float(np.mean(pc)), 2), "range95_pct": [round(float(x), 2) for x in np.percentile(pc, [2.5, 97.5])], "mean_added": round(float(np.mean(added)), 1)}
res["direct_resampling_strict"] = {c: {w: sim(SEATS[c], ix) for w, ix in IX.items()} for c in ("case_i_audit_free", "case_ii_all_empty")}
def dens(k):
    v = []
    for _ in range(400):
        d = fit[6 + rng.integers(2)]; sub = set(rng.choice(FA, k, replace=False)); v.append((F(d, "strict", set(FA) - sub) - F(d, "strict", FA)) / k)
    return r4(np.mean(v))
res["density_net_per_seat_1215_1216"] = {k: dens(k) for k in (1, 6, 12, 24)}
# check on real data: forecast vs hold-out arrivals (not re-fitted)
chk = {}
for m in BOOT:
    chk[m] = {}
    for w, ix in IX.items():
        ds = [hold[j] for j in ix]; row = {}
        for nm, A in (("all20", HA), ("copies_1217", C3), ("picks_1221", C4)):
            dd = [d for d in ds if seated[d] & set(A)]; n, g, mg = table(A, dd, m)
            e = (n.sum(0) * [scale if d == HALF else 1 for d in dd]).sum(); k = LOWKEY[m]; pt = res["rates"][m]["point"]
            row[nm] = {"seat_days": int(n.sum()), "scaled_seat_days": round(e, 1), "actual_marginal": int(mg.sum()), "actual_gross": int(g.sum()), "actual_group": sum(F(d, m) - F(d, m, A) for d in dd),
                "forecast_lowest": round(pt[k] * e, 1), "forecast_marginal": round(pt["net_marginal"] * e, 1), "forecast_group": round(pt["net_group"] * e, 1),
                "actual_rate_marginal": r4(mg.sum() / n.sum()), "miss_pct_marginal(actual/forecast-1)": round(100 * (mg.sum() / (pt["net_marginal"] * e) - 1), 1), "miss_pct_lowest": round(100 * (mg.sum() / (pt[k] * e) - 1), 1)}
            if nm == "all20" and w == "with_1224":
                row["range95_actual_rate_marginal"] = ci(boot(n, mg, [np.arange(5), np.arange(5, 20)])) if len(dd) == 6 else None
        chk[m][w] = row
res["check_forecast_vs_holdout_arrivals"] = chk
n, g, mg = table(FA, hold, "strict")
res["fit_arrivals_later_on_holdout_strict_marginal"] = {"note": "exploratory, not used", "C1": r4(mg[i1].sum() / n[i1].sum()), "C2": r4(mg[i2].sum() / n[i2].sum())}
# exploratory, after the verdict: why the check missed, and what candidate type does to the number
nf, gf, mf = table(FA, fit, "strict"); nh, gh, mh = table(HA, hold, "strict")
df = boot(nh, mh, [np.arange(5), np.arange(5, 20)]) - BOOT["strict"]["net_marginal"]
hr = mh.sum() / nh.sum(); pick = res["rates"]["strict"]["picks_marginal"]; cap = np.array(SEATS["supply_cap"]) * SC
res["after_verdict_exploratory"] = {
    "holdout_minus_fit_rate": {"point": r4(hr - mf.sum() / nf.sum()), "range95": ci(df)},
    "taken_from_others": {"fit": f"{int(gf.sum() - mf.sum())} of {int(gf.sum())} gross", "holdout": f"{int(gh.sum() - mh.sum())} of {int(gh.sum())} gross"},
    "case_i_pct_at_holdout_arrivals_own_rate": {w: round(100 * hr * ei[ix].sum() / actual["strict"][ix].sum(), 2) for w, ix in IX.items()},
    "supply_cap_pct_at_fit_pick_only_rate": {w: round(100 * pick * cap[ix].sum() / actual["strict"][ix].sum(), 2) for w, ix in IX.items()},
    "top_fit_arrivals_marginal": dict(sorted(((a, int(x)) for a, x in zip(FA, mf.sum(1))), key=lambda z: -z[1])[:5]),
    "holdout_arrivals_marginal": {a: int(x) for a, x in zip(HA, mh.sum(1))},
    "holdout_marginal_by_session": dict(zip(hold, mh.sum(0).astype(int).tolist()))}
# readouts: R and pace
def rec(A, ex=False):
    x = t[t.setup.isin(A) & ((t.date != HALF) | (not ex))]; dsum = x.groupby("date").r.sum(); dm = x.groupby("date").r.mean(); s = dsum.sort_values(ascending=False)
    w = lambda k: r4(x[~x.date.isin(s.index[:k])].r.mean()); tot = x.r.sum()
    return {"trades": len(x), "sessions": int(dm.size), "setups_traded": int(x.setup.nunique()), "total_R": round(float(tot), 2), "avg_R": r4(x.r.mean()), "avg_R_wo_best_day": w(1), "avg_R_wo_top2": w(2),
            "best_day": s.index[0], "best_day_R": round(float(s.iloc[0]), 2), "best_day_share_pct": round(100 * float(s.iloc[0] / tot), 1) if tot > 0 else None, "day_t": round(float(dm.mean() / (dm.std(ddof=1) / len(dm) ** .5)), 2),
            "total_R_wo_best_setup": round(float(tot - x.groupby("setup").r.sum().max()), 2)}
G = {"all44": FA + HA, "fit_1207": C1, "fit_1215": C2, "hold_1217": C3, "hold_1221": C4, "copies": [a for a in FA + HA if "-WB" in a], "picks_and_variant": [a for a in FA + HA if "-WB" not in a]}
res["R_record"] = {w: {k: rec(A, w == "ex_1224") for k, A in G.items()} for w in IX}
# incumbents for context, same sessions
res["R_record"]["other_A-H_setups_same_window"] = rec(sorted(set().union(*seated.values()) - set(arr.index)))
pace = {}
for ex in (False, True):
    p = seat[seat.setup.isin(arr.index) & ((seat.date != HALF) | (not ex))].groupby("setup").agg(first=("date", "min"), seated=("date", "size"), active=("active", "sum"), trades=("trades", "sum"), r=("r", "sum"))
    for a in ("active", "trades"): p[a + "_pace"] = p[a] / p.seated
    p["need"] = np.maximum(15 / p.active_pace.replace(0, np.nan), 30 / p.trades_pace.replace(0, np.nan)).fillna(np.inf)
    pace["ex_1224" if ex else "with_1224"] = {"max_active_days": int(p.active.max()), "ready_now": int(((p.active >= 15) & (p.trades >= 30)).sum()), "zero_trade_arrivals": int((p.trades == 0).sum()),
        "active_days_per_seated_session": r4(p.active.sum() / p.seated.sum()), "arrivals_per_week": round(len(p) / (13 if ex else 14) * 5, 1), "median_projected_sessions": round(float(p.need.median()), 1),
        "projected_ready_share_by_seated_sessions": {str(h): f"{int((p.need <= h).sum())}/44" for h in (20, 30, 40, 60)},
        "projected_ready_share_fit24": {str(h): f"{int((p.need[FA] <= h).sum())}/24" for h in (20, 30, 40, 60)}}
    if not ex: p.round(4).to_csv(f"{H}/arrivals.csv")
res["readiness"] = pace
res["configurations"] = {"planned": ["raw i", "raw ii", "strict i (verdict)", "strict ii", "loose i", "loose ii", "12-24 out", "leave cohort/arrival out", "supply cap"], "planned_n": 9,
    "exploratory": ["rate choice sensitivity", "leave one hold-out session out", "direct resampling", "density", "copies vs picks rates", "fit arrivals on hold-out", "supply cap plus holds", "hold-out minus fit rate", "case i at hold-out arrivals' own rate", "supply cap at pick-only rate"], "exploratory_n": 10}
json.dump(res, open(f"{H}/results.json", "w"), indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps(res, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
