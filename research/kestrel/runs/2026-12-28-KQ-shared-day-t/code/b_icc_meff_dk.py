"""KQ-02 analyst B: ICC / design effect (two levels, with and without the largest-|T_d| session), Meff (Nyholt, Li-Ji,
Galwey) + S_eff, and Driscoll-Kraay ratio (Bartlett, m = 3). Raw and market-adjusted R.
Source: Live, R after LR8 costs. Educational only - not financial advice."""
import numpy as np, pandas as pd, os
from b_common import *


def icc_block(x, col):
    """returns lot-level and cell-level one-way ANOVA ICC / deff with cross-checks, for lots x on column col."""
    r = x[col].values; N = len(r)
    gd = x.groupby("date")[col].agg(["size", "sum"])
    n_d, T_d = gd["size"].values.astype(float), gd["sum"].values
    D = len(gd); m_d = T_d / n_d; th = T_d.sum() / N
    msb = (n_d * (m_d - th) ** 2).sum() / (D - 1)
    msw = ((r ** 2).sum() - (T_d ** 2 / n_d).sum()) / (N - D)
    n0 = (N - (n_d ** 2).sum() / N) / (D - 1)
    rho = (msb - msw) / (msb + (n0 - 1) * msw)
    deff = 1 + ((n_d ** 2).sum() / N - 1) * rho
    se_lot = r.std(ddof=1) / np.sqrt(N)
    se_day = np.sqrt(D / (D - 1) * ((T_d - th * n_d) ** 2).sum()) / N
    lot = dict(level="lots_within_session", n_units=N, D=D, mean_per_session=N / D, size_term=(n_d ** 2).sum() / N,
               icc=rho, deff=deff, n_eff=N / deff, sqrt_deff=np.sqrt(max(deff, 0)), se_ratio=se_day / se_lot,
               se_ratio_sq=(se_day / se_lot) ** 2, deff_over_se_ratio_sq=deff / (se_day / se_lot) ** 2)
    cell = x.groupby(["date", "setup"])[col].mean().reset_index()
    m = cell[col].values; C = len(m); thc = m.mean()
    g = cell.groupby("date")[col].agg(["size", "sum"])
    c_d, s_d = g["size"].values.astype(float), g["sum"].values
    msb = (c_d * (s_d / c_d - thc) ** 2).sum() / (D - 1)
    msw = ((m ** 2).sum() - (s_d ** 2 / c_d).sum()) / (C - D)
    n0 = (C - (c_d ** 2).sum() / C) / (D - 1)
    rho = (msb - msw) / (msb + (n0 - 1) * msw)
    deff = 1 + ((c_d ** 2).sum() / C - 1) * rho
    se_c = m.std(ddof=1) / np.sqrt(C)
    se_cc = np.sqrt(D / (D - 1) * ((s_d - thc * c_d) ** 2).sum()) / C
    ce = dict(level="cells_within_session", n_units=C, D=D, mean_per_session=C / D, size_term=(c_d ** 2).sum() / C,
              icc=rho, deff=deff, n_eff=C / deff, sqrt_deff=np.sqrt(max(deff, 0)), se_ratio=se_cc / se_c,
              se_ratio_sq=(se_cc / se_c) ** 2, deff_over_se_ratio_sq=deff / (se_cc / se_c) ** 2)
    big = gd.index[np.argmax(np.abs(T_d))]
    return lot, ce, big, float(T_d[np.argmax(np.abs(T_d))])


def meff_all(Rm):
    lam = np.linalg.eigvalsh(Rm)
    lam = np.clip(lam, 0, None)
    S = len(lam)
    nyholt = 1 + (S - 1) * (1 - lam.var(ddof=1) / S)
    liji = float(((lam >= 1).astype(float) + (lam - np.floor(lam))).sum())
    galwey = np.sqrt(lam).sum() ** 2 / lam.sum()
    return nyholt, liji, galwey, lam


