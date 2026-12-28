"""KQ-02 shared-day t: the joint day block bootstrap tool (PREREG.md sections 3 and 7, analyst A).

What it does, in plain words: it redraws WHOLE SESSIONS with replacement (every setup's lots of a drawn session come
along together, a session drawn twice counts twice), recomputes "average R" three ways in each draw, and returns an
honest error bar (SE_boot), a null-centred bootstrap-t p-value and the bootstrap's own 5% line (c95), next to the
three naive error bars MCF could quote:
  (a) lot-level t      theta_lot  = sum of R / lots,                 SE = sd(R) / sqrt(lots)
  (b) setup-day t      theta_cell = mean of setup-day means m_sd,    SE = sd(m_sd) / sqrt(cells)
  (c) day-clustered t  theta_day  = mean of session means T_d / n_d, SE = sd(m_d) / sqrt(active sessions) (= day_t)
Inflation ratio IR_x = SE_boot(same estimator) / SE_x: 1.0 = honest, 1.5 = that t is 50% too big.

The date draw depends ONLY on (number of window sessions, L, B, seed), so every unit of a population-window scored
with the same seed gets the SAME dates: that is what makes the draw joint across setups.

L = 1 is the plain day draw; L > 1 is the stationary bootstrap (Politis-Romano): geometric blocks of mean length L,
circular over the sessions in calendar order.

Source label of every number made with this: "Live, resampled sessions", R after LR8 costs. No trade is simulated.
Research tool only (run folder); nothing in mcf/ uses it. Educational only - not financial advice.

Usage:
    from shared_day_boot import shared_day_boot
    out = shared_day_boot(lots, unit_mask=(lots.side == "long"), L=1, B=9999, seed=2026122801)
`lots` = DataFrame with columns date, setup, r for ONE population and window (duplicates already dropped).
"""
from __future__ import annotations

import math
from functools import lru_cache

import numpy as np

MIN_DISTINCT = 8  # a draw is valid for a unit when it holds >= 8 distinct active sessions of that unit


# --------------------------------------------------------------------------------------------------------------------
# date draws
# --------------------------------------------------------------------------------------------------------------------
def draw_indices(D: int, L: float, B: int, rng: np.random.Generator) -> np.ndarray:
    """B x D matrix of session positions (0..D-1). L = 1: iid draw. L > 1: stationary bootstrap, mean block L,
    circular over calendar order (position j continues the previous position + 1 with probability 1 - 1/L)."""
    starts = rng.integers(0, D, size=(B, D))
    if L <= 1:
        return starts
    new = rng.random((B, D)) < (1.0 / L)
    new[:, 0] = True
    pos = np.arange(D)[None, :]
    last_new = np.maximum.accumulate(np.where(new, pos, 0), axis=1)  # position where the current block began
    start_of_block = np.take_along_axis(starts, last_new, axis=1)
    return (start_of_block + (pos - last_new)) % D


def counts_from_indices(idx: np.ndarray, D: int) -> np.ndarray:
    B = idx.shape[0]
    flat = (idx + (np.arange(B)[:, None] * D)).ravel()
    return np.bincount(flat, minlength=B * D).reshape(B, D).astype(np.float64)


@lru_cache(maxsize=8)
def draw_counts(D: int, L: float, B: int, seed: int) -> np.ndarray:
    """B x D matrix: how many times each window session is drawn. Cached, so every unit shares the same dates."""
    rng = np.random.default_rng(seed)
    W = counts_from_indices(draw_indices(D, L, B, rng), D)
    W.setflags(write=False)
    return W


