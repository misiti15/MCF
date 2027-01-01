"""KQ-16 setup-mix helper (analyst A). Educational only - not financial advice.

ONE function, `setup_mix`, shows a pooled gap between two buckets of lots three ways (pooled / inside groups), as
registered in PREREG.md section 6.1 with Amendment 1:

  G  pooled gap            mean R of A lots - mean R of B lots (A = the bucket the standing claim favours)
  I  inside part           sum over overlap groups of (pA + pB) / 2 x (mA - mB)            (Kitagawa 1955)
  M  mix part              sum over overlap groups of (mA + mB) / 2 x (pA - pB)
  N  no-overlap line       sum over A-only groups of pA x mA - sum over B-only groups of pB x mB
  W  which-setup part      M + N          (identity G = I + M + N; R re-centred on the mean of all A + B lots)
  F  fixed-effects gap     sum w (mA - mB) / sum w,  w = nA nB / (nA + nB)   (= regression of R on the flag + group dummies)
  D  I - W                 (= 2 I - G: positive exactly when the inside share is above one half)
  V  share of the 0/1 flag's variance that sits inside groups

Error bars: delete-one-session jackknife, se = sqrt((n - 1) / n x sum (theta_(-i) - mean theta_(-i))^2), n = sessions
with at least one A or B lot (Amendment A2). "w/o best day" = the figure recomputed without the session whose removal
shrinks it most (moves it furthest toward zero / past zero), then greedily without the next one.

No tuning knobs. `tally_min` exists only because side table W1 registers ">= 5 blocked and >= 10 taken" instead of the
default ">= 10 lots in each bucket".
"""
from __future__ import annotations

import math

import numpy as np

FIGS = ("G", "I", "M", "N", "W", "F", "D")


