"""B22 power numbers and planted-effect check (PREREG section 6). python power.py -> scratch panel/power.md + panel/power.json
NOTHING here scores an outcome: the standard deviations of the morning move (m*) and the afternoon move (a*) are taken separately,
from BEFORE rows; the test code is run only on afternoons that were moved to other dates as whole days (so any real link to the
morning is broken), with or without a planted effect. The real slope is never computed. Educational only - not financial advice."""
import json, math, sys
import numpy as np, pandas as pd, lib
D = lib.D; Z_HOLM, Z_UN = 2.24 + 0.84, 1.645 + 0.84
NCDF = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))


def design(name):
    """Rows of one event design with columns g (1 treated / 0 control) and after (1 / 0). News days are out."""
    p = pd.read_parquet(D + "/panel/panel.parquet"); lib.guard_dates(p.date); p = p[p.news_day == 0]
    tt = p.weekday.isin([1, 3]) & (p.month_end == 0) & (p.holiday_week == 0)
    if name == "C01": d = p[(p.block == "S") & p.wave.isin([0, 1]) & p.period.isin(["BEFORE", "AFTER"])].assign(g=lambda x: x.treated, after=lambda x: (x.period == "AFTER").astype(int))
    elif name == "C03": d = p[(p.block == "S") & p.wave.isin([0, 2]) & p.period_w2.isin(["BEFORE", "AFTER"])].assign(g=lambda x: x.treated, after=lambda x: (x.period_w2 == "AFTER").astype(int))
    elif name == "C07": d = p[(p.block == "E") & (p.wave == 1) & tt].assign(g=lambda x: x.treated, after=lambda x: x.post)
    elif name == "C08": d = p[(p.block == "E") & (p.wave == 2) & tt].assign(g=lambda x: x.treated, after=lambda x: x.post)
    elif name == "C16":      # within-name: Wednesday (g=1) against Tuesday / Thursday (g=0), GLD SLV TLT USO UNG
        d = p[(p.block == "C") & p.period.isin(["BEFORE", "AFTER"]) & p.weekday.isin([1, 2, 3]) & (p.month_end == 0) & (p.holiday_week == 0)].assign(g=lambda x: (x.weekday == 2).astype(int), after=lambda x: x.post)
    elif name == "C10":      # no "before": non-third Fridays (after=1) against Monday..Thursday (after=0); weeklies (g=1) against monthly-only (g=0)
        d = p[(p.block == "W") & (p.pair_active == 1) & (p.third_friday == 0) & (p.holiday_week == 0)].assign(g=lambda x: x.treated, after=lambda x: (x.weekday == 4).astype(int))
    return d[["date", "symbol", "g", "after", "m_star", "a_star", "a_h", "r_unit_bp"]].reset_index(drop=True)


def power(name, d):
    """PREREG formula. s_m, s_a, rho from the BEFORE rows, all groups pooled (C10 has no before: its 2024 rows stand in)."""
    b = d[d.after == 0] if name != "C10" else d[d.date <= "2024-10-31"]
    s_m, s_a = float(b.m_star.std()), float(b.a_star.std()); c = b.pivot_table(index="date", columns="symbol", values="a_star").corr(min_periods=30).values
    rho = float(np.nanmean(c[~np.eye(len(c), dtype=bool)])) if len(c) > 1 else 0.0; cells = {}; se2 = 0
    for (g, a), q in d.groupby(["g", "after"]):
        Dn = q.date.nunique(); k = len(q) / Dn; DE = 1 + (k - 1) * rho; se = s_a / (s_m * math.sqrt(Dn * k / DE)); se2 += se * se
        cells[f"{'treated' if g else 'control'}_{'after' if a else 'before'}"] = dict(rows=len(q), days=Dn, names_per_day=round(k, 2), design_effect=round(DE, 2), se_cell=round(se, 4),
                                                                                     n_050=int((q.m_star.abs() >= 0.5).sum()), n_075=int((q.m_star.abs() >= 0.75).sum()), n_100=int((q.m_star.abs() >= 1).sum()))
    se = math.sqrt(se2); return dict(s_m=round(s_m, 4), s_a=round(s_a, 4), rho=round(rho, 3), cells=cells, se_did=round(se, 4), mde_holm=round(Z_HOLM * se, 4), mde_unadj=round(Z_UN * se, 4), underpowered=bool(Z_HOLM * se > 0.10))


def fade_power(d):
    """Fade MDE (C02-style): rows with |m*| >= 0.5. The size of the afternoon move is used, never its sign against the morning."""
    q = d[d.m_star.abs() >= 0.5]; b = q[q.after == 0]; out = {}
    for unit, v in (("bp", b.a_h), ("R", b.a_h / b.r_unit_bp)):
        sd = float(np.sqrt((v ** 2).mean())); Da, Db = q[(q.g == 1) & (q.after == 1)].date.nunique(), q[(q.g == 1) & (q.after == 0)].date.nunique()
        out[unit] = dict(sd_row=round(sd, 3), days_treated_after=Da, days_treated_before=Db, mde_holm_did=round(2 * Z_HOLM * sd * math.sqrt(1 / Da + 1 / Db), 3), mde_unadj_did=round(2 * Z_UN * sd * math.sqrt(1 / Da + 1 / Db), 3))
    return out


def did(d, y):
    """Slope DiD = (b treated after - b treated before) - (b control after - b control before), one intercept and one slope per cell,
    standard error clustered by day. Returns (estimate, se)."""
    cell = (2 * d.g + d.after).values; x = d.m_star.values.astype(float); w = np.array([1.0, -1.0, -1.0, 1.0])[cell]       # control-before +, control-after -, treated-before -, treated-after +
    est = 0.0; u = np.zeros(len(d))
    for c in range(4):
        k = cell == c; xc = x[k] - x[k].mean(); yc = y[k] - y[k].mean(); sxx = xc @ xc; b = xc @ yc / sxx; est += w[k][0] * b; u[k] = w[k][0] * xc * (yc - b * xc) / sxx
    g = pd.Series(u).groupby(d.date.values).sum().values; G = len(g); return est, math.sqrt(G / (G - 1) * (g @ g))


