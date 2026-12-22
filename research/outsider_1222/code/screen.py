"""Round 4: systematic condition screen (the 'start-to-finish pipeline' demo, option C in FASTEST_BACKTESTING.md).
At 4 decision times, every liquid symbol-day is placed in one cell of a 5x3x5x2x3 grid
(gap x relative volume x move-since-open in ATR x side of VWAP x SPY move-since-open). Trade = enter at the decision bar's
OPEN, exit at the 15:55 bar CLOSE (time exit), costs per PREREG. Direction of each cell = sign of its FIT mean (counted
as 2 configs per cell). Selection on FIT only: >= 150 trades, >= 100 days, fit day-t (t of per-day mean net) >= 4.0
(Bonferroni ~5% over 3,600 configs). Up to 10 cells, best fit t first. CHECK scored once for the selected cells, then the
selected cells are re-run in the full engine with a 1 ATR stop (R defined) for the standard report."""
import os, json, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
import engine as E, panel
from setups import M, EOD, liquid, relvol, build
OUT = os.path.join(os.path.dirname(__file__), "..", "results")
TIMES = {"10:00": M(10, 0), "11:00": M(11, 0), "13:00": M(13, 0), "14:30": M(14, 30)}
GAPB = [-np.inf, -0.03, -0.01, 0.01, 0.03, np.inf]
RVB = [-np.inf, 1.0, 2.0, np.inf]
MVB = [-np.inf, -1.0, -0.3, 0.3, 1.0, np.inf]
SPB = [-np.inf, -0.003, 0.003, np.inf]

def cost_vec(P, s, px, side):
    names = np.array(P.syms)[s]; hv = np.isin(names, list(E.HIVOL)); li = np.isin(names, list(E.LEVINV))
    hs = np.maximum(0.005 / px, 0.5e-4) * np.where(hv, 2, 1)
    return 2 * (1e-4 + hs) + 0.25e-4 + np.where(side < 0, np.where(hv | li, 5e-4, 2e-4), 0)

def frame(P):
    ok = liquid(P); spy = P.s("SPY"); out = []
    for tl, T in TIMES.items():
        s, d = np.where(ok)
        rv = relvol(P, T)[s, d]; mv = ((P.c[:, :, T - 1] - P.dopen) / P.atr)[s, d]
        vw = (P.c[:, :, T - 1] > P.vwap[:, :, T - 1])[s, d]
        sp = (P.c[spy, :, T - 1] / P.dopen[spy] - 1)[d]
        ep = P.o[s, d, T]; xp = P.c[s, d, EOD]
        f = pd.DataFrame(dict(T=tl, s=s, d=d, date=P.dates[d], g=np.digitize(P.gap[s, d], GAPB), rv=np.digitize(rv, RVB),
                              mv=np.digitize(mv, MVB), vw=vw.astype(int), sp=np.digitize(sp, SPB), ep=ep, ret=xp / ep - 1))
        f = f[np.isfinite(f.ret) & np.isfinite(rv) & np.isfinite(mv)]
        f["cl"] = cost_vec(P, f.s.values, f.ep.values, 1); f["cs"] = cost_vec(P, f.s.values, f.ep.values, -1)
        out.append(f)
    return pd.concat(out, ignore_index=True)

def daystats(net, date):
    g = pd.Series(net).groupby(date.values).mean(); n = len(g)
    t = g.mean() / (g.std(ddof=1) / np.sqrt(n)) if n > 2 and g.std() > 0 else np.nan
    return n, t

