"""activerate: pre-seat forecast of Live active-session rate and trades per active day (PREREG.md).
Educational only - not financial advice. Live run 1 labels; generator-time screen frequency; sibling live activity
strictly before first seat."""
import json, re, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr

TRUTH = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth"
sys.path.insert(0, TRUTH)
import truth  # noqa

OUT = sys.argv[1] if len(sys.argv) > 1 else "results.json"
K_RATE, K_TPAD, K_FAM = 10, 5, 20
RARE, FREQ = 0.15, 0.40
CUT = "2026-11-15"
rng = np.random.default_rng(20261222)

ss, _ = truth.load()
v = truth.verdicts()
sp = truth.split()
part = {s: "fit" for s in sp["by_setup"]["fit"]} | {s: "test" for s in sp["by_setup"]["test"]}
grp = dict(zip(v.setup, v.group)); fam = dict(zip(v.setup, v.family)); side = dict(zip(v.setup, v.side))

sd = ss.groupby(["setup", "date"]).agg(seated=("seated", "max"), active=("active", "max"), trades=("trades", "sum")).reset_index()
sd = sd[sd.seated == 1].copy()          # seat-sessions only (any account)
d0 = sd.groupby("setup").date.min()

g = pd.read_csv("gen_screen.csv").set_index("setup")
def base(s): return re.sub(r"-WB\d+$", "", s)

def window_of(s):
    b = base(s)
    if b in g.index and isinstance(g.at[b, "window"], str): return g.at[b, "window"]
    n = s.lower()
    for tok, w in [("open", "OPEN"), ("0945", "OPEN"), ("945", "OPEN"), ("0955", "OPEN"), ("early", "AM"), ("-am", "AM"),
                   ("noon", "LUNCH"), ("lunch", "LUNCH"), ("1100", "MID"), ("1130", "LUNCH"), ("-mid", "MID"),
                   ("-pm", "PM"), ("late", "LATE")]:
        if tok in n: return w
    return "other"

def sibfam(s):
    if fam.get(s) == "GEN": return f"GEN:{window_of(s)}:{side.get(s)}"
    return fam.get(s)

setups = sorted(d0.index)
F = pd.DataFrame(index=setups)
F["d0"] = d0; F["group"] = [grp.get(s, s) for s in setups]; F["family"] = [fam.get(s) for s in setups]
F["sibfam"] = [sibfam(s) for s in setups]; F["short"] = [1.0 if side.get(s) == "short" else 0.0 for s in setups]
F["is_copy"] = [1.0 if grp.get(s, s) != s else 0.0 for s in setups]
F["is_gen"] = [1.0 if fam.get(s) == "GEN" else 0.0 for s in setups]
F["window"] = [window_of(s) for s in setups]
for col in ["screen_day_rate", "screen_n", "screen_days", "n_conds", "geom", "gate"]:
    F[col] = [g.at[base(s), col] if base(s) in g.index else np.nan for s in setups]
F["has_screen"] = F.screen_day_rate.notna().astype(float)
F["screen_tpd"] = F.screen_n / F.screen_days

# ---- sibling priors strictly before d0 ----
sd["group"] = sd.setup.map(lambda s: grp.get(s, s)); sd["sibfam"] = sd.setup.map(sibfam)
def prior(s, fallback_rate, fallback_ltpad):
    t = F.at[s, "d0"]; h = sd[(sd.date < t) & (sd.setup != s)]
    if len(h):
        e3 = h.active.sum() / len(h)
        a = h[h.active == 1]; l3 = np.log(a.trades.sum() / len(a)) if len(a) else fallback_ltpad
    else:
        e3, l3 = fallback_rate, fallback_ltpad
    h2 = h[h.sibfam == F.at[s, "sibfam"]]; a2 = h2[h2.active == 1]
    e2 = (h2.active.sum() + K_RATE * e3) / (len(h2) + K_RATE)
    l2 = ((np.log(a2.trades).sum() if len(a2) else 0) + K_TPAD * l3) / (len(a2) + K_TPAD)
    h1 = h[h.group == F.at[s, "group"]]; a1 = h1[h1.active == 1]
    e1 = (h1.active.sum() + K_RATE * e2) / (len(h1) + K_RATE)
    l1 = ((np.log(a1.trades).sum() if len(a1) else 0) + K_TPAD * l2) / (len(a1) + K_TPAD)
    return e1, l1, len(h1), len(h2), e2, e3