def label_p(d, y, n_t, draws=5000, seed=22):
    """Few-names check: 'treated' given to n_t random names; share of draws with a DiD at or below the real one."""
    x = d.m_star.values.astype(float); names = sorted(d.symbol.unique()); ni = d.symbol.map({s: i for i, s in enumerate(names)}).values; S = np.zeros((2, len(names), 5))
    for a in (0, 1):
        k = d.after.values == a
        for j, v in enumerate((np.ones(k.sum()), x[k], y[k], x[k] * x[k], x[k] * y[k])): S[a, :, j] = np.bincount(ni[k], v, len(names))
    def slopes(Zm):                                                                                                          # Zm: draws x names (0/1)
        out = []
        for a in (0, 1):
            T = Zm @ S[a]; out.append((T[:, 4] - T[:, 1] * T[:, 2] / T[:, 0]) / (T[:, 3] - T[:, 1] ** 2 / T[:, 0]))
        return out[1] - out[0]
    real = np.array([[float(d.g[d.symbol == s].iloc[0]) for s in names]]); val = lambda Zm: slopes(Zm) - slopes(1 - Zm)
    rng = np.random.default_rng(seed); Zm = np.zeros((draws, len(names))); [Zm.__setitem__((i, rng.choice(len(names), n_t, replace=False)), 1) for i in range(draws)]
    return float((val(Zm) <= val(real)[0] + 1e-12).mean())


def moved(d, rng):
    """Afternoons moved to other dates as whole days inside each period (keeps what names share within a day, breaks any link to the morning)."""
    A = d.pivot_table(index="date", columns="symbol", values="a_star"); per = d.groupby("date").after.first().reindex(A.index).values; B = A.copy()
    for a in (0, 1):
        ix = np.flatnonzero(per == a); B.iloc[ix] = A.iloc[rng.permutation(ix)].values
    y = B.stack().rename("y").reset_index().dropna(); return d.merge(y, on=["date", "symbol"], how="inner")


def planted(name, d, mde, draws=200, labels=None):
    rng = np.random.default_rng(22); out = dict(null=[], plant=[], null_lab=[], plant_lab=[], est_null=[], se_null=[], est_plant=[])
    for r in range(draws):
        q = moved(d, rng)
        for tag, add in (("null", 0.0), ("plant", mde)):
            y = (q.y - add * q.m_star * ((q.g == 1) & (q.after == 1))).clip(-3, 3).values; est, se = did(q, y); p = NCDF(est / se); out[tag].append(p < 0.05); out["est_" + tag].append(est)
            if tag == "null": out["se_null"].append(se)
            if labels: out[tag + "_lab"].append(max(p, label_p(q, y, labels, 2000, 22 + r)) < 0.05)
    res = dict(mde_planted=mde, draws=draws, flag_rate_null=float(np.mean(out["null"])), flag_rate_planted=float(np.mean(out["plant"])), mean_est_null=float(np.mean(out["est_null"])), sd_est_null=float(np.std(out["est_null"], ddof=1)),
               mean_clustered_se=float(np.mean(out["se_null"])), mean_est_planted=float(np.mean(out["est_plant"])))
    if labels: res.update(flag_rate_null_with_label_p=float(np.mean(out["null_lab"])), flag_rate_planted_with_label_p=float(np.mean(out["plant_lab"])))
    return {k: round(v, 4) if isinstance(v, float) else v for k, v in res.items()}


def main():
    R = {}
    for name, lab in (("C01", 8), ("C03", 3), ("C07", None), ("C08", None), ("C16", None), ("C10", None)):
        d = design(name); assert set(d.groupby(["g", "after"]).size().index) == {(0, 0), (0, 1), (1, 0), (1, 1)}; R[name] = dict(power=power(name, d))
        if name in ("C01", "C03"): R[name]["fade"] = fade_power(d)
        if name != "C10":       # C10 has no before / after periods to move days within
            mde = R[name]["power"]["mde_holm"]; R[name]["planted"] = planted(name, d, mde, 200, lab)
            R[name]["empirical_mde_holm"] = round(Z_HOLM * R[name]["planted"]["sd_est_null"], 4); R[name]["empirical_mde_unadj"] = round(Z_UN * R[name]["planted"]["sd_est_null"], 4)
        print(name, json.dumps(R[name]), flush=True)
    # trade-grid counts (counts only): rows and days at each threshold, FIT and CONFIRM
    p = pd.read_parquet(D + "/panel/panel.parquet"); g = p[(p.grid == 1) & (p.news_day == 0)]; T = []
    for (bl, fc), q in g.groupby(["block", "fit_confirm"]):
        for thr in (0.5, 0.75, 1.0):
            k = q[q.m_star.abs() >= thr]; T.append(dict(universe="stocks" if bl == "S" else "ETFs", period=fc, threshold=thr, rows=len(k), days=k.date.nunique(), symbols=k.symbol.nunique(), median_cost_bp=round(float((k.cost_bp + k.cost_hedge_bp).median()), 2),
                                                      median_cost_R=round(float(((k.cost_bp + k.cost_hedge_bp) / k.r_unit_bp).median()), 3)))
    R["grid_counts"] = T; json.dump(R, open(D + "/panel/power.json", "w"), indent=1); print(pd.DataFrame(T).to_string())


if __name__ == "__main__": main()
