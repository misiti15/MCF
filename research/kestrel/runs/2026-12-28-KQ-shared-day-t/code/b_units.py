"""KQ-02 analyst B: closed-form side of prereg section 3 for all 340 eligible unit-windows.
(a) lot t, (b) setup-day t, (c) day t, (e) two-way cluster t, (f1) CR1 + t(D-1) + G_eff, (f2) wild cluster bootstrap-t
(theta_lot and theta_day), plus analytic inflation numbers. Source: Live, R after LR8 costs (raw R only).
Educational only - not financial advice."""
import numpy as np, pandas as pd, os, itertools
from b_common import *

SEED_F2, B_F2 = 2026122806, 9999


def sd1(x):
    return float(np.std(x, ddof=1)) if len(x) > 1 else np.nan


def unit_stats(x, W_sess, sess_index):
    """x: lots of the unit (date, setup, r). W_sess: (B, window sessions) Rademacher matrix; sess_index: date -> col."""
    r = x.r.values
    N = len(r)
    gd = x.groupby("date").r.agg(["size", "sum"])
    n_d, T_d = gd["size"].values.astype(float), gd["sum"].values
    D = len(gd)
    cell = x.groupby(["date", "setup"]).r.agg(["size", "sum"]).reset_index()
    m_sd = (cell["sum"] / cell["size"]).values
    C = len(cell)
    S = x.setup.nunique()
    m_d = T_d / n_d
    th_lot, th_cell, th_day = T_d.sum() / N, m_sd.mean(), m_d.mean()
    se_lot = sd1(r) / np.sqrt(N)
    se_cell = sd1(m_sd) / np.sqrt(C) if S > 1 else np.nan
    se_dayw = sd1(m_d) / np.sqrt(D)
    # (f1) CR1 session-clustered SE of theta_lot
    u_d = T_d - th_lot * n_d
    se_day = np.sqrt(D / (D - 1) * (u_d ** 2).sum()) / N
    g_eff = N ** 2 / (n_d ** 2).sum()
    # session-clustered SE of theta_cell (prereg formula in (d))
    cell["e"] = m_sd - th_cell
    e_d = cell.groupby("date").e.sum().values
    se_cellclu = np.sqrt(D / (D - 1) * (e_d ** 2).sum()) / C
    # cell-clustered CR1 SE of theta_lot (SOURCES recipe 2 "SE_cell")
    u_c = cell["sum"].values - th_lot * cell["size"].values
    v_cell = C / (C - 1) * (u_c ** 2).sum() / N ** 2 if C > 1 else np.nan
    out = dict(N=N, D=D, C=C, S=S, theta_lot=th_lot, theta_cell=th_cell, theta_day=th_day,
               se_lot=se_lot, se_cell=se_cell, se_dayw=se_dayw, se_day_cr1=se_day, se_cell_sessclu=se_cellclu,
               se_lot_cellclu=np.sqrt(v_cell) if C > 1 else np.nan, g_eff=g_eff,
               t_a=th_lot / se_lot, t_b=th_cell / se_cell if S > 1 else np.nan, t_c=th_day / se_dayw,
               t_f1=th_lot / se_day, t_cell_sessclu=th_cell / se_cellclu)
    df = D - 1
    out["crit_tD1"] = t_crit(df)
    out["p_a_norm"] = t_p2(out["t_a"], 1e9)
    out["p_b_norm"] = t_p2(out["t_b"], 1e9) if S > 1 else np.nan
    out["p_c_tD1"] = t_p2(out["t_c"], df)
    out["p_f1_tD1"] = t_p2(out["t_f1"], df)
    # (e) two-way cluster (session, setup, cell)
    if S >= 2:
        us = x.assign(u=r - th_lot).groupby("setup").u.sum().values
        v_sess = D / (D - 1) * (u_d ** 2).sum() / N ** 2
        v_setup = S / (S - 1) * (us ** 2).sum() / N ** 2
        v2 = v_sess + v_setup - v_cell
        flag = int(v_setup < v_cell or v2 <= 0)
        se2 = se_day if flag else np.sqrt(v2)
        df2 = min(D, S) - 1
        out.update(se_setup_clu=np.sqrt(v_setup), se_2way=se2, e_flag_fallback=flag, t_e=th_lot / se2, df_e=df2,
                   p_e=t_p2(th_lot / se2, df2), crit_e=t_crit(df2), v2_raw=v2)
    # (f2) wild cluster bootstrap-t, null imposed, Rademacher per session
    if D <= 17:
        Wm = np.array(list(itertools.product((-1.0, 1.0), repeat=D)))
        mode = f"all 2^{D}"
    else:
        Wm = W_sess[:, [sess_index[d] for d in gd.index]]
        mode = f"{B_F2} draws"
    A = Wm @ T_d
    ths = A / N
    ss = (T_d ** 2).sum() - 2 * ths * (Wm @ (T_d * n_d)) + ths ** 2 * (n_d ** 2).sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        ts = ths / (np.sqrt(D / (D - 1) * ss) / N)
    ok = np.isfinite(ts)
    out["p_f2_lot"] = float((np.abs(ts[ok]) >= abs(out["t_f1"]) - 1e-12).mean())
    out["c95_f2_lot"] = float(np.quantile(np.abs(ts[ok]), 0.95))
    mb = (Wm @ m_d) / D
    var = ((m_d ** 2).sum() - D * mb ** 2) / (D - 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        td = mb / np.sqrt(var / D)
    ok = np.isfinite(td)
    out["p_f2_day"] = float((np.abs(td[ok]) >= abs(out["t_c"]) - 1e-12).mean())
    out["c95_f2_day"] = float(np.quantile(np.abs(td[ok]), 0.95))
    out["f2_mode"] = mode
    # analytic inflation numbers
    out["IRa_analytic"] = se_day / se_lot                       # SE_day(CR1) / SE_lot        (same estimator theta_lot)
    out["IRb_analytic"] = se_cellclu / se_cell if S > 1 else np.nan   # session-clustered / naive, theta_cell
    out["IRc_analytic_cr1"] = 1.0                                # CR1 on theta_day == SE_dayw (identity)
    out["moulton_day_over_cellclu"] = se_day / out["se_lot_cellclu"]  # recipe 2: SE_day / cell-clustered SE (theta_lot)
    out["moulton_cellclu_over_lot"] = out["se_lot_cellclu"] / se_lot
    # "what an L=1 day bootstrap should return" (plug-in variance without D/(D-1); exact for theta_day when all
    # window sessions are active, linearised for the ratio estimators)
    k = np.sqrt((D - 1) / D)
    out["IRa_boot_expected"] = out["IRa_analytic"] * k
    out["IRb_boot_expected"] = out["IRb_analytic"] * k if S > 1 else np.nan
    out["IRc_boot_expected"] = k
    # design effect (lot level) for sqrt(deff)
    msb = (n_d * (m_d - th_lot) ** 2).sum() / (D - 1)
    msw = ((r ** 2).sum() - (T_d ** 2 / n_d).sum()) / (N - D)
    n0 = (N - (n_d ** 2).sum() / N) / (D - 1)
    rho = (msb - msw) / (msb + (n0 - 1) * msw)
    deff = 1 + ((n_d ** 2).sum() / N - 1) * rho
    out.update(icc_lot=rho, deff_lot=deff, sqrt_deff_lot=np.sqrt(deff) if deff > 0 else np.nan)
    if S > 1:
        cd = cell.groupby("date").size().values.astype(float)
        mc = cell.assign(m=m_sd).groupby("date").m.mean().values
        msb = (cd * (mc - th_cell) ** 2).sum() / (D - 1)
        msw = ((m_sd ** 2).sum() - (cd * mc ** 2).sum()) / (C - D) if C > D else np.nan
        n0 = (C - (cd ** 2).sum() / C) / (D - 1)
        rho = (msb - msw) / (msb + (n0 - 1) * msw)
        deff = 1 + ((cd ** 2).sum() / C - 1) * rho
        out.update(icc_cell=rho, deff_cell=deff, sqrt_deff_cell=np.sqrt(deff) if deff > 0 else np.nan)
    # stat line (robust.py definitions)
    order = np.argsort(-T_d, kind="stable")
    b = order[0]
    tot = T_d.sum()
    out["avg_wo_best_day"] = (tot - T_d[b]) / (N - n_d[b]) if N > n_d[b] else np.nan
    out["best_day_share"] = T_d[b] / tot if tot > 0 else np.nan
    out["avg_wo_top2_days"] = (tot - T_d[order[:2]].sum()) / (N - n_d[order[:2]].sum()) if D > 2 else np.nan
    return out


def main():
    L = load_lots()
    U = pd.read_csv(os.path.join(DATA, "prereg_units.csv"))
    U = U[U.eligible == 1]
    rows = []
    for (pop, w), uu in U.groupby(["population", "window"], sort=False):
        Y = popwin(L, pop, w)
        sess = sorted(Y.date.unique())
        W = np.random.default_rng(SEED_F2).choice((-1.0, 1.0), size=(B_F2, len(sess)))
        si = {d: i for i, d in enumerate(sess)}
        for r in uu.itertuples():
            x = Y[unit_mask(Y, r.unit_class, r.unit)]
            o = unit_stats(x, W, si)
            assert (o["N"], o["D"], o["S"]) == (r.n_lots, r.active_sessions, r.n_setups)
            rows.append(dict(population=pop, window=w, unit_class=r.unit_class, unit=r.unit,
                             window_sessions=len(sess), **o))
    R = pd.DataFrame(rows)
    R.to_csv(os.path.join(RES, "b_units.csv"), index=False, float_format="%.6g")
    print("rows", len(R))
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    h = R[R.unit_class.isin(["BOOK", "SIDE"])]
    print(h[["population", "window", "unit", "N", "D", "S", "theta_lot", "theta_cell", "theta_day", "t_a", "t_b", "t_c",
             "t_f1", "t_e", "IRa_analytic", "IRb_analytic", "sqrt_deff_lot", "sqrt_deff_cell", "g_eff"]].round(3).to_string())
    print(h[["population", "window", "unit", "crit_tD1", "p_c_tD1", "p_f1_tD1", "p_f2_lot", "p_f2_day", "c95_f2_lot",
             "c95_f2_day", "p_e", "df_e", "e_flag_fallback", "se_2way", "se_day_cr1", "se_setup_clu", "se_lot_cellclu"]].round(4).to_string())


if __name__ == "__main__":
    main()
