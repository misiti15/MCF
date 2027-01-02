# Educational only — not financial advice
"""KQ-10 registered model (analyst A code path), WK-05 weekend resume 2027-01-02. Research only, a measurement.
Source: Live closed paper lots, R after LR8 costs, data/setup_session.csv exactly as built (hash checked).
Unit = copy group x session. PRIMARY score = market-adjusted R (adjb); secondary = raw LR8 R."""
from __future__ import annotations
import hashlib, json, math, os
import numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import t as tdist

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "..", "data")
SEED = 20261231
LEVELS = {"L1": "mech", "L2": "info_source", "L3": "family_group"}
FIT_END = "2026-12-01"
TAU0 = 0.0005


def load(score="adjb", cut="all"):
    """Returns dict: X (units x sessions, NaN = inactive), dates, units frame (side, is_gen, L1..L3 labels)."""
    p = os.path.join(DATA, "setup_session.csv")
    h = json.load(open(os.path.join(DATA, "hashes.json")))["setup_session.csv"]
    assert hashlib.sha256(open(p, "rb").read()).hexdigest() == h, "panel hash mismatch -> INFRA"
    s = pd.read_csv(p); t = pd.read_csv(os.path.join(DATA, "setup_tags.csv"))
    s = s[s.side != "both"].copy(); t = t[t.side != "both"].copy()
    if cut == "arena":       # S1: Graveyard-journal lots OUT
        s["n"] = s.n_adj_arena if score != "raw" else s.n_lots_arena
        s["sr"] = {"adjb": s.sum_r_adjb_arena, "raw": s.sum_r_arena}[score]
    else:
        s["n"] = s.n_adj if score != "raw" else s.n_lots
        s["sr"] = {"adjb": s.sum_r_adjb, "raw": s.sum_r, "adj1": s.mean_r_adj1 * s.n_adj}[score]
    s = s[s.n > 0]
    g = s.groupby(["copy_group", "date"]).agg(sr=("sr", "sum"), n=("n", "sum")).reset_index()
    g["x"] = g.sr / g.n
    dates = sorted(pd.read_csv(p).date.unique())
    X = g.pivot(index="copy_group", columns="date", values="x").reindex(columns=dates)
    NL = g.pivot(index="copy_group", columns="date", values="n").reindex(columns=dates)
    inpanel = set(pd.read_csv(p).setup)
    rows = []
    for cg, m in t[t.setup.isin(inpanel)].groupby("copy_group"):
        par = m[m.copy_kind == "parent"]
        r = par.iloc[0] if len(par) else m.sort_values("setup").iloc[0]
        rows.append(dict(copy_group=cg, side=r.side, is_gen=int(r.is_gen), mech=r.mech, info_source=r.info_source,
                         family_group=r.family_group))
    U = pd.DataFrame(rows).set_index("copy_group").reindex(X.index)
    for L, c in LEVELS.items():
        U[L] = U.side + "|" + U[c].astype(str)
    return dict(X=X.to_numpy(float), NL=NL.to_numpy(float), dates=np.array(dates), U=U.reset_index())


def stage1(X):
    act = ~np.isnan(X); D = act.sum(1); keep = D > 0
    with np.errstate(all="ignore"):
        m = np.nanmean(X, 1); s2 = np.where(D > 1, np.nanvar(X, 1, ddof=1), 0.0)
    pool = np.median(s2[D >= 5]) if (D >= 5).any() else np.median(s2[keep])
    sig2 = ((D - 1) * s2 + 4 * pool) / (D + 3)
    v = sig2 / np.maximum(D, 1)
    return m, v, D, keep


def _sums(m, v, gi, ng, om2):
    w = 1.0 / (om2 + v)
    S = np.bincount(gi, w, ng); T = np.bincount(gi, w * m, ng)
    return w, S, T


def nll_m0(p, m, v, gi, ng):
    t2, o2 = p[0] ** 2, p[1] ** 2
    w, S, T = _sums(m, v, gi, ng, o2)
    return 0.5 * (-np.log(w).sum() + np.log1p(t2 * S).sum() + (w * m * m).sum() - (t2 * T * T / (1 + t2 * S)).sum())


def nll_m1(p, m, v, gi, ng, gside):
    t2, o2 = p[0] ** 2, p[1] ** 2
    w, S, T = _sums(m, v, gi, ng, o2)
    den = 1 + t2 * S
    A = np.bincount(gside, S / den, 2); B = np.bincount(gside, T / den, 2)
    ok = A > 0
    quad = (w * m * m).sum() - (t2 * T * T / den).sum() - (B[ok] ** 2 / A[ok]).sum()
    return 0.5 * (-np.log(w).sum() + np.log(den).sum() + np.log(A[ok]).sum() + quad)


STARTS = [(0.05, 0.10), (0.01, 0.05), (0.15, 0.20), (0.002, 0.30), (0.10, 0.01)]