# --------------------------------------------------------------------------------------------------------------------
# per-session sufficient statistics of one unit
# --------------------------------------------------------------------------------------------------------------------
def unit_arrays(day_idx, setup_idx, r, D: int) -> dict:
    """Per-session sums for one unit. day_idx = session position (0..D-1) of each lot, setup_idx = integer setup
    code of each lot, r = lot R. Sessions without a lot of the unit stay at 0 (inactive)."""
    day_idx = np.asarray(day_idx, dtype=np.int64)
    setup_idx = np.asarray(setup_idx, dtype=np.int64)
    r = np.asarray(r, dtype=np.float64)
    n = np.bincount(day_idx, minlength=D).astype(np.float64)
    T = np.bincount(day_idx, weights=r, minlength=D)
    Q = np.bincount(day_idx, weights=r * r, minlength=D)
    # cells = (setup, session)
    key = setup_idx * D + day_idx
    uk, inv = np.unique(key, return_inverse=True)
    cn = np.bincount(inv).astype(np.float64)
    cT = np.bincount(inv, weights=r)
    m_cell = cT / cn
    cday = (uk % D).astype(np.int64)
    c = np.bincount(cday, minlength=D).astype(np.float64)          # cells per session
    A = np.bincount(cday, weights=m_cell, minlength=D)             # sum of cell means per session
    A2 = np.bincount(cday, weights=m_cell * m_cell, minlength=D)   # sum of squared cell means per session
    act = (n > 0).astype(np.float64)
    m = np.divide(T, n, out=np.zeros(D), where=n > 0)
    return dict(n=n, T=T, Q=Q, c=c, A=A, A2=A2, act=act, m=m, n_setups=int(len(np.unique(setup_idx))))


def point_stats(u: dict) -> dict:
    """Real-sample estimators, the naive SEs (a), (b), (c) and the session-clustered SEs used for the bootstrap-t."""
    n, T, Q, c, A, A2, act, m = (u[k] for k in ("n", "T", "Q", "c", "A", "A2", "act", "m"))
    N, D, C = n.sum(), act.sum(), c.sum()
    nan = float("nan")
    th_lot = T.sum() / N
    th_cell = A.sum() / C
    th_day = m.sum() / D
    se_lot = math.sqrt(max(Q.sum() - N * th_lot ** 2, 0.0) / (N - 1) / N) if N > 1 else nan
    se_cell = math.sqrt(max(A2.sum() - C * th_cell ** 2, 0.0) / (C - 1) / C) if C > 1 else nan
    se_dayw = math.sqrt(max((act * (m - th_day) ** 2).sum(), 0.0) / (D - 1) / D) if D > 1 else nan
    se_cr1 = math.sqrt(D / (D - 1) * ((T - th_lot * n) ** 2).sum()) / N if D > 1 else nan       # (f1) CR1
    se_cellcl = math.sqrt(D / (D - 1) * ((A - th_cell * c) ** 2).sum()) / C if D > 1 else nan  # clustered, cell mean
    g_eff = N * N / (n * n).sum()

    def t(a, b):
        return a / b if b and b > 0 else nan

    return dict(n_lots=int(N), active_sessions=int(D), n_cells=int(C), n_setups=u["n_setups"],
                theta_lot=th_lot, theta_cell=th_cell, theta_day=th_day,
                se_lot=se_lot, se_cell=se_cell, se_dayw=se_dayw, se_cr1=se_cr1, se_cellcl=se_cellcl,
                t_a=t(th_lot, se_lot), t_b=t(th_cell, se_cell), t_c=t(th_day, se_dayw),
                t_cr1=t(th_lot, se_cr1), t_cellcl=t(th_cell, se_cellcl), g_eff=g_eff)


