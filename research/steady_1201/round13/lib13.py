"""ROUND 13 portfolio library: unit FIT statistics, weights (inverse-vol, equal-risk-contribution), greedy
max-diversification selection, long/short risk balance, the portfolio-day statistics and pass bars, the random
portfolio control, per-unit contribution. A "unit" is one MCF setup on the bench (each trade 1R, own book) or one
in-play momentum row (rounds 9/10). The portfolio's day P&L = sum over units of weight x the unit's net R that day.
Educational only - not financial advice."""
import math

import numpy as np
import pandas as pd
from scipy.stats import norm

SPY_FLAT = 0.25          # SPY open-to-close %: up > +0.25, down < -0.25, flat otherwise (round-5 bench convention)
N_PRIOR = 3_133_615      # cumulative configs after round 10 (rounds 11/12 added 0)
MIN_N = 30               # FIT trades a unit needs to be weighted at all


# ---------------------------------------------------------------- FIT unit statistics
def unit_stats(X: pd.DataFrame, C: pd.DataFrame) -> pd.DataFrame:
    """X: days x units net R (zero on no-trade days); C: trade counts. FIT halves = first / second half of sessions."""
    D = len(X)
    h = D // 2
    mu, sd = X.mean(), X.std(ddof=1)
    out = pd.DataFrame({"n": C.sum(), "mu": mu, "sd": sd, "t": mu / sd * math.sqrt(D),
                        "h1": X.iloc[:h].mean(), "h2": X.iloc[h:].mean(), "r": X.sum() / C.sum().replace(0, np.nan)})
    out["src"] = "daily"
    return out


def inplay_stats(fit9: dict, fit10: dict, rows: list) -> pd.DataFrame:
    """Rows of rounds 9/10: FIT n, r, t, trades/day from the committed summaries; daily mean = r x tpd; daily sd from
    the committed daily Sharpe (round 9) or mean x sqrt(days) / t (round 10). FIT halves are not available."""
    rec = {}
    for k in rows:
        if k.startswith("R9"):
            s = fit9["configs"][k]["stats"]; D = fit9["days"]
            mu = s["r"] * s["tpd"]; sd = mu / fit9["configs"][k]["daily_sr"]
            rec[k] = dict(n=s["n"], mu=mu, sd=abs(sd), t=s["t"], r=s["r"])
        else:
            s = fit10[k]; D = 168
            mu = s["r"] * s["tpd"]; sd = abs(mu * math.sqrt(D) / s["t"])
            rec[k] = dict(n=s["n"], mu=mu, sd=sd, t=s["t"], r=s["r"])
    out = pd.DataFrame(rec).T.astype(float)
    out["h1"] = np.nan; out["h2"] = np.nan; out["src"] = "summary"
    return out


def eligible(U: pd.DataFrame, tmin: float | None, halves: bool, mu_pos: bool = True) -> list:
    m = (U.n >= MIN_N) & (U.sd > 0)
    if mu_pos:
        m &= U.mu > 0
    if tmin is not None:
        m &= U.t >= tmin
    if halves:
        m &= (U.src == "summary") | ((U.h1 > 0) & (U.h2 > 0))     # summary rows: halves unknown -> not tested
    return list(U.index[m])


# ---------------------------------------------------------------- covariance / weights / selection
def cov_fit(X: pd.DataFrame, units: list, U: pd.DataFrame, shrink: float = 0.5) -> np.ndarray:
    """FIT daily covariance with the correlation shrunk a fixed 50 % toward identity (Ledoit-Wolf's own estimate is 1.0
    on these sparse, fat-tailed day series, i.e. it zeroes every correlation); each unit keeps its own variance.
    Summary-only units (in-play rows): variance from the summary, zero covariance with everything (assumption)."""
    d = [u for u in units if u in X.columns and U.loc[u, "src"] == "daily"]
    S = np.zeros((len(units), len(units)))
    if d:
        Z = X[d].to_numpy(float)
        sd = Z.std(axis=0, ddof=1)
        R = np.corrcoef(Z.T) if len(d) > 1 else np.ones((1, 1))
        R = (1 - shrink) * np.nan_to_num(R) + shrink * np.eye(len(d))
        ix = [units.index(u) for u in d]
        S[np.ix_(ix, ix)] = R * np.outer(sd, sd)
    for i, u in enumerate(units):
        if U.loc[u, "src"] != "daily":
            S[i, i] = U.loc[u, "sd"] ** 2
    return S


def w_iv(units, U):
    w = 1.0 / U.loc[units, "sd"].to_numpy(float)
    return w / w.mean()