def _figures(n: np.ndarray, s: np.ndarray) -> dict:
    """n, s: [..., groups, 2] lot counts and R sums per group; index 0 = bucket A, 1 = bucket B. Batched over leading dims."""
    n = n.astype(float)
    NA, NB = n[..., 0].sum(-1), n[..., 1].sum(-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        mu = s.sum((-1, -2)) / (NA + NB)
        sc = s - n * mu[..., None, None]                       # re-centred sums
        nA, nB = n[..., 0], n[..., 1]
        mA = np.where(nA > 0, sc[..., 0] / nA, 0.0)
        mB = np.where(nB > 0, sc[..., 1] / nB, 0.0)
        pA, pB = nA / NA[..., None], nB / NB[..., None]
        ov = (nA > 0) & (nB > 0)
        G = s[..., 0].sum(-1) / NA - s[..., 1].sum(-1) / NB
        I = np.where(ov, (pA + pB) / 2 * (mA - mB), 0.0).sum(-1)
        M = np.where(ov, (mA + mB) / 2 * (pA - pB), 0.0).sum(-1)
        N = np.where((nA > 0) & (nB == 0), pA * mA, 0.0).sum(-1) - np.where((nB > 0) & (nA == 0), pB * mB, 0.0).sum(-1)
        w = np.where(ov, nA * nB / np.where(ov, nA + nB, 1.0), 0.0)
        F = (w * (mA - mB)).sum(-1) / w.sum(-1)
    bad = (NA == 0) | (NB == 0)
    out = {"G": G, "I": I, "M": M, "N": N, "W": M + N, "F": F, "D": I - (M + N)}
    return {k: np.where(bad, np.nan, v) for k, v in out.items()}


def aggregate(flagA, r, gidx, sidx, n_g: int, n_s: int):
    """Counts and R sums as [groups, sessions, 2]."""
    k = (np.asarray(gidx) * n_s + np.asarray(sidx)) * 2 + (1 - np.asarray(flagA).astype(int))
    size = n_g * n_s * 2
    n = np.bincount(k, minlength=size).reshape(n_g, n_s, 2)
    s = np.bincount(k, weights=np.asarray(r, float), minlength=size).reshape(n_g, n_s, 2)
    return n, s


def jackknife(n: np.ndarray, s: np.ndarray) -> dict:
    """Point figures + delete-one-session jackknife se / t + greedy w/o best day and w/o top 2 days. n, s: [groups, sessions, 2]."""
    tn, ts = n.sum(1), s.sum(1)
    pt = {k: float(v) for k, v in _figures(tn, ts).items()}
    live = np.flatnonzero(n.sum((0, 2)) > 0)
    dn = tn[None] - np.moveaxis(n[:, live], 1, 0)
    ds = ts[None] - np.moveaxis(s[:, live], 1, 0)
    th = _figures(dn, ds)
    out = {"sessions": int(len(live))}
    for k in FIGS:
        v = th[k]; ok = np.isfinite(v); m = int(ok.sum())
        se = math.sqrt((m - 1) / m * float(((v[ok] - v[ok].mean()) ** 2).sum())) if m > 1 else float("nan")
        fig = pt[k]
        o = {"value": fig, "se": se, "t": (fig / se if se and se > 0 else float("nan")), "jk_n": m}
        sg = 1.0 if fig >= 0 else -1.0
        # w/o best day: the deletion that shrinks the figure most; then greedily the next one
        if m > 2 and np.isfinite(fig):
            vv = np.where(ok, sg * v, np.inf); b1 = int(np.argmin(vv)); o["wo_best"] = float(v[b1]); o["best_day_idx"] = int(live[b1])
            n2, s2 = dn[b1], ds[b1]
            rest = np.delete(live, b1)
            th2 = _figures(n2[None] - np.moveaxis(n[:, rest], 1, 0), s2[None] - np.moveaxis(s[:, rest], 1, 0))[k]
            ok2 = np.isfinite(th2)
            if ok2.any():
                b2 = int(np.argmin(np.where(ok2, sg * th2, np.inf))); o["wo_top2"] = float(th2[b2]); o["second_day_idx"] = int(rest[b2])
            else:
                o["wo_top2"] = float("nan")
            o["best_day_share"] = (1 - o["wo_best"] / fig) if fig != 0 else float("nan")
        else:
            o["wo_best"] = o["wo_top2"] = o["best_day_share"] = float("nan")
        out[k] = o
    return out


def sign_test_p(a: int, b: int) -> float:
    """Two-sided exact sign test (ties already dropped)."""
    m = a + b
    if m == 0:
        return float("nan")
    k = min(a, b)
    return min(1.0, 2 * sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m)


def setup_mix(flagA, r, group, session, tally_min=(10, 10)) -> dict:
    """The helper. flagA: 1 for bucket A lots, 0 for bucket B lots (lots outside the gap must be removed by the caller).
    r: R per lot. group: group label per lot, or None for the pooled level (G only). session: session label per lot.
    Returns the point figures, jackknife t's, w/o best day / top 2 days, V, the tally and the paired day t of G."""
    flagA = np.asarray(flagA).astype(int); r = np.asarray(r, float)
    sess, sidx = np.unique(np.asarray(session), return_inverse=True)
    if group is None:
        grp, gidx = np.array(["all"]), np.zeros(len(r), int)
    else:
        grp, gidx = np.unique(np.asarray(group), return_inverse=True)
    n, s = aggregate(flagA, r, gidx, sidx, len(grp), len(sess))
    out = jackknife(n, s)
    out["session_labels"] = sess
    for k in FIGS:
        for j in ("best_day_idx", "second_day_idx"):
            if j in out[k]:
                out[k][j.replace("_idx", "")] = str(sess[out[k].pop(j)])
    tn, ts = n.sum(1).astype(float), s.sum(1)
    nA, nB = tn[:, 0], tn[:, 1]
    out["lots_A"], out["lots_B"] = int(nA.sum()), int(nB.sum())
    ov = (nA > 0) & (nB > 0)
    out["groups"], out["groups_overlap"] = int(len(grp)), int(ov.sum())
    out["groups_A_only"], out["groups_B_only"] = int(((nA > 0) & (nB == 0)).sum()), int(((nB > 0) & (nA == 0)).sum())
    out["lots_in_overlap"] = int((nA + nB)[ov].sum())
    # V: share of the flag's variance inside groups
    f = nA.sum() / (nA + nB).sum(); tot = f * (1 - f)
    fg = nA / (nA + nB)
    out["V"] = float(1 - ((nA + nB) * (fg - f) ** 2).sum() / (nA + nB).sum() / tot) if tot > 0 else float("nan")
    # tally
    ok = (nA >= tally_min[0]) & (nB >= tally_min[1])
    with np.errstate(divide="ignore", invalid="ignore"):
        d = ts[:, 0] / nA - ts[:, 1] / nB
    up, dn = int((d[ok] > 0).sum()), int((d[ok] < 0).sum())
    kept_sessions = int((n[ok].sum((0, 2)) > 0).sum())
    out["tally"] = {"groups": int(ok.sum()), "A_better": up, "B_better": dn, "sign_p": sign_test_p(up, dn),
                    "lots": int((nA + nB)[ok].sum()), "lot_share": float((nA + nB)[ok].sum() / (nA + nB).sum()),
                    "sessions": kept_sessions}
    # paired day t of the pooled gap: sessions carrying both buckets
    dn_, ds_ = n.sum(0).astype(float), s.sum(0)
    both = (dn_[:, 0] > 0) & (dn_[:, 1] > 0)
    x = ds_[both, 0] / dn_[both, 0] - ds_[both, 1] / dn_[both, 1]
    if len(x) > 2 and x.std(ddof=1) > 0:
        out["paired"] = {"sessions": int(len(x)), "mean": float(x.mean()), "t": float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))}
    else:
        out["paired"] = {"sessions": int(len(x)), "mean": float(x.mean()) if len(x) else float("nan"), "t": float("nan")}
    out["_n"], out["_s"] = n, s
    return out


def fe_regression(flagA, r, group) -> float:
    """Tool check T6: coefficient on the flag in the least-squares regression of R on the flag + one dummy per group."""
    flagA = np.asarray(flagA, float); r = np.asarray(r, float)
    _, g = np.unique(np.asarray(group), return_inverse=True)
    X = np.zeros((len(r), g.max() + 2)); X[:, 0] = flagA; X[np.arange(len(r)), g + 1] = 1.0
    # groups with one bucket only leave the flag collinear with their dummy inside the group: lstsq handles it (min norm)
    beta = np.linalg.lstsq(X, r, rcond=None)[0]
    return float(beta[0])
