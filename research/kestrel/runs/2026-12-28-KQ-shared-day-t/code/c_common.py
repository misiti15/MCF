"""KQ-02 analyst C - shared helpers. Educational only - not financial advice.
Source: Live closed lots, R after LR8 costs (data/lots.csv.gz, dup == 0). Nothing is simulated: sessions are only
redrawn or sign-flipped. Builds per-session sufficient statistics per unit so that a placebo world or a bootstrap draw
is a reweighting of sessions.
"""
import os
import numpy as np
import pandas as pd

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(RUN, "data")
RES = os.path.join(RUN, "results")
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01"), "POST": ("2026-12-02", "2026-12-24")}
POOLED = ["SIDE", "ORIGIN_SIDE", "FG", "FG_SIDE"]
CLASSES = ["BOOK"] + POOLED + ["SETUP"]
NOTE = ("Rule-change note: ARENA rulebook from session 12-02 (1R = 0.125% of equity, -2R per-setup daily stop, 400 "
        "slots, SHOCK-V) - W-ALL pools two regimes; LR8 costs re-costed on one basis for the whole window.")


def load_lots(pop, win):
    L = pd.read_csv(os.path.join(DATA, "lots.csv.gz"),
                    usecols=["date", "graveyard", "setup", "family_group", "origin", "side", "r", "dup"])
    L = L[L.dup == 0]
    a, b = WIN[win]
    L = L[(L.graveyard == (1 if pop == "graveyard" else 0)) & (L.date >= a) & (L.date <= b)].copy()
    return L.reset_index(drop=True)


def unit_keys(L):
    """One key column per unit class (same definitions as code/prereg_units.py)."""
    return {"BOOK": pd.Series("book", index=L.index), "SIDE": L.side, "ORIGIN_SIDE": L.origin + "|" + L.side,
            "FG": L.family_group, "FG_SIDE": L.family_group + "|" + L.side, "SETUP": L.setup}


def eligible_units(pop, win):
    U = pd.read_csv(os.path.join(DATA, "prereg_units.csv"))
    U = U[(U.population == pop) & (U.window == win) & (U.eligible == 1)]
    U["o"] = U.unit_class.map({c: i for i, c in enumerate(CLASSES)})
    return U.sort_values(["o", "unit"]).drop(columns="o").reset_index(drop=True)


class Panel:
    """Per-session sufficient statistics, arrays of shape (D sessions, U units).
    n lots, T sum R, Q sum R^2, c cells (setup-days), M sum of cell means, MQ sum of cell means^2,
    m day mean (0 when inactive), a active flag, A sum over cells T_sd^2, Bx sum T_sd*n_sd, C2 sum n_sd^2.
    setup_mats[u] = (n_sd, T_sd) matrices (D, S_u) for the two-way cluster term."""

    def __init__(self, pop, win, check=True):
        self.pop, self.win = pop, win
        L = load_lots(pop, win)
        self.dates = sorted(L.date.unique())
        D = len(self.dates)
        di = L.date.map({d: i for i, d in enumerate(self.dates)}).values
        E = eligible_units(pop, win)
        keys = unit_keys(L)
        self.units = E[["unit_class", "unit"]].copy()
        U = len(E)
        names = ["n", "T", "Q", "c", "M", "MQ", "A", "Bx", "C2"]
        S = {k: np.zeros((D, U)) for k in names}
        self.setup_mats, self.n_setups = [], np.zeros(U, int)
        r = L.r.values
        for j, (cls, unit, nl, ad) in enumerate(zip(E.unit_class, E.unit, E.n_lots, E.active_sessions)):
            mk = (keys[cls] == unit).values
            d, x = di[mk], r[mk]
            S["n"][:, j] = np.bincount(d, minlength=D)
            S["T"][:, j] = np.bincount(d, weights=x, minlength=D)
            S["Q"][:, j] = np.bincount(d, weights=x * x, minlength=D)
            sc, sidx = np.unique(L.setup.values[mk], return_inverse=True)
            ns = np.zeros((D, len(sc)))
            Ts = np.zeros((D, len(sc)))
            np.add.at(ns, (d, sidx), 1.0)
            np.add.at(Ts, (d, sidx), x)
            act = ns > 0
            ms = np.where(act, Ts / np.where(act, ns, 1), 0.0)
            S["c"][:, j] = act.sum(1)
            S["M"][:, j] = ms.sum(1)
            S["MQ"][:, j] = (ms ** 2).sum(1)
            S["A"][:, j] = (Ts ** 2).sum(1)
            S["Bx"][:, j] = (Ts * ns).sum(1)
            S["C2"][:, j] = (ns ** 2).sum(1)
            self.setup_mats.append((ns, Ts))
            self.n_setups[j] = len(sc)
            if check:
                assert int(S["n"][:, j].sum()) == nl and int((S["n"][:, j] > 0).sum()) == ad, (cls, unit)
        S["a"] = (S["n"] > 0).astype(float)
        S["m"] = np.where(S["n"] > 0, S["T"] / np.where(S["n"] > 0, S["n"], 1), 0.0)
        self.S, self.D, self.U = S, D, U
        self.n_lots = len(L)


