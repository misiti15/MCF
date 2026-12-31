"""KQ-07 skeptic 1 - independent engine, written from PREREG.md sections 2-5 only (no import of a_/b_/c_ code).
Educational only - not financial advice.

Source of every number: Live (paper run 1) closed lots, R after LR8 costs, via code/kq07_load.py (hash-checked panel).
Report-only: an alarm is a mark on a chart, never a verdict on a setup (rule 26 floor: 16th active session, 30 lots).
"""
import math, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats as sst
from scipy.special import gammaln

HERE = Path(__file__).resolve().parent
RES = HERE.parent / "results"
sys.path.insert(0, str(HERE))
from kq07_load import load_setup_day, load_sessions  # noqa: E402

NEG = -np.inf
ALL20 = ["B-ROLL5", "B-ROLL10", "B-ROLL20", "B-ROLLZ5", "B-ROLLZ10", "B-ROLLZ20", "B-CUM", "B-FOOT",
         "A-CUS-S-k025", "A-CUS-S-k050", "A-CUS-F-k025", "A-CUS-F-k050", "A-PH-d025", "A-PH-d050",
         "B-BOC-l20-L5", "B-BOC-l20-L10", "B-BOC-l60-L5", "B-BOC-l60-L10", "B-SR-d05", "B-SR-d10"]


# ------------------------------------------------------------------------------------------------ data
def x2_own(P):
    """X2 by PREREG 2: mean_r minus the equal-weight mean of the OTHER arena series of that date, same side, different
    copy_of; side both or < 5 such -> all others with a different copy_of; < 3 -> subtract 0. Same-date rows only."""
    out = np.empty(len(P))
    P = P.reset_index(drop=True)
    for _, g in P.groupby("date"):
        ix = g.index.to_numpy(); r = g.mean_r.to_numpy(); sd = g.side.to_numpy(); cp = g.copy_of.to_numpy()
        for j in range(len(ix)):
            oth = cp != cp[j]
            same = oth & (sd == sd[j])
            use = oth if (sd[j] == "both" or same.sum() < 5) else same
            out[ix[j]] = r[j] - (r[use].mean() if use.sum() >= 3 else 0.0)
    return out


def panel(max_idx=59):
    P = load_setup_day()
    P = P[P.session_idx <= max_idx].reset_index(drop=True)
    P["x2"] = x2_own(P)
    return P


# ------------------------------------------------------------------------------------------------ detectors
def clip(X):
    W = X.copy()
    for j in range(8, X.shape[1]):                      # session t = j + 1 >= 9 uses x_1..x_{t-1} = columns 0..j-1
        med = np.median(X[:, :j], axis=1)
        mad = np.median(np.abs(X[:, :j] - med[:, None]), axis=1)
        h = 4 * np.maximum(1.4826 * mad, 0.10)
        W[:, j] = np.minimum(np.maximum(X[:, j], med - h), med + h)
    return W