# sensitivity k values computed with a closure over K_RATE
def prior_k(s, k, fb):
    t = F.at[s, "d0"]; h = sd[(sd.date < t) & (sd.setup != s)]
    e3 = h.active.sum() / len(h) if len(h) else fb
    h2 = h[h.sibfam == F.at[s, "sibfam"]]; e2 = (h2.active.sum() + k * e3) / (len(h2) + k)
    h1 = h[h.group == F.at[s, "group"]]; return (h1.active.sum() + k * e2) / (len(h1) + k)

def labels(lo=None, hi=None):
    x = sd
    if lo: x = x[x.date >= lo]
    if hi: x = x[x.date < hi]
    L = x.groupby("setup").agg(S=("seated", "size"), A=("active", "sum"), T=("trades", "sum"))
    L["rate"] = L.A / L.S; L["tpad"] = L["T"] / L.A.replace(0, np.nan)
    return L

def logit(p): p = np.clip(p, 1e-3, 1 - 1e-3); return np.log(p / (1 - p))
def expit(z): return 1 / (1 + np.exp(-z))

def fit_logit(X, A, S, lam=1.0):
    mu, sdv = X.mean(0), X.std(0); sdv[sdv == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - mu) / sdv]; b = np.zeros(Z.shape[1])
    P = np.eye(Z.shape[1]) * lam; P[0, 0] = 0
    for _ in range(100):
        p = expit(Z @ b); W = S * p * (1 - p) + 1e-9
        grad = Z.T @ (A - S * p) - P @ b; H = Z.T @ (Z * W[:, None]) + P
        step = np.linalg.solve(H, grad); b += step
        if np.abs(step).max() < 1e-8: break
    return lambda Xn: expit(np.c_[np.ones(len(Xn)), (Xn - mu) / sdv] @ b)

def fit_ols(X, y, lam=1.0):
    mu, sdv = X.mean(0), X.std(0); sdv[sdv == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - mu) / sdv]; P = np.eye(Z.shape[1]) * lam; P[0, 0] = 0
    b = np.linalg.solve(Z.T @ Z + P, Z.T @ y)
    return lambda Xn: np.c_[np.ones(len(Xn)), (Xn - mu) / sdv] @ b

def design(D, which):
    cols = {}
    if which in ("M3", "M5"):
        cols["lg_prior"] = logit(D.prior); cols["lg_screen"] = np.where(D.has_screen > 0, logit(D.screen_day_rate.fillna(0.3)), 0)
        cols["has_screen"] = D.has_screen; cols["short"] = D.short; cols["is_copy"] = D.is_copy
        cols["has_grp"] = (D.n_grp > 0).astype(float)
    if which in ("M4", "M5"):
        cols["short4"] = D.short; cols["is_gen"] = D.is_gen; cols["is_copy4"] = D.is_copy
        cols["n_conds"] = D.n_conds.fillna(0)
        for w in ["OPEN", "AM", "MID", "LUNCH", "LAM", "PM", "LATE"]: cols["w_" + w] = (D.window == w).astype(float)
        for gt in ["spy_fo", "qqq_fo", "breadth", "breadth_open"]: cols["g_" + gt] = (D.gate == gt).astype(float)
        for ge in ["hold", "holdtr", "t05s05", "t05s1", "t1s05", "t1s1"]: cols["geo_" + ge] = (D.geom == ge).astype(float)
    if which == "M2":
        cols["lg_screen"] = logit(D.screen_day_rate)
    return pd.DataFrame(cols, index=D.index).values.astype(float)