def w_erc(S, iters=2000):
    n = len(S)
    w = 1.0 / np.sqrt(np.diag(S))
    for _ in range(iters):
        rc = w * (S @ w)
        tgt = rc.mean()
        w_new = w * np.sqrt(tgt / np.maximum(rc, 1e-18))
        w_new = w_new / w_new.sum()
        w = w / w.sum()
        if np.max(np.abs(w_new / w - 1)) < 1e-9:
            w = w_new; break
        w = w_new
    return w / w.mean()


def dratio(w, S):
    return float(w @ np.sqrt(np.diag(S)) / math.sqrt(max(w @ S @ w, 1e-18)))


def greedy_mdiv(units, U, S, kmax=30, min_gain=0.01):
    """Start from the unit with the highest FIT t; add the unit that most raises the diversification ratio of the
    inverse-vol-weighted set; stop at kmax or when the best gain < min_gain (relative)."""
    sd = np.sqrt(np.diag(S))
    order = list(np.argsort(-U.loc[units, "t"].to_numpy(float)))
    sel = [order[0]]
    cur = 1.0
    while len(sel) < min(kmax, len(units)):
        best, bi = -1, None
        for j in range(len(units)):
            if j in sel:
                continue
            ix = sel + [j]
            w = 1 / sd[ix]
            dr = dratio(w, S[np.ix_(ix, ix)])
            if dr > best:
                best, bi = dr, j
        if best < cur * (1 + min_gain):
            break
        sel.append(bi); cur = best
    return [units[i] for i in sel]


def ls_balance(units, w, meta, X):
    """Scale the long-only and short-only groups so each has the same FIT daily vol (their mean); mixed-side units
    (in-play rows) keep their weight."""
    w = np.asarray(w, float).copy()
    side = meta.loc[units, "side"].to_numpy()
    vols = {}
    ua = np.array(units)
    for s in ("long", "short"):
        m = side == s
        if not m.any():
            return w
        vols[s] = float((X[list(ua[m])].to_numpy(float) @ w[m]).std(ddof=1))
    tgt = (vols["long"] + vols["short"]) / 2
    for s in ("long", "short"):
        if vols[s] > 0:
            w[side == s] *= tgt / vols[s]
    return w


# ---------------------------------------------------------------- portfolio statistics
def port(M: pd.DataFrame, C: pd.DataFrame, wts: dict):
    u = list(wts)
    w = np.array([wts[k] for k in u])
    P = M[u].to_numpy(float) @ w
    Wn = C[u].to_numpy(float) @ w
    return pd.Series(P, index=M.index), pd.Series(Wn, index=M.index)


def pstats(P: pd.Series, Wn: pd.Series, spy: pd.Series, n_trials: int) -> dict:
    D = len(P)
    tot, tw = float(P.sum()), float(Wn.sum())
    sd = float(P.std(ddof=1))
    di = pd.to_datetime(pd.Series(P.index))
    wk = P.groupby(di.dt.strftime("%G-%V").values).sum()
    mo = P.groupby(di.dt.strftime("%Y-%m").values).sum()
    sp = spy.reindex(P.index).to_numpy(float)
    bd = P.idxmax()
    sr = float(P.mean() / sd) if sd > 0 else float("nan")
    sk, ku = float(P.skew()), float(P.kurt() + 3)
    g = 0.5772156649
    v = 1.0 / D
    emax = math.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n_trials) + g * norm.ppf(1 - 1 / (n_trials * math.e)))
    den = math.sqrt(max(1e-12, 1 - sk * sr + (ku - 1) / 4 * sr * sr))
    dsr = float(norm.cdf((sr - emax) * math.sqrt(D - 1) / den)) if sr == sr else float("nan")
    return dict(days=D, trades_w=tw, tpd_w=tw / D, r=tot / tw if tw else float("nan"), tot=tot,
                t=float(P.mean() / (sd / math.sqrt(D))) if sd > 0 else float("nan"),
                green_d=float((P > 0).mean()), green_w=float((wk > 0).mean()), pos_m=float((mo > 0).mean()),
                up=float(P[sp > SPY_FLAT].sum()), down=float(P[sp < -SPY_FLAT].sum()),
                flat=float(P[np.abs(sp) <= SPY_FLAT].sum()),
                best_share=float(P.max() / tot) if tot > 0 else float("nan"), best_day=str(bd),
                r_wo_best=float((tot - P[bd]) / (tw - Wn[bd])) if tw - Wn[bd] > 0 else float("nan"),
                day_wo_best=float((tot - P[bd]) / (D - 1)),
                sharpe=sr * math.sqrt(252) if sr == sr else float("nan"), sr_d=sr, skew=sk, kurt=ku, dsr=dsr,
                emax_sr=emax, worst_day=float(P.min()), weeks=int(len(wk)), months=int(len(mo)))


