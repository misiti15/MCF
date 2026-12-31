"""KQ-07 SKEPTIC 2 - independent re-implementation (statistics and reproduction lens).
Educational only - not financial advice.

Written from PREREG.md sections 2-4 only; nothing is imported from a_core / b_core / c_core. Source of every number:
Live (paper run 1) closed lots, R after LR8 costs, arena setup x active session, DEV sessions only (session_idx 0..39,
2026-10-06..2026-12-01, all before the ARENA rulebook of 2026-12-02). X1 (raw per-session mean R) only.
Five configurations are re-coded: A-CUS-S-k025, A-PH-d025, B-BOC-l60-L10, B-ROLL10, B-ROLLZ10.
Report-only: an alarm is a mark on a chart, never a verdict on a setup.
"""
import sys
from pathlib import Path
import numpy as np
from scipy import stats as sps
from scipy.special import gammaln, logsumexp

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
RES = RUN / "results"
sys.path.insert(0, str(HERE))
from kq07_load import load_setup_day  # noqa: E402

CFG = ["B-ROLL10", "B-ROLLZ10", "A-CUS-S-k025", "A-PH-d025", "B-BOC-l60-L10"]
FROZEN = {"B-ROLL10": 1.93193, "B-ROLLZ10": 3.011043, "A-CUS-S-k025": 5.907451, "A-PH-d025": 5.64263,
          "B-BOC-l60-L10": 0.469002}          # FROZEN.md section 3, X1, 10%
T = 60
NDEV = 40
MY_SEED = 91310000                            # my worlds: default_rng(MY_SEED + w); theirs: 70700000 + w


# ------------------------------------------------------------------------------------------------------------ data
def load_dev():
    """DEV arena panel -> (names, val[S,40], lots[S,40], act[S,40]). Cut asserted."""
    P = load_setup_day()
    D = P[P.session_idx <= 39]
    assert D.date.max() <= "2026-12-01" and (D.arena_era == 0).all()
    g = D.groupby("series").agg(a=("date", "size"), l=("n_lots", "sum"))
    names = sorted(g[(g.a >= 15) & (g.l >= 30)].index)
    S = len(names)
    val = np.full((S, NDEV), np.nan); lots = np.zeros((S, NDEV)); act = np.zeros((S, NDEV), bool)
    for i, s in enumerate(names):
        r = D[D.series == s]
        k = r.session_idx.to_numpy()
        val[i, k] = r.mean_r.to_numpy(); lots[i, k] = r.n_lots.to_numpy(); act[i, k] = True
    return names, val, lots, act