def run(train_idx, test_idx, Ltr, Lte):
    # priors: fallbacks use the training global mean
    tr = F.loc[train_idx].join(Ltr, how="inner"); te = F.loc[test_idx].join(Lte, how="inner")
    tr = tr[tr.S >= 5]; te = te[te.S >= 5]
    gm = tr.A.sum() / tr.S.sum()
    tpad_tr = tr[tr.A >= 3]; glt = np.log(tpad_tr.tpad).mean()
    for D in (tr, te):
        pr = [prior(s, gm, glt) for s in D.index]
        D["prior"] = [p[0] for p in pr]; D["lprior_tpad"] = [p[1] for p in pr]; D["n_grp"] = [p[2] for p in pr]
        D["prior_k5"] = [prior_k(s, 5, gm) for s in D.index]; D["prior_k20"] = [prior_k(s, 20, gm) for s in D.index]
    tpad_tr = tr[tr.A >= 3]
    preds = {}
    preds["B0"] = np.full(len(te), gm)
    fm = tr.groupby("family").agg(A=("A", "sum"), S=("S", "sum"))
    fmr = (fm.A + K_FAM * gm) / (fm.S + K_FAM)
    preds["B1"] = te.family.map(fmr).fillna(gm).values
    preds["M1"] = te.prior.values; preds["M1_k5"] = te.prior_k5.values; preds["M1_k20"] = te.prior_k20.values
    gtr = tr[tr.has_screen > 0]; f2 = fit_logit(design(gtr, "M2"), gtr.A.values, gtr.S.values)
    m2 = preds["B1"].copy(); gte = (te.has_screen > 0).values
    if gte.any(): m2[gte] = f2(design(te[gte], "M2"))
    preds["M2"] = m2
    for m in ("M3", "M4", "M5"):
        f = fit_logit(design(tr, m), tr.A.values, tr.S.values); preds[m] = f(design(te, m))
    # TPAD
    tte = te[te.A >= 3]; y = np.log(tpad_tr.tpad.values)
    def dt(D):
        return np.c_[D.lprior_tpad, np.where(D.has_screen > 0, np.log(D.screen_tpd.fillna(1)), 0), D.has_screen, D.short, D.is_copy]
    ft = fit_ols(dt(tpad_tr), y)
    fml = tpad_tr.assign(l=np.log(tpad_tr.tpad)).groupby("family").l.agg(["sum", "size"])
    fmlr = (fml["sum"] + K_TPAD * glt) / (fml["size"] + K_TPAD)
    tp = {"T0": np.full(len(tte), glt), "T1": tte.family.map(fmlr).fillna(glt).values, "T3": ft(dt(tte))}
    return tr, te, preds, tte, tp, gm

def gboot(te, fn, B=2000):
    groups = te.group.values; ug = np.unique(groups); idx = {u: np.where(groups == u)[0] for u in ug}
    out = []
    for _ in range(B):
        pick = rng.choice(ug, len(ug)); ii = np.concatenate([idx[u] for u in pick])
        try: out.append(fn(ii))
        except Exception as e: print("bootfail", repr(e)); break
    out = np.array(out, float); out = out[np.isfinite(out)]
    return [round(float(np.percentile(out, 2.5)), 4), round(float(np.percentile(out, 97.5)), 4)]

