"""B27 DEV fits (PREREG Q1 fits, Q2 cut points, DEV values of Q1 / Q2 / Q4). DEV ONLY: no session after 2025-12-31 is loaded
(asserted at load and again before every table). Open choices: ADDENDUM.md B1-B10. Source label: "2-year history bars".

Writes results/frozen.json, results/dev_tables.md and results/dev_*.csv. The functions q1 / q2 / q4 take a period's arrays and the
frozen constants, so the 2026 scoring script can import them unchanged.
Usage: B27_DATA=<dir> python dev_fit.py            Educational only - not financial advice."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crit, features as F
RES = F.RES; DEV_END = "2025-12-31"; GRID = [1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 96, 192]; BASES = ["H1", "H2", "H3", "H4"]
BP = 1e4; TBAR = 3.2; COSTLINE = 16.


# ------------------------------------------------------------------ loading (DEV guard)
def feat_days():
    return sorted(f[:-4] for f in os.listdir(F.FEAT) if f.endswith(".npz") and ".tmp" not in f)

def load_dev():
    """P = common sample of DEV (with 5-minute steps); A = every panel symbol of every full session to 2025-12-31."""
    dd = [d for d in feat_days() if d <= DEV_END]; assert dd and max(dd) <= DEV_END
    P = F.load_period("DEV", r5=True); A = F.load_period(dd, ok_only=False, common_only=False)
    for X in (P, A): assert X["days"].day.max() <= DEV_END and X["t"].day.max() <= DEV_END, "a 2026 session was loaded"
    return P, A

def sub(P, m):
    """Rows m of a period dict, days renumbered (days left with no stock are dropped)."""
    t = P["t"][m]; keep = np.unique(t.di.to_numpy()); new = np.full(len(P["days"]), -1); new[keep] = np.arange(len(keep))
    t = t.assign(di=new[t.di.to_numpy()]).reset_index(drop=True); out = dict(t=t, days=P["days"].iloc[keep].reset_index(drop=True))
    for k in ("aft", "morn", "r5"):
        if k in P: out[k] = P[k][m]
    for k in ("spy_aft", "spy_morn", "spy_r5"):
        if k in P: out[k] = P[k][keep]
    return out


# ------------------------------------------------------------------ fits
def wls(X, B, Cs, di, nd):
    """Least squares on E for f = X @ beta: minimises sum_days mean_stocks [f^2 C - 2 f B] (the part of E that depends on f)."""
    w = 1 / np.bincount(di, minlength=nd)[di]; return np.linalg.solve((X * (w * Cs)[:, None]).T @ X, X.T @ (w * B))

def fit_all(P):
    t, r, x, di = P["t"], P["aft"].astype(float), P["spy_aft"], P["t"].di.to_numpy(); nd = len(x); B, Cs = crit.suff(r, x, di); one = np.ones(len(t))
    fits = {}
    for h in BASES:
        v = t[h].to_numpy(); a, b = wls(np.c_[one, v], B, Cs, di, nd)
        fits[h] = dict(a=float(a), b=float(b), E_raw_clipped=float(crit.E(crit.clip_f(v), r, x, di)), E_fit_clipped=float(crit.E(crit.clip_f(a + b * v), r, x, di)),
                       E_fit_unclipped=float(crit.E(a + b * v, r, x, di)))
    base = min(BASES, key=lambda h: fits[h]["E_fit_clipped"]); a, b = fits[base]["a"], fits[base]["b"]; hist = a + b * t[base].to_numpy()
    kap = {k: float(crit.E(crit.blend(hist, t.s.to_numpy(), t.q.to_numpy(), k), r, x, di)) for k in GRID}; kappa = min(GRID, key=lambda k: kap[k])
    c = wls(np.c_[one, hist, t.M1.to_numpy()], B, Cs, di, nd)
    chk = {}                                       # ADDENDUM B11: described check, never used for a choice
    for h in BASES:
        v = crit.clip_f(t[h].to_numpy()); ca, cb = wls(np.c_[one, v], B, Cs, di, nd); chk[h] = dict(a=float(ca), b=float(cb), E_fit_clipped=float(crit.E(crit.clip_f(ca + cb * v), r, x, di)))
    return dict(hist_fits=fits, clipped_base_check=chk, base=base, a=a, b=b, kappa=kappa, kappa_E=kap, kappa_at_grid_edge=bool(kappa in (GRID[0], GRID[-1])), E_HIST=fits[base]["E_fit_clipped"],
                lin=dict(c0=float(c[0]), c1=float(c[1]), c2=float(c[2])))

def fit_q3(A):
    """ADDENDUM B3': HIST on B5's beta exactly as lib.Hist.look returns it (H1b5: 5-minute slope, daily fallback, clipped 0.2-3) for Q3,
    every common stock-day passing drops 1-5. (B3's raw-fallback version was degenerate: see ADDENDUM.)"""
    t = A["t"]; base = t.H1b5.to_numpy(); m = ((t.grp == 0) & (t.sym != "SPY") & ~t["drop"].isin([1, 2, 3, 4, 5]) & np.isfinite(base) & np.isfinite(A["aft"]).all(1)).to_numpy()
    S = sub(A, m); v = base[m]; r, x, di = S["aft"].astype(float), S["spy_aft"], S["t"].di.to_numpy(); B, Cs = crit.suff(r, x, di)
    a, b = wls(np.c_[np.ones(len(v)), v], B, Cs, di, len(x))
    return dict(a=float(a), b=float(b), sessions=len(x), stock_days=int(m.sum()), fallback_share=float((S["t"].h1_n < 10).mean()),
                E_b5beta_clipped=float(crit.E(crit.clip_f(v), r, x, di)), E_fit_clipped=float(crit.E(crit.clip_f(a + b * v), r, x, di)))


# ------------------------------------------------------------------ forecasts
def forecasts(P, fr):
    """Scored (clipped) forecasts plus the raw pieces, for the rows of P['t']."""
    t = P["t"]; di = t.di.to_numpy(); nd = len(P["days"]); hist = fr["a"] + fr["b"] * t[fr["base"]].to_numpy(); s = np.clip(t.s.to_numpy(), -crit.SMAX, crit.SMAX)
    w = 1 / (1 + fr["kappa"] * t.q.to_numpy()); sm = crit.day_mean(s, di, nd)[di]; L = fr["lin"]
    f = {h: crit.clip_f(t[h].to_numpy()) for h in BASES + ["M1", "M2"]}
    f.update(HIST=crit.clip_f(hist), BLEND=crit.clip_f(hist + w * s), LIN=crit.clip_f(L["c0"] + L["c1"] * hist + L["c2"] * t.M1.to_numpy()),
             BLENDday=crit.clip_f(hist + w * sm), BLENDstock=crit.clip_f(hist + w * (s - sm)))
    return f, dict(hist_raw=hist, s=s, w=w, S=w * s)


# ------------------------------------------------------------------ Q1
def _row(name, d, D, C, n, **kw):
    se = float(crit.day_se(D, C)); return dict(row=name, delta=d, se=se, t=d / se, visible=2.8 * se, se_block5=float(crit.day_se(D, C, block=5)), days=len(C), stock_days=int(n), **kw)

def cmp(name, f, g, r, x, di, **kw):
    """Delta = E(f) - E(g) (> 0: g is the better beta)."""
    d, D, C = crit.delta(f, g, r, x, di); return _row(name, d, D, C, len(r), **kw)

def leadlag_parts(f, g, r5, x5, di):
    xl = x5.copy(); xl[:, 1:] += x5[:, :-1]; xl[:, :-1] += x5[:, 1:]; B = (r5 * xl[di]).sum(1); C = (x5 * x5).sum(1)
    D = crit.dparts(f, g, B, C[di], di, len(x5)); return D.sum() / C.sum(), D, C

def calib(f, B, Cs, di):
    g = pd.Series(f).groupby(di).transform(lambda v: np.ceil(v.rank(method="first") / len(v) * 10)).to_numpy().astype(int)
    T = pd.DataFrame(dict(g=g, B=B, C=Cs, fC=f * Cs)).groupby("g").sum(); T["realized"] = T.B / T.C; T["forecast"] = T.fC / T.C
    sl, ic = np.polyfit(T.forecast, T.realized, 1); return T[["forecast", "realized"]].reset_index(), float(sl), float(ic)

def q1(P, fr, label, etf=None):
    """Every Q1 comparison for one period. Returns (table, calibration table, extras)."""
    t, r, x, di = P["t"], P["aft"].astype(float), P["spy_aft"], P["t"].di.to_numpy(); nd = len(x); f, pc = forecasts(P, fr); R = []; dd = P["days"]
    R.append(cmp("PRIMARY E(HIST) - E(BLEND)", f["HIST"], f["BLEND"], r, x, di, kind="test"))
    for h in ["H2", "H3", "H4", "HIST", "M1", "M2", "BLEND"]: R.append(cmp(f"E(H1) - E({h})", f["H1"], f[h], r, x, di, kind="test"))
    R.append(cmp("E(HIST) - E(LIN)", f["HIST"], f["LIN"], r, x, di, kind="test"))
    if etf is not None:
        fe, _ = forecasts(etf, fr); R.append(cmp("ETF row: E(HIST) - E(BLEND), ETFs", fe["HIST"], fe["BLEND"], etf["aft"].astype(float), etf["spy_aft"], etf["t"].di.to_numpy(), kind="test (described)",
                                                 note=f"E(H1) {crit.E(fe['H1'], etf['aft'].astype(float), etf['spy_aft'], etf['t'].di.to_numpy()):.4f}"))
    r5, x5 = P["r5"].astype(float), P["spy_r5"]
    R.append(cmp("primary on 5-minute steps", f["HIST"], f["BLEND"], r5, x5, di, kind="described repeat"))
    d, D, C = leadlag_parts(f["HIST"], f["BLEND"], r5, x5, di); R.append(_row("primary on 5-minute lead-lag steps", d, D, C, len(r), kind="described repeat"))
    R.append(cmp("E(HIST) - E(BLEND-day)", f["HIST"], f["BLENDday"], r, x, di, kind="described repeat"))
    R.append(cmp("E(HIST) - E(BLEND-stock)", f["HIST"], f["BLENDstock"], r, x, di, kind="described repeat"))
    R.append(cmp("E(M2) - E(M1) (>= 0.01 against M1 = stale-price handicap)", f["M1"], f["M2"], r, x, di, kind="check")); R[-1]["delta"] *= -1; R[-1]["t"] *= -1
    for h in ("H2", "H3"):
        v = t[h + "x"].to_numpy(); m = np.isfinite(v); S = sub(P, m)
        R.append(cmp(f"E(H1) - E({h} without big daily returns)", f["H1"][m], crit.clip_f(v[m]), S["aft"].astype(float), S["spy_aft"], S["t"].di.to_numpy(), kind="check"))
    # robustness rows of the primary (never new findings)
    d0, D, C = crit.delta(f["HIST"], f["BLEND"], r, x, di)
    def days_row(name, m): R.append(_row("primary, " + name, D[m].sum() / C[m].sum(), D[m], C[m], np.isin(di, np.flatnonzero(m)).sum(), kind="robustness"))
    rk = pd.Series(C).rank(ascending=False, method="first").to_numpy(); days_row("without the 5 days with the largest SPY afternoon sum of squares", rk > 5)
    sx = dd.spy_x.to_numpy(); days_row("SPY-up mornings", sx > 0); days_row("SPY-down mornings", sx < 0)
    th = np.ceil(pd.Series(C).rank(method="first") / nd * 3).to_numpy()
    for k, nm in ((1, "lowest"), (2, "middle"), (3, "highest")): days_row(f"{nm} third of SPY afternoon sum of squares", th == k)
    days_row("fifth of days with the largest SPY morning move", np.ceil(pd.Series(np.abs(sx)).rank(method="first") / nd * 5).to_numpy() == 5)
    adv = t.adv.to_numpy()
    for nm, m in (("$1B+ a day", adv >= 1e9), ("$100M-1B", (adv >= 1e8) & (adv < 1e9)), ("$50-100M", (adv >= 5e7) & (adv < 1e8)), ("under $50M", adv < 5e7)):
        S = sub(P, m); R.append(cmp("primary, dollar volume " + nm, f["HIST"][m], f["BLEND"][m], S["aft"].astype(float), S["spy_aft"], S["t"].di.to_numpy(), kind="robustness"))
    T = pd.DataFrame(R); T.insert(0, "period", label)
    # second criterion
    B, Cs = crit.suff(r, x, di); CAL = []; ex = {"E": {k: float(crit.E(v, r, x, di)) for k, v in f.items()}}
    for h in ("H1", "HIST", "BLEND"):
        c, sl, ic = calib(f[h], B, Cs, di); c.insert(0, "forecaster", h); c.insert(0, "period", label); CAL.append(c); ex[f"calib_{h}"] = dict(slope=sl, intercept=ic)
    h, dl = f["HIST"], f["BLEND"] - f["HIST"]; M = np.array([[(h * h * Cs).sum(), (h * dl * Cs).sum()], [(h * dl * Cs).sum(), (dl * dl * Cs).sum()]])
    co = np.linalg.solve(M, [(h * B).sum(), (dl * B).sum()]); ex["pooled_regression"] = dict(coef_HIST=float(co[0]), coef_BLEND_minus_HIST=float(co[1]))
    ex["clip_share"] = {k: float(((v <= crit.LO) | (v >= crit.HI)).mean()) for k, v in f.items()}; ex["mean_w"] = float(pc["w"].mean()); ex["mean_abs_S"] = float(np.abs(pc["S"]).mean())
    return T, pd.concat(CAL, ignore_index=True), ex


# ------------------------------------------------------------------ Q2
def slope_draws(g, x, draws=crit.DRAWS, seed=27):
    """Slope with intercept of g on x over days; returns (slope, redraw slopes [draws]) - whole days redrawn, slope refitted each draw."""
    g, x = np.asarray(g, float), np.asarray(x, float); n = len(g); W = crit.redraw(n, draws, 1, seed)
    f = lambda w: ((w * x * g).sum(-1) - (w * x).sum(-1) * (w * g).sum(-1) / w.sum(-1)) / ((w * x * x).sum(-1) - (w * x).sum(-1) ** 2 / w.sum(-1))
    return float(f(np.ones(n))), f(W)

def gstat(name, g, x, **kw):
    ok = np.isfinite(g) & np.isfinite(x); g, x = g[ok], x[ok]; G, dr = slope_draws(g, x); se = float(dr.std(ddof=1)); v = pd.Series(g * BP); z = v.sort_values(); tot = v.sum()
    m = v.mean(); sem = v.std(ddof=1) / np.sqrt(len(v))
    return dict(test=name, G=G, se=se, t=G / se, visible=2.8 * se, days=int(ok.sum()), mean_gap_bp=m, gap_day_t=m / sem, gap_bp_wo_best_day=z[:-1].mean(),
                gap_best_day_share=(z.iloc[-1] / tot if tot > 0 else None), **kw), dr

def lists(beta_sort, t, x_d, di):
    """LEAD fifths (5 = leaders) formed inside the day's beta fifths; x_d = SPY p0 -> close 17 per day."""
    x = x_d[di]; lead = (t.ret_m.to_numpy() - beta_sort * x) * np.sign(x) / (t.atr / t.p0).to_numpy(); bf = crit.fifth(beta_sort, di); return crit.fifth(lead, di * 5 + bf - 1)

def gap(y, q, di, nd, hi=5, lo=1):
    a = lambda k: np.bincount(di[q == k], weights=y[q == k], minlength=nd) / np.maximum(np.bincount(di[q == k], minlength=nd), 1)
    ok = (np.bincount(di[q == hi], minlength=nd) > 0) & (np.bincount(di[q == lo], minlength=nd) > 0); return np.where(ok, a(hi) - a(lo), np.nan)

def aft_ret(aft): return np.prod(1 + aft.astype(float), axis=1) - 1            # close 18 -> close 76 from the clipped steps

def q2(P, A, fr, cuts, label, last_day):
    """D0..D10 for one period. A = all-symbol tables of every full session that may be read (for D1 / D2); last_day = the latest
    session D1 / D2 may touch (DEV: 2025-12-31)."""
    t, di, dd = P["t"], P["t"].di.to_numpy(), P["days"]; nd = len(dd); f, _ = forecasts(P, fr); xm, xa = dd.spy_x.to_numpy(), dd.spy_ra.to_numpy(); ra = aft_ret(P["aft"])
    size = np.abs(xm) / (dd.spy_atr / dd.spy_p0).to_numpy(); d0 = size >= .20; hed = lambda b: ra - b * xa[di]
    q1_, qH = lists(f["H1"], t, xm, di), lists(f["HIST"], t, xm, di); g0 = gap(hed(f["H1"]), q1_, di, nd); R = []; DR = {}
    def add(name, g, x, m, ref=None, **kw):
        gg = np.where(m, g, np.nan); r, dr = gstat(name, gg, x, **kw); DR[name] = dr
        if ref is not None:                       # paired with G0 on the same days, same redraws
            r0, d0r = gstat("ref", np.where(m & np.isfinite(g), ref, np.nan), xa); r.update(G0_same_days=r0["G"], ratio_to_G0=r["G"] / r0["G"], se_diff_vs_G0=float((dr - d0r).std(ddof=1)))
        R.append(r)
    add("D0 fixed-clock analogue: G with H1, |x| >= 0.20 ATR", g0, xa, d0)
    # D1 / D2: the same lists on the previous / next full session
    full = sorted(A["days"].day); pos = {d: k for k, d in enumerate(full)}; At = A["t"]; Ara = aft_ret(A["aft"]); Ad = A["days"].set_index("day")
    okA = ((At.h1_n >= 10) & np.isfinite(At.H1) & np.isfinite(Ara)).to_numpy(); Aidx = {d: g.index.to_numpy() for d, g in At.groupby("day", sort=False)}; tidx = {d: g.index.to_numpy() for d, g in t.groupby("day", sort=False)}
    allfull = feat_days()
    for name, step in (("D1 same lists, PREVIOUS session's afternoon", -1), ("D2 same lists, NEXT session's afternoon", 1)):
        g, xo = np.full(nd, np.nan), np.full(nd, np.nan)
        for k, d in enumerate(dd.day):
            j = allfull.index(d) + step
            if not d0[k] or j < 0 or j >= len(allfull): continue
            o = allfull[j]
            if o > last_day or abs((pd.Timestamp(o) - pd.Timestamp(d)).days) > 5: continue
            assert o in pos and o <= last_day
            ia = Aidx[o][okA[Aidx[o]]]; ho = pd.Series(Ara[ia] - crit.clip_f(At.H1.to_numpy()[ia]) * Ad.spy_ra[o], index=At.sym.to_numpy()[ia]); it = tidx[d]
            v = ho.reindex(t.sym.to_numpy()[it]).to_numpy(); qq = q1_[it]; a, b = v[(qq == 5) & np.isfinite(v)], v[(qq == 1) & np.isfinite(v)]
            if len(a) >= 10 and len(b) >= 10: g[k] = a.mean() - b.mean(); xo[k] = Ad.spy_ra[o]
        add(name, g, xo, d0, ref=g0)
    add("D3 sort and hedge with HIST", gap(hed(f["HIST"]), qH, di, nd), xa, d0, ref=g0)
    add("D4 sort with HIST, hedge with BLEND", gap(hed(f["BLEND"]), qH, di, nd), xa, d0, ref=g0)
    th = np.where(size < cuts[0], 1, np.where(size < cuts[1], 2, 3))
    for k, nm in ((1, "D5 flat third of SPY morning size"), (2, "D6 middle third"), (3, "D7 big third")): add(nm + ": G with H1", g0, xa, th == k)
    mv = np.abs(t.ret_m.to_numpy() - f["H1"] * xm[di]) / (t.atr / t.p0).to_numpy(); qm = crit.fifth(mv, di * 5 + crit.fifth(f["H1"], di) - 1)
    add("D8 movers of either sign (flat third): top fifth of |own move| minus middle fifth", gap(hed(f["H1"]), qm, di, nd, 5, 3), xa, th == 1)
    add("D9 SPY-up mornings: G with H1", g0, xa, d0 & (xm > 0)); add("D10 SPY-down mornings: G with H1", g0, xa, d0 & (xm < 0))
    T = pd.DataFrame(R); T.insert(0, "period", label); a, b = T.iloc[-2], T.iloc[-1]
    ex = dict(days_in_period=nd, d0_days=int(d0.sum()), third_days=[int((th == k).sum()) for k in (1, 2, 3)], D9_minus_D10=float(a.G - b.G), se_D9_minus_D10=float(np.hypot(a.se, b.se)))
    return T, ex, DR


# ------------------------------------------------------------------ Q4
def spread_bp(adv, px):                                   # B5 lib.py, copied
    s = np.select([adv >= 1e9, adv >= 1e8, adv >= 5e7], [8., 10., 12.], 16.); return np.maximum(s, 100 / px)
def fees_bp(day, px):                                     # B5 lib.py, copied
    sec = 27.8 if day < "2025-05-14" else 0. if day < "2026-04-04" else 20.6
    return sec / 100 + ((.000195 if day >= "2026-01-01" else .000166) + .0001) / px * 1e4
def cost_bp(t, side, hedged=False, wide=1.):              # B5 lib.py, copied (columns: adv, px, day, beta, spy_px)
    s = spread_bp(t.adv.to_numpy(), t.px.to_numpy()); s = np.where(t.adv < 5e7, s * wide, s); f = np.array([fees_bp(a, p) for a, p in zip(t.day, t.px)])
    c = 1 + np.maximum(1, 100 / t.px.to_numpy()) + s + f + 1.2 * (np.asarray(side) < 0)
    if hedged: c = c + t.beta.to_numpy() * (1 + 1 + .3 + np.array([fees_bp(a, p) for a, p in zip(t.day, t.spy_px)]))
    return c
def stats(v):                                             # B5 lib.stats, unrounded
    v = pd.Series(v).dropna(); n = len(v); se = v.std(ddof=1) / np.sqrt(n); z = v.sort_values(); T = v.sum()
    return dict(days=n, mean=v.mean(), se=se, t=v.mean() / se, visible=2.8 * se, wo_best_day=z[:-1].mean(), wo_best_2=z[:-2].mean(), best_day_share=(z.iloc[-1] / T if T > 0 else None))

def q4(P, fr, label, costline=None):
    """K1..K4, one value per day. costline = dict config -> bool (frozen from DEV) saying which get an after-cost row; None = decide here."""
    t, di, dd = P["t"], P["t"].di.to_numpy(), P["days"]; nd = len(dd); f, pc = forecasts(P, fr); S = pc["S"]; atrp = (t.atr / t.p0).to_numpy()
    Sf = crit.fifth(S, di * 5 + crit.fifth(f["HIST"], di) - 1); own = (t.ret_m.to_numpy() - f["BLEND"] * dd.spy_x.to_numpy()[di]) / atrp
    wl = crit.fifth(own, di * 5 + Sf - 1); af = crit.fifth(np.abs(own), di); has = np.isfinite(t.ent.to_numpy())
    h = (np.clip(t.r_q4.to_numpy(), -.20, .20) - f["BLEND"] * dd.spy_rq4.to_numpy()[di]) * BP                 # hedged entry -> exit, bp
    def leg(m, y):
        m = m & has; n = np.bincount(di[m], minlength=nd); return np.where(n > 0, np.bincount(di[m], weights=y[m], minlength=nd) / np.maximum(n, 1), np.nan)
    k1 = leg((Sf == 5) & (wl == 1), h) - leg((Sf == 5) & (wl == 5), h); k2 = leg((Sf == 1) & (wl == 1), h) - leg((Sf == 1) & (wl == 5), h)
    am = np.abs(h) / BP / atrp; k4 = np.nanmean([leg((af == j) & (Sf == 5), am) - leg((af == j) & (Sf == 1), am) for j in range(1, 6)], axis=0)
    ser = dict(K1=k1, K2=k2, K3=k1 - k2, K4=k4); R = []
    names = dict(K1="K1 top S fifth: losers minus winners", K2="K2 bottom S fifth: losers minus winners", K3="K3 = K1 - K2", K4="K4 |afternoon move| / ATR, top S fifth minus bottom (not a trade)")
    c = pd.DataFrame(dict(adv=t.adv, px=t.ent, day=t.day, beta=f["BLEND"], spy_px=dd.spy_ent.to_numpy()[di])); ok = has.copy(); cl, cs = np.full(len(t), np.nan), np.full(len(t), np.nan)
    cl[ok] = cost_bp(c[ok], 1, True); cs[ok] = cost_bp(c[ok], -1, True); etb = t.etb.to_numpy().astype(bool)
    def net(sf, longq, shortq): return leg((Sf == sf) & (wl == longq), h - cl) + leg((Sf == sf) & (wl == shortq) & etb, -h - cs)
    n1 = net(5, 1, 5); nrev2 = net(1, 5, 1); nets = dict(K1=n1, K2=net(1, 1, 5), K3=n1 + nrev2)
    two = float(np.nanmean(leg((Sf == 5) & (wl == 1), cl) + leg((Sf == 5) & (wl == 5) & etb, cs)))
    for k in ("K1", "K2", "K3", "K4"):
        s = stats(ser[k]); unit = "ATR" if k == "K4" else "bp"; worth = (abs(s["mean"]) >= COSTLINE if costline is None else bool(costline[k])) if k != "K4" else False
        row = dict(period=label, config=k, what=names[k], unit=unit, **s, worth_cost_line=worth)
        if worth:
            sn = stats(nets[k]); row.update(net_mean=sn["mean"], net_t=sn["t"], net_wo_best_day=sn["wo_best_day"], net_best_day_share=sn["best_day_share"])
        R.append(row)
    ex = dict(stock_days=len(t), no_bar19_print=int((~has).sum()), top_S_fifth_mean_S=float(S[Sf == 5].mean()), bottom_S_fifth_mean_S=float(S[Sf == 1].mean()),
              stocks_per_leg_median=float(np.median(np.bincount(di[(Sf == 5) & (wl == 1) & has], minlength=nd))), two_side_cost_bp_K1=two,
              short_leg_easy_to_borrow_share=float(etb[(Sf == 5) & (wl == 5) & has].mean()))
    return pd.DataFrame(R), ex, pd.DataFrame(ser, index=dd.day)


# ------------------------------------------------------------------ output
def md(T, cols, fmt):
    L = ["| " + " | ".join(cols.values()) + " |", "|" + "---|" * len(cols)]
    for _, r in T.iterrows():
        L.append("| " + " | ".join(("" if r[c] is None or (isinstance(r[c], float) and np.isnan(r[c])) else fmt.get(c, "{}").format(r[c])) for c in cols) + " |")
    return "\n".join(L)

def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return None if not np.isfinite(o) else round(float(o), 8)
    if isinstance(o, (np.integer,)): return int(o)
    if isinstance(o, (np.bool_,)): return bool(o)
    return o

if __name__ == "__main__":
    P, A = load_dev(); dd = P["days"]; assert len(dd) == 191 and dd.day.max() <= DEV_END
    fr = fit_all(P); fr["q3_hist"] = fit_q3(A)
    size = (np.abs(dd.spy_x) / (dd.spy_atr / dd.spy_p0)).to_numpy(); cuts = [float(v) for v in np.quantile(size, [1 / 3, 2 / 3])]; fr["q2_cuts_abs_x_over_spy_atr"] = cuts
    At = A["t"]; me = ((At.grp == 1) & (At["drop"] == 0) & (At.sym != "SPY") & np.isfinite(A["aft"]).all(1)).to_numpy(); ETF = sub(A, me)
    T1, CAL, X1 = q1(P, fr, "DEV (in-sample)", etf=ETF); T2, X2, _ = q2(P, A, fr, cuts, "DEV (in-sample for D3 / D4)", DEV_END); T4, X4, K = q4(P, fr, "DEV (in-sample)")
    fits = pd.DataFrame([dict(base=h, **v, **{"check_" + k: w for k, w in fr["clipped_base_check"][h].items()}) for h, v in fr["hist_fits"].items()]); kap = pd.DataFrame([dict(kappa=k, E_BLEND=v, E_HIST_minus_E_BLEND=fr["E_HIST"] - v) for k, v in fr["kappa_E"].items()])
    fits.to_csv(RES + "/dev_fit_bases.csv", index=False); kap.to_csv(RES + "/dev_fit_kappa.csv", index=False); T1.to_csv(RES + "/dev_q1.csv", index=False)
    CAL.to_csv(RES + "/dev_q1_calibration.csv", index=False); T2.to_csv(RES + "/dev_q2.csv", index=False); T4.to_csv(RES + "/dev_q4.csv", index=False); K.to_csv(RES + "/dev_q4_days.csv")
    costline = {r.config: bool(r.worth_cost_line) for r in T4.itertuples()}
    out = dict(note="Educational only - not financial advice. B27 DEV fits, frozen before 2026 is read. Source: 2-year history bars.", script="code/dev_fit.py", definitions="PREREG.md + ADDENDUM.md A1-A8, B1-B11, B3'",
               dev=dict(sessions=len(dd), first=dd.day.min(), last=dd.day.max(), stock_days=len(P["t"]), etf_symbol_days=int(me.sum())),
               constants=dict(base=fr["base"], a=fr["a"], b=fr["b"], kappa=fr["kappa"], kappa_at_grid_edge=fr["kappa_at_grid_edge"], kappa_grid=GRID, lin=fr["lin"], s_limit=crit.SMAX, clip=[crit.LO, crit.HI],
                              q3_hist=fr["q3_hist"], q2_cuts_abs_x_over_spy_atr=cuts, q2_d0_min_abs_x_over_spy_atr=.20, q4_cost_line=costline, q4_cost_line_bp=COSTLINE),
               fits=dict(hist_fits=fr["hist_fits"], clipped_base_check_B11_not_used=fr["clipped_base_check"], kappa_E=fr["kappa_E"], E_HIST=fr["E_HIST"]),
               tries=dict(hist_bases=4, kappa_values=14, lin_fit=1, q3_hist_fits=2, clipped_base_check=4, total_fitting_tries=25,
                          note="all in-sample on DEV; PREREG counted 18 (4 + 14); also named: LIN's fit, the Q3 fit twice (B3 degenerate and discarded, B3' kept) and the 4 clipped-base check fits (B11, not used)"),
               dev_numbers=dict(q1=T1.to_dict("records"), q1_extras=X1, q1_calibration=CAL.to_dict("records"), q2=T2.to_dict("records"), q2_extras=X2, q4=T4.to_dict("records"), q4_extras=X4))
    json.dump(clean(out), open(RES + "/frozen.json", "w"), indent=1)
    # ---- readable tables
    f4 = "{:.4f}"; c1 = dict(row="Comparison", kind="Kind", delta="Δ", se="SE (days)", t="t", visible="Smallest visible", se_block5="SE 5-session blocks", days="Days", stock_days="Stock-days")
    fm1 = dict(delta="{:+.4f}", se=f4, t="{:+.1f}", visible=f4, se_block5=f4, stock_days="{:,}")
    c2 = dict(test="Test", G="G", se="SE", t="t", visible="Smallest visible", days="Days", G0_same_days="G0 same days", ratio_to_G0="÷ G0", se_diff_vs_G0="SE of (G − G0)", mean_gap_bp="Mean gap bp", gap_day_t="Gap day t",
              gap_bp_wo_best_day="Gap w/o best day", gap_best_day_share="Best-day share")
    fm2 = dict(G="{:+.3f}", se="{:.3f}", t="{:+.1f}", visible="{:.3f}", G0_same_days="{:+.3f}", ratio_to_G0="{:.2f}", se_diff_vs_G0="{:.3f}", mean_gap_bp="{:+.1f}", gap_day_t="{:+.1f}", gap_bp_wo_best_day="{:+.1f}", gap_best_day_share="{:.0%}")
    c4 = dict(config="Config", what="What", unit="Unit", mean="Mean / day", se="SE", t="Day t", visible="Smallest visible", wo_best_day="W/o best day", wo_best_2="W/o best 2", best_day_share="Best-day share", days="Days",
              worth_cost_line="Worth a cost line (>= 16 bp)?"); fm4 = {k: "{:+.3f}" for k in ("mean", "wo_best_day", "wo_best_2")}; fm4.update(se="{:.3f}", t="{:+.2f}", visible="{:.3f}", best_day_share="{:.0%}")
    if "net_mean" in T4: c4.update(net_mean="After cost", net_t="After-cost t", net_wo_best_day="After cost w/o best day"); fm4.update(net_mean="{:+.1f}", net_t="{:+.2f}", net_wo_best_day="{:+.1f}")
    cf = dict(base="Base", a="a", b="b", E_raw_clipped="E of the raw base (clipped)", E_fit_clipped="E after its fit (scored, clipped)", E_fit_unclipped="E after its fit, no clip", check_a="B11 check: a", check_b="B11 check: b", check_E_fit_clipped="B11 check: E, base clipped before the fit (not used)")
    cal = CAL.pivot(index="g", columns="forecaster", values=["forecast", "realized"]).round(3)
    L = ["Educational only — not financial advice", "", "# B27 DEV tables (frozen before 2026 is read)", "",
         f"Source: **2-year history bars**. Script: `code/dev_fit.py`. Sample: DEV = {len(dd)} sessions ({dd.day.min()}..{dd.day.max()}), {len(P['t']):,} stock-days (common stocks). "
         "**Every number here is in-sample** (the constants were fitted on these days). No 2026 outcome was loaded. Locked block never read. Definitions: PREREG.md, ADDENDUM.md A1-A8, B1-B11 and B3'.", "",
         "## Frozen constants", f"- **HIST = {fr['a']:.4f} + {fr['b']:.4f} x {fr['base']}** (scored clipped 0.2-3).",
         f"- **κ = {fr['kappa']}**" + (" — **at the end of the grid** (not extended)." if fr["kappa_at_grid_edge"] else " (inside the grid).") + f" Mean weight w on the surprise: {X1['mean_w']:.3f}; mean |S| = {X1['mean_abs_S']:.3f}.",
         f"- LIN = {fr['lin']['c0']:.4f} + {fr['lin']['c1']:.4f} x HIST + {fr['lin']['c2']:.4f} x M1 (described only).",
         f"- Q3's HIST (B5's beta as its code returns it, daily fallback, clipped; ADDENDUM B3'): {fr['q3_hist']['a']:.4f} + {fr['q3_hist']['b']:.4f} x beta; {fr['q3_hist']['sessions']} sessions, {fr['q3_hist']['stock_days']:,} stock-days, "
         f"fallback share {fr['q3_hist']['fallback_share']:.1%}; E {fr['q3_hist']['E_b5beta_clipped']:.4f} -> {fr['q3_hist']['E_fit_clipped']:.4f}.",
         f"- Q2 cut points, |x| ÷ (SPY ATR ÷ price): thirds at **{cuts[0]:.4f}** and **{cuts[1]:.4f}**; D0 days need >= 0.20.",
         f"- Q4 cost line (>= 16 bp gross on DEV): " + ", ".join(f"{k} {'yes' if v else 'no'}" for k, v in costline.items()) + ".",
         "- Fitting tries (all in-sample): 4 bases + 14 κ = 18, plus LIN's fit, the Q3 fit twice (the first, B3, was degenerate and is discarded) and 4 clipped-base check fits (B11, not used) = 25.",
         f"- B11 check (not used): best clipped-base fit = {min(fr['clipped_base_check'], key=lambda h: fr['clipped_base_check'][h]['E_fit_clipped'])} with E {min(v['E_fit_clipped'] for v in fr['clipped_base_check'].values()):.4f}, against the frozen HIST's {fr['E_HIST']:.4f}.", "",
         "## HIST: the 4 candidate bases (`results/dev_fit_bases.csv`)", md(fits, cf, {k: f4 for k in cf if k != "base"}), "", "## κ grid (`results/dev_fit_kappa.csv`)",
         md(kap, dict(kappa="κ", E_BLEND="E(BLEND)", E_HIST_minus_E_BLEND="E(HIST) − E(BLEND)"), dict(E_BLEND=f4, E_HIST_minus_E_BLEND="{:+.4f}")), "",
         "## Q1 on DEV, in-sample (`results/dev_q1.csv`)", "Δ > 0 means the second forecaster is the better beta. 0.01 = a typical beta error of 0.10 removed. Pass line (read on 2026 only): Δ >= 0.010, day t >= 3.2.",
         md(T1, c1, fm1), "", "E of each scored forecaster: " + ", ".join(f"{k} {v:.4f}" for k, v in X1["E"].items()) + ".",
         "Share of forecasts sitting on the 0.2 / 3 clip: " + ", ".join(f"{k} {v:.1%}" for k, v in X1["clip_share"].items()) + ".",
         "Shuffled placebo on DEV (κ = 12, H1; `results/prefit_placebo.csv`): −0.0259.", "",
         "### Second criterion, DEV (`results/dev_q1_calibration.csv`)", "Ten groups by forecast inside each day; realized = pooled afternoon beta of the group. Slope 1, intercept 0 = well calibrated.",
         "| Forecaster | Slope | Intercept |", "|---|---|---|"] + [f"| {h} | {X1['calib_' + h]['slope']:.3f} | {X1['calib_' + h]['intercept']:+.3f} |" for h in ("H1", "HIST", "BLEND")] + [
         f"Pooled regression of step returns on HIST x SPY and (BLEND − HIST) x SPY: {X1['pooled_regression']['coef_HIST']:.3f} and {X1['pooled_regression']['coef_BLEND_minus_HIST']:.3f} (near 1 on the second = the morning adds what the blend says).", "",
         "```", cal.to_string(), "```", "",
         "## Q2 on DEV (`results/dev_q2.csv`)", f"G = slope of (leaders − laggards hedged afternoon return) on SPY's afternoon return. D0 days: {X2['d0_days']} of {X2['days_in_period']}; days per third (flat / middle / big): {X2['third_days']}. "
         f"D3 and D4 are in-sample here. Labels are read on 2026, not here. D9 − D10 = {X2['D9_minus_D10']:+.3f} (SE {X2['se_D9_minus_D10']:.3f}).", md(T2, c2, fm2), "",
         "## Q4 on DEV, gross (`results/dev_q4.csv`, per day `results/dev_q4_days.csv`)",
         f"K1-K3 in bp a day before costs (hedged with BLEND, 11:05 -> 15:55); K4 in ATR units. Stocks per leg (median): {X4['stocks_per_leg_median']:.0f}; no bar-19 print: {X4['no_bar19_print']:,} of {X4['stock_days']:,}; "
         f"mean S in the top / bottom S fifth: {X4['top_S_fifth_mean_S']:+.3f} / {X4['bottom_S_fifth_mean_S']:+.3f}. Two-side cost of K1 (B5's table, SPY legs in, shorts easy-to-borrow only: {X4['short_leg_easy_to_borrow_share']:.0%} of the short leg): "
         f"**{X4['two_side_cost_bp_K1']:.1f} bp**. No R figure.", md(T4, c4, fm4), ""]
    open(RES + "/dev_tables.md", "w").write("\n".join(L)); print("\n".join(L))
