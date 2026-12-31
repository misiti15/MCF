"""KQ-07 analyst B core: DEV-cut loader, world builder, shared detector inputs, BOCPD / Shiryaev-Roberts / anchor.
Educational only - not financial advice.

Source of every number: Live (paper run 1) closed lots, R after LR8 costs, per-session mean R of a setup (PREREG 2).
Independent implementation (PREREG section 8): nothing here is imported from analyst A or C.

Run the self-test:  PYTHONDONTWRITEBYTECODE=1 python3 research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/b_core.py
"""
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import gammaln

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
RES = RUN / "results"
sys.path.insert(0, str(HERE))
from kq07_load import load_setup_day, load_sessions  # noqa: E402

DEV_END = 39                     # last DEV session_idx (2026-12-01); HOLDOUT is never read by this stage
T_MAX = 60                       # stream length in Block S
MON_LO, MON_HI = 16, 45          # false-alarm window (active-session index, 1-based)
MIN_LOTS = 30
ALPHAS = (0.10, 0.05, 0.20)
BOC = [("B-BOC-l20-L5", 20, 5), ("B-BOC-l20-L10", 20, 10), ("B-BOC-l60-L5", 60, 5), ("B-BOC-l60-L10", 60, 10)]
SR = [("B-SR-d05", 0.5), ("B-SR-d10", 1.0)]
ANCHOR = "B-ROLLZ10"
MY_CONFIGS = [c[0] for c in BOC] + [c[0] for c in SR]
ALL_CONFIGS = MY_CONFIGS + [ANCHOR]
PRIMARY = "B-BOC-l60-L10"
DETECTOR = {**{c[0]: "BOCPD" for c in BOC}, **{c[0]: "SR" for c in SR}, ANCHOR: "ROLLZ"}


def through_idx() -> int:
    """Last session_idx this process may read. 39 (DEV) unless the integration stage unlocks the HOLDOUT explicitly
    AFTER results/thresholds_B.csv is committed (PREREG 5 'Scored once'). Analyst B never sets the variable."""
    if os.environ.get("KQ07_UNLOCK_HOLDOUT") == "1":
        if not (RES / "thresholds_B.csv").exists():
            raise RuntimeError("HOLDOUT unlock refused: results/thresholds_B.csv is not there")
        return 59
    return DEV_END


def add_x2(P: pd.DataFrame) -> pd.DataFrame:
    """X2 = mean_r minus the equal-weight mean of mean_r over the OTHER arena series active that date with the same
    side and a different copy_of (>= 5 needed and side != both; else all others with a different copy_of; fewer than
    3: subtract 0, net_thin = 1). PREREG section 2. Uses rows of one date only."""
    P = P.copy()
    x2 = np.empty(len(P)); thin = np.zeros(len(P), dtype=int); pos = {ix: k for k, ix in enumerate(P.index)}
    for _, g in P.groupby("date", sort=False):
        m = g.mean_r.to_numpy(); co = g.copy_of.to_numpy(); sd = g.side.to_numpy()
        for j, ix in enumerate(g.index):
            oth = co != co[j]
            same = oth & (sd == sd[j])
            if sd[j] != "both" and same.sum() >= 5:
                ref = m[same].mean()
            elif oth.sum() >= 3:
                ref = m[oth].mean()
            else:
                ref = 0.0; thin[pos[ix]] = 1
            x2[pos[ix]] = m[j] - ref
    P["x2"] = x2; P["net_thin"] = thin
    return P


def load_panel(pool: str = "arena") -> pd.DataFrame:
    """Active setup x session rows up to through_idx() (DEV end unless unlocked), with x1 / x2 / x3 columns."""
    cut = through_idx()
    P = load_setup_day(pool=pool)
    P = P[P.session_idx <= cut].copy()            # the cut happens before any statistic is formed
    assert int(P.session_idx.max()) <= cut and (P.idle == 0).all()
    if cut == DEV_END:
        assert P.date.max() <= "2026-12-01", P.date.max()
    P = add_x2(P) if pool == "arena" else P.assign(x2=np.nan, net_thin=0)
    P["x1"] = P.mean_r; P["x3"] = P.mean_r_madj
    return P.sort_values(["series", "session_idx"]).reset_index(drop=True)


