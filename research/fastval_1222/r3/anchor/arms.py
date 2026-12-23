"""ANCHOR arms A / B / C, hybrid H and jackknife+ intervals. Educational only - not financial advice. Research only."""
import os, sys, json, math, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
A_DIR = os.path.dirname(os.path.abspath(__file__))
F = os.path.abspath(A_DIR + "/../..")
sys.path.insert(0, F + "/r2/verdict/scripts")
import common as C, lib
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

COV = ["short", "minute", "ex_target", "ex_stop", "ex_flat", "stop_cost", "spread", "liq", "etb_border",
       "lots_per_day", "book", "down_share", "transplant", "burst"]
LOTF = ["short", "minute", "ex_target", "ex_stop", "ex_flat", "r", "mae_r", "mfe_r", "spread_bps", "stop_cost_r", "liq",
        "etb_border", "down_day", "up_day", "book", "burst10", "transplant"]


def load():
    lots = pd.read_parquet(A_DIR + "/data/lots.parquet")
    live = pd.read_parquet(A_DIR + "/data/live_cover.parquet")
    SC = pd.read_csv(A_DIR + "/data/setups.csv", index_col=0)
    SC["d"] = SC.rep_avg - SC.live_avg
    for c in COV:
        SC[c] = SC[c].fillna(SC[c].median())
    SD = {s: set(map(tuple, v)) for s, v in json.load(open(A_DIR + "/data/symday.json")).items()}
    return lots, live, SC, SD


# ------------------------------------------------------------------ arm A: baseline anchor
def arm_A(SC, SD, targets, train, k=5, wov=0.0):
    panel = [s for s in train if SC.loc[s, "pop"] in ("CAL16", "WIDE")]
    Zp = SC.loc[panel, COV]; mu, sd = Zp.mean(), Zp.std().replace(0, 1)
    Zp = ((Zp - mu) / sd).values; dk = SC.loc[panel, "d"].values
    out = {}
    for t in targets:
        z = ((SC.loc[t, COV] - mu) / sd).values.astype(float)
        dist = np.sqrt(((Zp - z) ** 2).sum(1))
        if wov:
            st = SD.get(t, set())
            ov = np.array([len(st & SD.get(p, set())) / max(1, len(st | SD.get(p, set()))) for p in panel])
            dist = dist - wov * ov
        dist = dist - dist.min()  # shift so weights are well defined
        idx = np.argsort(dist)[:k]
        w = 1 / (dist[idx] + 0.5); w = w / w.sum()
        corr = float((w * dk[idx]).sum())
        var = float((w * (dk[idx] - corr) ** 2).sum()) * len(idx) / max(len(idx) - 1, 1)
        out[t] = dict(pred=SC.loc[t, "rep_avg"] - corr, nb_sd=math.sqrt(var), nbrs=[panel[i] for i in idx])
    return out


# ------------------------------------------------------------------ arm B: covariate ridge on d
def arm_B(SC, targets, train, alpha=10.0):
    X = SC.loc[train, COV]; mu, sd = X.mean(), X.std().replace(0, 1)
    Z = ((X - mu) / sd).values; y = SC.loc[train, "d"].values
    w = 1 / (SC.loc[train, "se_rep"].fillna(0.1).values ** 2 + 0.03 ** 2)
    # weighted ridge with unpenalised intercept
    wm = (w[:, None] * Z).sum(0) / w.sum(); ym = (w * y).sum() / w.sum()
    Zc = Z - wm; yc = y - ym
    Wt = Zc * w[:, None]
    beta = np.linalg.solve(Zc.T @ Wt + alpha * np.eye(Z.shape[1]), Wt.T @ yc)
    b0 = ym - wm @ beta
    out = {}
    for t in targets:
        z = ((SC.loc[t, COV] - mu) / sd).values.astype(float)
        out[t] = dict(pred=SC.loc[t, "rep_avg"] - (b0 + z @ beta))
    return out


# ------------------------------------------------------------------ arm C: live surrogate (trade level)
HGB = dict(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=200, l2_regularization=1.0, random_state=0)


def fit_C(lots, SC, train, use_clf=True, date_max=None):
    tl = lots[lots.setup.isin(train)]
    if date_max: tl = tl[tl.date <= date_max]
    Xa = tl[LOTF].astype(float).values
    clf = None
    if use_clf:
        clf = HistGradientBoostingClassifier(**HGB).fit(Xa, tl.matched.astype(int).values)
    m = tl[tl.matched]
    reg = HistGradientBoostingRegressor(**HGB).fit(m[LOTF].astype(float).values, (m.live_r - m.r).values)
    st = SC.loc[[s for s in train if s in SC.index]]
    rho = st.n_liveonly.fillna(0).sum() / max(st.n_matched.sum(), 1)
    ok = st[st.n_liveonly.fillna(0) > 0]
    delta = float(np.average(ok.liveonly_avg - ok.matched_live_avg.fillna(ok.liveonly_avg), weights=ok.n_liveonly)) if len(ok) else 0.0
    return dict(clf=clf, reg=reg, rho=float(rho), delta=delta)