# --------------------------------------------------------------------------------------------------------------------
# the bootstrap on the sufficient statistics
# --------------------------------------------------------------------------------------------------------------------
def boot_from_arrays(u: dict, W: np.ndarray, min_distinct: int = MIN_DISTINCT, return_draws: bool = False) -> dict:
    """Joint day (block) bootstrap of one unit given the shared B x D count matrix W."""
    n, T, c, A, A2, act, m = (u[k] for k in ("n", "T", "c", "A", "A2", "act", "m"))
    ps = point_stats(u)
    B = W.shape[0]
    distinct = (W > 0).astype(np.float64) @ act
    valid = distinct >= min_distinct
    Wv = W[valid]
    Bv = int(valid.sum())
    out = dict(ps)
    out.update(B=B, B_valid=Bv, invalid_share=1.0 - Bv / B)
    nan = float("nan")
    names = ("lot", "cell", "day")
    if Bv < 2:
        for k in names:
            out.update({f"se_boot_{k}": nan, f"t_d_{k}": nan, f"p_boot_{k}": nan, f"c95_{k}": nan,
                        f"n_degenerate_{k}": 0})
        out.update(IR_a=nan, IR_b=nan, IR_c=nan, IR_f1=nan)
        return out
    Ds = Wv @ act                       # clusters in the draw (a session drawn twice = two clusters)
    Ns = Wv @ n
    Cs = Wv @ c
    with np.errstate(divide="ignore", invalid="ignore"):
        # theta_lot and its CR1 SE inside the draw
        th_lot = (Wv @ T) / Ns
        ss = Wv @ (T * T) - 2 * th_lot * (Wv @ (T * n)) + th_lot ** 2 * (Wv @ (n * n))
        se_lot_s = np.sqrt(np.maximum(ss, 0.0) * Ds / (Ds - 1)) / Ns
        # theta_cell and its session-clustered SE
        th_cell = (Wv @ A) / Cs
        ss = Wv @ (A * A) - 2 * th_cell * (Wv @ (A * c)) + th_cell ** 2 * (Wv @ (c * c))
        se_cell_s = np.sqrt(np.maximum(ss, 0.0) * Ds / (Ds - 1)) / Cs
        # theta_day and SE_dayw
        th_day = (Wv @ m) / Ds
        ss = Wv @ (m * m) - Ds * th_day ** 2
        se_day_s = np.sqrt(np.maximum(ss, 0.0) / (Ds - 1) / Ds)
    real = dict(lot=(ps["theta_lot"], ps["se_cr1"]), cell=(ps["theta_cell"], ps["se_cellcl"]),
                day=(ps["theta_day"], ps["se_dayw"]))
    draws = dict(lot=(th_lot, se_lot_s), cell=(th_cell, se_cell_s), day=(th_day, se_day_s))
    for k in names:
        th_hat, se_hat = real[k]
        th_s, se_s = draws[k]
        se_boot = float(np.std(th_s, ddof=1))
        t_hat = th_hat / se_hat if se_hat and se_hat > 0 else nan
        num = th_s - th_hat
        with np.errstate(divide="ignore", invalid="ignore"):
            t_s = num / se_s
        # a draw whose own SE is 0: |t*| = inf unless the numerator is 0 too (then 0). Counted and reported.
        degenerate = ~(se_s > 1e-12)
        t_s = np.where(degenerate, np.where(np.abs(num) < 1e-12, 0.0, np.inf), t_s)
        abs_t = np.abs(t_s)
        p = (1 + int((abs_t >= abs(t_hat)).sum())) / (Bv + 1) if t_hat == t_hat else nan
        out.update({f"se_boot_{k}": se_boot,
                    f"t_d_{k}": th_hat / se_boot if se_boot > 0 else nan,
                    f"p_boot_{k}": p,
                    f"c95_{k}": float(np.quantile(abs_t, 0.95)),
                    f"n_degenerate_{k}": int(degenerate.sum())})
        if return_draws:
            out[f"draws_{k}"] = th_s
    out["IR_a"] = out["se_boot_lot"] / ps["se_lot"] if ps["se_lot"] > 0 else nan
    out["IR_b"] = out["se_boot_cell"] / ps["se_cell"] if ps["se_cell"] > 0 else nan
    out["IR_c"] = out["se_boot_day"] / ps["se_dayw"] if ps["se_dayw"] > 0 else nan
    out["IR_f1"] = out["se_boot_lot"] / ps["se_cr1"] if ps["se_cr1"] > 0 else nan
    return out


