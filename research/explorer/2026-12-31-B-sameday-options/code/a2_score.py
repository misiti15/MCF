"""B22 Analyst 2 - scores C11..C22 of PREREG.md, each once. Source label: "10-year bars event study" (returns from 5-minute bars, no simulator).
python a2_score.py selftest   -> sanity checks only (no real outcome is read into a result)
python a2_score.py            -> writes results/a2/*.csv
Outcome: slope of the afternoon move a* (13:00 -> 15:55) on the morning move m* (09:50 -> 13:00), both in daily ranges.
A more negative slope = more of the morning move comes back. The mechanism predicts every contrast below to be NEGATIVE.
Educational only - not financial advice."""
import json, math, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, power
OUT = lib.RES + "/a2"; NCDF = power.NCDF


def load():
    p = pd.read_parquet(lib.D + "/panel/panel.parquet"); lib.guard_dates(p.date); return p[p.news_day == 0].copy()


def contrast(d, cell, w, y=None):
    """Sum over cells of w[c] x (OLS slope of y on m* inside cell c; own intercept and slope per cell). SE clustered by day.
    Returns (estimate, se, {cell: (slope, rows, days)})."""
    x = d.m_star.values.astype(float); y = d.a_star.values.astype(float) if y is None else np.asarray(y, float); cell = np.asarray(cell); dates = d.date.values
    est = 0.0; u = np.zeros(len(d)); info = {}
    for c, wc in w.items():
        k = cell == c; xc = x[k] - x[k].mean(); yc = y[k] - y[k].mean(); sxx = xc @ xc; b = xc @ yc / sxx
        est += wc * b; u[k] = wc * xc * (yc - b * xc) / sxx; info[c] = (float(b), int(k.sum()), int(pd.unique(dates[k]).size))
    use = np.isin(cell, list(w)); g = pd.Series(u[use]).groupby(dates[use]).sum().values; G = len(g)
    return float(est), float(math.sqrt(G / (G - 1) * (g @ g))), info


def influence(d, cell, w):
    """Estimate again without the day (and then the 2 days, greedy) whose removal moves it most toward zero. Exact recomputation."""
    d = d.reset_index(drop=True); cell = np.asarray(cell); est0 = contrast(d, cell, w)[0]; out = []; keep = np.ones(len(d), bool)
    for step in (1, 2):
        best = None
        for day in pd.unique(d.date.values[keep]):
            k = keep & (d.date.values != day); e = contrast(d[k], cell[k], w)[0]; score = abs(e) if e * est0 > 0 else -abs(e)      # crossing zero counts as "most toward zero"
            if best is None or score < best[0]: best = (score, day, e)
        keep &= d.date.values != best[1]; out.append((best[1], best[2]))
    return out


def label_p_generic(d, cell_names, w, treated_names, n_t, draws=5000, seed=22):
    """Few-names check for any contrast of the form sum_c w[c] x (slope of treated names in cell-type c - slope of the other names in c).
    'Treated' is given to n_t random names; returns (p = share of draws at or below the real value, sd of the random-label values, 5% and 95% points)."""
    x = d.m_star.values.astype(float); y = d.a_star.values.astype(float); names = sorted(d.symbol.unique()); ni = d.symbol.map({s: i for i, s in enumerate(names)}).values
    cn = np.asarray(cell_names); S = {}
    for c in w:
        k = cn == c; S[c] = np.stack([np.bincount(ni[k], v, len(names)) for v in (np.ones(k.sum()), x[k], y[k], x[k] * x[k], x[k] * y[k])], axis=1)
    def val(Z):
        tot = 0
        for c, wc in w.items():
            for sgn, ZZ in ((1, Z), (-1, 1 - Z)):
                T = ZZ @ S[c]; tot = tot + sgn * wc * (T[:, 4] - T[:, 1] * T[:, 2] / T[:, 0]) / (T[:, 3] - T[:, 1] ** 2 / T[:, 0])
        return tot
    real = val(np.array([[1.0 if s in treated_names else 0.0 for s in names]]))[0]
    rng = np.random.default_rng(seed); Z = np.zeros((draws, len(names)))
    for i in range(draws): Z[i, rng.choice(len(names), n_t, replace=False)] = 1
    v = val(Z); return float((v <= real + 1e-12).mean()), float(v.std(ddof=1)), float(np.quantile(v, 0.05)), float(np.quantile(v, 0.95)), float(real)