def predict_C(model, lots, targets, date_min=None):
    out = {}
    tl = lots[lots.setup.isin(targets)]
    if date_min: tl = tl[tl.date > date_min]
    if not len(tl): return out
    X = tl[LOTF].astype(float).values
    p = model["clf"].predict_proba(X)[:, 1] if model["clf"] is not None else np.ones(len(tl))
    g = model["reg"].predict(X)
    tl = tl.assign(p=p, rl=tl.r.values + g)
    for s, h in tl.groupby("setup"):
        sp = h.p.sum()
        mh = (h.p * h.rl).sum() / sp
        rho, dl = model["rho"], model["delta"]
        pred = (sp * mh + rho * sp * (mh + dl)) / ((1 + rho) * sp)
        out[s] = dict(pred=float(pred), p_mean=float(h.p.mean()))
    return out


# ------------------------------------------------------------------ LOFO driver
def lofo(lots, SC, SD, cfgA=(5, 0.0), cfgB=10.0, cfgC=True, regime="lofo", arms=("A", "B", "C")):
    """Returns DataFrame setup x {A,B,C} predictions (+ A's neighbour sd). regime 'lofo' or 'strict'."""
    scor = SC.index[SC.scorable].tolist()
    rows = {s: {} for s in SC.index}
    for f, g in SC.groupby("fam"):
        targets = g.index.tolist()
        train = [s for s in scor if SC.loc[s, "fam"] != f]
        if regime == "strict":
            train = [s for s in train if SC.loc[s, "pop"] == "CAL16"]
        if "A" in arms:
            for t, v in arm_A(SC, SD, targets, train, *cfgA).items():
                rows[t]["A"] = v["pred"]; rows[t]["A_sd"] = v["nb_sd"]
        if "B" in arms:
            for t, v in arm_B(SC, targets, train, cfgB).items():
                rows[t]["B"] = v["pred"]
        if "C" in arms:
            mdl = fit_C(lots, SC, train, use_clf=cfgC)
            for t, v in predict_C(mdl, lots, targets).items():
                rows[t]["C"] = v["pred"]; rows[t]["C_p"] = v["p_mean"]
    D = pd.DataFrame.from_dict(rows, orient="index")
    if set(arms) >= {"A", "B", "C"}:
        D["H"] = D[["A", "B", "C"]].mean(1)
    return D


def dl_tau(resid, se):
    se = np.maximum(np.nan_to_num(se, nan=0.1), 0.01)
    t2, _, _ = lib.dl_tau2(resid, se)
    return math.sqrt(t2)


def intervals(SC, pred, col):
    """Normalised jackknife+ conformal: for a target of family F, scores from scorable setups outside F."""
    scor = SC.index[SC.scorable]
    res = (pred.loc[scor, col] - SC.loc[scor, "live_avg"])
    out = {}
    for f, g in SC.groupby("fam"):
        oth = [s for s in scor if SC.loc[s, "fam"] != f and pd.notna(res.get(s))]
        r = res[oth].values; se = SC.loc[oth, "se_rep"].values
        a = dl_tau(r, se)
        sc = np.abs(r) / np.sqrt(a ** 2 + se ** 2)
        n = len(sc)
        q80 = np.quantile(sc, min(1, 0.80 * (1 + 1 / n))); q95 = np.quantile(sc, min(1, 0.95 * (1 + 1 / n)))
        for t in g.index:
            s_t = math.sqrt(a ** 2 + SC.loc[t, "se_rep"] ** 2)
            p = pred.loc[t, col]
            out[t] = (p - q80 * s_t, p + q80 * s_t, p - q95 * s_t, p + q95 * s_t)
    return pd.DataFrame.from_dict(out, orient="index", columns=["lo80", "hi80", "lo95", "hi95"])


def native_A(SC, pred):
    s = np.sqrt(pred.A_sd ** 2 + SC.loc[pred.index, "se_rep"] ** 2)
    return pd.DataFrame({"lo80": pred.A - 1.2816 * s, "hi80": pred.A + 1.2816 * s,
                         "lo95": pred.A - 1.96 * s, "hi95": pred.A + 1.96 * s})
