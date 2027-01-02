# Educational only — not financial advice
"""KQ-10 HOLDOUT pass (2026-12-02..12-31, ARENA era) — run ONCE after results/fit_frozen.json is committed.
P7 (L1, primary score) first; then the registered secondary / sensitivity rows. Writes results/holdout.json."""
import json, os, sys
import numpy as np
from scipy.stats import spearmanr, f as fdist
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kq10_lib as K

OUT = os.path.join(K.HERE, "..", "results", "holdout.json")
assert not os.path.exists(OUT), "holdout already scored"
FZ = json.load(open(os.path.join(K.HERE, "..", "results", "fit_frozen.json")))
CAL = json.load(open(os.path.join(K.HERE, "..", "results", "calib_e.json")))

def wf_test(fz, P, L, draws=2000, unit_mask=None):
    """(c) for one level: predictions from the frozen FIT json, target from HOLDOUT sessions."""
    hm = P["dates"] > K.FIT_END; X = P["X"][:, hm]; U = P["U"]; lab = U[L].to_numpy()
    if unit_mask is not None:
        X = X[unit_mask]; lab = lab[unit_mask]
    gl, Y = K.day_series(X, lab)
    gi = np.unique(lab, return_inverse=True)[1]
    rows = []
    for j, g in enumerate(gl):
        fr = fz["levels"][L]["groups"].get(g)
        if not fr or not fr.get("fit_eligible"):
            continue
        nu = int((~np.isnan(X[gi == j]).all(1)).sum()); ns = int((~np.isnan(Y[j])).sum())
        if nu < 2 or ns < 5:
            continue
        rows.append((j, g, fr))
    idx = [r[0] for r in rows]; Yh = Y[idx]
    pool = np.array([r[2]["theta"] for r in rows]); raw = np.array([r[2]["mean"] for r in rows])
    grand = np.array([fz["P_grand"][r[1].split("|")[0]] for r in rows]); zero = np.zeros(len(rows))
    def losses(Yd):
        act = ~np.isnan(Yd); w = act.sum(1).astype(float); ok = w > 0
        with np.errstate(all="ignore"):
            H = np.nanmean(Yd, 1)
        f = lambda p: float((w[ok] * (H[ok] - p[ok]) ** 2).sum() / w[ok].sum())
        return f(pool), f(raw), f(zero), f(grand), H, w
    lp, lr, lz, lg, H, w = losses(Yh)
    rng = np.random.default_rng(K.SEED); n = Yh.shape[1]; d1, d2, d3 = [], [], []
    for _ in range(draws):
        a, b, c, e, _, _ = losses(Yh[:, rng.integers(0, n, n)])
        d1.append(b - a); d2.append(c - a); d3.append(e - a)
    d1, d2, d3 = map(np.array, (d1, d2, d3))
    se = np.array([np.nanstd(y, ddof=1) / np.sqrt((~np.isnan(y)).sum()) for y in Yh])
    inside = []
    for (j, g, fr), h, s in zip(rows, H, se):
        ci = fr.get("theta_ci")
        if ci:
            inside.append(ci[0] - 1.96 * s <= h <= ci[1] + 1.96 * s)
    slope = float((w * H * pool).sum() / (w * pool * pool).sum()) if (pool != 0).any() else None
    res = dict(groups=len(rows), mse_pool=lp, mse_raw=lr, mse_zero=lz, mse_grand=lg,
               c1_diff=lr - lp, c1_p5=float(np.percentile(d1, 5)), c1=bool(lr - lp > 0 and np.percentile(d1, 5) > 0),
               c2_diff=lz - lp, c2_p5=float(np.percentile(d2, 5)), c2=bool(lz - lp > 0 and np.percentile(d2, 5) > 0),
               c2_share_pos=float((d2 > 0).mean()), c3_diff=lg - lp, c3_share_pos=float((d3 > 0).mean()),
               calib_slope=slope, spearman=float(spearmanr(pool, H)[0]) if (pool != 0).any() else None,
               share_inside_widened_ci=float(np.mean(inside)) if inside else None,
               table={g: dict(P_pool=float(pp), P_raw=float(pr), H=float(h), ho_sessions=int(ww), ho_se=float(s),
                              ho_lots=int(np.nansum(P["NL"][:, hm][(P["U"][L].to_numpy() == g)])))
                      for (j, g, fr), pp, pr, h, ww, s in zip(rows, pool, raw, H, w, se)})
    res["c_met"] = bool(res["c1"] and res["c2"])
    return res