W4 = {"g1_after": 1.0, "g1_before": -1.0, "g0_after": -1.0, "g0_before": 1.0}


def cells(d): return ("g" + d.g.astype(str) + np.where(d.after == 1, "_after", "_before")).values


# ------------------------------------------------------------------ designs (all fixed before any outcome was read)
def weekday_design(q, after):
    """Within-name weekday test for Block S: g = 1 Monday / Wednesday, 0 Tuesday / Thursday. PREREG: a Monday / Wednesday on which the name has NO expiry
    after listing is left out. Reading choice (fixed before scoring): Tuesdays / Thursdays that ARE an expiry day (holiday shifts) are left out of the comparison side."""
    q = q[q.weekday.isin([0, 1, 2, 3])].assign(after=after.loc[q.index].astype(int) if hasattr(after, "loc") else after)
    q = q.assign(g=q.weekday.isin([0, 2]).astype(int)); n0 = len(q)
    drop_noexp = (q.g == 1) & (q.after == 1) & (q.treated == 1) & (q.expiry_day == 0); drop_tt = (q.g == 0) & (q.expiry_day == 1)
    return q[~drop_noexp & ~drop_tt].reset_index(drop=True), dict(rows_in=n0, dropped_mon_wed_without_expiry=int(drop_noexp.sum()), dropped_tue_thu_with_expiry=int(drop_tt.sum()))


def designs(p):
    D = {}; S = p[p.block == "S"]
    s1 = S[S.wave.isin([0, 1]) & S.period.isin(["BEFORE", "AFTER"])]; a1 = (s1.period == "AFTER")
    D["C11"] = weekday_design(s1[s1.wave == 1], a1); D["C12"] = weekday_design(s1, a1)
    s2 = S[(S.wave == 2) & S.period_w2.isin(["BEFORE", "AFTER"])]; D["C13"] = weekday_design(s2, (s2.period_w2 == "AFTER"))
    for name, wave, syms in (("C14", 2, ["IWM"]), ("C15", 1, ["SPY", "QQQ"])):      # g = 1 Tuesday / Thursday, 0 Monday / Wednesday / Friday
        e = p[(p.block == "E") & (p.wave == wave) & p.symbol.isin(syms)]; n0 = len(e); e = e[(e.month_end == 0) & (e.holiday_week == 0)]; n1 = len(e)
        e = e.assign(g=e.weekday.isin([1, 3]).astype(int), after=e.post.astype(int)); bad = (e.g == 1) & (e.expiry_day != e.after)      # Tue / Thu must be an expiry after and none before
        D[name] = (e[~bad].reset_index(drop=True), dict(rows_in=n0, dropped_month_end_or_holiday_week=n0 - n1, dropped_tue_thu_wrong_expiry_state=int(bad.sum())))
    D["C16"] = (power.design("C16").merge(p[p.block == "C"][["date", "symbol", "expiry_day"]], on=["date", "symbol"]), dict(note="the data build's design: Wednesday (g=1) against Tuesday / Thursday (g=0), month-end and holiday weeks out"))
    c = p[(p.block == "C") & p.period.isin(["AFTER", "LATE"]) & p.weekday.isin([1, 3])]; n0 = len(c); c = c[(c.month_end == 0) & (c.holiday_week == 0)]; n1 = len(c)
    c = c.assign(g=(c.symbol == "GLD").astype(int), after=(c.period == "LATE").astype(int)); bad = c.expiry_day != (c.g * c.after)      # GLD after = expiry; everything else = no expiry
    D["C17"] = (c[~bad].reset_index(drop=True), dict(rows_in=n0, dropped_month_end_or_holiday_week=n0 - n1, dropped_wrong_expiry_state=int(bad.sum()), before="2023-11-29..2026-08-19 (Block C AFTER rows: Wednesday expiries already listed, locked block out)"))
    b = S[S.wave.isin([0, 1]) & (S.period == "BEFORE")]; D["C19"] = (b.assign(g=b.treated.astype(int), after=(b.date >= "2025-09-08").astype(int)).reset_index(drop=True), dict(fake_event="2025-09-08"))
    ctl = pd.read_csv(lib.RES + "/controls_S.csv"); top8 = ctl[ctl.kept == 1].sort_values("rank").symbol.head(8).tolist()
    pool = S[(S.wave == 0) & S.period.isin(["BEFORE", "AFTER"])]; D["C20"] = (pool.assign(g=pool.symbol.isin(top8).astype(int), after=(pool.period == "AFTER").astype(int)).reset_index(drop=True), dict(fake_treated=" ".join(top8)))
    e = p[(p.block == "E") & (p.wave == 2) & p.weekday.isin([1, 3]) & (p.month_end == 0) & (p.holiday_week == 0) & (p.post == 0)]
    D["C21"] = (e.assign(g=e.treated.astype(int), after=(e.date >= "2023-08-01").astype(int)).reset_index(drop=True), dict(fake_event="2023-08-01"))
    return D


