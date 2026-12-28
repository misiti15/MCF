"""KQ-02 analyst B: pairwise daily correlations between setups (prereg section 4), P1 and P2, raw and market-adjusted R,
all splits, day-bootstrap band (B = 2,000, seed 2026122811) and no-link permutation reference (200, seed 2026122812).
Source: Live / Live, resampled sessions; R after LR8 costs. Educational only - not financial advice."""
import numpy as np, pandas as pd, os, sys
from b_common import *

B_BOOT, SEED_BOOT, N_PERM, SEED_PERM = 2000, 2026122811, 200, 2026122812
MIN_DISTINCT = 5   # analyst choice: a pair counts in a bootstrap draw with >= 5 distinct sessions in its mask


def wcorr(Mk, Xi, Xj, Cw):
    """weighted Pearson per pair (rows) per draw (cols of Cw: D x B session multiplicities)."""
    n = Mk @ Cw
    sx, sy = (Mk * Xi) @ Cw, (Mk * Xj) @ Cw
    sxx, syy, sxy = (Mk * Xi * Xi) @ Cw, (Mk * Xj * Xj) @ Cw, (Mk * Xi * Xj) @ Cw
    with np.errstate(divide="ignore", invalid="ignore"):
        vx, vy = sxx - sx * sx / n, syy - sy * sy / n
        r = (sxy - sx * sy / n) / np.sqrt(vx * vy)
        r[(vx <= 1e-12) | (vy <= 1e-12) | (n < 3)] = np.nan
    return r


def build(Y, basis, w):
    col = "r" if basis == "raw" else "r_adjb"
    sess = sorted(Y.date.unique()); D = len(sess)
    g = Y.groupby(["setup", "date"])[col].agg(["size", "sum"]).reset_index()
    setups = sorted(g.setup.unique()); S = len(setups)
    si = pd.Series(range(S), index=setups); di = pd.Series(range(D), index=sess)
    A = np.zeros((S, D), bool); T = np.zeros((S, D)); M = np.zeros((S, D))
    ii, jj = si[g.setup].values, di[g.date].values
    A[ii, jj] = True; T[ii, jj] = g["sum"].values; M[ii, jj] = (g["sum"] / g["size"]).values
    return setups, sess, A, T, M


def pair_sets(A, T, M, minsh):
    S, D = A.shape
    iu, ju = np.triu_indices(S, 1)
    first = A.argmax(1); last = D - 1 - A[:, ::-1].argmax(1)
    # P1: both traded
    sh = (A[iu] & A[ju])
    k1 = sh.sum(1) >= minsh
    P1 = (iu[k1], ju[k1], sh[k1].astype(float), M)
    # P2: zero-filled totals between later first day and earlier last day
    a, b = np.maximum(first[iu], first[ju]), np.minimum(last[iu], last[ju])
    idx = np.arange(D)[None, :]
    span = (idx >= a[:, None]) & (idx <= b[:, None])
    k2 = (span.sum(1) >= minsh) & ((span & A[iu]).sum(1) >= 8) & ((span & A[ju]).sum(1) >= 8)
    P2 = (iu[k2], ju[k2], span[k2].astype(float), T)
    return P1, P2, first, last


def split_masks(i, j, meta):
    fam, fg, side, cp = (meta[c].values for c in ("family", "family_group", "side", "copy_of"))
    sf, sg = fam[i] == fam[j], fg[i] == fg[j]
    si, sj = side[i], side[j]
    return {
        "all": np.ones(len(i), bool),
        "within_family": sf,
        "within_family_group": sg,
        "same_group_other_family": sg & ~sf,
        "across_groups": ~sg,
        "same_side_long_long": (si == "long") & (sj == "long"),
        "same_side_short_short": (si == "short") & (sj == "short"),
        "opposite_side": ((si == "long") & (sj == "short")) | ((si == "short") & (sj == "long")),
        "parent_copy": cp[i] == cp[j],
    }


