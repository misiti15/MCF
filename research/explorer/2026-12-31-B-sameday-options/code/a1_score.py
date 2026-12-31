"""B22 Analyst 1 - event difference-in-differences, C01-C10 (PREREG section 8). Source label: 10-year bars event study.
python a1_score.py selftest   -> sanity checks only (no real outcome is read)
python a1_score.py            -> selftest, then every configuration scored ONCE; outputs in results/a1/
Nothing here is a Live number. No trade is simulated (C02 is a before-cost measurement). Educational only - not financial advice."""
import json, math, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib, power

OUT = lib.RES + "/a1"; os.makedirs(OUT, exist_ok=True)
NCDF = power.NCDF
SIGN = np.array([1.0, -1.0, -1.0, 1.0])            # cell = 2 * g + after: control-before +, control-after -, treated-before -, treated-after +


def panel():
    p = pd.read_parquet(lib.D + "/panel/panel.parquet"); lib.guard_dates(p.date)      # raises on a locked-block date
    return p[p.news_day == 0].copy()


def slope_did(d, x="m_star", y="a_star", w=None, igrp=None):
    """DiD of reversal slopes. One slope per cell (g, after); one intercept per cell, or per (stack, cell) when igrp is given.
    Optional row weights. Standard error clustered by calendar day. Returns (estimate, se, [4 cell slopes])."""
    cell = (2 * d.g.values + d.after.values).astype(int); X = d[x].values.astype(float); Y = d[y].values.astype(float)
    W = np.ones(len(d)) if w is None else d[w].values.astype(float); ig = cell if igrp is None else d[igrp].values.astype(int) * 4 + cell
    sw = np.bincount(ig, W); xm = np.bincount(ig, W * X) / np.where(sw > 0, sw, 1); ym = np.bincount(ig, W * Y) / np.where(sw > 0, sw, 1); xc = X - xm[ig]; yc = Y - ym[ig]
    est = 0.0; u = np.zeros(len(d)); bs = []
    for c in range(4):
        k = cell == c; sxx = (W[k] * xc[k] * xc[k]).sum(); b = (W[k] * xc[k] * yc[k]).sum() / sxx; bs.append(b); est += SIGN[c] * b; u[k] = SIGN[c] * W[k] * xc[k] * (yc[k] - b * xc[k]) / sxx
    g = pd.Series(u).groupby(d.date.values).sum().values; G = len(g); return est, math.sqrt(G / (G - 1) * (g @ g)), bs


def cell_slope(q, x="m_star", y="a_star"):
    """Slope of one cell with a day-clustered standard error."""
    X = q[x].values - q[x].values.mean(); Y = q[y].values - q[y].values.mean(); sxx = X @ X; b = X @ Y / sxx
    g = pd.Series(X * (Y - b * X) / sxx).groupby(q.date.values).sum().values; G = len(g); return b, math.sqrt(G / (G - 1) * (g @ g))


def influence(d, **kw):
    """PREREG 'influence': the estimate again without the day, and without the 2 days (second picked after the first is out),
    whose removal moves it most toward zero."""
    est = slope_did(d, **kw)[0]; out = []; cur = d
    for _ in range(2):
        best = None
        for day, ix in cur.groupby("date").indices.items():
            e = slope_did(cur.drop(cur.index[ix]), **kw)[0]; key = e if est < 0 else -e
            if best is None or key > best[0]: best = (key, day, e)
        cur = cur[cur.date != best[1]]; out.append((best[1], best[2]))
    return out