def sessions_cut() -> pd.DataFrame:
    S = load_sessions()
    S = S[S.session_idx <= through_idx()].copy()
    return S


def dev_series(P: pd.DataFrame) -> list:
    D = P[P.session_idx <= DEV_END]
    g = D.groupby("series").agg(a=("date", "size"), l=("n_lots", "sum"))
    dev = sorted(g[(g.a >= 15) & (g.l >= 30)].index)
    return dev


def dev_grids(P: pd.DataFrame, series: list):
    """Per-series arrays over DEV session_idx 0..39: active flag, x1, x2, n_lots (0 where not active)."""
    D = P[(P.session_idx <= DEV_END) & P.series.isin(series)]
    S = len(series); si = {s: i for i, s in enumerate(series)}
    act = np.zeros((S, 40), bool); x1 = np.zeros((S, 40)); x2 = np.zeros((S, 40)); lots = np.zeros((S, 40))
    i = D.series.map(si).to_numpy(); k = D.session_idx.to_numpy()
    act[i, k] = True; x1[i, k] = D.x1.to_numpy(); x2[i, k] = D.x2.to_numpy(); lots[i, k] = D.n_lots.to_numpy()
    return act, x1, x2, lots


def draws(w: int, kind: str = "main") -> np.ndarray:
    """The ONE shared day sequence of world w (PREREG 3)."""
    if kind == "main":
        return np.random.default_rng(70700000 + w).integers(0, 40, size=600)
    if kind == "early":
        return np.random.default_rng(70750000 + w).integers(0, 20, size=600)
    if kind == "late":
        return np.random.default_rng(70760000 + w).integers(20, 40, size=600)
    raise ValueError(kind)


def build_streams(act, grids: dict, worlds, kind="main", skip=()):
    """-> dict name -> (W, S, 60) arrays: for each series its rows on the drawn days it was active, in draw order,
    first 60 kept. `skip` removes draws of those session_idx from the same sequence."""
    S = act.shape[0]; W = len(worlds)
    out = {k: np.empty((W, S, T_MAX)) for k in grids}
    out["idx"] = np.empty((W, S, T_MAX), dtype=np.int16)
    for a, w in enumerate(worlds):
        d = draws(w, kind)
        if len(skip):
            d = d[~np.isin(d, list(skip))]
        m = act[:, d]                                            # (S, n_draws)
        assert (m.sum(1) >= T_MAX).all(), f"world {w}: a stream is shorter than {T_MAX}"
        order = np.argsort(~m, axis=1, kind="stable")[:, :T_MAX]  # first 60 active draw positions, in draw order
        dd = d[order]                                            # (S, 60) session_idx
        rows = np.arange(S)[:, None]
        for k, G in grids.items():
            out[k][a] = G[rows, dd]
        out["idx"][a] = dd
    return out


# ------------------------------------------------------------------ shared detector inputs (PREREG 4, no look-ahead)
def clip_w(x: np.ndarray) -> np.ndarray:
    """w_t = x_t clipped to median +- 4 * max(1.4826 * MAD, 0.10) of x_1..x_{t-1}; no clip for t <= 8. x: (N, T)."""
    N, T = x.shape
    w = x.copy()
    for t in range(9, T + 1):                                    # 1-based t
        past = x[:, : t - 1]
        med = np.median(past, axis=1)
        mad = np.median(np.abs(past - med[:, None]), axis=1)
        h = 4.0 * np.maximum(1.4826 * mad, 0.10)
        w[:, t - 1] = np.clip(x[:, t - 1], med - h, med + h)
    return w


def z_frozen(x: np.ndarray) -> np.ndarray:
    """z_t = (w_t - mu0) / s0, mu0 / s0 = mean / sd (ddof 1, floor 0.10) of w_1..w_15. Needs T >= 15."""
    w = clip_w(x)
    mu0 = w[:, :15].mean(1); s0 = np.maximum(w[:, :15].std(1, ddof=1), 0.10)
    return (w - mu0[:, None]) / s0[:, None]