def stats20(X, N, configs=ALL20, S=None):
    """X (n, T) per-session mean R, N (n, T) lots, S optional sum R (default X * N). Returns {config: (n, T)} with
    -inf where no alarm is possible. Each column t uses columns <= t only."""
    X = np.asarray(X, float); N = np.asarray(N, float)
    n, T = X.shape
    S = X * N if S is None else S
    t1 = np.arange(1, T + 1)
    mon = (t1[None, :] >= 16) & (np.cumsum(N, 1) >= 30)
    out = {}
    if T < 16:
        return {c: np.full((n, T), NEG) for c in configs}
    W = clip(X)
    mu0 = W[:, :15].mean(1); s0 = np.maximum(W[:, :15].std(1, ddof=1), 0.10)
    Z = (W - mu0[:, None]) / s0[:, None]
    c1 = np.cumsum(W, 1); c2 = np.cumsum(W * W, 1)
    mean_t = c1 / t1
    with np.errstate(invalid="ignore", divide="ignore"):
        sd_t = np.sqrt(np.maximum(c2 - t1 * mean_t ** 2, 0) / np.maximum(t1 - 1, 1))
    sd_f = np.maximum(sd_t, 0.10)
    U = np.zeros((n, T))
    for j in range(15, T):                              # self-starting score, history = columns 0..j-1
        t = j + 1
        a = math.sqrt((t - 1) / t) * (W[:, j] - mean_t[:, j - 1]) / sd_f[:, j - 1]
        U[:, j] = sst.norm.ppf(np.clip(sst.t.cdf(a, df=t - 2), 1e-15, 1 - 1e-15))
    cz = np.concatenate([np.zeros((n, 1)), np.cumsum(Z, 1)], 1)
    cw = np.concatenate([np.zeros((n, 1)), c1], 1)
    for c in configs:
        st = np.full((n, T), NEG)
        if c.startswith("B-ROLLZ") or c.startswith("B-ROLL"):
            zed = c.startswith("B-ROLLZ"); K = int(c[7:] if zed else c[6:])
            for j in range(max(15, K - 1), T):
                if zed:
                    st[:, j] = -math.sqrt(K) * (cz[:, j + 1] - cz[:, j + 1 - K]) / K
                else:
                    st[:, j] = -math.sqrt(K) * ((cw[:, j + 1] - cw[:, j + 1 - K]) / K) / sd_f[:, j]
        elif c == "B-CUM":
            S2 = S.copy(); S2[:, :15] = 0
            st = -np.cumsum(S2, 1)
        elif c == "B-FOOT":
            cx = np.cumsum(X, 1); cx2 = np.cumsum(X * X, 1); m = cx / t1
            with np.errstate(invalid="ignore", divide="ignore"):
                sd = np.sqrt(np.maximum(cx2 - t1 * m * m, 0) / np.maximum(t1 - 1, 1))
                dt = np.where(sd > 0, m / (sd / np.sqrt(t1)), 0.0)
            cS = np.cumsum(S, 1); cN = np.cumsum(N, 1)
            best = np.maximum.accumulate(S, axis=1)
            bn = np.empty_like(N); cur = N[:, 0].copy(); b = S[:, 0].copy()
            for j in range(T):
                up = S[:, j] > b
                b = np.where(up, S[:, j], b); cur = np.where(up, N[:, j], cur); bn[:, j] = cur
            with np.errstate(invalid="ignore", divide="ignore"):
                wo = np.where(cN - bn > 0, (cS - best) / (cN - bn), np.nan)
                ok = (cS / cN <= 0) & (wo <= 0)
            st = np.where(ok, -dt, NEG)
        elif c.startswith("A-CUS"):
            k = 0.25 if c.endswith("k025") else 0.50
            inc = U if "-S-" in c else Z
            acc = np.zeros(n)
            for j in range(15, T):
                acc = np.maximum(0, acc - inc[:, j] - k); st[:, j] = acc
        elif c.startswith("A-PH"):
            d = 0.25 if c.endswith("d025") else 0.50
            m = np.zeros(n); mx = np.zeros(n)
            for j in range(15, T):
                m = m + (W[:, j] - mean_t[:, j]) + d * sd_f[:, j]
                mx = np.maximum(mx, m); st[:, j] = (mx - m) / sd_f[:, j]
        elif c.startswith("B-SR"):
            d = 0.5 if c.endswith("d05") else 1.0
            R = np.zeros(n)
            for j in range(15, T):
                R = (1 + R) * np.exp(-d * Z[:, j] - d * d / 2)
                with np.errstate(divide="ignore"):
                    st[:, j] = np.log(R)
        elif c.startswith("B-BOC"):
            lam = 20.0 if "-l20-" in c else 60.0
            L = 5 if c.endswith("-L5") else 10
            st = bocpd(Z, lam, L)
        st = np.where(mon, st, NEG)
        out[c] = st
    return out


