"""CTRLVAR step 4: sequential (SPRT-style) kill / continue / advance on real Live session paths, vs fixed rules.
Educational only - not financial advice. Rule-24/26 guardrail item: any use needs the owner's yes."""
import json, os, sys, itertools, math
import numpy as np, pandas as pd
from scipy.stats import norm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv

FSET = "MP"
LAM = {k: (np.inf if str(v) in ("inf", "Infinity") else float(v)) for k, v in json.load(open(cv.W + "/out/lambda.json")).items()}[FSET]
pop = json.load(open(cv.F + "/r2/verdict/populations.json"))
HOLD = set(pop["WIDE"]) | set(pop["OLD8"])
L = cv.load_live(); PT = cv.panel_tables(L); DL = cv.daily(L)
dates = sorted(DL.date.unique())
SIG0 = 0.25

# ---- per (date, setup) running records: raw and adjusted, betas fit on data <= date
T = {}
for d in dates:
    dd = DL[DL.date <= d].reset_index(drop=True)
    X = cv.design(dd, PT, d, FSET); Bt = cv.Betas(dd, X)
    rec = {}
    act = set(DL.setup[DL.date == d])
    for s, idx in dd.groupby("setup").indices.items():
        sd, fm = dd.side.values[idx[0]], dd.fam.values[idx[0]]
        y = dd.s.values[idx] / dd.n.values[idx]; n = dd.n.values[idx].astype(float)
        b = Bt.bsetup(s, LAM, sd, fm)
        raw, adj, se_r, se_a = cv.adjusted(y, n, X[idx], b)
        G = len(idx)
        rec[s] = (raw, adj, np.nan_to_num(se_r, nan=1.0), np.nan_to_num(se_a, nan=1.0), G, sd, fm, s in act)
    T[d] = rec
    print(d, len(rec), flush=True) if d.endswith("01") else None


def prior(rec, s, use_adj, side, fm):
    def pool(keys):
        ms = np.array([rec[k][1 if use_adj else 0] for k in keys]); ses = np.array([rec[k][3 if use_adj else 2] for k in keys])
        return ms.mean(), math.sqrt(max(ms.var(ddof=1) - (ses ** 2).mean(), 0.02 ** 2))
    others = [k for k, v in rec.items() if k != s and v[4] >= 5]
    f = [k for k in others if rec[k][5] == side and rec[k][6] == fm]
    if len(f) >= 4: return pool(f)
    sd = [k for k in others if rec[k][5] == side]
    if len(sd) >= 4: return pool(sd)
    return -0.05, 0.10


# per setup path: P_t for three score types
PATH = {}
for s in DL.setup.unique():
    sdays = sorted(DL.date[DL.setup == s])
    if len(sdays) < 3: continue
    rows = []
    for k, d in enumerate(sdays, 1):
        raw, adj, se_r, se_a, G, side, fm, _ = T[d][s]
        out = {}
        for nm, use_adj, use_prior in (("adj_prior", True, True), ("raw_prior", False, True), ("adj_flat", True, False)):
            m = adj if use_adj else raw; se = se_a if use_adj else se_r
            sv = math.sqrt(max(se ** 2, SIG0 ** 2 / G))
            if use_prior:
                mu, tau = prior(T[d], s, use_adj, side, fm)
                pm = (mu / tau ** 2 + m / sv ** 2) / (1 / tau ** 2 + 1 / sv ** 2); ps = 1 / math.sqrt(1 / tau ** 2 + 1 / sv ** 2)
            else:
                pm, ps = m, sv
            out[nm] = float(norm.cdf(pm / ps))
        rows.append(dict(k=k, date=d, **out))
    PATH[s] = pd.DataFrame(rows)
print("paths", len(PATH), flush=True)

LOTS = {s: g for s, g in L.groupby("setup")}