# ------------------------------------------------------------------ detectors (analyst B)
def bocpd_stats(z: np.ndarray, lam: float, Ls=(5, 10), prior=(0.0, 1.0, 1.0, 1.0)) -> dict:
    """Adams-MacKay recursion on z_1..z_t, constant hazard 1/lam, Normal-inverse-gamma prior (mu, kappa, alpha, beta),
    Student-t predictive. Run length r = number of latest sessions in the current run (0 = a change right after t).
    Statistic(L) = P(r_t < L | z_1..t) if DOWN else 0; r* = most probable r in 1..L-1 (lowest r on ties);
    DOWN = mean(z of the last r* sessions) < mean(z before them). Returns {L: (N, T) array}; values before t = 16
    are left at 0 (no alarm is possible there)."""
    N, T = z.shape
    H = 1.0 / lam
    m0, k0, a0, b0 = prior
    r = np.arange(T + 1)
    kappa = k0 + r; alpha = a0 + r / 2.0; df = 2.0 * alpha
    logc = gammaln((df + 1) / 2) - gammaln(df / 2) - 0.5 * np.log(df * np.pi)
    p = np.zeros((N, T + 1)); p[:, 0] = 1.0
    mu = np.full((N, T + 1), m0); beta = np.full((N, T + 1), b0)
    cs = np.concatenate([np.zeros((N, 1)), np.cumsum(z, axis=1)], axis=1)
    out = {L: np.zeros((N, T)) for L in Ls}
    rows = np.arange(N)
    for t in range(1, T + 1):
        x = z[:, t - 1][:, None]
        R = t                                                    # run lengths 0..t-1 exist before this datum
        sc2 = beta[:, :R] * (kappa[:R] + 1) / (alpha[:R] * kappa[:R])
        dev = x - mu[:, :R]
        pred = np.exp(logc[:R] - 0.5 * np.log(sc2) - (df[:R] + 1) / 2 * np.log1p(dev * dev / (sc2 * df[:R])))
        joint = p[:, :R] * pred
        tot_cp = joint.sum(1) * H
        p[:, 1 : R + 1] = joint * (1 - H)
        p[:, 0] = tot_cp
        p[:, : R + 1] /= p[:, : R + 1].sum(1, keepdims=True)
        nb = beta[:, :R] + kappa[:R] * dev * dev / (2.0 * (kappa[:R] + 1))
        nm = (kappa[:R] * mu[:, :R] + x) / (kappa[:R] + 1)
        beta[:, 1 : R + 1] = nb; beta[:, 0] = b0
        mu[:, 1 : R + 1] = nm; mu[:, 0] = m0
        if t >= 16:
            for L in Ls:
                prob = p[:, :L].sum(1)
                rs = 1 + np.argmax(p[:, 1:L], axis=1)
                last = (cs[rows, t] - cs[rows, t - rs]) / rs
                before = cs[rows, t - rs] / (t - rs)
                out[L][:, t - 1] = np.where(last < before, prob, 0.0)
    return out


def bocpd_posterior(z1: np.ndarray, lam: float) -> np.ndarray:
    """Slow scalar reference (self-test only): run-length posterior after the last datum of one series."""
    H = 1.0 / lam
    p = [1.0]; par = [(0.0, 1.0, 1.0, 1.0)]
    for x in z1:
        pred = []
        for (m, k, a, b) in par:
            df = 2 * a; sc = math.sqrt(b * (k + 1) / (a * k)); u = (x - m) / sc
            pred.append(math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi) / sc
                        * (1 + u * u / df) ** (-(df + 1) / 2))
        joint = [pi * q for pi, q in zip(p, pred)]
        newp = [sum(joint) * H] + [j * (1 - H) for j in joint]
        s = sum(newp); p = [v / s for v in newp]
        par = [(0.0, 1.0, 1.0, 1.0)] + [((k * m + x) / (k + 1), k + 1, a + 0.5, b + k * (x - m) ** 2 / (2 * (k + 1)))
                                        for (m, k, a, b) in par]
    return np.array(p)


def sr_stats(z: np.ndarray, d: float) -> np.ndarray:
    """log R_t, R_t = (1 + R_{t-1}) * exp(-d z_t - d^2/2), R_15 = 0. (N, T); -inf before t = 16."""
    N, T = z.shape
    out = np.full((N, T), -np.inf)
    lr = np.full(N, -np.inf)
    for t in range(16, T + 1):
        lr = np.logaddexp(0.0, lr) + (-d * z[:, t - 1] - d * d / 2.0)
        out[:, t - 1] = lr
    return out