def reading_band(ir: float) -> str:
    """PREREG section 3 reading bands."""
    if ir != ir:
        return "n/a"
    if ir >= 1.15:
        return "inflated"
    if ir >= 1.10:
        return "grey"
    if ir >= 0.90:
        return "honest"
    return "conservative"


# --------------------------------------------------------------------------------------------------------------------
# the one public function (PREREG section 7)
# --------------------------------------------------------------------------------------------------------------------
def shared_day_boot(lots, unit_mask=None, L: float = 1, B: int = 9999, seed: int = 2026122801, sessions=None,
                    min_distinct: int = MIN_DISTINCT, return_draws: bool = False) -> dict:
    """Joint day block bootstrap for one unit.

    lots      DataFrame with columns `date`, `setup`, `r` holding ONE population and window (e.g. arena W-ALL lots,
              dup == 0). The sessions that are redrawn are the sessions of `lots` BEFORE the mask (or `sessions`).
    unit_mask boolean array over the rows of `lots` selecting the unit (None = the book).
    L         mean block length: 1 = plain day draw, 2 / 3 = stationary bootstrap, circular in calendar order.
    B, seed   number of draws and the seed (numpy.random.default_rng(seed)).
    Returns   theta_lot / theta_cell / theta_day, naive SEs (se_lot, se_cell, se_dayw), session-clustered SEs
              (se_cr1, se_cellcl), se_boot_*, t_d_* (theta / SE_boot), p_boot_* (null-centred bootstrap-t,
              two-sided symmetric), c95_* (95th percentile of |t*|), invalid_share, IR_a / IR_b / IR_c (/ IR_f1).
    """
    dates = np.asarray(lots["date"]).astype(str)
    ses = np.array(sorted(set(dates))) if sessions is None else np.array([str(s) for s in sessions])
    D = len(ses)
    pos = {s: i for i, s in enumerate(ses)}
    day_idx = np.fromiter((pos[d] for d in dates), dtype=np.int64, count=len(dates))
    _, setup_idx = np.unique(np.asarray(lots["setup"]).astype(str), return_inverse=True)
    r = np.asarray(lots["r"], dtype=np.float64)
    if unit_mask is not None:
        mk = np.asarray(unit_mask, dtype=bool)
        day_idx, setup_idx, r = day_idx[mk], setup_idx[mk], r[mk]
    u = unit_arrays(day_idx, setup_idx, r, D)
    W = draw_counts(D, float(L), int(B), int(seed))
    out = boot_from_arrays(u, W, min_distinct=min_distinct, return_draws=return_draws)
    out.update(window_sessions=D, L=L, seed=seed)
    return out


if __name__ == "__main__":
    import sys
    import pandas as pd

    path = sys.argv[1] if len(sys.argv) > 1 else "data/lots.csv.gz"
    X = pd.read_csv(path, usecols=["date", "graveyard", "setup", "side", "r", "dup"])
    X = X[(X.dup == 0) & (X.graveyard == 0)]
    print("Educational only - not financial advice. Source: Live, resampled sessions; R after LR8 costs.")
    print("Rule-change note: ARENA rulebook from session 12-02 (two regimes pooled in W-ALL); LR8 re-costed on one basis.")
    for name, mask in (("arena book", None), ("arena long", (X.side == "long").values),
                       ("arena short", (X.side == "short").values)):
        o = shared_day_boot(X, mask)
        print(f"{name}: lots {o['n_lots']}, sessions {o['active_sessions']}, IR_a {o['IR_a']:.2f}, "
              f"IR_b {o['IR_b']:.2f}, IR_c {o['IR_c']:.2f}, day t {o['t_c']:.2f}, boot p(day) {o['p_boot_day']:.3f}")