def run(pop, w, basis, L, meta_all):
    Y = popwin(L, pop, w)
    setups, sess, A, T, M = build(Y, basis, w)
    S, D = A.shape
    minsh = 10 if w == "POST" else 15
    meta = meta_all[meta_all.pool == pop].set_index("setup").loc[setups]
    P1, P2, first, last = pair_sets(A, T, M, minsh)
    rng_b = np.random.default_rng(SEED_BOOT)
    draws = rng_b.integers(0, D, size=(B_BOOT, D))
    Cw = np.zeros((D, B_BOOT))
    for b in range(B_BOOT):
        Cw[:, b] = np.bincount(draws[b], minlength=D)
    Cd = (Cw > 0).astype(float)
    rows = []
    for name, (i, j, Mk, X) in (("P1", P1), ("P2", P2)):
        K = len(i)
        if K == 0:
            rows.append(dict(population=pop, window=w, basis=basis, definition=name, split="all", n_pairs=0)); continue
        Xi, Xj = X[i], X[j]
        r = wcorr(Mk, Xi, Xj, np.ones((D, 1)))[:, 0]
        sp = split_masks(i, j, meta)
        # bootstrap (chunks)
        bm = {k: np.full(B_BOOT, np.nan) for k in sp}; kept = 0.0
        for c0 in range(0, B_BOOT, 200):
            cw = Cw[:, c0:c0 + 200]
            rb = wcorr(Mk, Xi, Xj, cw)
            rb[(Mk @ Cd[:, c0:c0 + 200]) < MIN_DISTINCT] = np.nan
            kept += np.isfinite(rb[np.isfinite(r)]).sum()
            for k, mk in sp.items():
                if mk.any():
                    with np.errstate(invalid="ignore"), __import__("warnings").catch_warnings():
                        __import__("warnings").simplefilter("ignore")
                        bm[k][c0:c0 + 200] = np.nanmean(rb[mk], axis=0)
        # no-link permutation: each setup's days permuted independently
        rng_p = np.random.default_rng(SEED_PERM)
        pm = {k: np.full(N_PERM, np.nan) for k in sp}; pmed = np.full(N_PERM, np.nan)
        pshare = np.full((N_PERM, 2), np.nan)
        for p in range(N_PERM):
            Xp = X.copy()
            for s in range(S):
                if name == "P1":
                    ix = np.flatnonzero(A[s])
                else:
                    ix = np.arange(first[s], last[s] + 1)
                Xp[s, ix] = X[s, rng_p.permutation(ix)]
            rp = wcorr(Mk, Xp[i], Xp[j], np.ones((D, 1)))[:, 0]
            for k, mk in sp.items():
                if mk.any() and np.isfinite(rp[mk]).any():
                    pm[k][p] = np.nanmean(rp[mk])
            pmed[p] = np.nanmedian(rp); pshare[p] = [np.nanmean(rp > 0.3), np.nanmean(rp < -0.3)]
        for k, mk in sp.items():
            x = r[mk]; x = x[np.isfinite(x)]
            row = dict(population=pop, window=w, basis=basis, definition=name, split=k, n_setups=S, n_sessions=D,
                       n_pairs=int(mk.sum()), n_pairs_finite=len(x))
            if len(x):
                q = np.percentile(x, [5, 25, 50, 75, 95])
                row.update(mean=x.mean(), median=q[2], p5=q[0], p25=q[1], p75=q[3], p95=q[4],
                           share_gt_p30=(x > 0.3).mean(), share_lt_m30=(x < -0.3).mean(),
                           boot_lo=np.nanpercentile(bm[k], 2.5), boot_hi=np.nanpercentile(bm[k], 97.5),
                           boot_sd=np.nanstd(bm[k], ddof=1), boot_mean=np.nanmean(bm[k]),
                           nolink_mean=np.nanmean(pm[k]), nolink_p5=np.nanpercentile(pm[k], 5),
                           nolink_p95=np.nanpercentile(pm[k], 95), nolink_max=np.nanmax(pm[k]),
                           perm_p_mean_ge=(1 + np.nansum(pm[k] >= x.mean())) / (N_PERM + 1))
                if k == "all":
                    row.update(nolink_median=np.nanmean(pmed), nolink_share_gt_p30=pshare[:, 0].mean(),
                               nolink_share_lt_m30=pshare[:, 1].mean(),
                               boot_pair_kept_share=kept / (np.isfinite(r).sum() * B_BOOT))
            rows.append(row)
    return rows


if __name__ == "__main__":
    L = load_lots()
    meta = pd.read_csv(os.path.join(DATA, "setups.csv"))[["setup", "pool", "family", "family_group", "side", "copy_of"]]
    out = []
    for pop in ("arena", "graveyard"):
        for w in ("ALL", "PRE", "POST"):
            for basis in ("raw", "adj"):
                out += run(pop, w, basis, L, meta)
                print(pop, w, basis, "done", flush=True)
    R = pd.DataFrame(out)
    R.to_csv(os.path.join(RES, "b_pairs.csv"), index=False, float_format="%.5g")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 500)
    print(R[["population", "window", "basis", "definition", "split", "n_pairs", "mean", "boot_lo", "boot_hi", "nolink_mean",
             "nolink_p5", "nolink_p95", "median", "p5", "p95", "share_gt_p30", "share_lt_m30"]].round(3).to_string())