def dose_design(p):
    """C18. Dose of an expiry day = option volume (contracts, calls + puts) traded in the contracts expiring on the PREVIOUS Monday / Wednesday expiry day of
    the same name, on that day, divided by that day's share volume. High = above the name's own median dose."""
    r = pd.read_csv(lib.D + "/options/dose_raw.csv"); lib.guard_dates(r.date); dl = pd.read_parquet(lib.D + "/daily/daily.parquet", columns=["sym", "day", "rv"]).rename(columns={"sym": "symbol", "day": "date"})
    r = r.merge(dl, on=["symbol", "date"], how="left").sort_values(["symbol", "date"]); r["ratio"] = np.where(r.opt_volume > 0, r.opt_volume / r.rv, np.nan)
    r["dose"] = r.groupby("symbol").ratio.shift(1); S = p[(p.block == "S") & (p.treated == 1) & (p.post == 1) & (p.expiry_day == 1) & p.weekday.isin([0, 2])]
    q = S.merge(r[["symbol", "date", "dose", "ratio"]], on=["symbol", "date"], how="left"); n0 = len(q); q = q[q.dose.notna()]
    q = q.assign(g=(q.dose > q.groupby("symbol").dose.transform("median")).astype(int)).reset_index(drop=True)
    return q, dict(rows_in=n0, dropped_no_prior_dose=n0 - len(q), median_dose_contracts_per_share=float(q.dose.median()), zero_volume_days_in_pull=int((r.opt_volume == 0).sum()))


# ------------------------------------------------------------------ scoring
def row(name, what, d, cell, w, extra=None, label=None):
    est, se, info = contrast(d, cell, w); inf = influence(d, cell, w); z = est / se
    r = dict(config=name, what=what, rows=int(np.isin(cell, list(w)).sum()), days=int(d.date[np.isin(cell, list(w))].nunique()), names=int(d.symbol.nunique()), window=f"{d.date.min()}..{d.date.max()}",
             estimate=round(est, 4), se=round(se, 4), t=round(z, 2), p_one_sided_clustered=round(NCDF(z), 4), p_two_sided=round(2 * (1 - NCDF(abs(z))), 4),
             ci90_lo=round(est - 1.645 * se, 4), ci90_hi=round(est + 1.645 * se, 4), wo_1_day=round(inf[0][1], 4), day_1=inf[0][0], wo_2_days=round(inf[1][1], 4), day_2=inf[1][0])
    if label: r.update(p_label=round(label[0], 4), label_sd=round(label[1], 4), label_q05=round(label[2], 4), label_q95=round(label[3], 4), p_used=round(max(NCDF(z), label[0]), 4))
    else: r.update(p_used=round(NCDF(z), 4))
    r["cells"] = json.dumps({c: dict(slope=round(v[0], 4), rows=v[1], days=v[2]) for c, v in info.items()}); r["notes"] = json.dumps(extra or {}); return r