def bocpd(Z, lam, L):
    """Adams-MacKay, log space, hazard 1/lam, NIG prior (0, 1, 1, 1), Student-t predictive; run length r = number of
    latest sessions in the current run. Statistic = P(r_t < L | z_1..t) if DOWN else 0."""
    n, T = Z.shape
    H = 1 / lam
    lp = np.zeros((n, 1))
    mu = np.zeros((n, 1)); ka = np.ones((n, 1)); al = np.ones((n, 1)); be = np.ones((n, 1))
    out = np.full((n, T), NEG)
    cz = np.concatenate([np.zeros((n, 1)), np.cumsum(Z, 1)], 1)
    ar = np.arange(n)
    for j in range(T):
        z = Z[:, j:j + 1]
        df = 2 * al; s2 = be * (ka + 1) / (al * ka)
        ll = gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * np.log(df * np.pi * s2) - (df + 1) / 2 * np.log1p((z - mu) ** 2 / (df * s2))
        j0 = np.logaddexp.reduce(lp + ll, axis=1, keepdims=True) + math.log(H)
        lp = np.concatenate([j0, lp + ll + math.log(1 - H)], 1)
        lp = lp - np.logaddexp.reduce(lp, axis=1, keepdims=True)
        mu_n = (ka * mu + z) / (ka + 1); be_n = be + ka * (z - mu) ** 2 / (2 * (ka + 1))
        mu = np.concatenate([np.zeros((n, 1)), mu_n], 1); be = np.concatenate([np.ones((n, 1)), be_n], 1)
        ka = np.concatenate([np.ones((n, 1)), ka + 1], 1); al = np.concatenate([np.ones((n, 1)), al + 0.5], 1)
        t = j + 1
        if t >= 16:
            pr = np.exp(lp[:, :L]).sum(1)
            rs = 1 + np.argmax(lp[:, 1:L], axis=1)
            last = (cz[ar, t] - cz[ar, t - rs]) / rs
            before = cz[ar, t - rs] / (t - rs)
            out[:, j] = np.where(last < before, pr, 0.0)
    return out


def onsets(st, thr):
    hit = st >= thr
    prev = np.concatenate([np.zeros((st.shape[0], 1), bool), hit[:, :-1]], 1)
    return hit & ~prev


def thresholds():
    """Frozen thresholds {(series_type, config, alpha): value} read from the three committed csv files."""
    out = {}
    for a in "ABC":
        d = pd.read_csv(RES / f"thresholds_{a}.csv")
        for r in d.itertuples():
            out[(r.series_type, r.config, round(float(r.alpha), 2))] = float(r.threshold)
    return out


# ------------------------------------------------------------------------------------------------ worlds (Block S)
def dev_tables(P, col="mean_r", lo=0, hi=39):
    D = P[(P.session_idx >= lo) & (P.session_idx <= hi)]
    full = P[P.session_idx <= 39]
    g = full.groupby("series").agg(a=("date", "size"), l=("n_lots", "sum"))
    names = sorted(g[(g.a >= 15) & (g.l >= 30)].index)
    tabs = {}
    for s in names:
        q = D[D.series == s]
        v = np.zeros(40); n = np.zeros(40); a = np.zeros(40, bool)
        v[q.session_idx] = q[col]; n[q.session_idx] = q.n_lots; a[q.session_idx] = True
        tabs[s] = (v, n, a)
    return names, tabs


def draws(w0, w1, seed=70700000, lo=0, hi=40):
    return np.stack([np.random.default_rng(seed + w).integers(lo, hi, size=600) for w in range(w0, w1)])


def stream(D, tab, e0=0.10, centre=True):
    v, n, a = tab
    m = a[D]
    pos = np.argsort(~m, axis=1, kind="stable")[:, :60]
    assert m.sum(1).min() >= 60
    sess = np.take_along_axis(D, pos, 1)
    x = v[sess]
    if centre:
        x = x - v[a].mean() + e0
    return x, n[sess]