def main():
    P = E.Panel(); F = frame(P)
    fit = (F.date >= panel.FIT[0]) & (F.date <= panel.FIT[1]); chk = (F.date >= panel.CHECK[0]) & (F.date <= panel.CHECK[1])
    keys = ["T", "g", "rv", "mv", "vw", "sp"]
    rows = []
    for k, grp in F[fit].groupby(keys):
        if len(grp) < 150: continue
        m = grp.ret.mean(); side = 1 if m > 0 else -1
        net = side * grp.ret.values - (grp.cl.values if side > 0 else grp.cs.values)
        nd, t = daystats(net, grp.date)
        rows.append(dict(zip(keys, k), side=side, fit_n=len(grp), fit_days=nd, fit_avg_bp=net.mean() * 1e4, fit_day_t=t))
    S = pd.DataFrame(rows)
    n_cells = F[fit].groupby(keys).ngroups
    print("cells with any fit data:", n_cells, "cells with >=150 fit trades:", len(S), "configs counted (x2 directions):", 2 * n_cells)
    sel = S[(S.fit_days >= 100) & (S.fit_day_t >= 4.0)].sort_values("fit_day_t", ascending=False).head(10)
    S.sort_values("fit_day_t", ascending=False).to_csv(f"{OUT}/screen_fit_cells.csv", index=False, float_format="%.3f")
    print("selected:", len(sel)); res = []
    for _, r in sel.iterrows():
        q = F[chk]
        for kk in keys: q = q[q[kk] == r[kk]]
        net = r.side * q.ret.values - (q.cl.values if r.side > 0 else q.cs.values)
        nd, t = daystats(net, q.date) if len(q) else (0, np.nan)
        # full engine run with a 1-ATR stop for the standard report
        a = F[(F.T == r["T"])]
        for kk in keys[1:]: a = a[a[kk] == r[kk]]
        Tm = TIMES[r["T"]]; s, d = a.s.values, a.d.values
        stop = P.c[s, d, Tm - 1] - r.side * 1.0 * P.atr[s, d]
        tr = E.simulate(P, build(P, s, d, np.full(len(s), Tm), int(r.side), stop))
        name = f"screen_{r['T'].replace(':', '')}_g{r.g}_rv{r.rv}_mv{r.mv}_vw{r.vw}_sp{r.sp}"
        tr.to_parquet(f"/home/user/outsider_data/trades/{name}.parquet")
        cf, cc = E.stats(E.period(tr, "fit")), E.stats(E.period(tr, "check"))
        res.append(dict(setup=name, **r.to_dict(), chk_n_timeexit=len(q), chk_avg_bp_timeexit=net.mean() * 1e4 if len(q) else np.nan, chk_day_t_timeexit=t,
                        **{f"fit_{k}": v for k, v in cf.items()}, **{f"chk_{k}": v for k, v in cc.items()}))
        print(name, "side", r.side, f"fit n={r.fit_n} bp={r.fit_avg_bp:.2f} t={r.fit_day_t:.2f} | chk(time-exit) n={len(q)} bp={res[-1]['chk_avg_bp_timeexit']:.2f} t={t:.2f} | engine chk bp={cc.get('avg_bp', np.nan):.2f} t={cc.get('day_t', np.nan):.2f}")
    pd.DataFrame(res).to_csv(f"{OUT}/summary_screen.csv", index=False, float_format="%.4f")

if __name__ == "__main__" and not os.environ.get("EXPLORE"):
    main()

def explore(top=10):
    """EXPLORATORY, outside the pre-registered gate (no cell reached fit t >= 4): check-period result of the 10 cells with the
    highest fit t, to see whether fit ranking carries over at all. Not a verdict."""
    P = E.Panel(); F = frame(P); S = pd.read_csv(f"{OUT}/screen_fit_cells.csv").head(top)
    chk = (F.date >= panel.CHECK[0]) & (F.date <= panel.CHECK[1]); keys = ["T", "g", "rv", "mv", "vw", "sp"]; res = []
    for _, r in S.iterrows():
        q = F[chk]
        for kk in keys: q = q[q[kk] == r[kk]]
        net = r.side * q.ret.values - (q.cl.values if r.side > 0 else q.cs.values)
        nd, t = daystats(net, q.date) if len(q) > 2 else (len(q), np.nan)
        res.append(dict(**r.to_dict(), chk_n=len(q), chk_days=nd, chk_avg_bp=net.mean() * 1e4 if len(q) else np.nan, chk_day_t=t))
    out = pd.DataFrame(res); out.to_csv(f"{OUT}/screen_exploratory_top10.csv", index=False, float_format="%.3f"); print(out.round(2).to_string())

if __name__ == "__main__" and os.environ.get("EXPLORE"):
    explore()