def rec(D):
    if not len(D):
        return dict(n=0, tot=0.0, avg=np.nan, wo=np.nan, G=0, best_share=np.nan, t_day=np.nan, green=np.nan)
    dd = D.groupby("date").r.agg(["count", "sum"])
    n = int(dd["count"].sum()); tot = float(dd["sum"].sum()); b = dd["sum"].idxmax()
    wo = (tot - dd.loc[b, "sum"]) / (n - dd.loc[b, "count"]) if n > dd.loc[b, "count"] else np.nan
    means = (dd["sum"] / dd["count"]).values
    t = means.mean() / (means.std(ddof=1) / math.sqrt(len(means))) if len(means) > 2 and means.std(ddof=1) > 0 else np.nan
    return dict(n=n, tot=tot, avg=tot / n, wo=wo, G=len(dd), best_share=dd.loc[b, "sum"] / tot if tot > 0 else np.nan,
                t_day=t, green=float((dd["sum"] > 0).mean()))


def fixed_verdict(s, end, rule):
    g = LOTS[s][LOTS[s].date <= end]
    for d in sorted(g.date.unique()):
        r = rec(g[g.date <= d])
        ft = r["G"] >= 15 and r["n"] >= 30 and r["avg"] <= 0 and (r["wo"] <= 0) and (r["t_day"] <= -1.5)
        sh = r["n"] / (r["n"] + 150) * r["avg"] + 150 / (r["n"] + 150) * (-0.10)
        b2 = r["n"] >= 30 and r["G"] >= 15 and r["wo"] > 0 and r["green"] >= 0.5 and sh > 0 and (r["best_share"] < 0.5)
        if rule in ("FOOTRACE", "CURRENT") and ft: return "kill", d
        if rule in ("BAR2", "CURRENT") and b2: return "advance", d
        if rule == "FIXED15" and r["G"] >= 15 and r["n"] >= 30: return ("advance" if r["wo"] > 0 else "kill"), d
        if rule == "KILLALL": return "kill", d
    return None, None


def sprt_verdict(s, end, nm, nmin, pk, pa):
    p = PATH[s]; p = p[p.date <= end]
    for _, r in p.iterrows():
        if r.k < nmin: continue
        if r[nm] < pk: return "kill", r.date
        if r[nm] > pa: return "advance", r.date
    return None, None


def evaluate(setups, end, fn):
    res = []
    for s in setups:
        g = LOTS[s][LOTS[s].date <= end]
        v, d = fn(s)
        cut = d if d else end
        spent = int(g[g.date <= cut].groupby(["account", "date"]).ngroups)
        later = g[g.date > d] if d else g.iloc[0:0]
        lr = rec(later)
        judged = v is not None and lr["G"] >= 3 and lr["n"] >= 10
        good = bool(lr["wo"] > 0) if judged else None
        res.append(dict(setup=s, verdict=v, date=d, spent=spent, judged=judged, later_good=good, later_R=lr["tot"],
                        later_wo=lr["wo"], later_best_share=lr["best_share"], later_tday=lr["t_day"], later_G=lr["G"],
                        later_slots=int(later.groupby(["account", "date"]).ngroups) if len(later) else 0))
    R = pd.DataFrame(res)
    J = R[R.judged].copy(); J["later_good"] = J.later_good.astype(bool)
    kills = J[J.verdict == "kill"]; adv = J[J.verdict == "advance"]
    correct = int((~kills.later_good).sum() + adv.later_good.sum())  # bool dtype
    o = dict(setups=int(len(R)), verdicts=int(R.verdict.notna().sum()), judged=int(len(J)), correct=correct,
             accuracy=float(correct / len(J)) if len(J) else np.nan,
             kills=int((R.verdict == "kill").sum()), advances=int((R.verdict == "advance").sum()),
             false_pass=int((~adv.later_good.astype(bool)).sum()) if len(adv) else 0,
             false_pass_rate=float((~adv.later_good.astype(bool)).mean()) if len(adv) else np.nan,
             winners_lost=int(kills.later_good.astype(bool).sum()) if len(kills) else 0,
             kill_precision=float((~kills.later_good.astype(bool)).mean()) if len(kills) else np.nan,
             slot_sessions_spent=int(R.spent.sum()),
             slots_per_correct=float(R.spent.sum() / correct) if correct else np.nan,
             median_sessions_to_verdict=float(R[R.verdict.notna()].apply(lambda r: (LOTS[r.setup][LOTS[r.setup].date <= r.date].date.nunique()), axis=1).median()) if R.verdict.notna().any() else np.nan,
             R_freed=float(-R[R.verdict == "kill"].later_R.sum()),
             slots_freed=int(R[R.verdict == "kill"].later_slots.sum()),
             utility=correct - 2 * (int((~adv.later_good.astype(bool)).sum()) if len(adv) else 0) - 2 * (int(kills.later_good.astype(bool).sum()) if len(kills) else 0))
    wl = kills[kills.later_good.astype(bool)] if len(kills) else kills
    o["winners_lost_list"] = wl[["setup", "date", "later_wo", "later_best_share", "later_tday", "later_G"]].round(3).to_dict("records")
    return o, R


