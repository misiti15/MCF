"""B4 T2 (FIT only): SPY's next 30 / 60 min on one ETF's hedged last-30-min z, controlling for SPY's last 30 min and time-of-day dummies.
23 ETFs x 2 horizons = 46 configs, clustered by day, BH 10%. Educational only - not financial advice."""
import json
import numpy as np, pandas as pd
from scipy import stats
import lib
CORE = "XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC".split()
EXT = "SMH XBI KRE IGV GDX XOP ITB XRT IYT IBB OIH KBE".split()
HALT = ["2020-03-09", "2020-03-12", "2020-03-16", "2020-03-18"]
RNG = np.random.default_rng(20261224)

def bh(p):
    p = np.asarray(p); o = np.argsort(p); q = p[o] * len(p) / np.arange(1, len(p) + 1)
    r = np.empty(len(p)); r[o] = np.minimum(np.minimum.accumulate(q[::-1])[::-1], 1); return r

def resid(g):
    """z30 with controls (c dummies, SPY last 30 min) projected out, and the projection itself."""
    X = np.column_stack([(g.c.to_numpy() == c).astype(float) for c in np.sort(g.c.unique())] + [g.m30.to_numpy() * 1e4])
    Q, _ = np.linalg.qr(X); M = lambda v: v - Q @ (Q.T @ v)
    return M(g.z30.to_numpy()), M, X.shape[1] + 1

def fit(x, M, k, y, day, nd):
    """FWL slope with day-clustered (CR1) standard error; partial = share of day contributions."""
    yr = M(y); sxx = x @ x; b = x @ yr / sxx; u = yr - b * x; n = len(y)
    s = np.bincount(day, x * u, nd); se = np.sqrt((s @ s) * nd / (nd - 1) * (n - 1) / (n - k)) / sxx
    tot = ((y - y.mean()) ** 2).sum(); return b, se, b * b * sxx / tot, yr

d = lib.load("FIT"); assert d.date.max() <= "2021-12-31" and d.date.min() >= "2016-04-01"
spy = d[(d.sym == "SPY")]; d = d[d.c.between(630, 870) & d.sym.isin(CORE + EXT) & (d.cover >= .95)]
rows = []; plant = []; null = []
for s in CORE + EXT:
    for h in (30, 60):
        g = d[(d.sym == s)].dropna(subset=["z30", "m30", f"m_e_{h}"]); y = 1e4 * g[f"m_e_{h}"].to_numpy()
        x, M, k = resid(g); day, u = pd.factorize(g.date); nd = len(u); b, se, r2, yr = fit(x, M, k, y, day, nd); sg = np.sign(b)
        p = lambda t: 2 * stats.t.sf(abs(t), nd - 1)
        num = np.bincount(day, x * yr, nd) * sg; den = np.bincount(day, x * x, nd); o = np.argsort(-num)   # days by contribution to the slope
        lo = [sg * np.delete(num, o[:j]).sum() / np.delete(den, o[:j]).sum() for j in (1, 2)]
        gh = g[~g.date.isin(HALT)]; xh, Mh, kh = resid(gh); dh, uh = pd.factorize(gh.date)
        bh_, seh, _, _ = fit(xh, Mh, kh, 1e4 * gh[f"m_e_{h}"].to_numpy(), dh, len(uh))
        rows.append(dict(sym=s, group="CORE" if s in CORE else "EXT", horizon=h, n=len(g), days=nd, first=g.date.min(), coef_bp_per_z=b, se=se, t=b / se, p=p(b / se), sign="+" if b > 0 else "-",
            incr_r2=r2, wo_best_day=lo[0], wo_best2=lo[1], best_day_share=num[o[0]] / num.sum(), coef_no_halt=bh_, t_no_halt=bh_ / seh))
        # planted 1 bp per z on a no-signal outcome: SPY outcomes moved as whole days to other dates (keeps clustering and time of day), plus the plant
        Y = g.assign(y=y).pivot(index="date", columns="c", values="y"); full = Y.dropna(); A = full.to_numpy(); cs = {c: i for i, c in enumerate(full.columns)}
        ci = g.c.map(cs).to_numpy(); z = g.z30.to_numpy()
        for _ in range(100):
            y0 = A[RNG.integers(0, len(A), nd)][day, ci]; b0, s0, _, _ = fit(x, M, k, y0, day, nd); b1, s1, _, _ = fit(x, M, k, y0 + z, day, nd)
            null.append((s, h, _, p(b0 / s0))); plant.append((s, h, b1, b1 / s1, p(b1 / s1)))
        ba, sa, _, _ = fit(x, M, k, y + z, day, nd); rows[-1].update(t_real_plus_1bp=ba / sa, min_detectable_bp=2.8 * se,
            power_1bp_5pct=stats.norm.sf(1.96 - 1 / se), power_1bp_bh1=stats.norm.sf(stats.norm.isf(.05 / 46) - 1 / se))   # at the REAL clustered se (stricter than the shuffled-day plant); bh1 = must pass BH as the only effect