def stack_label_p(S, draws=5000, seed=22):
    """Few-names check for the stacked Block S design (C04). S = all 41 names on both calendars (columns stack, after, symbol, m_star, a_star).
    Each draw gives 'wave 1' to 8 random names and 'wave 2' to 3 other random names; the other 30 are controls in both stacks."""
    names = sorted(S.symbol.unique()); ni = S.symbol.map({s: i for i, s in enumerate(names)}).values; x = S.m_star.values; y = S.a_star.values; T = np.zeros((2, 2, len(names), 5))
    for s in (0, 1):
        for a in (0, 1):
            k = (S["stack"].values == s) & (S.after.values == a)
            for j, v in enumerate((np.ones(k.sum()), x[k], y[k], x[k] * x[k], x[k] * y[k])): T[s, a, :, j] = np.bincount(ni[k], v, len(names))

    def val(w1, w2):
        ctl = np.ones(len(names), bool); ctl[w1] = False; ctl[w2] = False; tr = [np.zeros(len(names), bool), np.zeros(len(names), bool)]; tr[0][w1] = True; tr[1][w2] = True; b = {}
        for a in (0, 1):
            for g in (0, 1):
                sxy = sxx = 0.0
                for s in (0, 1):
                    t = T[s, a, tr[s] if g else ctl].sum(0); sxy += t[4] - t[1] * t[2] / t[0]; sxx += t[3] - t[1] ** 2 / t[0]
                b[g, a] = sxy / sxx
        return (b[1, 1] - b[1, 0]) - (b[0, 1] - b[0, 0])
    idx = {s: i for i, s in enumerate(names)}; real = val([idx[s] for s in lib.WAVE1], [idx[s] for s in lib.WAVE2]); rng = np.random.default_rng(seed); n = 0
    for _ in range(draws):
        pm = rng.permutation(len(names)); n += val(pm[:8], pm[8:11]) <= real + 1e-12
    return real, n / draws


# ---------------------------------------------------------------- fade measurement (C02)
def fade_stats(q):
    """PREREG line for every fade number: n, avg bp, avg R, avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2 days."""
    if not len(q): return dict(n=0)
    day = q.groupby("date").f_R.agg(["sum", "mean", "size"]).sort_values("sum", ascending=False); tot = day["sum"].sum(); n = len(q)
    wo = lambda k: (tot - day["sum"].iloc[:k].sum()) / (n - day["size"].iloc[:k].sum()) if len(day) > k else float("nan")
    t = day["mean"].mean() / (day["mean"].std(ddof=1) / math.sqrt(len(day))) if len(day) > 2 else float("nan")
    return dict(n=n, days=len(day), avg_bp=q.f_bp.mean(), avg_R=q.f_R.mean(), avg_R_wo_best_day=wo(1), best_day=day.index[0], best_day_share=(day["sum"].iloc[0] / tot if tot > 0 else float("nan")),
                day_clustered_t=t, avg_R_wo_top2_days=wo(2))


def mean_did(d, v):
    cell = (2 * d.g.values + d.after.values).astype(int); Y = d[v].values; est = 0.0; u = np.zeros(len(d))
    for c in range(4):
        k = cell == c; est += SIGN[c] * Y[k].mean(); u[k] = SIGN[c] * (Y[k] - Y[k].mean()) / k.sum()
    g = pd.Series(u).groupby(d.date.values).sum().values; G = len(g); return est, math.sqrt(G / (G - 1) * (g @ g))


def mean_label_p(d, v, n_t, draws=5000, seed=22, upper=True):
    """Few-names check for a DiD of means. The mechanism predicts a HIGHER fade return, so p = share of draws at or above the real one."""
    names = sorted(d.symbol.unique()); ni = d.symbol.map({s: i for i, s in enumerate(names)}).values; N = np.zeros((2, len(names))); Sm = np.zeros((2, len(names)))
    for a in (0, 1): k = d.after.values == a; N[a] = np.bincount(ni[k], None, len(names)); Sm[a] = np.bincount(ni[k], d[v].values[k], len(names))
    def val(z): return (Sm[1][z].sum() / N[1][z].sum() - Sm[0][z].sum() / N[0][z].sum()) - (Sm[1][~z].sum() / N[1][~z].sum() - Sm[0][~z].sum() / N[0][~z].sum())
    real = val(np.array([d.g[d.symbol == s].iloc[0] == 1 for s in names])); rng = np.random.default_rng(seed); n = 0
    for _ in range(draws):
        z = np.zeros(len(names), bool); z[rng.choice(len(names), n_t, replace=False)] = True; e = val(z); n += (e >= real - 1e-12) if upper else (e <= real + 1e-12)
    return n / draws