def rollz_stats(z: np.ndarray, K: int = 10) -> np.ndarray:
    """Anchor B-ROLLZ10: -sqrt(K) * mean(z_{t-K+1..t}), t >= max(16, K)."""
    N, T = z.shape
    cs = np.concatenate([np.zeros((N, 1)), np.cumsum(z, axis=1)], axis=1)
    out = np.full((N, T), -np.inf)
    for t in range(max(16, K), T + 1):
        out[:, t - 1] = -math.sqrt(K) * (cs[:, t] - cs[:, t - K]) / K
    return out


def all_stats(x: np.ndarray, configs=ALL_CONFIGS) -> dict:
    """x: (N, T >= 16) raw series values (X1 / X2 / X3, any centring). -> {config: (N, T) statistic}."""
    z = z_frozen(x)
    out = {}
    for lam in (20, 60):
        need = [(c, L) for c, l, L in BOC if l == lam and c in configs]
        if need:
            st = bocpd_stats(z, lam, Ls=tuple(L for _, L in need))
            for c, L in need:
                out[c] = st[L]
    for c, d in SR:
        if c in configs:
            out[c] = sr_stats(z, d)
    if ANCHOR in configs:
        out[ANCHOR] = rollz_stats(z, 10)
    return out


def monitored(lots: np.ndarray) -> np.ndarray:
    """(N, T) bool: active session t >= 16 with cumulative lots through t >= 30 (rule 26 floor)."""
    N, T = lots.shape
    t = np.arange(1, T + 1)[None, :]
    return (t >= 16) & (np.cumsum(lots, axis=1) >= MIN_LOTS)


def first_alarm(stat: np.ndarray, mon: np.ndarray, thr: float) -> np.ndarray:
    """First monitored session (1-based) with stat >= thr; 0 if none. (N,)"""
    hit = mon & (stat >= thr)
    f = np.argmax(hit, axis=1) + 1
    return np.where(hit.any(1), f, 0).astype(np.int16)


def plant_add(tau: int, size: float, kind: str = "step", T: int = T_MAX) -> np.ndarray:
    """R per lot added at active session t = 1..T. step: size from tau on. ramp: 0 at tau-1 falling linearly to size at
    tau+9, then flat."""
    t = np.arange(1, T + 1)
    if kind == "step":
        return np.where(t >= tau, size, 0.0)
    if kind == "ramp":
        return size * np.clip((t - (tau - 1)) / 10.0, 0.0, 1.0)
    raise ValueError(kind)