r = pd.DataFrame(rows); r.insert(10, "bh_q", bh(r.p)); r["bh10"] = r.bh_q <= .10
cost, csf, ru = spy.cost.median(), spy.cost_sf.median(), spy.r_unit.median()
r["move2z_bp"] = 2 * r.coef_bp_per_z.abs(); r["move2z_vs_full_cost"] = r.move2z_bp / cost; r["move2z_net_full"] = r.move2z_bp - cost; r["move2z_net_sf"] = r.move2z_bp - csf
r["move2z_net_full_R"] = r.move2z_net_full / ru
pl = pd.DataFrame(plant, columns=["sym", "h", "b", "t", "p"]); pl["ok"] = (pl.p < .05) & (pl.b > 0); pl["ok31"] = (pl.t > 3.1)
r = r.merge(pl.groupby(["sym", "h"]).agg(plant_mean=("b", "mean"), plant_found_5pct=("ok", "mean"), plant_found_t31=("ok31", "mean")).reset_index().rename(columns={"h": "horizon"}), on=["sym", "horizon"])
P = r.p.round(6), r.incr_r2.round(7); r = r.round(3); r["p"], r["incr_r2"] = P; r.sort_values("p").to_csv(f"{lib.RES}/t2_fit.csv", index=False)
nl = pd.DataFrame(null, columns=["s", "h", "_", "p"])
S = dict(configs=46, bh10_survivors=int(r.bh10.sum()), p_lt_05=int((r.p < .05).sum()), positive=int((r.coef_bp_per_z > 0).sum()), spy_cost_full_bp=cost, spy_cost_spread_fees_bp=csf, spy_r_unit_bp=ru,
    max_abs_coef=r.coef_bp_per_z.abs().max(), max_move2z_bp=r.move2z_bp.max(), max_abs_t=r.t.abs().max(), max_incr_r2=r.incr_r2.max(), median_se={h: g.se.median() for h, g in r.groupby("horizon")},
    plant_mean=pl.b.mean(), plant_found_5pct={h: g.ok.mean() for h, g in pl.groupby("h")}, plant_found_t31={h: g.ok31.mean() for h, g in pl.groupby("h")}, false_alarm_5pct=(nl.p < .05).mean(), power_real_se_5pct={h: g.power_1bp_5pct.median() for h, g in r.groupby('horizon')}, power_real_se_bh1={h: g.power_1bp_bh1.median() for h, g in r.groupby('horizon')}, configs_power80=int((r.power_1bp_5pct >= .8).sum()), max_ci_abs_bp=float((r.coef_bp_per_z.abs() + 1.96 * r.se).max()), ci_2z_below_cost=int((2 * (r.coef_bp_per_z.abs() + 1.96 * r.se) < cost).sum()), real_plus_plant_t2=int((r.t_real_plus_1bp > 2).sum()))
S = json.loads(json.dumps(S, default=float), parse_float=lambda v: round(float(v), 5)); json.dump(S, open(f"{lib.RES}/t2_fit_summary.json", "w"), indent=1); print(json.dumps(S, indent=1))
print(r.sort_values("p").drop(columns=["group", "first", "se"]).to_string())