# ---------------------------------------------------------------- sanity checks
def selftest():
    """No real outcome is read: every check runs on afternoons moved to other days (seed 22), on made-up numbers, or compares two codes on moved data."""
    rng = np.random.default_rng(22); d = power.design("C01"); q = power.moved(d, rng); y = q.y.values; q = q.assign(a_star=y)
    e0, s0 = power.did(q, y); e1, s1, _ = slope_did(q); assert abs(e0 - e1) < 1e-10 and abs(s0 - s1) < 1e-10, "slope_did differs from the data agent's did"
    # hand-computed 4-cell example: slopes 0.1, 0.3, -0.2, -0.5 -> DiD = (-0.5 - -0.2) - (0.3 - 0.1) = -0.5
    rows = []
    for (g, a), b in {(0, 0): 0.1, (0, 1): 0.3, (1, 0): -0.2, (1, 1): -0.5}.items():
        for i, xv in enumerate((-1.0, 0.0, 1.0, 2.0)): rows.append(dict(date=f"d{g}{a}{i}", g=g, after=a, m_star=xv, a_star=5 + b * xv + (0.01 if i % 2 else -0.01) * (1 if i < 2 else -1)))
    h = pd.DataFrame(rows); eh = slope_did(h)[0]; hand = []
    for (g, a), k in h.groupby(["g", "after"]): hand.append(np.polyfit(k.m_star, k.a_star, 1)[0])
    assert abs(eh - ((hand[3] - hand[2]) - (hand[1] - hand[0]))) < 1e-12 and abs(eh + 0.5) < 0.02, eh
    # planted effect on moved afternoons: -0.10 x m* added to treated-after rows must come back as about -0.10
    est = []
    for r in range(40):
        q = power.moved(d, rng); base = slope_did(q.assign(a_star=q.y))[0]; pl = slope_did(q.assign(a_star=q.y - 0.10 * q.m_star * ((q.g == 1) & (q.after == 1))))[0]; est.append(pl - base)
    assert abs(np.mean(est) + 0.10) < 1e-9, np.mean(est)
    # weighted / stacked path: weight 2 on every row and one stack must give the same answer as the plain path
    q = power.moved(d, rng).assign(w=2.0, st=0); q["a_star"] = q.y; a = slope_did(q); b = slope_did(q, w="w", igrp="st"); assert abs(a[0] - b[0]) < 1e-10 and abs(a[1] - b[1]) < 1e-10
    # doubling a design as two identical stacks must leave the estimate unchanged
    q2 = pd.concat([q.assign(st=0), q.assign(st=1)], ignore_index=True); assert abs(slope_did(q2, igrp="st")[0] - a[0]) < 1e-10
    # fade statistics on a made-up table
    f = pd.DataFrame(dict(date=["a", "a", "b", "c"], f_R=[1.0, 3.0, 1.0, -1.0], f_bp=[10.0, 30.0, 10.0, -10.0])); s = fade_stats(f)
    assert s["n"] == 4 and abs(s["avg_R"] - 1.0) < 1e-12 and abs(s["avg_R_wo_best_day"] - 0.0) < 1e-12 and abs(s["best_day_share"] - 1.0) < 1e-12 and abs(s["avg_R_wo_top2_days"] + 1.0) < 1e-12
    print("selftest OK: matches the data agent's did to 1e-10; hand example DiD %.4f (true -0.5); planted -0.10 recovered as %.4f; weights / stacks consistent; fade table OK" % (eh, np.mean(est)))


# ---------------------------------------------------------------- designs
def designs(p):
    S = p[p.block == "S"]; tt = p.weekday.isin([1, 3]) & (p.month_end == 0) & (p.holiday_week == 0); D = {}
    c01 = S[S.wave.isin([0, 1]) & S.period.isin(["BEFORE", "AFTER"])].assign(g=lambda x: x.treated, after=lambda x: (x.period == "AFTER").astype(int))
    c03 = S[S.wave.isin([0, 2]) & S.period_w2.isin(["BEFORE", "AFTER"])].assign(g=lambda x: x.treated, after=lambda x: (x.period_w2 == "AFTER").astype(int))
    D["C01"] = c01; D["C03"] = c03; D["C04"] = pd.concat([c01.assign(stack=0), c03.assign(stack=1)], ignore_index=True)
    u = c01.copy(); u["m_star"] = (u.m / 1e4 / u.atr_pct).clip(-3, 3); u["a_star"] = (u.a / 1e4 / u.atr_pct).clip(-3, 3); D["C05"] = u
    cs = pd.read_csv(lib.RES + "/controls_S.csv"); cnt = {}
    for s in lib.WAVE1:
        for m in cs.loc[cs.symbol == s, "matched"].iloc[0].split(): cnt[m] = cnt.get(m, 0) + 1
    m6 = c01[(c01.g == 1) | c01.symbol.isin(cnt)].copy(); m6["w"] = np.where(m6.g == 1, 1.0, m6.symbol.map(cnt).fillna(0)); D["C06"] = m6; D["_c06_weights"] = cnt
    e1 = p[(p.block == "E") & (p.wave == 1) & tt].assign(g=lambda x: x.treated, after=lambda x: x.post); e2 = p[(p.block == "E") & (p.wave == 2) & tt].assign(g=lambda x: x.treated, after=lambda x: x.post)
    D["C07"] = e1; D["C08"] = e2; D["C09"] = pd.concat([e1.assign(stack=0), e2.assign(stack=1)], ignore_index=True)
    D["C10"] = p[(p.block == "W") & (p.pair_active == 1) & (p.third_friday == 0) & (p.holiday_week == 0)].assign(g=lambda x: x.treated, after=lambda x: (x.weekday == 4).astype(int))
    # all 41 names on both calendars, for the stacked few-names check
    a = S[S.period.isin(["BEFORE", "AFTER"])].assign(stack=0, after=lambda x: (x.period == "AFTER").astype(int)); b = S[(S.date >= "2026-02-02")].assign(stack=1, after=lambda x: (x.date >= lib.EV2).astype(int))
    D["_stack41"] = pd.concat([a, b], ignore_index=True)
    return {k: (v.reset_index(drop=True) if isinstance(v, pd.DataFrame) else v) for k, v in D.items()}