def score():
    os.makedirs(OUT, exist_ok=True); p = load(); D = designs(p); R = []
    d, x = D["C11"]; R.append(row("C11", "S wave 1: (Mon/Wed expiry days - Tue/Thu) after minus before", d, cells(d), W4, x))
    d, x = D["C12"]; c = np.where(d.treated == 1, "T_", "C_") + cells(d); w = {**{"T_" + k: v for k, v in W4.items()}, **{"C_" + k: -v for k, v in W4.items()}}
    lab = label_p_generic(d, cells(d), W4, set(lib.WAVE1), 8); r = row("C12", "S wave 1: C11 minus the same in the 30-name pool (triple difference)", d, c, w, x, lab); R.append(r)
    d, x = D["C13"]; R.append(row("C13", "S wave 2 (AMD MU INTC): C11", d, cells(d), W4, x))
    d, x = D["C14"]; R.append(row("C14", "IWM: (Tue/Thu - Mon/Wed/Fri) after minus before 2024-04-23", d, cells(d), W4, x))
    d, x = D["C15"]; R.append(row("C15", "SPY+QQQ: (Tue/Thu - Mon/Wed/Fri) after minus before 2022-11-15", d, cells(d), W4, x))
    d, x = D["C16"]; R.append(row("C16", "GLD SLV TLT USO UNG: (Wed - Tue/Thu) after minus before 2023-11-29", d, cells(d), W4, x))
    d, x = D["C17"]; R.append(row("C17", "GLD Tue/Thu after minus before 2026-08-20, against SLV TLT USO UNG", d, cells(d), W4, x))
    d, x = dose_design(p); c = np.where(d.g == 1, "high", "low"); R.append(row("C18", "treated names, Mon/Wed expiry days: slope on high-dose days minus low-dose days", d, c, {"high": 1.0, "low": -1.0}, x))
    d, x = D["C19"]; lab = label_p_generic(d, np.where(d.after == 1, "after", "before"), {"after": 1.0, "before": -1.0}, set(lib.WAVE1), 8); R.append(row("C19", "PLACEBO date: wave 1 against pool, fake event 2025-09-08", d, cells(d), W4, x, lab))
    d, x = D["C20"]; lab = label_p_generic(d, np.where(d.after == 1, "after", "before"), {"after": 1.0, "before": -1.0}, set(x["fake_treated"].split()), 8); R.append(row("C20", "PLACEBO group: 8 most liquid pool names against the other 22, real dates", d, cells(d), W4, x, lab))
    d, x = D["C21"]; R.append(row("C21", "PLACEBO date: IWM against SPY+QQQ, Tue/Thu, fake event 2023-08-01", d, cells(d), W4, x))
    R = pd.DataFrame(R); R.to_csv(OUT + "/a2_results.csv", index=False)
    print(R.drop(columns=["cells", "notes", "what"]).to_string())
    for _, r in R.iterrows(): print(r.config, r.cells, r.notes)
    # C22 bridge: slope per calendar year and symbol (description, never a pass)
    b = p[p.block == "bridge"].assign(year=lambda x: x.date.str[:4]); T = []
    grp = {"index (SPY QQQ IWM)": lib.INDEX, "sectors (11)": lib.SECTOR}
    for y, q in b.groupby("year"):
        for s, k in q.groupby("symbol"):
            e, se, info = contrast(k, np.zeros(len(k)), {0: 1.0}); T.append(dict(year=y, unit=s, slope=round(e, 4), se=round(se, 4), rows=len(k), days=k.date.nunique()))
        for gname, syms in grp.items():
            k = q[q.symbol.isin(syms)]; e, se, info = contrast(k, np.zeros(len(k)), {0: 1.0}); T.append(dict(year=y, unit=gname, slope=round(e, 4), se=round(se, 4), rows=len(k), days=k.date.nunique()))
    T = pd.DataFrame(T); T.to_csv(OUT + "/a2_c22_bridge_by_year.csv", index=False)
    print(T[T.unit.isin(list(grp) + ["SPY"])].pivot(index="year", columns="unit", values="slope").to_string())
    print(T[T.unit.isin(list(grp))].pivot(index="year", columns="unit", values="se").to_string())