# ------------------------------------------------------------------ self-test
def self_test() -> dict:
    res = {}
    # 1. BOCPD hand calculation, two data points z = (0, 3), hazard 1/20, prior (0, 1, 1, 1):
    #    step 1: only run r = 0, so P(r_1 = 0) = H, P(r_1 = 1) = 1 - H.
    #    step 2: run r = 1 has (mu 0, kappa 2, alpha 1.5, beta 1): Student-t df 3 scale 1 -> pdf(3) = 6 sqrt(3) / (pi 12^2);
    #            run r = 0 is the prior: Student-t df 2 scale sqrt(2) -> pdf(3) = (2 + 4.5)^-1.5 / sqrt(2).
    H = 1 / 20
    f1 = 6 * math.sqrt(3) / (math.pi * 144.0)
    f0 = (2 + 4.5) ** -1.5 / math.sqrt(2)
    j2 = (1 - H) * f1 * (1 - H); j1 = H * f0 * (1 - H); j0 = H * ((1 - H) * f1 + H * f0)
    hand = np.array([j0, j1, j2]) / (j0 + j1 + j2)
    ref = bocpd_posterior(np.array([0.0, 3.0]), 20)
    assert np.allclose(ref, hand, atol=1e-12), (ref, hand)
    assert abs(hand[0] - H) < 1e-12
    res["bocpd_hand_posterior_r0_r1_r2"] = [float(v) for v in hand]
    # 2. vector code == scalar reference on a random series (statistic at every t >= 16, both L)
    rng = np.random.default_rng(1)
    z = rng.standard_normal((3, 40)); z[1, 25:] -= 2.5; z[2, 25:] += 2.5
    st = bocpd_stats(z, 60, Ls=(5, 10))
    for n in range(3):
        for t in (16, 20, 27, 30, 40):
            p = bocpd_posterior(z[n, :t], 60)
            for L in (5, 10):
                rs = 1 + int(np.argmax(p[1:L])); down = z[n, t - rs : t].mean() < z[n, : t - rs].mean()
                want = p[:L].sum() if down else 0.0
                assert abs(st[L][n, t - 1] - want) < 1e-9, (n, t, L, st[L][n, t - 1], want)
    # 3. toy step: fires on a downward step, stays quiet on the same series without it, ignores an upward step
    res["bocpd_toy_before_step_max"] = float(st[10][1, 15:25].max())
    res["bocpd_toy_after_down_step_max"] = float(st[10][1, 25:32].max())
    res["bocpd_toy_first_t_above_0.5"] = int(np.argmax(st[10][1] > 0.5) + 1)
    res["bocpd_toy_up_step_max"] = float(st[10][2, 25:32].max())
    assert st[10][1, 25:32].max() > 0.9 and st[10][2, 25:32].max() == 0.0 and 26 <= res["bocpd_toy_first_t_above_0.5"] <= 30
    # 4. Shiryaev-Roberts hand calculation: d = 1, z_16 = -2, z_17 = -1 -> log R_16 = 1.5, R_17 = (1 + e^1.5) e^0.5
    zz = np.zeros((1, 20)); zz[0, 15] = -2.0; zz[0, 16] = -1.0
    s = sr_stats(zz, 1.0)
    assert abs(s[0, 15] - 1.5) < 1e-12 and abs(s[0, 16] - math.log((1 + math.exp(1.5)) * math.exp(0.5))) < 1e-12
    assert np.isinf(s[0, 14])
    res["sr_hand_logR16_logR17"] = [float(s[0, 15]), float(s[0, 16])]
    s2 = sr_stats(z, 0.5)
    assert s2[1, 30] > s2[0, 30] + 5 and s2[2, 30] < s2[0, 30]
    res["sr_toy_logR31_nochange_down_up"] = [float(s2[0, 30]), float(s2[1, 30]), float(s2[2, 30])]
    # 5. anchor hand value: z = -1 on sessions 7..16 -> -sqrt(10) * (-1) = sqrt(10)
    za = np.zeros((1, 16)); za[0, 6:16] = -1.0
    assert abs(rollz_stats(za)[0, 15] - math.sqrt(10)) < 1e-12
    # 6. clip: no clip for t <= 8; t = 9 clipped to median +- 4 * max(1.4826 MAD, 0.10)
    xc = np.array([[0.0, 1, 2, 3, 4, 5, 6, 7, 100.0, -100.0]])
    wc = clip_w(xc)
    assert wc[0, 8] == 3.5 + 4 * 1.4826 * 2.0                      # median 3.5, MAD 2 of 0..7
    med9 = np.median(xc[0, :9]); mad9 = np.median(np.abs(xc[0, :9] - med9))
    assert wc[0, 9] == med9 - 4 * 1.4826 * mad9 and (wc[0, :8] == xc[0, :8]).all()
    # 7. no look-ahead: changing x after t leaves the statistics up to t unchanged
    xa = rng.standard_normal((2, 40)); xb = xa.copy(); xb[:, 30:] -= 5
    A = all_stats(xa); B = all_stats(xb)
    for c in ALL_CONFIGS:
        assert np.array_equal(A[c][:, :30], B[c][:, :30]), c
    # 8. location / e0 invariance of every B statistic (they read z only)
    C = all_stats(xa + 0.37)
    for c in ALL_CONFIGS:
        assert np.allclose(A[c], C[c], atol=1e-9), c
    # 9. plant shapes
    assert plant_add(26, -0.4)[24] == 0 and plant_add(26, -0.4)[25] == -0.4
    rp = plant_add(26, -0.4, "ramp")
    assert rp[24] == 0 and abs(rp[25] + 0.04) < 1e-12 and abs(rp[34] + 0.4) < 1e-12 and abs(rp[59] + 0.4) < 1e-12
    res["ok"] = True
    return res


if __name__ == "__main__":
    import json
    out = self_test()
    print(json.dumps(out, indent=1))
    if "--write" in sys.argv:
        RES.mkdir(exist_ok=True)
        (RES / "b_selftest.json").write_text(json.dumps(out, indent=1))