WHAT = {"C01": "PRIMARY. Wave 1 (8 names) vs 30-name pool, SPY-hedged, all weekdays", "C03": "Wave 2 (AMD, MU, INTC) vs pool", "C04": "Waves 1 and 2 stacked on event time",
        "C05": "C01 without the SPY hedge", "C06": "C01 with matched controls (3 nearest per treated name)", "C07": "E1: SPY + QQQ vs IWM, Tue / Thu, event 2022-11-15",
        "C08": "E2: IWM vs SPY + QQQ, Tue / Thu, event 2024-04-23", "C09": "E1 and E2 stacked", "C10": "Block W: (non-third Friday - Mon..Thu) in weeklies stocks minus the same in monthly-only stocks"}


def main():
    selftest()
    if len(sys.argv) > 1 and sys.argv[1] == "selftest": return
    p = panel(); D = designs(p); pw = json.load(open(lib.D + "/panel/power.json")); R = []; cells = []
    for c in ("C01", "C03", "C04", "C05", "C06", "C07", "C08", "C09", "C10"):
        d = D[c]; kw = {}
        if c in ("C04", "C09"): kw["igrp"] = "stack"
        if c == "C06": kw["w"] = "w"
        for n in ("C01", "C03", "C07", "C08", "C10"):          # same rows as the design the power numbers were printed for
            if c == n: assert len(d) == len(power.design(n)), c
        est, se, bs = slope_did(d, **kw); p_day = NCDF(est / se); p_lab = None
        if c in ("C01", "C05"): p_lab = power.label_p(d, d.a_star.values, 8)
        if c == "C03": p_lab = power.label_p(d, d.a_star.values, 3)
        if c == "C04": real, p_lab = stack_label_p(D["_stack41"]); assert abs(real - est) < 1e-9, (real, est)
        inf = influence(d, **kw); p_use = max(p_day, p_lab) if p_lab is not None else p_day
        R.append(dict(config=c, what=WHAT[c], rows=len(d), days=d.date.nunique(), names=d.symbol.nunique(), did=est, se=se, t=est / se, lo90=est - 1.645 * se, hi90=est + 1.645 * se, p_day_one_sided=p_day, p_few_names=p_lab, p_used=p_use,
                      p_two_sided=2 * (1 - NCDF(abs(est / se))), b_control_before=bs[0], b_control_after=bs[1], b_treated_before=bs[2], b_treated_after=bs[3],
                      drop1_day=inf[0][0], did_wo_1_day=inf[0][1], drop2_day=inf[1][0], did_wo_2_days=inf[1][1], se_formula=pw.get(c, {}).get("power", {}).get("se_did"), mde_holm=pw.get(c, {}).get("power", {}).get("mde_holm"),
                      underpowered=pw.get(c, {}).get("power", {}).get("underpowered")))
        for (g, a), q in d.groupby(["g", "after"]):
            b, s = cell_slope(q); cells.append(dict(config=c, group="treated" if g else "control", period="after" if a else "before", rows=len(q), days=q.date.nunique(), names=q.symbol.nunique(), slope=b, se=s,
                                                    note="pooled over stacks, one intercept (the DiD uses one intercept per stack)" if c in ("C04", "C09") else ("unweighted (the DiD weights controls by times matched)" if c == "C06" and not g else "")))
        print(c, "done", flush=True)
    R = pd.DataFrame(R)
    fam = R[R.config.isin(["C01", "C03", "C07", "C08"])].sort_values("p_used"); adj = {}; run = 0.0                      # Holm, one-sided, family of four
    for i, (_, r) in enumerate(fam.iterrows()): run = max(run, min(1.0, (4 - i) * r.p_used)); adj[r.config] = run
    R["p_holm"] = R.config.map(adj); R.to_csv(OUT + "/a1_did.csv", index=False, float_format="%.5f"); pd.DataFrame(cells).to_csv(OUT + "/a1_cell_slopes.csv", index=False, float_format="%.5f")

    # ---- C02: C01 as a fade return on days with a morning move of at least half a usual daily range (before costs; a measurement, not a trade)
    d = D["C01"]; q = d[d.m_star.abs() >= 0.5].copy(); q["f_bp"] = -np.sign(q.m_h) * q.a_h; q["f_R"] = q.f_bp / q.r_unit_bp; F = []
    for (g, a), k in q.groupby(["g", "after"]): F.append(dict(group="treated" if g else "control", period="after" if a else "before", **fade_stats(k)))
    F = pd.DataFrame(F); F.to_csv(OUT + "/a1_c02_fade_cells.csv", index=False, float_format="%.4f"); C2 = {}
    for v in ("f_bp", "f_R"):
        e, s = mean_did(q, v); C2[v] = dict(did=e, se=s, t=e / s, p_day_one_sided=1 - NCDF(e / s), p_few_names=mean_label_p(q, v, 8)); C2[v]["p_used"] = max(C2[v]["p_day_one_sided"], C2[v]["p_few_names"])
    C2["rows"] = len(q); C2["days"] = int(q.date.nunique()); C2["mde_holm"] = {u: pw["C01"]["fade"][u]["mde_holm_did"] for u in ("bp", "R")}; json.dump(C2, open(OUT + "/a1_c02_fade_did.json", "w"), indent=1)

    # ---- description added after the fact (counted as exploratory): the same slope by calendar period, so a reader sees WHEN it moved
    S = p[(p.block == "S") & (p.period != "GAP")].copy(); mth = S.date.str[5:7].astype(int); yr = S.date.str[:4]
    S["bucket"] = np.where((yr == "2026") & (mth == 1), "2025Q4", yr + "Q" + ((mth - 1) // 3 + 1).astype(str)); S["grp"] = S.wave.map({0: "pool (30 controls)", 1: "wave 1 (8 names)", 2: "wave 2 (AMD, MU, INTC)"}); X1 = []
    for (bk, g), k in S.groupby(["bucket", "grp"]): b, s = cell_slope(k); X1.append(dict(bucket=bk, group=g, first_day=k.date.min(), last_day=k.date.max(), rows=len(k), days=k.date.nunique(), slope=b, se=s))
    pd.DataFrame(X1).to_csv(OUT + "/a1_x1_blockS_by_quarter.csv", index=False, float_format="%.5f")
    E = p[(p.block == "E") & p.weekday.isin([1, 3]) & (p.month_end == 0) & (p.holiday_week == 0)].drop_duplicates(["date", "symbol"]).copy(); E["year"] = E.date.str[:4]; X2 = []
    for (yv, sy), k in E.groupby(["year", "symbol"]): b, s = cell_slope(k); X2.append(dict(year=yv, symbol=sy, first_day=k.date.min(), last_day=k.date.max(), rows=len(k), slope=b, se=s))
    pd.DataFrame(X2).to_csv(OUT + "/a1_x2_blockE_by_year.csv", index=False, float_format="%.5f")
    json.dump(dict(c06_control_weights=D["_c06_weights"]), open(OUT + "/a1_meta.json", "w"), indent=1)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
    print(R.drop(columns=["what"]).round(4).to_string()); print(pd.DataFrame(cells).round(4).to_string()); print(F.round(4).to_string()); print(json.dumps(C2, indent=1)); print(pd.DataFrame(X1).round(4).to_string()); print(pd.DataFrame(X2).round(4).to_string())


if __name__ == "__main__": main()