def day_draws(seed0, w0, w1, block=1, skip=()):
    """[W,600] session indices. block=1: iid days (PREREG). block=b: moving blocks of b CONSECUTIVE real sessions
    (start uniform on 0..39, wraps past idx 39) - keeps real day-to-day dependence. Shared by all series of a world."""
    out = []
    for w in range(w0, w1):
        rng = np.random.default_rng(seed0 + w)
        if block == 1:
            d = rng.integers(0, NDEV, size=600)
        else:
            st = rng.integers(0, NDEV, size=600 // block + 1)
            d = ((st[:, None] + np.arange(block)[None, :]) % NDEV).ravel()[:600]
        out.append(d)
    return np.array(out)


def streams(D, i, val, lots, act, centre=True, e0=0.10):
    """Series i in every world: its row on each drawn day it was active, in draw order, first 60."""
    W = D.shape[0]
    X = np.empty((W, T)); N = np.empty((W, T))
    a = act[i]
    for w in range(W):
        d = D[w]
        k = d[a[d]][:T]
        if len(k) < T:
            raise RuntimeError("fewer than 60 active draws")
        X[w] = val[i, k]; N[w] = lots[i, k]
    if centre:
        X = X - val[i, a].mean() + e0
    return X, N


# ------------------------------------------------------------------------------------------------------- detectors
def clipw(X):
    W = X.copy()
    for t in range(9, X.shape[1] + 1):                 # 1-based t, history x_1..x_{t-1}
        h = X[:, : t - 1]
        med = np.median(h, axis=1)
        mad = np.median(np.abs(h - med[:, None]), axis=1)
        b = 4 * np.maximum(1.4826 * mad, 0.10)
        W[:, t - 1] = np.minimum(np.maximum(X[:, t - 1], med - b), med + b)
    return W


def zfrozen(W):
    mu = W[:, :15].mean(1); s = np.maximum(W[:, :15].std(1, ddof=1), 0.10)
    return (W - mu[:, None]) / s[:, None]


def cus_s(W, k=0.25):
    n, TT = W.shape
    out = np.full((n, TT), -np.inf); c = np.zeros(n)
    for t in range(16, TT + 1):
        h = W[:, : t - 1]
        m = h.mean(1); s = np.maximum(h.std(1, ddof=1), 0.10)
        a = np.sqrt((t - 1) / t) * (W[:, t - 1] - m) / s
        u = sps.norm.ppf(np.clip(sps.t.cdf(a, t - 2), 1e-15, 1 - 1e-15))
        c = np.maximum(0.0, c - u - k)
        out[:, t - 1] = c
    return out


def ph(W, d=0.25):
    n, TT = W.shape
    out = np.full((n, TT), -np.inf); m = np.zeros(n); mx = np.zeros(n)
    for t in range(16, TT + 1):
        h = W[:, :t]
        xb = h.mean(1); s = np.maximum(h.std(1, ddof=1), 0.10)
        m = m + (W[:, t - 1] - xb) + d * s
        mx = np.maximum(mx, m)
        out[:, t - 1] = (mx - m) / s
    return out


def roll(W, K=10):
    n, TT = W.shape
    out = np.full((n, TT), -np.inf)
    for t in range(max(16, K), TT + 1):
        s = np.maximum(W[:, :t].std(1, ddof=1), 0.10)
        out[:, t - 1] = -np.sqrt(K) * W[:, t - K : t].mean(1) / s
    return out


def rollz(Z, K=10):
    n, TT = Z.shape
    out = np.full((n, TT), -np.inf)
    for t in range(max(16, K), TT + 1):
        out[:, t - 1] = -np.sqrt(K) * Z[:, t - K : t].mean(1)
    return out


def bocpd(Z, lam=60.0, L=10):
    """Adams-MacKay in log space; NIG prior (0, 1, 1, 1); statistic P(r_t < L) if DOWN else 0."""
    n, TT = Z.shape
    lh, l1h = np.log(1 / lam), np.log(1 - 1 / lam)
    r = np.arange(TT + 1)
    kap = 1.0 + r; alp = 1.0 + r / 2.0
    lp = np.full((n, TT + 1), -np.inf); lp[:, 0] = 0.0
    mu = np.zeros((n, TT + 1)); bet = np.ones((n, TT + 1))
    cs = np.concatenate([np.zeros((n, 1)), np.cumsum(Z, 1)], 1)
    out = np.full((n, TT), -np.inf)
    rows = np.arange(n)
    for t in range(1, TT + 1):
        x = Z[:, t - 1][:, None]
        k, a = kap[:t], alp[:t]
        df = 2 * a
        sc2 = bet[:, :t] * (k + 1) / (a * k)
        e = x - mu[:, :t]
        lpred = gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * np.log(df * np.pi * sc2) - (df + 1) / 2 * np.log1p(e * e / (df * sc2))
        j = lp[:, :t] + lpred
        new0 = logsumexp(j, axis=1) + lh
        grow = j + l1h
        nb = bet[:, :t] + k * e * e / (2 * (k + 1)); nm = (k * mu[:, :t] + x) / (k + 1)
        lp[:, 1 : t + 1] = grow; lp[:, 0] = new0
        lp[:, : t + 1] -= logsumexp(lp[:, : t + 1], axis=1)[:, None]
        bet[:, 1 : t + 1] = nb; bet[:, 0] = 1.0
        mu[:, 1 : t + 1] = nm; mu[:, 0] = 0.0
        if t >= 16:
            pr = np.exp(lp[:, :L]).sum(1)
            rs = 1 + np.argmax(lp[:, 1:L], axis=1)
            last = (cs[rows, t] - cs[rows, t - rs]) / rs
            before = cs[rows, t - rs] / (t - rs)
            out[:, t - 1] = np.where(last < before, pr, 0.0)
    return out


def all_stats(X, N, cfgs=CFG):
    """config -> statistic [W,60], -inf where not monitored (t < 16 or cumulative lots < 30)."""
    W = clipw(X); Z = zfrozen(W)
    mon = (np.arange(1, X.shape[1] + 1)[None, :] >= 16) & (np.cumsum(N, 1) >= 30)
    f = {"B-ROLL10": lambda: roll(W, 10), "B-ROLLZ10": lambda: rollz(Z, 10), "A-CUS-S-k025": lambda: cus_s(W, 0.25),
         "A-PH-d025": lambda: ph(W, 0.25), "B-BOC-l60-L10": lambda: bocpd(Z, 60.0, 10)}
    return {c: np.where(mon, f[c](), -np.inf) for c in cfgs}


# ------------------------------------------------------------------------------------------------------ estimators
def q_higher(M, q):
    return float(np.quantile(M, q, method="higher"))


def far(S, thr, lo=16, hi=45):
    """share of rows with an alarm in sessions lo..hi (1-based, inclusive)."""
    return (S[:, lo - 1 : hi].max(1) >= thr)


def rmd20(S, thr, tau=26):
    """(per-row min(delay, 20) with NaN where an alarm came before tau, valid mask)."""
    pre = S[:, 15 : tau - 1].max(1) >= thr
    hit = S[:, tau - 1 : tau + 19] >= thr
    first = np.where(hit.any(1), hit.argmax(1) + 1, 20)
    return np.where(pre, np.nan, np.minimum(first, 20).astype(float)), ~pre


def boot_ci(d, seed=91399, B=2000):
    rng = np.random.default_rng(seed)
    d = np.asarray(d, float)
    m = d[rng.integers(0, len(d), size=(B, len(d)))].mean(1)
    return float(d.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def self_test():
    rng = np.random.default_rng(5)
    X = 0.1 + 0.6 * rng.standard_normal((300, 60)); N = np.full((300, 60), 5.0)
    Y = X.copy(); Y[:, 30:] -= 1.0
    S0, S1 = all_stats(X, N), all_stats(Y, N)
    for c in CFG:
        assert np.array_equal(S0[c][:, :30], S1[c][:, :30]), c          # no look-ahead
        thr = q_higher(S0[c][:, 15:45].max(1), 0.9)
        assert (S1[c][:, 30:45].max(1) >= thr).mean() > 0.7, c
        assert np.all(np.isneginf(S0[c][:, :15]))
    # BOCPD against a slow scalar recursion
    z = zfrozen(clipw(X[:1]))[0, :25]
    p = [1.0]; par = [(0.0, 1.0, 1.0, 1.0)]
    for x in z:
        pred = [float(sps.t.pdf(x, 2 * a, loc=m, scale=np.sqrt(b * (k + 1) / (a * k)))) for (m, k, a, b) in par]
        jn = [pi * q for pi, q in zip(p, pred)]
        newp = [sum(jn) / 60] + [v * (1 - 1 / 60) for v in jn]
        p = [v / sum(newp) for v in newp]
        par = [(0.0, 1.0, 1.0, 1.0)] + [((k * m + x) / (k + 1), k + 1, a + 0.5, b + k * (x - m) ** 2 / (2 * (k + 1))) for (m, k, a, b) in par]
    v = bocpd(zfrozen(clipw(X[:1]))[:, :25], 60.0, 10)[0, 24]
    assert v == 0.0 or abs(v - sum(p[:10])) < 1e-9, (v, sum(p[:10]))
    print("s2_core self-test OK")


if __name__ == "__main__":
    self_test()