R = {}
PP = K.load("adjb"); PR = K.load("raw")
# ---- P7 first (the one primary holdout configuration)
R["P7_L1_primary"] = wf_test(FZ["primary"], PP, "L1")
json.dump(R, open(OUT + ".p7", "w"), indent=1, default=float)      # written down before anything else runs
# ---- sign hold for every (b) flag, every level, primary score
R["sign_hold"] = {}
for L in K.LEVELS:
    t = wf_test(FZ["primary"], PP, L) if L != "L1" else R["P7_L1_primary"]
    if L != "L1":
        R[f"C_{L}_primary"] = t
    for g, fr in FZ["primary"]["levels"][L]["groups"].items():
        if fr.get("b", {}).get("flag"):
            row = t["table"].get(g)
            if not row or row["ho_lots"] < 30 or row["ho_sessions"] < 5:
                R["sign_hold"][f"{L}:{g}"] = dict(met=False, why="not assessable")
            else:
                ok = row["H"] * fr["theta"] > 0 and abs(row["H"]) >= 0.5 * abs(fr["theta"])
                R["sign_hold"][f"{L}:{g}"] = dict(met=bool(ok), H=row["H"], theta=fr["theta"])
# ---- secondary rows: raw score, all three levels
for L in K.LEVELS:
    R[f"R_{L}_raw"] = wf_test(FZ["raw"], PR, L)
# ---- sensitivities
R["S1_P7_arena_only"] = wf_test(FZ["S1_arena"], K.load("adjb", "arena"), "L1")
R["S4_P7_fit_wo_1125"] = wf_test(FZ["S4_no1125"], PP, "L1")
# S10: predictions from the light FIT (no theta interval, so no 'inside' share)
R["S10_P7_beta1"] = wf_test(FZ["S10_adj1"], K.load("adj1"), "L1")
# S6: units present in both windows only (FIT refit on that unit set; activity pattern decides the set, not R)
fitm = PP["dates"] <= K.FIT_END; both = (~np.isnan(PP["X"][:, fitm])).any(1) & (~np.isnan(PP["X"][:, ~fitm])).any(1)
def refit(P, cols, mask):
    X = P["X"][mask][:, cols]; U = P["U"][mask]; side = U.side.to_numpy(); m, v, D, keep = K.stage1(X)
    out = {"P_grand": {s: float(np.nanmean(np.nanmean(X[side == s], 0))) for s in ("long", "short")}, "levels": {}}
    for L in K.LEVELS:
        lab = U[L].to_numpy(); f0 = K.fit(m[keep], v[keep], lab[keep], side[keep], "M0")
        f1 = K.fit(m[keep], v[keep], lab[keep], side[keep], "M1")
        gl, el, nu, ns = K.eligible(X, lab); _, Y = K.day_series(X, lab); th = dict(zip(f0["groups"], f0["theta"]))
        out["levels"][L] = {"M0_tau": f0["tau"], "M1_tau": f1["tau"], "groups": {
            g: dict(fit_eligible=bool(el[j]), theta=float(th.get(g, np.nan)), **K.seven(Y[j])) for j, g in enumerate(gl)}}
    return out
R["S6_P7_units_in_both"] = dict(units=int(both.sum()), **wf_test(refit(PP, fitm, both), PP, "L1", unit_mask=both))
# S5: split inside the ARENA era (FIT 12-02..12-16, HOLDOUT 12-17..12-31): too few sessions for a verdict
hd = PP["dates"][~fitm]; a = (PP["dates"] > K.FIT_END) & (PP["dates"] <= "2026-12-16")
fz5 = refit(PP, a, np.ones(len(PP["U"]), bool))
for L in fz5["levels"]:
    for g, r in fz5["levels"][L]["groups"].items():
        r["fit_eligible"] = r.get("sessions", 0) >= 5
keep_cols = (PP["dates"] <= K.FIT_END) | (PP["dates"] > "2026-12-16")
P5 = dict(X=PP["X"][:, keep_cols], NL=PP["NL"][:, keep_cols], dates=PP["dates"][keep_cols], U=PP["U"])
R["S5_P7_inside_arena"] = wf_test(fz5, P5, "L1")
# S7: M1 tau in the ARENA era (descriptive), 3 levels x 2 scores
R["S7_M1_tau_arena_era"] = {}
for nm, P in (("primary", PP), ("raw", PR)):
    z = refit(P, ~fitm, np.ones(len(P["U"]), bool))
    R["S7_M1_tau_arena_era"][nm] = {L: z["levels"][L]["M1_tau"] for L in K.LEVELS}
