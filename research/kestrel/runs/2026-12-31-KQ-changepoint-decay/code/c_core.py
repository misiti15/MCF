"""KQ-07 analyst C core: DEV-cut loader, X2 series, world builder, the 8 baseline detectors (PREREG section 4) and
C's own re-implementation of the two outside primaries (only for the as-is re-threshold comparison).
Educational only - not financial advice.

Source of every number: Live (paper run 1) closed lots, LR8 after costs, identical signals once (code/kq07_load.py).
Self-test: python code/c_core.py   (toy step, hand calculations).

HOLDOUT guard: load_panel() cuts at session_idx <= 39 (DEV, 2026-10-06..2026-12-01) and asserts it. Rows of idx >= 40
are dropped before anything is computed. Only the integration stage may set KQ07_ALLOW_HOLDOUT=1.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats as sps
from scipy.special import gammaln

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
RES = RUN / "results"
sys.path.insert(0, str(HERE))
from kq07_load import load_setup_day, load_sessions  # noqa: E402

DEV_END = 39
ALLOW_HOLDOUT = os.environ.get("KQ07_ALLOW_HOLDOUT") == "1"
T_STREAM = 60
WARM = 15                 # sessions 1..15 warm-up, alarms from session 16
MIN_LOTS = 30
FAR_LO, FAR_HI = 16, 45   # false-alarm window (sessions, 1-based, inclusive)
BASE = ["B-ROLL5", "B-ROLL10", "B-ROLL20", "B-ROLLZ5", "B-ROLLZ10", "B-ROLLZ20", "B-CUM", "B-FOOT"]
OUTSIDE = ["A-CUS-S-k025", "B-BOC-l60-L10"]          # C's re-implementation, as-is comparison only
ASIS = {"B-ROLL10": 0.0, "B-CUM": 10.0, "B-FOOT": 1.5}  # live rule points in statistic units
DOMINANT = (36, 7, 34)    # 11-25, 10-15, 11-23
NEG = -np.inf


# ----------------------------------------------------------------------------------------------- data
def add_x2(P: pd.DataFrame, ref: pd.DataFrame = None) -> pd.DataFrame:
    """X2 = mean_r minus the equal-weight mean of mean_r over the OTHER arena series active that date with the same
    side and a different copy_of; side 'both' or < 5 such series -> all other arena series with a different copy_of;
    < 3 -> subtract 0 and flag net_thin. `ref` = the arena rows used as the reference set (default: P itself)."""
    ref = P if ref is None else ref
    P = P.copy()
    x2 = np.empty(len(P)); thin = np.zeros(len(P), int); nref = np.zeros(len(P), int)
    rg = {d: g for d, g in ref.groupby("date")}
    pos = {d: np.asarray(ix) for d, ix in P.groupby("date").indices.items()}
    sv, cv, mv, kv = P.side.values, P.copy_of.values, P.mean_r.values, P.series.values
    for d, ix in pos.items():
        g = rg.get(d)
        for i in ix:
            if g is None:
                x2[i] = mv[i]; thin[i] = 1; continue
            other = (g.copy_of.values != cv[i]) & (g.series.values != kv[i])
            same = other & (g.side.values == sv[i])
            use = same if (sv[i] != "both" and same.sum() >= 5) else other
            if use.sum() < 3:
                x2[i] = mv[i]; thin[i] = 1
            else:
                x2[i] = mv[i] - g.mean_r.values[use].mean(); nref[i] = int(use.sum())
    P["x2"] = x2; P["net_thin"] = thin; P["n_ref"] = nref
    return P


def load_panel(pool="arena", join_pools=False, max_idx=DEV_END, idle=False) -> pd.DataFrame:
    """Active setup x session rows cut at max_idx, with X2 (arena reference) and X3 (= mean_r_madj)."""
    if max_idx > DEV_END and not ALLOW_HOLDOUT:
        raise RuntimeError("HOLDOUT rows requested without KQ07_ALLOW_HOLDOUT=1 (analyst C never reads idx >= 40)")
    P = load_setup_day(pool=pool, join_pools=join_pools, idle=idle)
    P = P[P.session_idx <= max_idx].reset_index(drop=True)
    assert P.session_idx.max() <= max_idx
    if not ALLOW_HOLDOUT:
        assert P.session_idx.max() <= DEV_END and P.date.max() <= "2026-12-01", "DEV cut failed"
    if idle:
        return P
    if pool == "arena":
        P = add_x2(P)
    else:
        A = load_setup_day()
        A = A[A.session_idx <= max_idx]
        P = add_x2(P, ref=A)
    P["x3"] = P.mean_r_madj
    return P


def dev_series(P: pd.DataFrame) -> list:
    D = P[P.session_idx <= DEV_END]
    g = D.groupby("series").agg(a=("date", "size"), l=("n_lots", "sum"))
    return sorted(g[(g.a >= 15) & (g.l >= 30)].index)


def pools(P: pd.DataFrame, series: list, lo=0, hi=DEV_END, ndays=40):
    """Per series: act (ndays,), x1, x2, lots arrays indexed by session_idx - lo."""
    out = {}
    for s in series:
        g = P[(P.series == s) & (P.session_idx >= lo) & (P.session_idx <= hi)]
        act = np.zeros(ndays, bool); x1 = np.zeros(ndays); x2 = np.zeros(ndays); n = np.zeros(ndays)
        k = g.session_idx.values - lo
        act[k] = True; x1[k] = g.mean_r.values; x2[k] = g.x2.values; n[k] = g.n_lots.values
        out[s] = dict(act=act, X1=x1, X2=x2, n=n)
    return out


# ----------------------------------------------------------------------------------------------- worlds
def draws(w0, w1, seed0=70700000, lo=0, hi=40, size=600):
    return np.stack([np.random.default_rng(seed0 + w).integers(lo, hi, size=size) for w in range(w0, w1)])


def stream(D, pool, stype, e0=0.10, skip=(), centre=None, off=0, T=T_STREAM):
    """Series stream in each world: its row on every drawn day on which it was active, in draw order, first T.
    Returns x' (centred on the series' mean + e0) and lots, shape (worlds, T)."""
    act = pool["act"]
    m = act[D - off]
    if len(skip):
        m &= ~np.isin(D, list(skip))
    assert m.sum(1).min() >= T, "a world has fewer than T active draws"
    order = np.argsort(~m, axis=1, kind="stable")[:, :T]
    idx = np.take_along_axis(D, order, axis=1) - off
    x = pool[stype][idx]; n = pool["n"][idx]
    mu = pool[stype][act].mean() if centre is None else centre
    return x - mu + e0, n


def plant(x, kind, size, tau):
    """Add the planted change from active session tau (1-based) on. kind: none / step / ramp."""
    if kind == "none" or size == 0:
        return x
    T = x.shape[1]; t = np.arange(1, T + 1)
    if kind == "step":
        add = np.where(t >= tau, size, 0.0)
    elif kind == "ramp":   # 0 at tau-1 falling linearly to size at tau+9, then flat
        add = np.where(t >= tau, size * np.minimum(1.0, (t - (tau - 1)) / 10.0), 0.0)
    else:
        raise ValueError(kind)
    return x + add[None, :]


# ----------------------------------------------------------------------------------------------- detectors
def clip_w(X):
    """w_t = x_t clipped to median +- 4 x max(1.4826 MAD, 0.10) of x_1..x_{t-1}; no clip for t <= 8."""
    W = X.copy()
    for t in range(8, X.shape[1]):
        prev = X[:, :t]
        med = np.median(prev, axis=1)
        mad = np.median(np.abs(prev - med[:, None]), axis=1)
        h = 4.0 * np.maximum(1.4826 * mad, 0.10)
        W[:, t] = np.clip(X[:, t], med - h, med + h)
    return W


def _run_sd(W):
    """sd (ddof 1) of w_1..w_t for every t (NaN at t = 1)."""
    t = np.arange(1, W.shape[1] + 1)
    c1 = np.cumsum(W, 1); c2 = np.cumsum(W * W, 1)
    with np.errstate(invalid="ignore", divide="ignore"):
        v = (c2 - c1 * c1 / t) / (t - 1)
    return np.sqrt(np.maximum(v, 0.0)), c1 / t


def _roll_mean(A, K):
    c = np.cumsum(A, 1)
    out = np.full(A.shape, np.nan)
    out[:, K - 1:] = (c[:, K - 1:] - np.concatenate([np.zeros((A.shape[0], 1)), c[:, :-K]], 1)) / K
    return out


def zscore(W):
    mu0 = W[:, :WARM].mean(1); s0 = np.maximum(W[:, :WARM].std(1, ddof=1), 0.10)
    return (W - mu0[:, None]) / s0[:, None]


def baseline_stats(X, N, configs=BASE):
    """All baseline statistics, shape (worlds, T) each; -inf where no alarm is possible (t < 16, t < K, cumulative
    lots < 30). Larger = more alarm. X = per-session mean R (x'), N = lots. Uses data up to t only."""
    Wn, T = X.shape
    out = {}
    if T <= WARM:
        return {c: np.full((Wn, T), NEG) for c in configs}
    t = np.arange(1, T + 1)
    cumN = np.cumsum(N, 1)
    ok = (t[None, :] > WARM) & (cumN >= MIN_LOTS)
    W = clip_w(X)
    sd_run, _ = _run_sd(W)
    sd_run = np.maximum(sd_run, 0.10)
    Z = zscore(W)
    for c in configs:
        if c.startswith("B-ROLLZ"):
            K = int(c[7:]); s = -np.sqrt(K) * _roll_mean(Z, K); okc = ok & (t[None, :] >= K)
        elif c.startswith("B-ROLL"):
            K = int(c[6:]); s = -np.sqrt(K) * _roll_mean(W, K) / sd_run; okc = ok & (t[None, :] >= K)
        elif c == "B-CUM":
            S = X * N; S[:, :WARM] = 0.0
            s = -np.cumsum(S, 1); okc = ok
        elif c == "B-FOOT":
            S = X * N
            sdx, mx = _run_sd(X)
            with np.errstate(invalid="ignore", divide="ignore"):
                dt = np.where(sdx > 0, mx / (sdx / np.sqrt(t)), 0.0)
            cumS = np.cumsum(S, 1)
            best = np.empty_like(S); bestn = np.empty_like(N)   # best day so far by total R (first one on ties)
            b = S[:, 0].copy(); bn = N[:, 0].copy()
            for j in range(T):
                up = S[:, j] > b
                b = np.where(up, S[:, j], b); bn = np.where(up, N[:, j], bn)
                best[:, j] = b; bestn[:, j] = bn
            with np.errstate(invalid="ignore", divide="ignore"):
                avg = cumS / cumN
                wo = np.where(cumN - bestn > 0, (cumS - best) / (cumN - bestn), np.nan)
            cond = (avg <= 0) & (wo <= 0)
            s = np.where(cond, -dt, NEG); okc = ok
        else:
            raise ValueError(c)
        out[c] = np.where(okc, s, NEG)
    return out


def cusum_selfstart(X, k=0.25):
    """A-CUS-S (C's re-implementation): u_t = Phi^-1(F_t,df=t-2(sqrt((t-1)/t)(w_t - m)/s)), m, s of w_1..w_{t-1}
    (sd floor 0.10); C_t = max(0, C_{t-1} - u_t - k), C_15 = 0, runs from t = 16."""
    Wn, T = X.shape
    W = clip_w(X)
    sd, mean = _run_sd(W)
    C = np.zeros(Wn); out = np.full((Wn, T), NEG)
    for j in range(WARM, T):          # session t = j + 1 >= 16
        tt = j + 1
        m = mean[:, j - 1]; s = np.maximum(sd[:, j - 1], 0.10)
        q = np.sqrt((tt - 1) / tt) * (W[:, j] - m) / s
        p = np.clip(sps.t.cdf(q, df=tt - 2), 1e-12, 1 - 1e-12)
        u = sps.norm.ppf(p)
        C = np.maximum(0.0, C - u - k)
        out[:, j] = C
    return out


def bocpd(X, lam=60.0, L=10):
    """B-BOC (C's re-implementation; conventions are C's reading of PREREG): Adams-MacKay on z_1..z_t from t = 1,
    hazard 1/lam, NIG prior (mu 0, kappa 1, alpha 1, beta 1), Student-t predictive. r = number of latest sessions in
    the current run (0..t). Statistic = P(r_t < L | z_1..t) if DOWN else 0; r* = most probable r in 1..L-1; DOWN =
    mean(z of the last r* sessions) < mean(z before them)."""
    Wn, T = X.shape
    Z = zscore(clip_w(X))
    H = 1.0 / lam
    logR = np.zeros((Wn, 1))
    mu = np.zeros((Wn, 1)); ka = np.ones((Wn, 1)); al = np.ones((Wn, 1)); be = np.ones((Wn, 1))
    out = np.full((Wn, T), NEG)
    cz = np.concatenate([np.zeros((Wn, 1)), np.cumsum(Z, 1)], 1)
    for j in range(T):
        z = Z[:, j:j + 1]
        df = 2 * al; sc2 = be * (ka + 1) / (al * ka)
        lp = (gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * np.log(df * np.pi * sc2)
              - (df + 1) / 2 * np.log1p((z - mu) ** 2 / (df * sc2)))
        grow = logR + lp + np.log(1 - H)
        cp = np.logaddexp.reduce(logR + lp + np.log(H), axis=1, keepdims=True)
        logR = np.concatenate([cp, grow], 1)
        logR -= np.logaddexp.reduce(logR, axis=1, keepdims=True)
        mu_n = (ka * mu + z) / (ka + 1); be_n = be + ka * (z - mu) ** 2 / (2 * (ka + 1))
        mu = np.concatenate([np.zeros((Wn, 1)), mu_n], 1); ka = np.concatenate([np.ones((Wn, 1)), ka + 1], 1)
        al = np.concatenate([np.ones((Wn, 1)), al + 0.5], 1); be = np.concatenate([np.ones((Wn, 1)), be_n], 1)
        tt = j + 1
        if tt > WARM:
            pr = np.exp(logR[:, :L]).sum(1)
            rs = 1 + np.argmax(logR[:, 1:L], axis=1)                    # most probable r in 1..L-1
            last = (cz[:, tt] - cz[np.arange(Wn), tt - rs]) / rs
            nb = tt - rs
            before = cz[np.arange(Wn), tt - rs] / np.maximum(nb, 1)
            down = (nb > 0) & (last < before)
            out[:, j] = np.where(down, pr, 0.0)
    return out


def all_stats(X, N, configs):
    out = baseline_stats(X, N, [c for c in configs if c in BASE]) if any(c in BASE for c in configs) else {}
    cumN = np.cumsum(N, 1)
    if "A-CUS-S-k025" in configs:
        out["A-CUS-S-k025"] = np.where(cumN >= MIN_LOTS, cusum_selfstart(X, 0.25), NEG)
    if "B-BOC-l60-L10" in configs:
        out["B-BOC-l60-L10"] = np.where(cumN >= MIN_LOTS, bocpd(X, 60.0, 10), NEG)
    return out


def q_higher(M, q):
    """numpy.quantile(M, q, method='higher'), written out so -inf entries cannot produce NaN."""
    s = np.sort(np.asarray(M).ravel())
    return s[int(np.ceil((len(s) - 1) * q))]


def first_alarm(stat, thr):
    """First session (1-based) with stat >= thr; 0 if none."""
    hit = stat >= thr
    f = hit.argmax(1) + 1
    return np.where(hit.any(1), f, 0).astype(np.int16)


def onsets(stat, thr):
    """Boolean (worlds, T): statistic >= threshold at a monitored session and below it (or not monitored) at the
    previous active session."""
    hit = stat >= thr
    prev = np.concatenate([np.zeros((stat.shape[0], 1), bool), hit[:, :-1]], 1)
    return hit & ~prev


# ----------------------------------------------------------------------------------------------- self-test
def _selftest():
    rng = np.random.default_rng(1)
    # 1. hand calculation on a constant-then-step toy series (sd floor active)
    x = np.r_[np.full(15, 0.2), np.full(15, -0.3)][None, :]
    n = np.full((1, 30), 3.0)
    S = baseline_stats(x, n)
    # w = x (clip band = median +- 0.4: -0.3 vs median 0.2 is clipped to -0.2 until the median moves)
    W = clip_w(x)
    assert abs(W[0, 15] - (-0.2)) < 1e-12 and abs(W[0, 14] - 0.2) < 1e-12
    # z_16 = (-0.2 - 0.2) / 0.10 = -4 (sd floor); B-ROLLZ5 at t=16 = -sqrt(5) * mean(0,0,0,0,-4) = 1.788854
    assert abs(S["B-ROLLZ5"][0, 15] - np.sqrt(5) * 0.8) < 1e-9, S["B-ROLLZ5"][0, 15]
    # B-ROLLZ10 at t = 17: z_17 = -4 -> -sqrt(10) * (-8/10) = 2.529822
    assert abs(S["B-ROLLZ10"][0, 16] - np.sqrt(10) * 0.8) < 1e-9
    # B-ROLL5 at t=16: mean(w_12..16) = (0.8 - 0.2)/5 = 0.12; sd(w_1..16) = sqrt(15*0.2^2+... ) by formula
    w16 = W[0, :16]; hand = -np.sqrt(5) * 0.12 / max(w16.std(ddof=1), 0.10)
    assert abs(S["B-ROLL5"][0, 15] - hand) < 1e-9
    # B-CUM at t = 18: -(3 sessions x 3 lots x -0.3) = 2.7
    assert abs(S["B-CUM"][0, 17] - 2.7) < 1e-9
    # B-FOOT at t = 30: mean 0 -> avg R per lot = 0 <= 0 but avg w/o best day = (0 - 0.6)/87 < 0; day t = -0.05/(sd/sqrt(30))
    xs = x[0]; dt = xs.mean() / (xs.std(ddof=1) / np.sqrt(30))
    assert abs(S["B-FOOT"][0, 29] - (-dt)) < 1e-9 and S["B-FOOT"][0, 20] == NEG   # at t=21 avg R per lot > 0
    assert all(np.all(v[0, :15] == NEG) for v in S.values()), "alarm possible before session 16"
    assert np.all(S["B-ROLL20"][0, :19] == NEG) and np.isfinite(S["B-ROLL20"][0, 19])
    # lot floor: 1 lot a session -> no alarm before cumulative lots >= 30 (session 30)
    S1 = baseline_stats(x, np.ones((1, 30)))
    assert np.all(S1["B-ROLLZ5"][0, :29] == NEG) and np.isfinite(S1["B-ROLLZ5"][0, 29])
    # 2. toy step in noise: every detector fires more after a -1.0R step than without it
    X = rng.normal(0.1, 0.5, size=(400, 60)); N = np.full((400, 60), 4.0)
    S0 = all_stats(X, N, BASE + OUTSIDE); S1 = all_stats(plant(X, "step", -1.0, 26), N, BASE + OUTSIDE)
    for c in BASE + OUTSIDE:
        thr = q_higher(S0[c][:, 15:45].max(1), 0.90)
        f0 = first_alarm(S0[c][:, :45], thr); f1 = first_alarm(S1[c][:, :45], thr)
        far, det = (f0 > 0).mean(), ((f1 >= 26)).sum() / max((~((f1 > 0) & (f1 < 26))).sum(), 1)
        assert 0.09 <= far <= 0.13 and det > 0.80, (c, far, det)
        assert np.array_equal(S0[c][:, :25], S1[c][:, :25]), "look-ahead: pre-tau statistic changed by the plant"
    # 3. quantile helper = numpy on finite data; onset logic; plant shapes
    a = rng.normal(size=1001)
    assert q_higher(a, 0.9) == np.quantile(a, 0.9, method="higher")
    st = np.array([[NEG, 1, 3, 3, 1, 4]]); assert onsets(st, 2).tolist() == [[False, False, True, False, False, True]]
    r = plant(np.zeros((1, 40)), "ramp", -0.4, 26)[0]
    assert r[24] == 0 and abs(r[25] + 0.04) < 1e-12 and abs(r[34] + 0.4) < 1e-12 and abs(r[39] + 0.4) < 1e-12
    # 4. CUSUM hand value: first monitored session, u from the t distribution
    xx = np.r_[np.linspace(-0.5, 0.5, 15), -1.0][None, :]
    ww = clip_w(xx)[0]; q = np.sqrt(15 / 16) * (ww[15] - ww[:15].mean()) / ww[:15].std(ddof=1)
    u = sps.norm.ppf(sps.t.cdf(q, 14))
    assert abs(cusum_selfstart(xx, 0.25)[0, 15] - max(0, -u - 0.25)) < 1e-9
    # 5. world builder: deterministic, shared draws, skip removes the day
    D = draws(0, 3)
    assert D.shape == (3, 600) and np.array_equal(D[2], np.random.default_rng(70700002).integers(0, 40, size=600))
    act = np.zeros(40, bool); act[[1, 5, 9, 13, 17, 21, 25, 36]] = True
    pool = dict(act=act, X1=np.arange(40.0), X2=np.arange(40.0), n=np.ones(40))
    xs, _ = stream(D, pool, "X1", e0=0.0, centre=0.0)
    ref = [v for v in D[0] if act[v]][:60]
    assert xs[0].tolist() == [float(v) for v in ref]
    xs2, _ = stream(D, pool, "X1", e0=0.0, centre=0.0, skip=(36,))
    assert xs2[0].tolist() == [float(v) for v in D[0] if act[v] and v != 36][:60]
    print("c_core self-test OK")


if __name__ == "__main__":
    _selftest()
    P = load_panel()
    dev = dev_series(P)
    print("DEV rows", len(P), "max idx", P.session_idx.max(), "series at floor", len(dev), "first", dev[0],
          "| X2 thin rows", int(P.net_thin.sum()))