# ------------------------------------------------------------------ sanity checks (no real outcome is reported from here)
def selftest():
    p = load(); D = designs(p); rng = np.random.default_rng(22)
    # 1. hand-built data with a known answer: slopes 0.3 / -0.1 / 0.2 / 0.05 in the four cells -> contrast = (0.3 - -0.1) - (0.2 - 0.05) = 0.25
    n = 4000; t = pd.DataFrame(dict(date=rng.integers(0, 200, n).astype(str), symbol="X", g=rng.integers(0, 2, n), after=rng.integers(0, 2, n), m_star=rng.normal(0, 1, n)))
    true = {(1, 1): 0.3, (1, 0): -0.1, (0, 1): 0.2, (0, 0): 0.05}; t["a_star"] = [true[(g, a)] * m for g, a, m in zip(t.g, t.after, t.m_star)]
    e, se, _ = contrast(t, cells(t), W4); assert abs(e - 0.25) < 1e-9 and se < 1e-9, (e, se); print("1. exact slopes recovered:", round(e, 6))
    # 2. same estimate and SE as the data build's power.did on moved afternoons (not real outcomes), and as a full dummy regression with a day-clustered sandwich
    d = power.moved(power.design("C16"), rng); y = d.y.values; e1, s1 = power.did(d, y); e2, s2, _ = contrast(d, cells(d), W4, y); assert abs(e1 - e2) < 1e-10 and abs(s1 - s2) < 1e-10
    c = 2 * d.g.values + d.after.values; X = np.zeros((len(d), 8))
    for k in range(4): X[c == k, k] = 1; X[c == k, 4 + k] = d.m_star.values[c == k]
    beta = np.linalg.lstsq(X, y, rcond=None)[0]; res = y - X @ beta; bread = np.linalg.inv(X.T @ X); sc = pd.DataFrame(X * res[:, None]).groupby(d.date.values).sum().values; G = len(sc)
    V = bread @ (sc.T @ sc) @ bread * G / (G - 1); L = np.zeros(8); L[4:] = [1, -1, -1, 1]; e3, s3 = L @ beta, math.sqrt(L @ V @ L); assert abs(e3 - e2) < 1e-9 and abs(s3 - s2) / s2 < 1e-6, (e3, s3, e2, s2)
    print("2. matches power.did and a full regression with day-clustered errors:", round(e2, 4), round(s2, 4), round(s3, 4))
    # 3. planted effect on C11 and C12 with afternoons moved to other dates as whole days: flags by chance <= 10%, flags a planted effect >= 70%
    for name in ("C11", "C12"):
        d = D[name][0]; trip = name == "C12"; cc = (np.where(d.treated == 1, "T_", "C_") + cells(d)) if trip else cells(d)
        w = {**{"T_" + k: v for k, v in W4.items()}, **{"C_" + k: -v for k, v in W4.items()}} if trip else W4; f0 = f1 = 0; ses = []; ests = []
        A = d.pivot_table(index="date", columns="symbol", values="a_star"); per = d.groupby("date").after.first().reindex(A.index).values; wd = d.groupby("date").g.first().reindex(A.index).values
        for r in range(200):
            B = A.copy()
            for a in (0, 1):
                ix = np.flatnonzero(per == a); B.iloc[ix] = A.iloc[rng.permutation(ix)].values
            q = d.merge(B.stack().rename("y").reset_index().dropna(), on=["date", "symbol"], how="inner"); qc = (np.where(q.treated == 1, "T_", "C_") + cells(q)) if trip else cells(q)
            e, se, _ = contrast(q, qc, w, q.y.values); ses.append(se); ests.append(e); f0 += NCDF(e / se) < 0.05; plant = 2.49 * se
            yy = (q.y - plant * q.m_star * ((q.g == 1) & (q.after == 1) & (q.treated == 1))).clip(-3, 3).values; e, se, _ = contrast(q, qc, w, yy); f1 += NCDF(e / se) < 0.05
        print(f"3. {name}: flagged with nothing added {f0 / 2:.1f}% (bar <= 10%), flagged with -2.49 x SE planted {f1 / 2:.1f}% (bar >= 70%); mean clustered SE {np.mean(ses):.4f}, sd of estimates {np.std(ests, ddof=1):.4f}")
        assert f0 <= 20 and f1 >= 140
        json.dump(dict(se=float(np.mean(ses)), sd=float(np.std(ests, ddof=1)), null=f0 / 200, plant=f1 / 200), open(lib.D + f"/panel/a2_selftest_{name}.json", "w"))
    # 4. generic label check equals power.label_p on moved afternoons (2x2 case)
    d = power.moved(power.design("C01"), rng); d2 = d.assign(a_star=d.y); pa = power.label_p(d, d.y.values, 8, 2000, 5); pb = label_p_generic(d2, np.where(d2.after == 1, "after", "before"), {"after": 1.0, "before": -1.0}, set(lib.WAVE1), 8, 2000, 5)[0]
    assert abs(pa - pb) < 1e-12, (pa, pb); print("4. generic random-label p equals power.label_p:", pa)
    # 5. cell counts only (no outcome)
    for k, (d, x) in D.items(): print(k, d.groupby(["g", "after"]).agg(rows=("date", "size"), days=("date", "nunique")).T.to_dict(), x)
    d, x = dose_design(p); print("C18", d.groupby("g").agg(rows=("date", "size"), days=("date", "nunique")).T.to_dict(), x)
    print("selftest OK")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["selftest"] else score()