# stat blocks: EVEN under a whole-day sign flip / ODD (multiplied by the sign)
def slot_stats(S, idx=None, sign=None):
    """Return dict of derived slot arrays for a world (rows = slots)."""
    g = (lambda k: S[k] if idx is None else S[k][idx])
    n, T, Q, c, M, MQ, m, a, A, Bx, C2 = (g(k) for k in ["n", "T", "Q", "c", "M", "MQ", "m", "a", "A", "Bx", "C2"])
    if sign is not None:
        s = sign[:, None]
        T, M, m, Bx = T * s, M * s, m * s, Bx * s
    return dict(n=n, T=T, Q=Q, c=c, M=M, MQ=MQ, m=m, a=a, A=A, Bx=Bx, C2=C2,
                T2=T * T, Tn=T * n, n2=n * n, M2=M * M, Mc=M * c, c2=c * c, m2=m * m)


def outer(W):
    """Point estimates and SEs of a world from its slot arrays. All vectors over units."""
    with np.errstate(divide="ignore", invalid="ignore"):
        s = {k: v.sum(0) for k, v in W.items()}
        N, Da, C = s["n"], s["a"], s["c"]
        tl = s["T"] / N
        tc = s["M"] / C
        td = s["m"] / Da
        se_a = np.sqrt((s["Q"] - N * tl ** 2) / (N - 1) / N)
        se_b = np.sqrt((s["MQ"] - C * tc ** 2) / (C - 1) / C)
        se_c = np.sqrt((s["m2"] - Da * td ** 2) / (Da - 1) / Da)
        ss = s["T2"] - 2 * tl * s["Tn"] + tl ** 2 * s["n2"]
        se_f1 = np.sqrt(Da / (Da - 1) * ss) / N
        ssc = s["M2"] - 2 * tc * s["Mc"] + tc ** 2 * s["c2"]
        se_cc = np.sqrt(Da / (Da - 1) * ssc) / C
        v_cell = C / (C - 1) * (s["A"] - 2 * tl * s["Bx"] + tl ** 2 * s["C2"]) / N ** 2
    return dict(N=N, Da=Da, C=C, tl=tl, tc=tc, td=td, se_a=se_a, se_b=se_b, se_c=se_c, se_f1=se_f1, se_cc=se_cc,
                v_cell=v_cell, ss=ss)


def multinomial_counts(rng, B, D):
    idx = rng.integers(0, D, size=(B, D))
    return counts_from_idx(idx, D)


def counts_from_idx(idx, D):
    B = idx.shape[0]
    flat = (np.arange(B)[:, None] * D + idx).ravel()
    return np.bincount(flat, minlength=B * D).reshape(B, D).astype(float)


def stationary_idx(rng, B, D, L):
    """Politis-Romano stationary bootstrap index paths, circular, mean block length L."""
    idx = np.empty((B, D), dtype=np.int64)
    cur = rng.integers(0, D, size=B)
    idx[:, 0] = cur
    for t in range(1, D):
        new = rng.random(B) < 1.0 / L
        cur = np.where(new, rng.integers(0, D, size=B), (cur + 1) % D)
        idx[:, t] = cur
    return idx


def boot_t(W, O, Cb, min_distinct=8):
    """Null-centred bootstrap-t for the three estimators inside one world.
    W slot arrays, O = outer(W), Cb (B, slots) count matrix. Returns |t*| arrays (B, U) with nan where invalid."""
    U = W["n"].shape[1]
    keys = ["n", "T", "T2", "Tn", "n2", "a", "c", "M", "M2", "Mc", "c2", "m", "m2"]
    big = np.concatenate([W[k] for k in keys], axis=1)
    P = Cb @ big
    g = {k: P[:, i * U:(i + 1) * U] for i, k in enumerate(keys)}
    dist = (Cb > 0).astype(float) @ W["a"]
    with np.errstate(divide="ignore", invalid="ignore"):
        Db = g["a"]
        f = Db / (Db - 1)
        tl = g["T"] / g["n"]
        se = np.sqrt(f * (g["T2"] - 2 * tl * g["Tn"] + tl ** 2 * g["n2"])) / g["n"]
        t_l = (tl - O["tl"]) / se
        tc = g["M"] / g["c"]
        se = np.sqrt(f * (g["M2"] - 2 * tc * g["Mc"] + tc ** 2 * g["c2"])) / g["c"]
        t_c = (tc - O["tc"]) / se
        td = g["m"] / Db
        se = np.sqrt((g["m2"] - Db * td ** 2) / (Db - 1) / Db)
        t_d = (td - O["td"]) / se
    bad = dist < min_distinct
    out = []
    for t in (t_l, t_c, t_d):
        t = np.abs(t)
        t[bad | ~np.isfinite(t)] = np.nan
        out.append(t)
    return out


def boot_p(tabs, that):
    """p = (1 + #{|t*| >= |t_hat|}) / (B_valid + 1); also returns number of valid draws."""
    ok = ~np.isnan(tabs)
    nv = ok.sum(0)
    with np.errstate(invalid="ignore"):
        ge = (tabs >= np.abs(that)[None, :] * (1 - 1e-12)) & ok
    return (1 + ge.sum(0)) / (nv + 1), nv