def dk(x, col, sess, m=3):
    N = len(x); th = x[col].sum() / N
    g = x.groupby("date")[col].agg(["size", "sum"]).reindex(sess).fillna(0.0)
    h = (g["sum"] - th * g["size"]).values
    v0 = (h ** 2).sum()
    v = v0
    ac = []
    for j in range(1, m + 1):
        cj = (h[j:] * h[:-j]).sum()
        ac.append(cj / v0)
        v += 2 * (1 - j / (m + 1)) * cj
    return dict(D_window=len(sess), D_active=int((g["size"] > 0).sum()), se_day_plain=np.sqrt(v0) / N,
                se_dk=np.sqrt(v) / N if v > 0 else np.nan, dk_ratio=np.sqrt(v / v0) if v > 0 else np.nan,
                acf1=ac[0], acf2=ac[1], acf3=ac[2], m_rule=int(np.floor(4 * (len(sess) / 100) ** (2 / 9))))


if __name__ == "__main__":
    L = load_lots()
    U = pd.read_csv(os.path.join(DATA, "prereg_units.csv")); U = U[U.eligible == 1]
    icc_rows, meff_rows, dk_rows = [], [], []
    for pop in POPS:
        for w in WIN:
            Y = popwin(L, pop, w); sess = sorted(Y.date.unique())
            for basis, col in (("raw", "r"), ("adj", "r_adjb")):
                for unit in ("book", "long", "short"):
                    x = Y if unit == "book" else Y[Y.side == unit]
                    lot, ce, big, bigT = icc_block(x, col)
                    for d in (lot, ce):
                        icc_rows.append(dict(population=pop, window=w, basis=basis, unit=unit, largest_day="kept", **d))
                    lot2, ce2, _, _ = icc_block(x[x.date != big], col)
                    for d in (lot2, ce2):
                        icc_rows.append(dict(population=pop, window=w, basis=basis, unit=unit,
                                             largest_day=f"dropped {big} (T={bigT:+.1f}R)", **d))
                    if (pop, w) in (("arena", "ALL"), ("arena", "PRE"), ("graveyard", "ALL")):
                        dk_rows.append(dict(population=pop, window=w, basis=basis, unit=unit, **dk(x, col, sess)))
                if (pop, w) in (("arena", "ALL"), ("arena", "PRE"), ("graveyard", "ALL")):
                    uu = U[(U.population == pop) & (U.window == w)]
                    for cls in ("FG_SIDE", "SETUP"):
                        ks = list(uu[uu.unit_class == cls].unit)
                        X = np.zeros((len(sess), len(ks)))
                        for k, key in enumerate(ks):
                            x = Y[unit_mask(Y, cls, key)]
                            X[:, k] = x.groupby("date")[col].sum().reindex(sess).fillna(0.0).values
                        Rm = np.corrcoef(X, rowvar=False)
                        S = len(ks); D = len(sess)
                        ny, lj, ga, lam = meff_all(Rm)
                        off = Rm[np.triu_indices(S, 1)]
                        rb = off.mean()
                        seff = S / (1 + (S - 1) * rb)
                        row = dict(population=pop, window=w, basis=basis, unit_set=cls, S=S, D=D, cap_D_minus_1=D - 1,
                                   cap_binds=int(S > D - 1), meff_nyholt=ny, meff_liji=lj, meff_galwey=ga,
                                   rho_bar=rb, rho_abs_bar=np.abs(off).mean(), S_eff=seff,
                                   top_eig=lam[-1], top_eig_share=lam[-1] / lam.sum(), eig_ge_1=int((lam >= 1).sum()),
                                   bar_sqrt2lnN_S=np.sqrt(2 * np.log(S)))
                        for nm, v in (("nyholt", ny), ("liji", lj), ("galwey", ga), ("seff", seff)):
                            row[f"bar_{nm}"] = np.sqrt(2 * np.log(v)) if v > 1 else np.nan
                        meff_rows.append(row)
    I = pd.DataFrame(icc_rows); M = pd.DataFrame(meff_rows); K = pd.DataFrame(dk_rows)
    I.to_csv(os.path.join(RES, "b_icc.csv"), index=False, float_format="%.6g")
    M.to_csv(os.path.join(RES, "b_meff.csv"), index=False, float_format="%.6g")
    K.to_csv(os.path.join(RES, "b_dk.csv"), index=False, float_format="%.6g")
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40); pd.set_option("display.max_rows", 500)
    print(I[["population", "window", "basis", "unit", "largest_day", "level", "n_units", "D", "size_term", "icc", "deff",
             "n_eff", "sqrt_deff", "se_ratio", "deff_over_se_ratio_sq"]].round(4).to_string())
    print(M.round(3).to_string()); print(K.round(4).to_string())
    print("rows", len(I), len(M), len(K))