def fit(m, v, labels, side, model="M0", starts=STARTS, penal=False):
    """ML (M0) / REML (M1) for tau, omega >= 0. Returns dict(tau, omega, groups, theta, ybar, Vg)."""
    gl, gi = np.unique(labels, return_inverse=True); ng = len(gl)
    gside = np.zeros(ng, int)
    gside[gi] = (side == "short").astype(int)
    if model == "M0":
        f = (lambda p: nll_m0(p, m, v, gi, ng) - (math.log(max(abs(p[0]), 1e-12)) if penal else 0.0))
    else:
        f = (lambda p: nll_m1(p, m, v, gi, ng, gside) - (math.log(max(abs(p[0]), 1e-12)) if penal else 0.0))
    best = None
    for s in starts:
        r = minimize(f, s, method="L-BFGS-B", bounds=[(0, 3), (0, 3)])
        if best is None or r.fun < best.fun - 1e-10:
            best = r
    tau, om = abs(best.x[0]), abs(best.x[1])
    w, S, T = _sums(m, v, gi, ng, om ** 2)
    ybar = T / S; Vg = 1 / S
    t2 = tau ** 2 if tau >= TAU0 else 0.0
    theta = t2 / (t2 + Vg) * ybar
    return dict(tau=float(tau), omega=float(om), groups=gl, theta=theta, ybar=ybar, Vg=Vg, ok=bool(best.success or True))


def day_series(X, labels):
    """y(g, d) = equal-weighted mean of x(u, d) over the group's units active that day. Returns groups, Y (g x d)."""
    gl, gi = np.unique(labels, return_inverse=True)
    Y = np.full((len(gl), X.shape[1]), np.nan)
    for j in range(len(gl)):
        with np.errstate(all="ignore"):
            Y[j] = np.nanmean(X[gi == j], 0) if (gi == j).any() else np.nan
    return gl, Y


def tbar(n):
    """A1.1 bar: two-sided t point at p = 0.00318 on (n - 1) df, never below 2.95."""
    return max(2.95, float(tdist.ppf(1 - 0.00318 / 2, n - 1))) if n > 1 else float("inf")


def seven(y):
    """Row statistics of one group's day series (NaN = inactive)."""
    y = y[~np.isnan(y)]; n = len(y)
    if n < 2:
        return dict(sessions=n)
    mean = y.mean(); sd = y.std(ddof=1); t = mean / (sd / math.sqrt(n)) if sd > 0 else float("nan")
    sg = 1.0 if mean >= 0 else -1.0
    o = np.argsort(-(y * sg)); tot = y.sum()
    wo1 = np.delete(y, o[:1]).mean(); wo2 = np.delete(y, o[:2]).mean() if n > 2 else float("nan")
    return dict(sessions=n, mean=float(mean), sd=float(sd), day_t=float(t), wo_best=float(wo1), wo_top2=float(wo2),
                best_share=float(y[o[0]] / tot) if tot != 0 else float("nan"), bar=tbar(n),
                nominal=float(tdist.ppf(0.975, n - 1)))


def eligible(X, labels, min_units=3, min_sess=10):
    gl, Y = day_series(X, labels)
    gi = np.unique(labels, return_inverse=True)[1]
    nu = np.array([(~np.isnan(X[gi == j]).all(1)).sum() for j in range(len(gl))])
    ns = (~np.isnan(Y)).sum(1)
    return gl, (nu >= min_units) & (ns >= min_sess), nu, ns


def boot_theta(X, labels, side, draws=2000, seed=SEED, model_shift=0.0):
    """Whole-session bootstrap of the M0 shrunk group means. Returns groups, TH (draws x groups, NaN = invalid)."""
    rng = np.random.default_rng(seed); n = X.shape[1]
    gl = np.unique(labels); TH = np.full((draws, len(gl)), np.nan)
    for b in range(draws):
        Xb = X[:, rng.integers(0, n, n)]
        m, v, D, keep = stage1(Xb)
        if keep.sum() < 5:
            continue
        f = fit(m[keep] - model_shift, v[keep], labels[keep], side[keep], "M0", starts=STARTS[:3])
        ix = np.searchsorted(gl, f["groups"])
        TH[b, ix] = f["theta"] + model_shift
    return gl, TH


def z_mult(power=0.8, z_alpha=1.96):
    from statistics import NormalDist
    return z_alpha + NormalDist().inv_cdf(power)


def sessions_needed(sd, edge, power=0.8, z_alpha=1.96, active_rate=1.0):
    """mcf.analytics.madj.sessions_needed (code branch, verbatim formula)."""
    if not (sd and sd > 0 and edge and edge > 0 and 0 < active_rate <= 1):
        return None
    return int(math.ceil((z_mult(power, z_alpha) * sd / edge) ** 2 / active_rate))
