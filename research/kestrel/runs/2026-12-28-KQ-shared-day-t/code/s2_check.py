"""KQ-02 SKEPTIC 2 - independent small-K re-runs. Educational only - not financial advice.
Source: Live closed lots, R after LR8 costs (data/lots.csv.gz, dup == 0); every resampled figure is
"Live, resampled sessions". Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes);
LR8 re-costed on one basis. Arena = Testing A-H + Setup Generator as one pool; Graveyard not used here.
Own code: imports nothing from a_*, b_*, c_* or shared_day_boot. Seeds are the skeptic's own (9028xx), NOT the
registered ones: these are reproductions at reduced K / B, not registered configurations.
Usage: python code/s2_check.py   (about 1-2 minutes, one process). Writes results/s2_*.csv.
"""
import os
import numpy as np
import pandas as pd

RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(RUN, "results")
NOTE = ("Rule-change note: ARENA rulebook from session 12-02 (W-ALL pools two regimes); LR8 re-costed on one basis. "
        "Live / Live, resampled sessions; R after LR8 costs. Educational only - not financial advice.")
print(NOTE)
X = pd.read_csv(os.path.join(RUN, "data", "lots.csv.gz"), usecols=["date", "graveyard", "setup", "side", "r", "dup"])
X = X[(X.dup == 0) & (X.graveyard == 0)].reset_index(drop=True)
WIN = {"ALL": ("2026-10-06", "2026-12-24"), "PRE": ("2026-10-06", "2026-12-01")}
T975 = {56: 2.003241, 39: 2.022691}
out_rows = []


def sess_stats(L):
    """Per-session rows: n lots, T total R, c cells, M sum of setup-day means, m day mean."""
    g = L.groupby("date").r.agg(n="size", T="sum")
    cell = L.groupby(["date", "setup"]).r.mean().reset_index()
    h = cell.groupby("date").r.agg(c="size", M="sum")
    S = g.join(h).sort_index()
    S["m"] = S["T"] / S["n"]
    return S, cell


def est(n, T, c, M, m, axis=0):
    """Estimators and session-clustered SEs from session rows (or weighted sums when axis = 1)."""
    D = n.shape[axis]
    N, C = n.sum(axis), c.sum(axis)
    tl, tc, td = T.sum(axis) / N, M.sum(axis) / C, m.sum(axis) / D
    e = (lambda v: v if axis == 0 else v[:, None])
    se_l = np.sqrt(D / (D - 1) * ((T - e(tl) * n) ** 2).sum(axis)) / N
    se_c = np.sqrt(D / (D - 1) * ((M - e(tc) * c) ** 2).sum(axis)) / C
    se_d = np.sqrt(((m - e(td)) ** 2).sum(axis) / (D - 1) / D)
    return tl, tc, td, se_l, se_c, se_d


def rows_at(S, idx):
    return tuple(S[k].values[idx] for k in ("n", "T", "c", "M", "m"))