def strict(s: dict, p95: float) -> dict:
    return {"t>=2.5": s["r"] > 0 and s["t"] >= 2.5, "green days>=60%": s["green_d"] >= 0.60,
            "green weeks>=70%": s["green_w"] >= 0.70, "pos months>=75%": s["pos_m"] >= 0.75,
            "SPY up>0": s["up"] > 0, "SPY down>0": s["down"] > 0, "SPY flat>0": s["flat"] > 0,
            "best day<20%": s["best_share"] == s["best_share"] and s["best_share"] < 0.20,
            "beats random p95": s["r"] > p95}


def solid(s: dict) -> dict:
    return {"R>0": s["r"] > 0, "t>=2": s["t"] >= 2.0, "green days>=55%": s["green_d"] >= 0.55,
            "green weeks>=60%": s["green_w"] >= 0.60, "Sharpe>=1.5": s["sharpe"] >= 1.5}


def contrib(M: pd.DataFrame, wts: dict, meta: pd.DataFrame) -> dict:
    """Per unit: weighted total R on the split (help > 0 / hurt < 0) and drop-one change in the daily Sharpe."""
    u = list(wts)
    w = np.array([wts[k] for k in u])
    Z = M[u].to_numpy(float) * w
    P = Z.sum(1)
    sr = P.mean() / P.std(ddof=1)
    c = Z.sum(0)
    dsr = []
    for j in range(len(u)):
        Q = P - Z[:, j]
        dsr.append(sr - Q.mean() / Q.std(ddof=1) if Q.std() > 0 else np.nan)
    df = pd.DataFrame({"unit": u, "family": meta.loc[u, "family"].values, "w": w, "contrib_R": c, "sharpe_gain": dsr})
    fam = df.groupby("family").contrib_R.sum()
    return dict(n=len(u), help=int((c > 0).sum()), hurt=int((c < 0).sum()), help_R=float(c[c > 0].sum()),
                hurt_R=float(c[c < 0].sum()), sharpe_help=int((np.array(dsr) > 0).sum()),
                sharpe_hurt=int((np.array(dsr) <= 0).sum()), fam_help=int((fam > 0).sum()), fam_hurt=int((fam < 0).sum()),
                fam_R={k: float(v) for k, v in fam.sort_values().items()},
                top_help=df.nlargest(5, "contrib_R")[["unit", "contrib_R"]].values.tolist(),
                top_hurt=df.nsmallest(5, "contrib_R")[["unit", "contrib_R"]].values.tolist(),
                per_unit=df.round(5).values.tolist())


# ---------------------------------------------------------------- one config -> weights
def fit_units(rec: dict, cap, inplay_U: pd.DataFrame, days=None) -> tuple:
    """FIT matrix (LIVE-L) of the bench setups (capped when cap) + unit stats incl. the in-play summary rows."""
    key = f"cap{cap}_LIVE" if cap else "LIVE"
    X = rec[key]
    X = X[[c for c in X.columns if c not in inplay_U.index]]
    C = rec[f"cap{cap}_cnt" if cap else "cnt"][X.columns]
    if days is not None:
        X, C = X.loc[days], C.loc[days]
    return X, pd.concat([unit_stats(X, C), inplay_U])


def build(cfg: dict, X: pd.DataFrame, U: pd.DataFrame, meta: pd.DataFrame, units=None) -> dict:
    """cfg: method IV / ERC / MDIV, tmin (None = FIT mean > 0 only), halves, ls. units given = random draw (skip
    selection; MDIV draws are inverse-vol weighted like MDIV's own set)."""
    if units is None:
        units = eligible(U, cfg["tmin"], cfg["halves"])
        if cfg["method"] == "MDIV" and len(units) > 1:
            units = greedy_mdiv(units, U, cov_fit(X, units, U), kmax=cfg.get("kmax", 30))
    units = list(units)
    if not units:
        return {}
    if cfg["method"] == "ERC" and len(units) > 1:
        w = w_erc(cov_fit(X, units, U))
    else:
        w = w_iv(units, U)
    if cfg.get("ls"):
        w = ls_balance(units, w, meta, X.reindex(columns=units).fillna(0.0))
        w = w / w.mean()
    return dict(zip(units, map(float, w)))
