"""KQ-07 analyst A - shared engine: DEV-cut loader, X2, world builder, CUSUM / Page-Hinkley detectors, self-test.
Educational only - not financial advice.

Source of every number: Live (paper run 1) closed lots, R after LR8 costs, via code/kq07_load.py. This module reads
DEV sessions only (session_idx 0..39, 2026-10-06..2026-12-01, all before the ARENA rulebook of 2026-12-02); the cut is
asserted in load_dev(). Nothing here is a verdict on a setup: the detectors are monitoring marks (rule 26: no alarm
before the 16th active session and 30 cumulative lots).

Run the self-test:  python research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/a_core.py
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats as st

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
RES = RUN / "results"
sys.path.insert(0, str(HERE))
from kq07_load import load_setup_day, load_sessions  # noqa: E402

DEV_END_IDX = 39            # last DEV session (2026-12-01)
DEV_END_DATE = "2026-12-01"
WARM = 15                   # sessions 1..15 = warm-up; alarms from session 16
MIN_LOTS = 30
T_STREAM = 60
FA_LO, FA_HI = 16, 45       # false-alarm window (sessions, 1-based, inclusive)
E0 = 0.10
ALPHAS = (0.10, 0.05, 0.20)
CONFIGS = {                 # config id -> (detector family, kind, parameter)
    "A-CUS-S-k025": ("CUSUM-selfstart", "cus_s", 0.25),
    "A-CUS-S-k050": ("CUSUM-selfstart", "cus_s", 0.50),
    "A-CUS-F-k025": ("CUSUM-frozen", "cus_f", 0.25),
    "A-CUS-F-k050": ("CUSUM-frozen", "cus_f", 0.50),
    "A-PH-d025": ("Page-Hinkley", "ph", 0.25),
    "A-PH-d050": ("Page-Hinkley", "ph", 0.50),
    "B-ROLLZ10": ("ROLLZ-anchor(A copy)", "rollz", 10),
}
OWN = [c for c in CONFIGS if c.startswith("A-")]
PRIMARY = "A-CUS-S-k025"
ANCHOR = "B-ROLLZ10"


# ----------------------------------------------------------------------------------------------------------- data
def add_x2(P: pd.DataFrame) -> pd.DataFrame:
    """X2 = mean_r minus the equal-weight mean of mean_r over the OTHER arena series active that date with the same
    side and a different copy_of; side 'both' or fewer than 5 such -> all other arena series with a different copy_of;
    fewer than 3 -> subtract 0 and flag net_thin. Uses same-date rows only (no look-ahead)."""
    P = P.copy()
    x2 = np.empty(len(P)); thin = np.zeros(len(P), dtype=int)
    for _, g in P.groupby("session_idx", sort=False):
        r = g.mean_r.to_numpy(); side = g.side.to_numpy(); cp = g.copy_of.to_numpy()
        for j, ix in enumerate(g.index):
            other = cp != cp[j]
            same = other & (side == side[j])
            if side[j] == "both" or same.sum() < 5:
                same = other
            if same.sum() < 3:
                net, thin[P.index.get_loc(ix)] = 0.0, 1
            else:
                net = r[same].mean()
            x2[P.index.get_loc(ix)] = r[j] - net
    P["x2"] = x2; P["net_thin"] = thin
    return P


def load_dev(pool: str = "arena") -> pd.DataFrame:
    """Arena (or Graveyard) active setup-sessions of DEV only. HOLDOUT / ARENA-band rows are dropped BEFORE anything
    is computed; X2 is built from DEV rows only (it needs same-date rows only)."""
    P = load_setup_day(pool=pool)
    P = P[P.session_idx <= DEV_END_IDX].reset_index(drop=True)
    assert P.session_idx.max() <= DEV_END_IDX and P.date.max() <= DEV_END_DATE, "DEV cut violated"
    assert (P.arena_era == 0).all(), "an ARENA-era row is inside DEV"
    if pool == "arena":
        P = add_x2(P)
    else:
        P["x2"] = np.nan; P["net_thin"] = 0
    assert P.session_idx.max() <= DEV_END_IDX
    return P


def dev_series(P: pd.DataFrame) -> list:
    g = P.groupby("series").agg(a=("date", "size"), l=("n_lots", "sum"))
    return sorted(g[(g.a >= 15) & (g.l >= 30)].index)


def series_tables(P: pd.DataFrame, names: list, col: str) -> dict:
    """series -> (value by session idx [40], lots by idx [40], active mask [40])."""
    out = {}
    for s in names:
        g = P[P.series == s]
        v = np.full(40, np.nan); n = np.zeros(40); a = np.zeros(40, dtype=bool)
        v[g.session_idx] = g[col]; n[g.session_idx] = g.n_lots; a[g.session_idx] = True
        out[s] = (v, n, a)
    return out


# ---------------------------------------------------------------------------------------------------------- worlds
def draws(ws, seed0: int = 70700000, lo: int = 0, hi: int = 40) -> np.ndarray:
    """One day sequence of 600 session indices per world, shared by every series in the world."""
    return np.stack([np.random.default_rng(seed0 + int(w)).integers(lo, hi, size=600) for w in ws])


def stream(D: np.ndarray, tab, skip=()) -> tuple:
    """Series stream per world: its row on each drawn day on which it was active, in draw order, first 60 kept.
    Returns (x [W,60], lots [W,60], session idx [W,60])."""
    v, n, a = tab
    m = a[D]
    if len(skip):
        m &= ~np.isin(D, list(skip))
    assert m.sum(1).min() >= T_STREAM, "a world has fewer than 60 active draws"
    pos = np.argsort(~m, axis=1, kind="stable")[:, :T_STREAM]
    sess = np.take_along_axis(D, pos, axis=1)
    return v[sess], n[sess], sess


def plant_path(kind: str, size: float, tau: int, T: int = T_STREAM) -> np.ndarray:
    """Shift (R per lot) added at sessions 1..T. step: size from tau on. ramp: 0 at tau-1 falling linearly to size at
    tau+9, then flat."""
    t = np.arange(1, T + 1)
    if kind == "none":
        return np.zeros(T)
    if kind == "step":
        return np.where(t >= tau, size, 0.0)
    if kind == "ramp":
        return size * np.clip((t - (tau - 1)) / 10.0, 0.0, 1.0)
    raise ValueError(kind)


# ------------------------------------------------------------------------------------------------------- detectors
def shared_inputs(X: np.ndarray) -> tuple:
    """X [N,T] -> (w, z, u). No look-ahead: the clip at t uses x_1..x_{t-1}; z uses w_1..w_15; u uses w_1..w_{t-1}.
    w_t = x_t clipped to median +- 4 x max(1.4826 x MAD, 0.10) of x_1..x_{t-1} (no clip for t <= 8)."""
    X = np.asarray(X, dtype=float)
    N, T = X.shape
    w = X.copy()
    for j in range(8, T):                                  # t = j + 1 >= 9
        med = np.median(X[:, :j], axis=1)
        mad = np.median(np.abs(X[:, :j] - med[:, None]), axis=1)
        h = 4.0 * np.maximum(1.4826 * mad, 0.10)
        w[:, j] = np.clip(X[:, j], med - h, med + h)
    z = np.full((N, T), np.nan); u = np.full((N, T), np.nan)
    if T >= WARM:
        mu0 = w[:, :WARM].mean(1); s0 = np.maximum(w[:, :WARM].std(1, ddof=1), 0.10)
        z = (w - mu0[:, None]) / s0[:, None]
    cs = np.cumsum(w, axis=1); cs2 = np.cumsum(w * w, axis=1)
    for j in range(3, T):                                  # t = j + 1 >= 4, history = w_1..w_{t-1} (j values)
        m = cs[:, j - 1] / j
        var = np.maximum(cs2[:, j - 1] - j * m * m, 0.0) / (j - 1)
        s = np.maximum(np.sqrt(var), 0.10)
        t = j + 1
        a = np.sqrt((t - 1) / t) * (w[:, j] - m) / s
        p = np.clip(st.t.cdf(a, df=t - 2), 1e-15, 1 - 1e-15)
        u[:, j] = st.norm.ppf(p)
    return w, z, u


def run_stats(X: np.ndarray, lots: np.ndarray, configs=None) -> dict:
    """Alarm statistic per config, [N,T]; -inf where not monitored (t < 16 or cumulative lots < 30).
    Every accumulator is 0 at t = 15 and runs from t = 16. Larger = more alarm (downward change)."""
    configs = configs or list(CONFIGS)
    X = np.asarray(X, dtype=float); N, T = X.shape
    w, z, u = shared_inputs(X)
    mon = (np.arange(1, T + 1)[None, :] >= WARM + 1) & (np.cumsum(lots, axis=1) >= MIN_LOTS)
    out = {}
    cnt = np.arange(1, T + 1)
    xbar = np.cumsum(w, axis=1) / cnt
    with np.errstate(invalid="ignore", divide="ignore"):
        var = np.maximum(np.cumsum(w * w, axis=1) - cnt * xbar * xbar, 0.0) / np.maximum(cnt - 1, 1)
    srun = np.maximum(np.sqrt(var), 0.10)
    for c in configs:
        _, kind, par = CONFIGS[c]
        S = np.full((N, T), -np.inf)
        if T > WARM:
            if kind in ("cus_s", "cus_f"):
                inc = u if kind == "cus_s" else z
                acc = np.zeros(N)
                for j in range(WARM, T):
                    acc = np.maximum(0.0, acc - inc[:, j] - par)
                    S[:, j] = acc
            elif kind == "ph":
                m = np.zeros(N); mx = np.zeros(N)           # m_15 = 0 is inside the running maximum
                for j in range(WARM, T):
                    m = m + (w[:, j] - xbar[:, j]) + par * srun[:, j]
                    mx = np.maximum(mx, m)
                    S[:, j] = (mx - m) / srun[:, j]
            elif kind == "rollz":
                K = int(par); cz = np.cumsum(z, axis=1)
                for j in range(max(WARM, K - 1), T):
                    tot = cz[:, j] - (cz[:, j - K] if j - K >= 0 else 0.0)
                    S[:, j] = -np.sqrt(K) * tot / K
        S[~mon] = -np.inf
        out[c] = S
    return out


# ------------------------------------------------------------------------------------------------------- self-test
def _hand_cusum_f(x, k):
    """Plain-Python reference for the frozen CUSUM (inputs chosen so that the clip never binds)."""
    mu = sum(x[:15]) / 15
    sd = max((sum((v - mu) ** 2 for v in x[:15]) / 14) ** 0.5, 0.10)
    c, out = 0.0, []
    for t in range(16, len(x) + 1):
        c = max(0.0, c - (x[t - 1] - mu) / sd - k); out.append(c)
    return out


def self_test() -> None:
    rng = np.random.default_rng(1)
    # (1) hand calculation, frozen CUSUM: reference 15 values 0.10 + 0.05 x (i - 7), i = 0..14 (mean 0.10,
    #     sd 0.05 x sqrt(280 / 14) = 0.223607), then six sessions at -0.40 (z = -0.5 / 0.223607 = -2.236068).
    #     The clip never binds here (median 0.10, MAD about 0.2 -> band about +-1.19).
    x = [0.10 + 0.05 * (i - 7) for i in range(15)] + [-0.4] * 6
    lots = np.full((1, 21), 5.0)
    S = run_stats(np.array([x]), lots)
    mu = 0.10
    sd = 0.05 * (280 / 14) ** 0.5
    z16 = (-0.4 - mu) / sd
    hand = [(i + 1) * (-z16 - 0.25) for i in range(6)]          # no reset: +1.986068 per session
    assert abs(sd - 0.2236068) < 1e-6 and abs(z16 + 2.2360680) < 1e-6 and abs(hand[0] - 1.9860680) < 1e-6
    assert np.allclose(shared_inputs(np.array([x]))[0][0], x), "clip bound in the hand example"
    assert np.allclose(S["A-CUS-F-k025"][0, 15:], hand, atol=1e-9), "frozen CUSUM != hand calculation"
    assert np.allclose(S["A-CUS-F-k025"][0, 15:], _hand_cusum_f(x, 0.25), atol=1e-9)
    assert np.allclose(S["A-CUS-F-k050"][0, 15:], _hand_cusum_f(x, 0.50), atol=1e-9)
    assert np.all(np.isneginf(S["A-CUS-F-k025"][0, :15])), "statistic defined before session 16"
    # (2) hand calculation, self-starting score at t = 16: m, s of w_1..w_15, a = sqrt(15/16) (w - m)/s, df 14
    a16 = (15 / 16) ** 0.5 * (-0.4 - mu) / sd
    u16 = st.norm.ppf(st.t.cdf(a16, df=14))
    assert abs(S["A-CUS-S-k025"][0, 15] - max(0.0, -u16 - 0.25)) < 1e-9, "self-starting CUSUM != hand calculation"
    # (3) hand calculation, Page-Hinkley at t = 16 and 17
    w = np.array(x); m = 0.0; mx = 0.0; ph = []
    for t in (16, 17):
        xb = w[:t].mean(); s = max(w[:t].std(ddof=1), 0.10)
        m += (w[t - 1] - xb) + 0.25 * s; mx = max(mx, m); ph.append((mx - m) / s)
    assert np.allclose(S["A-PH-d025"][0, 15:17], ph, atol=1e-9) and ph[1] > ph[0] > 0, "Page-Hinkley != hand calculation"
    # (4) anchor: -sqrt(10) x mean of z_7..z_16
    zz = (np.array(x) - mu) / sd
    assert abs(S["B-ROLLZ10"][0, 15] + np.sqrt(10) * zz[6:16].mean()) < 1e-9
    # (5) lot floor: 1 lot per session -> cumulative 30 lots only at session 30
    S1 = run_stats(np.array([x + [-0.4] * 20]), np.ones((1, 41)))
    assert np.all(np.isneginf(S1["A-CUS-F-k025"][0, :29])) and np.isfinite(S1["A-CUS-F-k025"][0, 29])
    # (6) toy step: noise sd 0.6, level +0.1, drop of 1.0R at session 31 -> every detector's statistic rises well above
    #     its no-change level and above a generous line (5) within 10 sessions; nothing comparable before the step
    X = 0.1 + 0.6 * rng.standard_normal((400, 60)); Y = X.copy(); Y[:, 30:] -= 1.0
    L = np.full((400, 60), 5.0)
    S0, SP = run_stats(X, L), run_stats(Y, L)
    for c in OWN:
        thr = np.quantile(S0[c][:, 15:45].max(1), 0.90, method="higher")
        pre = (SP[c][:, 15:30].max(1) >= thr).mean(); hit = (SP[c][:, 30:40].max(1) >= thr).mean()
        base = (S0[c][:, 30:40].max(1) >= thr).mean()
        assert hit > 0.80 and hit > 5 * base, (c, hit, base)
        assert np.array_equal(S0[c][:, :30], SP[c][:, :30]), "statistic before the step depends on later data (look-ahead)"
        assert pre <= 0.10 + 1e-9
    # (7) shift invariance: adding a constant to the whole stream changes no statistic of this family
    S2 = run_stats(X + 0.37, L)
    for c in CONFIGS:
        assert np.allclose(S0[c][:, 15:], S2[c][:, 15:], atol=1e-7), c
    # (8) clip: one wild value at t = 20 is cut to median + 4 robust sd of the 19 values before it
    Xc = X[:1].copy(); Xc[0, 19] = 50.0
    wc = shared_inputs(Xc)[0]
    med = np.median(Xc[0, :19]); mad = np.median(np.abs(Xc[0, :19] - med))
    assert abs(wc[0, 19] - (med + 4 * max(1.4826 * mad, 0.10))) < 1e-12
    # (9) plant paths
    assert plant_path("step", -0.4, 26)[24] == 0 and plant_path("step", -0.4, 26)[25] == -0.4
    r = plant_path("ramp", -0.4, 26)
    assert r[24] == 0 and abs(r[25] + 0.04) < 1e-12 and abs(r[34] + 0.4) < 1e-12 and abs(r[59] + 0.4) < 1e-12
    # (10) stream builder: first 60 active draws in draw order
    D = draws([0, 1]); a = np.zeros(40, dtype=bool); a[[1, 5, 9, 20, 33]] = True
    v = np.arange(40.0); xs, ns, ss = stream(D, (v, np.ones(40), a))
    ref = [d for d in D[0] if a[d]][:60]
    assert list(ss[0]) == ref and list(xs[0]) == [float(d) for d in ref]
    print("a_core self-test OK: hand calculations (frozen CUSUM, self-starting score, Page-Hinkley, anchor), lot floor, "
          "toy step, no look-ahead, shift invariance, clip, plants, stream builder")


if __name__ == "__main__":
    self_test()