SEL = sorted(s for s in PATH if cv.fam(s) == "GEN" and s not in HOLD and (DL.date[DL.setup == s] <= "2026-12-03").sum() >= 3)
SCD = sorted(s for s in PATH if not (cv.fam(s) == "GEN" and s not in HOLD))
GRID = list(itertools.product([3, 5, 8], [0.05, 0.10, 0.20], [0.80, 0.90, 0.95]))
out = {"note": "Educational only - not financial advice. CTRLVAR step 4 (Live paths, factor set MP). Rule-24/26 guardrail item.",
       "sel_setups": len(SEL), "scored_setups": len(SCD), "grid": {}}
choice = {}
for nm in ("adj_prior", "raw_prior", "adj_flat"):
    best = None
    for (nmin, pk, pa) in GRID:
        o, _ = evaluate(SEL, "2026-12-03", lambda s: sprt_verdict(s, "2026-12-03", nm, nmin, pk, pa))
        out["grid"][f"{nm}|{nmin}|{pk}|{pa}"] = {k: v for k, v in o.items() if k != "winners_lost_list"}
        key = (o["utility"], -o["slot_sessions_spent"])
        if best is None or key > best[0]: best = (key, (nmin, pk, pa))
    choice[nm] = best[1]
out["choice"] = choice
print("choice", choice, flush=True)
fixed = {r: (lambda s, r=r: fixed_verdict(s, cv.END, r)) for r in ("FOOTRACE", "BAR2", "CURRENT", "FIXED15", "KILLALL")}
fixed_sel = {r: (lambda s, r=r: fixed_verdict(s, "2026-12-03", r)) for r in ("FOOTRACE", "BAR2", "CURRENT", "FIXED15", "KILLALL")}
out["selection_rows"] = {r: evaluate(SEL, "2026-12-03", f)[0] for r, f in fixed_sel.items()}
for nm, (nmin, pk, pa) in choice.items():
    out["selection_rows"]["SPRT_" + nm] = evaluate(SEL, "2026-12-03", lambda s: sprt_verdict(s, "2026-12-03", nm, nmin, pk, pa))[0]
scored = {}; allR = []
for pop_name, pop_set in (("scored", SCD), ("GEN_scored", [s for s in SCD if cv.fam(s) == "GEN"]), ("OLD8", [s for s in SCD if s in set(pop["OLD8"])])):
    scored[pop_name] = {}
    for r, f in fixed.items():
        o, R = evaluate(pop_set, cv.END, f); scored[pop_name][r] = o
        if pop_name == "scored": allR.append(R.assign(rule=r))
    for nm, (nmin, pk, pa) in choice.items():
        o, R = evaluate(pop_set, cv.END, lambda s: sprt_verdict(s, cv.END, nm, nmin, pk, pa)); scored[pop_name]["SPRT_" + nm] = o
        if pop_name == "scored": allR.append(R.assign(rule="SPRT_" + nm))
out["scored"] = scored
pd.concat(allR).to_csv(cv.W + "/out/step4_verdicts.csv", index=False)
json.dump(out, open(cv.W + "/out/step4_results.json", "w"), indent=1, default=float)
for pn, d in scored.items():
    print(pn)
    for r, o in d.items():
        print(" ", r, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in o.items() if k not in ("winners_lost_list",)})