# (a2) day type, whole window, descriptive (D1-D4)
import pandas as pd
dt = pd.read_csv(os.path.join(K.DATA, "day_tags.csv")).set_index("date").reindex(PP["dates"]).day_type3.to_numpy()
era = (PP["dates"] > K.FIT_END).astype(int)
def a2(P, L, n=1000):
    gl, Y = K.day_series(P["X"], P["U"][L].to_numpy())
    Rz = Y.copy()
    for e in (0, 1):
        with np.errstate(all="ignore"):
            Rz[:, era == e] -= np.nanmean(Y[:, era == e], 1, keepdims=True)
    def stat(tags):
        Fs = []
        for y in Rz:
            gs = [y[(tags == k) & ~np.isnan(y)] for k in ("flat", "up", "down")]
            if min(len(g) for g in gs) < 3:
                continue
            allv = np.concatenate(gs); gm = allv.mean()
            ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in gs); ssw = sum(((g - g.mean()) ** 2).sum() for g in gs)
            Fs.append((ssb / 2) / (ssw / (len(allv) - 3)))
        return float(np.mean(Fs)), len(Fs)
    real, k = stat(dt); rng = np.random.default_rng(K.SEED); c = 0
    for _ in range(n):
        t2 = dt.copy()
        for e in (0, 1):
            ix = np.where(era == e)[0]; t2[ix] = dt[rng.permutation(ix)]
        c += stat(t2)[0] >= real
    return dict(mean_F=real, groups=k, p=(1 + c) / (n + 1))
R["a2_day_type"] = {f"{L}_{nm}": a2(P, L) for L in ("L1", "L2") for nm, P in (("primary", PP), ("raw", PR))}
# (d) sessions needed, FIT-eligible groups, whole window, primary score; z 1.96 and the study bar 2.95
R["d_sessions_needed"] = {}
for L in K.LEVELS:
    lab = PP["U"][L].to_numpy(); gl, Y = K.day_series(PP["X"], lab); gi = np.unique(lab, return_inverse=True)[1]
    for j, g in enumerate(gl):
        if not FZ["primary"]["levels"][L]["groups"][g].get("fit_eligible"):
            continue
        y = Y[j][~np.isnan(Y[j])]; sd = float(y.std(ddof=1)); ar = len(y) / Y.shape[1]
        us = []
        for x in PP["X"][gi == j]:
            x = x[~np.isnan(x)]
            if len(x) >= 10:
                us.append(K.sessions_needed(float(x.std(ddof=1)), 0.05, 0.8, 2.95, len(x) / Y.shape[1]))
        R["d_sessions_needed"][f"{L}:{g}"] = dict(sd_day=sd, active_rate=ar,
            **{f"z{z}_edge{e}": K.sessions_needed(sd, e, 0.8, z, ar) for z in (1.96, 2.95) for e in (0.02, 0.05, 0.10)},
            unit_median_z295_edge005=(float(np.median(us)) if us else None), units_d10=len(us))
# ---- verdict (A5)
p7 = R["P7_L1_primary"]; flags_L1 = [k for k in R["sign_hold"] if k.startswith("L1:")]
held_L1 = [k for k in flags_L1 if R["sign_hold"][k]["met"]]
a_cleared = any(FZ["primary"]["levels"][L].get("a_cleared") for L in K.LEVELS)
e1, e2 = CAL["e1_met"], CAL["e2_met"]
n_wf = p7["groups"]
if n_wf < 8 or not e1:
    v = "INFRA"
elif (p7["c_met"] and p7["c3_diff"] > 0 and e2 and flags_L1 and held_L1 and len(held_L1) >= len(flags_L1) / 2):
    v = "PASS"
elif (a_cleared or (p7["c1"] and p7["c2_diff"] > 0 and p7["c2_share_pos"] >= 0.8)
      or (e2 and any(x["met"] for x in R["sign_hold"].values())) or (p7["c_met"] and not p7["c3_diff"] > 0)):
    v = "PROMISING"
else:
    v = "FAIL"
R["verdict"] = dict(grade=v, a_cleared=a_cleared, e1=e1, e2=e2, flags=list(R["sign_hold"]), c1=p7["c1"], c2=p7["c2"],
                    c2_met_c1_not=bool(p7["c2"] and not p7["c1"]))
json.dump(R, open(OUT, "w"), indent=1, default=float)
os.remove(OUT + ".p7")
print(json.dumps({k: v for k, v in R.items() if k not in ("d_sessions_needed",)}, indent=1, default=float)[:200])
print(R["verdict"])
