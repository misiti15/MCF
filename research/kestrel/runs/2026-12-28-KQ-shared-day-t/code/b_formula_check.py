"""KQ-02 analyst B: formula check of the session-clustered (CR1), two-way and Driscoll-Kraay SEs and of the t(D-1)
p-values against open implementations (statsmodels cluster / two-way / groupsum-HAC covariance, scipy.stats.t).
Needs statsmodels + scipy on PYTHONPATH (installed OUTSIDE the repo: pip install --target <scratch>/pylib).
Source: Live, R after LR8 costs. Educational only - not financial advice."""
import numpy as np, pandas as pd, os
import statsmodels, scipy
import statsmodels.api as sm
from scipy import stats
from b_common import *
from b_icc_meff_dk import dk

L = load_lots()
Bu = pd.read_csv(os.path.join(RES, "b_units.csv"))
rows = []
for pop, w, unit in (("arena", "ALL", "book"), ("arena", "PRE", "book"), ("arena", "POST", "book"), ("arena", "ALL", "long"),
                     ("arena", "ALL", "short"), ("graveyard", "ALL", "book")):
    Y = popwin(L, pop, w)
    x = Y if unit == "book" else Y[Y.side == unit]
    mine = Bu[(Bu.population == pop) & (Bu.window == w) & (Bu.unit == unit)].iloc[0]
    y = x.r.values; X = np.ones((len(y), 1))
    gs = pd.factorize(x.date)[0]; gu = pd.factorize(x.setup)[0]
    f1 = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": gs})
    f2 = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": np.column_stack([gs, gu])})
    fs = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": gu})
    fc = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(x.date + "|" + x.setup)[0]})
    f0 = sm.OLS(y, X).fit()
    sess = sorted(Y.date.unique())
    order = np.argsort(pd.factorize(x.date, sort=True)[0], kind="stable")
    tix = pd.factorize(x.date, sort=True)[0][order]
    fd = sm.OLS(y[order], X[order]).fit(cov_type="nw-groupsum", cov_kwds={"time": tix, "maxlags": 3,
                                                                      "use_correction": False})
    d = dk(x, "r", sess)
    def add(name, a, b):
        rows.append(dict(population=pop, window=w, unit=unit, quantity=name, analyst_B=a, open_impl=b,
                         rel_diff=(a - b) / b))
    add("SE_lot (OLS nonrobust)", mine.se_lot, f0.bse[0])
    add("SE_day CR1 (cluster by session)", mine.se_day_cr1, f1.bse[0])
    add("SE cluster by setup", mine.se_setup_clu, fs.bse[0])
    add("SE cluster by cell", mine.se_lot_cellclu, fc.bse[0])
    add("SE two-way (unflagged formula sqrt(V))", np.sqrt(mine.v2_raw) if mine.v2_raw > 0 else np.nan, f2.bse[0])
    add("SE Driscoll-Kraay m=3 (no small-sample factor)", d["se_dk"], fd.bse[0])
    add("p t(D-1) of t_f1", mine.p_f1_tD1, 2 * stats.t.sf(abs(mine.t_f1), mine.D - 1))
    add("5% line t(D-1)", mine.crit_tD1, stats.t.ppf(0.975, mine.D - 1))
R = pd.DataFrame(rows)
R["versions"] = f"statsmodels {statsmodels.__version__}, scipy {scipy.__version__}"
R.to_csv(os.path.join(RES, "b_formula_check.csv"), index=False, float_format="%.8g")
pd.set_option("display.width", 220)
print(R.drop(columns="versions").to_string())
print("max |rel diff|", R.rel_diff.abs().max())