for win, (a, b) in WIN.items():
    L = X[(X.date >= a) & (X.date <= b)]
    S, cell = sess_stats(L)
    D = len(S)
    n, T, c, M, m = (S[k].values for k in ("n", "T", "c", "M", "m"))
    tl, tc, td, se_l, se_c, se_d = est(n, T, c, M, m)
    N = n.sum()
    se_a = L.r.std(ddof=1) / np.sqrt(N)
    se_b = cell.r.std(ddof=1) / np.sqrt(len(cell))
    # 1. headline rebuild, plain day draw, B = 9,999, 3 own seeds
    for seed in (902801, 902802, 902803):
        rng = np.random.default_rng(seed)
        idx = rng.integers(0, D, size=(9999, D))
        r = est(*rows_at(S, idx), axis=1)
        out_rows.append(dict(block="headline_rebuild", window=win, seed=seed, sessions=D, lots=int(N),
                             IR_a=r[0].std(ddof=1) / se_a, IR_b=r[1].std(ddof=1) / se_b, IR_c=r[2].std(ddof=1) / se_d,
                             t_a=tl / se_a, t_b=tc / se_b, t_c=td / se_d, t_cr1=tl / se_l,
                             IR_a_cr1=se_l / se_a, IR_b_cl=se_c / se_b))
    print(win, "book", {k: round(v, 3) for k, v in out_rows[-1].items() if isinstance(v, float)})
    # 2. how much of H1 is one session: leave-one-session-out IR_a (closed form CR1 / naive)
    loo = []
    for d in range(D):
        k = np.arange(D) != d
        Ld = L[L.date != S.index[d]]
        r = est(n[k], T[k], c[k], M[k], m[k])
        loo.append(r[3] / (Ld.r.std(ddof=1) / np.sqrt(len(Ld))))
    loo = np.array(loo)
    u2 = (T - tl * n) ** 2
    top = np.argsort(-u2)[:3]
    print(win, "leave-one-session-out IR_a (CR1/naive): full", round(se_l / se_a, 2), "min", round(loo.min(), 2),
          "at", S.index[loo.argmin()], "median", round(np.median(loo), 2), "max", round(loo.max(), 2),
          "| top-3 sessions share of clustered variance", round(u2[top].sum() / u2.sum(), 3), list(S.index[top]))
    out_rows.append(dict(block="loo_IR_a", window=win, sessions=D, lots=int(N), IR_a_cr1=se_l / se_a,
                         loo_min=loo.min(), loo_min_date=S.index[loo.argmin()], loo_median=float(np.median(loo)),
                         loo_max=loo.max(), top3_var_share=u2[top].sum() / u2.sum(), top1_var_share=u2[top[0]] / u2.sum()))
    # 3. calibration cells re-run: PL1, PL2 (and PL3 on W-ALL) for the BOOK, K = 500, inner B = 999
    K, B = 500, 999
    tcrit = T975[D - 1]
    big = int(np.argmax(u2))
    for pl in (["PL1", "PL2", "PL3"] if win == "ALL" else ["PL1", "PL2"]):
        rw, ri = np.random.default_rng(902810 + len(pl) + ord(pl[-1])), np.random.default_rng(902820)
        rej = {t: np.zeros(K) for t in ("d_lot", "d_cell", "d_day", "c_tD", "f1_cr1", "hi_d_lot")}
        nbig = np.zeros(K)
        th = np.zeros((K, 3))
        for k in range(K):
            if pl == "PL1":
                sg = rw.integers(0, 2, size=D) * 2.0 - 1.0
                w = (n, T * sg, c, M * sg, m * sg)
                truth = (0.0, 0.0, 0.0)
                nbig[k] = sg[big]
            else:
                if pl == "PL2":
                    ix = rw.integers(0, D, size=D)
                else:  # stationary blocks, mean length 3, circular
                    ix = np.empty(D, dtype=int)
                    ix[0] = rw.integers(0, D)
                    for t in range(1, D):
                        ix[t] = rw.integers(0, D) if rw.random() < 1 / 3 else (ix[t - 1] + 1) % D
                w = rows_at(S, ix)
                truth = (tl, tc, td)
                nbig[k] = (ix == big).sum()
            o = est(*w)
            th[k] = o[:3]
            that = [(o[i] - truth[i]) / o[i + 3] for i in range(3)]
            bi = ri.integers(0, D, size=(B, D))
            r = est(*(v[bi] for v in w), axis=1)
            for i, name in enumerate(("d_lot", "d_cell", "d_day")):
                ts = np.abs((r[i] - o[i]) / r[i + 3])
                p = (1 + (ts >= abs(that[i])).sum()) / (B + 1)
                rej[name][k] = p < 0.05
            rej["hi_d_lot"][k] = rej["d_lot"][k] and that[0] > 0
            rej["c_tD"][k] = abs(that[2]) > tcrit
            rej["f1_cr1"][k] = abs(that[0]) > tcrit
        row = dict(block="calibration_rerun", window=win, placebo=pl, K=K, inner_B=B, mc_se_pt=100 * np.sqrt(.05 * .95 / K))
        for t in ("d_lot", "d_cell", "d_day", "c_tD", "f1_cr1"):
            row["size_" + t] = 100 * rej[t].mean()
        row["d_lot_too_high_pt"] = 100 * rej["hi_d_lot"].mean()
        if pl != "PL1":
            row["d_lot_size_big_session_absent"] = 100 * rej["d_lot"][nbig == 0].mean()
            row["d_lot_size_big_session_present"] = 100 * rej["d_lot"][nbig > 0].mean()
            row["share_worlds_big_absent"] = float((nbig == 0).mean())
            row["IR_a_worlds"] = th[:, 0].std(ddof=1) / se_a
            row["IR_c_worlds"] = th[:, 2].std(ddof=1) / se_d
        out_rows.append(row)
        print(win, pl, {k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)

pd.DataFrame(out_rows).round(5).to_csv(os.path.join(RES, "s2_rerun.csv"), index=False)

# 4. selection null re-run (arena W-ALL, 75 eligible setups), B = 3,000, own seed: is N1 joint, N2 independent?
a, b = WIN["ALL"]
L = X[(X.date >= a) & (X.date <= b)]
g = L.groupby("setup").agg(nl=("r", "size"), nd=("date", "nunique"))
names = sorted(g.index[(g.nl >= 30) & (g.nd >= 15)])
P = L[L.setup.isin(names)].groupby(["date", "setup"]).r.mean().unstack("setup").reindex(sorted(L.date.unique()))[names]
act = P.notna().values.astype(float)
mm = np.nan_to_num(P.values)
D, Sn = mm.shape
Dn = act.sum(0)


def tt(sm, sq, dn):
    with np.errstate(divide="ignore", invalid="ignore"):
        mu = sm / dn
        return mu / np.sqrt((sq - dn * mu ** 2) / (dn - 1) / dn)


tobs = tt(mm.sum(0), (mm ** 2).sum(0), Dn)
x = (mm - (mm.sum(0) / Dn)[None, :]) * act
Bs = 3000
rng = np.random.default_rng(902831)
idx = rng.integers(0, D, size=(Bs, D))
Cj = np.zeros((Bs, D))
np.add.at(Cj, (np.repeat(np.arange(Bs), D), idx.ravel()), 1.0)
t1 = tt(Cj @ x, Cj @ (x * x), Cj @ act)
t1[((Cj > 0).astype(float) @ act) < 8] = np.nan
t1[~np.isfinite(t1)] = np.nan
t2 = np.empty((Bs, Sn))
for s in range(Sn):                                   # own date draw per setup
    ix = rng.integers(0, D, size=(Bs, D))
    xs, as_ = x[:, s][ix], act[:, s][ix]
    t = tt(xs.sum(1), (xs * xs).sum(1), as_.sum(1))
    dist = np.array([len(set(r[q > 0])) for r, q in zip(ix, as_)])
    t[(dist < 8) | ~np.isfinite(t)] = np.nan
    t2[:, s] = t
with np.errstate(invalid="ignore"):
    c1, c2 = (t1 > 2).sum(1), (t2 > 2).sum(1)
    l1, l2 = (t1 < -2).sum(1), (t2 < -2).sum(1)
# Romano-Wolf step-down, written the slow obvious way
A = np.abs(tobs)
order = np.argsort(-A)
N1 = np.where(np.isnan(t1), -np.inf, np.abs(t1))
padj, prev = np.empty(Sn), 0.0
for rank, j in enumerate(order):
    mx = N1[:, order[rank:]].max(1)
    prev = max(prev, (1 + (mx >= A[j]).sum()) / (Bs + 1))
    padj[j] = prev
# how thin setups drive the null max |t|: which setup holds the max in each N1 draw
arg = np.nanargmax(np.where(np.isnan(t1), -np.inf, np.abs(t1)), axis=1)
thin = Dn[arg] <= 20
sel = dict(block="selection_rerun", n_setups=Sn, B=Bs, obs_gt2=int((tobs > 2).sum()), obs_lt_m2=int((tobs < -2).sum()),
           obs_max_t=tobs.max(), obs_min_t=tobs.min(), sd_gt2_N1=c1.std(ddof=1), sd_gt2_N2=c2.std(ddof=1),
           sd_ratio_gt2=c1.std(ddof=1) / c2.std(ddof=1), sd_ratio_lt_m2=l1.std(ddof=1) / l2.std(ddof=1),
           mean_gt2_N1=c1.mean(), mean_gt2_N2=c2.mean(), p_lt_m2_N1=(1 + (l1 >= (tobs < -2).sum()).sum()) / (Bs + 1),
           maxt_p95_N1=np.nanpercentile(np.nanmax(t1, 1), 95), maxt_p95_N2=np.nanpercentile(np.nanmax(t2, 1), 95),
           rw_min_adj_p=padj.min(), rw_n_below_010=int((padj < 0.10).sum()),
           share_null_max_abs_t_from_setups_le20_days=float(thin.mean()), n_setups_le20_days=int((Dn <= 20).sum()),
           single_setup_share_gt2_N1=float(np.nanmean(t1 > 2)), single_setup_share_abs_gt2_N1=float(np.nanmean(np.abs(t1) > 2)))
print("selection", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in sel.items()})
pd.DataFrame([sel]).round(5).to_csv(os.path.join(RES, "s2_selection.csv"), index=False)
# 5. PL3 block worlds for the BOOK day t only, K = 4,000 x 3 own seeds (cheap: needs only the session means)
rows = []
for win, (a, b) in WIN.items():
    mser = X[(X.date >= a) & (X.date <= b)].groupby("date").r.mean().sort_index().values
    D, td, tcrit, K = len(mser), mser.mean(), T975[len(mser) - 1], 4000
    for seed in (902841, 902842, 902843):
        rng = np.random.default_rng(seed)
        idx = np.empty((K, D), dtype=int)
        idx[:, 0] = rng.integers(0, D, K)
        for t in range(1, D):
            new = rng.random(K) < 1 / 3
            idx[:, t] = np.where(new, rng.integers(0, D, K), (idx[:, t - 1] + 1) % D)
        w = mser[idx]
        ts = (w.mean(1) - td) / (w.std(1, ddof=1) / np.sqrt(D))
        rows.append(dict(block="pl3_day_t_book", window=win, seed=seed, K=K, size_c_tD=100 * (np.abs(ts) > tcrit).mean(),
                         too_high=100 * (ts > tcrit).mean(), too_low=100 * (ts < -tcrit).mean(),
                         IR_c_block_worlds=w.mean(1).std(ddof=1) / (mser.std(ddof=1) / np.sqrt(D))))
        print(rows[-1])
pd.DataFrame(rows).round(4).to_csv(os.path.join(RES, "s2_pl3_day_t.csv"), index=False)
print("done")
