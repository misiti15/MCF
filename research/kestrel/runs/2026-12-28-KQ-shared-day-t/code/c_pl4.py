"""KQ-02 analyst C - PL4 shuffled family labels (prereg section 6). Educational only - not financial advice.
Usage: python code/c_pl4.py [K=1000]
Source: Live closed lots, arena W-ALL, R after LR8 costs. family_group labels are permuted across setups within setup
side (long / short; the 7 two-sided setups, 304 lots, are left out - they have no "same side" rest). For every
pseudo-group with >= 30 lots and >= 15 active sessions the contrast "group minus the rest of the same side" is tested
three ways at nominal 5%: Welch lot-level t; day-paired t (d_d = m_d(group) - m_d(rest), vs t(D - 1));
day bootstrap-t (B = 999) on the mean of d_d. Seed 2026122823. Writes results/c_pl4_arena_ALL.csv.
"""
import sys
import numpy as np
import pandas as pd
from scipy import stats as st
import c_common as cc

K = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
B_IN = 999
L = cc.load_lots("arena", "ALL")
dates = sorted(L.date.unique())
D = len(dates)
sd_ = L.groupby("setup").agg(ns=("side", "nunique"), side=("side", "first"), fg=("family_group", "first"))
sd_ = sd_[sd_.ns == 1]
rng = np.random.default_rng(2026122823)
mats = {}
for side in ("long", "short"):
    names = sorted(sd_.index[sd_.side == side])
    X = L[L.setup.isin(names)]
    di = X.date.map({d: i for i, d in enumerate(dates)}).values
    si = X.setup.map({s: i for i, s in enumerate(names)}).values
    n, T, Q = (np.zeros((D, len(names))) for _ in range(3))
    np.add.at(n, (di, si), 1.0)
    np.add.at(T, (di, si), X.r.values)
    np.add.at(Q, (di, si), X.r.values ** 2)
    lab, li = np.unique(sd_.loc[names, "fg"].values, return_inverse=True)
    mats[side] = (n, T, Q, li, len(lab))


def contrasts(n, T, Q, li, nl, Cb):
    G = np.zeros((len(li), nl))
    G[np.arange(len(li)), li] = 1.0
    ng, Tg, Qg = n @ G, T @ G, Q @ G
    nr, Tr, Qr = n.sum(1, keepdims=True) - ng, T.sum(1, keepdims=True) - Tg, Q.sum(1, keepdims=True) - Qg
    el = (ng.sum(0) >= 30) & ((ng > 0).sum(0) >= 15) & (nr.sum(0) >= 30)
    ng, Tg, Qg, nr, Tr, Qr = (x[:, el] for x in (ng, Tg, Qg, nr, Tr, Qr))
    with np.errstate(divide="ignore", invalid="ignore"):
        Ng, Nr = ng.sum(0), nr.sum(0)
        mg, mr = Tg.sum(0) / Ng, Tr.sum(0) / Nr
        vg, vr = (Qg.sum(0) - Ng * mg ** 2) / (Ng - 1) / Ng, (Qr.sum(0) - Nr * mr ** 2) / (Nr - 1) / Nr
        tw = (mg - mr) / np.sqrt(vg + vr)
        df = (vg + vr) ** 2 / (vg ** 2 / (Ng - 1) + vr ** 2 / (Nr - 1))
        r_w = np.where(np.abs(tw) > st.t.ppf(0.975, df), np.sign(tw), 0)
        a = ((ng > 0) & (nr > 0)).astype(float)
        d = np.where(a > 0, Tg / np.where(ng > 0, ng, 1) - Tr / np.where(nr > 0, nr, 1), 0.0)
        Dn = a.sum(0)
        md = d.sum(0) / Dn
        se = np.sqrt(((d * d).sum(0) - Dn * md ** 2) / (Dn - 1) / Dn)
        tp = md / se
        r_p = np.where(np.abs(tp) > st.t.ppf(0.975, Dn - 1), np.sign(tp), 0)
        Db = Cb @ a
        mb = (Cb @ d) / Db
        tb = np.abs((mb - md) / np.sqrt(((Cb @ (d * d)) - Db * mb ** 2) / (Db - 1) / Db))
        tb[(((Cb > 0).astype(float) @ a) < 8) | ~np.isfinite(tb)] = np.nan
        p, nv = cc.boot_p(tb, tp)
        r_b = np.where((p < 0.05) & (nv >= 200), np.sign(tp), 0)
    return r_w, r_p, r_b, int(el.sum())


rows = []
for k in range(K):
    Cb = cc.multinomial_counts(rng, B_IN, D)
    for side in ("long", "short"):
        n, T, Q, li, nl = mats[side]
        rw_, rp, rb, ng_ = contrasts(n, T, Q, rng.permutation(li), nl, Cb)
        for name, r in (("welch_lot_t", rw_), ("day_paired_t_tD", rp), ("d_boot_t_day_diff", rb)):
            rows.append(dict(world=k, side=side, test=name, groups=ng_, rej_hi=int((r > 0).sum()), rej_lo=int((r < 0).sum())))
R = pd.DataFrame(rows)
out = []
for (test,), g in R.groupby(["test"], sort=False):
    w = g.groupby("world")[["groups", "rej_hi", "rej_lo"]].sum()
    rate = (w.rej_hi + w.rej_lo) / w.groups
    tot = w.groups.sum()
    out.append(dict(population="arena", window="ALL", placebo="PL4", test=test, K=K, pseudo_groups_tested=int(tot),
                    groups_per_world=tot / K, size=(w.rej_hi.sum() + w.rej_lo.sum()) / tot,
                    size_too_high=w.rej_hi.sum() / tot, size_too_low=w.rej_lo.sum() / tot,
                    mc_se_over_worlds=rate.std(ddof=1) / np.sqrt(K),
                    share_worlds_any_reject=float(((w.rej_hi + w.rej_lo) > 0).mean())))
O = pd.DataFrame(out)
O.round(5).to_csv(f"{cc.RES}/c_pl4_arena_ALL.csv", index=False)
print(O.round(4).to_string())
# the real labels, for context only: how many real groups pass eligibility per side
for side in ("long", "short"):
    n, T, Q, li, nl = mats[side]
    print(side, "setups", n.shape[1], "labels", nl)