def score(te, preds, tte, tp, gm):
    y = te.rate.values; res = {"n_test": int(len(te)), "n_groups": int(te.group.nunique()),
                               "actual_mean": round(float(y.mean()), 4), "train_global_mean": round(float(gm), 4),
                               "share_rare": round(float((y < RARE).mean()), 3), "share_freq": round(float((y >= FREQ).mean()), 3)}
    for m, p in preds.items():
        r = {}
        r["spearman"] = round(float(spearmanr(p, y).statistic), 4) if np.ptp(p) > 1e-9 else None
        r["spearman_ci"] = gboot(te, lambda ii: spearmanr(p[ii], y[ii]).statistic) if np.ptp(p) > 1e-9 else None
        r["mae"] = round(float(np.abs(p - y).mean()), 4)
        for bm in ("B0", "B1"):
            q = preds[bm]
            r[f"mae_minus_{bm}"] = round(float(np.abs(p - y).mean() - np.abs(q - y).mean()), 4)
            r[f"mae_minus_{bm}_ci"] = gboot(te, lambda ii: np.abs(p[ii] - y[ii]).mean() - np.abs(q[ii] - y[ii]).mean()) if m not in (bm,) else None
        r["bias"] = round(float((p - y).mean()), 4)
        if np.ptp(p) > 1e-9:
            r["slope"] = round(float(np.polyfit(p, y, 1)[0]), 3)
            r["slope_ci"] = gboot(te, lambda ii: np.polyfit(p[ii], y[ii], 1)[0])
            q5 = pd.qcut(pd.Series(p).rank(method="first"), 5, labels=False).values
            r["calib_bins"] = [[round(float(p[q5 == b].mean()), 3), round(float(y[q5 == b].mean()), 3), int((q5 == b).sum())] for b in range(5)]
            rare, freq = y < RARE, y >= FREQ
            r["rare_pred_freq"] = f"{int(((p >= FREQ) & rare).sum())}/{int(rare.sum())}"
            r["freq_pred_rare"] = f"{int(((p < RARE) & freq).sum())}/{int(freq.sum())}"
            r["rare_in_top_quintile"] = f"{int(((q5 == 4) & rare).sum())}/{int(rare.sum())}"
            r["freq_in_bottom_quintile"] = f"{int(((q5 == 0) & freq).sum())}/{int(freq.sum())}"
        res[m] = r
    yt = np.log(tte.tpad.values); res["tpad_n"] = int(len(tte))
    for m, p in tp.items():
        res[m] = {"spearman": round(float(spearmanr(p, yt).statistic), 4) if np.ptp(p) > 1e-9 else None,
                  "spearman_ci": gboot(tte, lambda ii: spearmanr(p[ii], yt[ii]).statistic) if np.ptp(p) > 1e-9 else None,
                  "mae_log": round(float(np.abs(p - yt).mean()), 4), "bias_log": round(float((p - yt).mean()), 4)}
        if m != "T0":
            q = tp["T0"]; res[m]["mae_minus_T0_ci"] = gboot(tte, lambda ii: np.abs(p[ii] - yt[ii]).mean() - np.abs(q[ii] - yt[ii]).mean())
            q = tp["T1"]; res[m]["mae_minus_T1_ci"] = gboot(tte, lambda ii: np.abs(p[ii] - yt[ii]).mean() - np.abs(q[ii] - yt[ii]).mean()) if m != "T1" else None
    return res

out = {}
# H-A by setup
L = labels()
fit_s = [s for s in setups if part.get(s) == "fit"]; test_s = [s for s in setups if part.get(s) == "test"]
tr, te, preds, tte, tp, gm = run(fit_s, test_s, L, L)
out["HA_by_setup"] = score(te, preds, tte, tp, gm)
te.assign(**{f"pred_{k}": v for k, v in preds.items()}).to_csv("pred_HA.csv")
# H-B out of time
Ltr = labels(hi=CUT); Lte = labels()
fit_s = [s for s in setups if F.at[s, "d0"] < CUT]; test_s = [s for s in setups if F.at[s, "d0"] >= CUT]
tr, te, preds, tte, tp, gm = run(fit_s, test_s, Ltr, Lte)
out["HB_oot"] = score(te, preds, tte, tp, gm)
te.assign(**{f"pred_{k}": v for k, v in preds.items()}).to_csv("pred_HB.csv")
F.to_csv("features.csv")
# firm bar
a, b = out["HA_by_setup"]["M3"], out["HB_oot"]["M3"]
c1 = a["spearman_ci"][0] > 0 and b["spearman_ci"][0] > 0
c2 = b["mae_minus_B0_ci"][1] < 0 and b["mae_minus_B1_ci"][1] < 0
c3 = abs(b["bias"]) <= 0.05 and b["slope_ci"][0] <= 1 <= b["slope_ci"][1] and b["slope_ci"][0] > 0.5
out["firm_bar"] = {"c1_spearman": bool(c1), "c2_mae_vs_baselines": bool(c2), "c3_calibration": bool(c3), "firm": bool(c1 and c2 and c3)}
json.dump(out, open(OUT, "w"), indent=1)
print(json.dumps(out["firm_bar"]))
