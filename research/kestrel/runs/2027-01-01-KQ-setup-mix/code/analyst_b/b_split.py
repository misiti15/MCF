"""Educational only - not financial advice.

KQ-16 analyst B: own implementation of the two-part (Kitagawa) split of a pooled gap, the fixed-effects gap,
delete-one-session jackknife error bars and the robustness columns. Does not import analyst A's helper.
"""
import math
import numpy as np
from mcf.analytics import robust


def _codes(x):
    u, inv = np.unique(np.asarray(x).astype(str), return_inverse=True)
    return inv, len(u), u


def cells(sess, grp, flag, r):
    """Dense (session x group) tables of lot counts and R sums for bucket A (flag 1) and B (flag 0)."""
    si, S, su = _codes(sess)
    gi, K, gu = _codes(grp)
    f = np.asarray(flag).astype(int)
    r = np.asarray(r, float)
    out = []
    for b in (1, 0):
        k = f == b
        lin = si[k] * K + gi[k]
        out.append(np.bincount(lin, minlength=S * K).reshape(S, K).astype(float))
        out.append(np.bincount(lin, weights=r[k], minlength=S * K).reshape(S, K))
    return out + [su, gu]


def figures(nA, sA, nB, sB):
    """G, I, M, N, W, F, D from group totals; works on (K,) or (J, K) arrays (J = jackknife deletions)."""
    nA, sA, nB, sB = (np.atleast_2d(x) for x in (nA, sA, nB, sB))
    NA, NB = nA.sum(1, keepdims=True), nB.sum(1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        c = (sA.sum(1, keepdims=True) + sB.sum(1, keepdims=True)) / (NA + NB)     # re-centre R
        mA = np.where(nA > 0, sA / nA - c, 0.0)
        mB = np.where(nB > 0, sB / nB - c, 0.0)
        pA, pB = nA / NA, nB / NB
        both = (nA > 0) & (nB > 0)
        G = sA.sum(1) / NA[:, 0] - sB.sum(1) / NB[:, 0]
        I = np.where(both, (pA + pB) / 2 * (mA - mB), 0.0).sum(1)
        M = np.where(both, (mA + mB) / 2 * (pA - pB), 0.0).sum(1)
        N = np.where((nA > 0) & ~both, pA * mA, 0.0).sum(1) - np.where((nB > 0) & ~both, pB * mB, 0.0).sum(1)
        w = np.where(both, nA * nB / np.where(both, nA + nB, 1.0), 0.0)
        F = (w * (mA - mB)).sum(1) / w.sum(1)
    bad = (NA[:, 0] == 0) | (NB[:, 0] == 0)
    res = {"G": G, "I": I, "M": M, "N": N, "W": M + N, "F": F, "D": I - (M + N)}
    for k in res:
        res[k] = np.where(bad, np.nan, res[k])
    res["F"] = np.where(both.any(1), res["F"], np.nan)
    return res


def jk_se(v):
    v = v[np.isfinite(v)]
    n = len(v)
    if n < 2:
        return float("nan")
    return math.sqrt((n - 1) / n * ((v - v.mean()) ** 2).sum())


def sign_test(a, b):
    n = a + b
    if n == 0:
        return float("nan")
    k = min(a, b)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def split(sess, grp, flag, r, paired=False, min_a=10, min_b=10):
    """One level of the split. Returns point figures, jackknife t, w/o best day / top 2 days, tally, V, counts."""
    nA, sA, nB, sB, su, gu = cells(sess, grp, flag, r)
    live = (nA.sum(1) + nB.sum(1)) > 0
    nA, sA, nB, sB = nA[live], sA[live], nB[live], sB[live]
    tA, tSA, tB, tSB = nA.sum(0), sA.sum(0), nB.sum(0), sB.sum(0)
    full = {k: float(v[0]) for k, v in figures(tA, tSA, tB, tSB).items()}
    jk = figures(tA - nA, tSA - sA, tB - nB, tSB - sB)
    out = {"n_sessions": int(live.sum()), "lots_A": int(tA.sum()), "lots_B": int(tB.sum()),
           "sessions_A": int((nA.sum(1) > 0).sum()), "sessions_B": int((nB.sum(1) > 0).sum()),
           "identity_err": abs(full["I"] + full["M"] + full["N"] - full["G"])}
    for k in ("G", "I", "M", "N", "W", "F", "D"):
        se = jk_se(jk[k])
        out[k] = full[k]
        out["se_" + k] = se
        out["t_" + k] = full[k] / se if se and se > 0 else float("nan")
    # w/o best day, w/o top 2 days (greedy), for G, I, F
    for k in ("G", "I", "F"):
        sg = 1.0 if full[k] >= 0 else -1.0
        v = np.where(np.isfinite(jk[k]), sg * jk[k], np.inf)
        i1 = int(np.argmin(v))
        wo1 = float(jk[k][i1])
        jk2 = figures(tA - nA[i1] - nA, tSA - sA[i1] - sA, tB - nB[i1] - nB, tSB - sB[i1] - sB)[k]
        v2 = np.where(np.isfinite(jk2), sg * jk2, np.inf)
        v2[i1] = np.inf
        wo2 = float(jk2[int(np.argmin(v2))])
        out["wo1_" + k], out["wo2_" + k] = wo1, wo2
        out["bestday_" + k] = str(su[live][i1])
        out["bestshare_" + k] = 1 - wo1 / full[k] if full[k] != 0 else float("nan")
    # groups
    both = (tA > 0) & (tB > 0)
    ge = (tA >= min_a) & (tB >= min_b)
    with np.errstate(divide="ignore", invalid="ignore"):
        d = tSA / tA - tSB / tB
    up, dn = int((d[ge] > 0).sum()), int((d[ge] < 0).sum())
    Ntot = tA.sum() + tB.sum()
    p = tA.sum() / Ntot
    ng = tA + tB
    with np.errstate(divide="ignore", invalid="ignore"):
        pg = np.where(ng > 0, tA / ng, 0.0)
    between = (ng * (pg - p) ** 2).sum() / Ntot
    out.update(groups=int((ng > 0).sum()), overlap=int(both.sum()), A_only=int(((tA > 0) & ~both).sum()),
               B_only=int(((tB > 0) & ~both).sum()), lots_overlap=int(ng[both].sum()),
               ge10=int(ge.sum()), lots_ge10=int(ng[ge].sum()), share_ge10=float(ng[ge].sum() / Ntot),
               sessions_ge10=int(((nA[:, ge].sum(1) + nB[:, ge].sum(1)) > 0).sum()),
               tally_up=up, tally_dn=dn, sign_p=sign_test(up, dn),
               V=float(1 - between / (p * (1 - p))) if 0 < p < 1 else float("nan"))
    if paired:
        for k in ("G", "F"):
            per = figures(nA, sA, nB, sB)[k]
            per = per[np.isfinite(per)]
            out["paired_n_" + k] = int(len(per))
            out["paired_t_" + k] = robust.day_t(per.tolist())
            out["paired_mean_" + k] = float(per.mean()) if len(per) else float("nan")
    return out


def rob(date, r):
    """Standard columns for one bucket: lots, sessions, avg R, w/o best day, best-day share, day t, w/o top 2 days."""
    date, r = np.asarray(date).astype(str), np.asarray(r, float)
    if not len(r):
        return {"lots": 0, "sessions": 0}
    days = {}
    for d, x in zip(date, r):
        a = days.setdefault(d, [0, 0.0])
        a[0] += 1
        a[1] += x
    tot = sum(v[1] for v in days.values())
    best = max(v[1] for v in days.values())
    return {"lots": len(r), "sessions": len(days), "avg": tot / len(r), "wo_best": robust.wo_top_days(days, 1),
            "best_share": best / tot if tot > 0 else None, "day_t": robust.day_t_daily(days),
            "wo_top2": robust.wo_top_days(days, 2)}


def fe_regression(grp, flag, r):
    """Independent check for T6: least squares of R on the flag plus one dummy per group (groups with one bucket only
    carry no information on the flag and are kept as dummies)."""
    gi, K, _ = _codes(grp)
    X = np.zeros((len(gi), K + 1))
    X[np.arange(len(gi)), gi] = 1.0
    X[:, K] = np.asarray(flag, float)
    return float(np.linalg.lstsq(X, np.asarray(r, float), rcond=None)[0][K])
