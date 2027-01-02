"""B27 pre-fit checks (PREREG "Two checks the plan critic runs before any DEV fit"). Only these numbers are printed; the real,
unshuffled Delta is never computed here. Source label: "2-year history bars". Writes results/prefit_planted.csv, prefit_placebo.csv.

1. Planted: stock afternoon steps are SIMULATED as (H1 + 0.3 x s) x SPY's real step + random noise of the stock's ATR size
   (sd per step = ATR / p0 x sqrt(step minutes / 390)); Delta(H1, H1 + 0.3 s) must equal 0.09 x the SPY-weighted mean of s^2 within 20%.
   No real stock afternoon return is read (load_period's `aft` is not touched in this part).
2. Shuffled placebo: kappa = 12, H1 in place of HIST; s is shuffled between stocks of the same day and H1 fifth, 200 shuffles
   (each stock keeps its own weight w = 1 / (1 + 12 q)). Printed: placebo Delta (must be <= 0) and its day-redraw standard error.
Usage: B27_DATA=<dir> python prefit.py        Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crit, features as F
RES = F.RES; KAPPA, NSHUF, STEP_MIN = 12, 200, np.array([25] + [30] * 8 + [25])

def planted(P, seed):
    t, x, di = P["t"], P["spy_aft"], P["t"].di.to_numpy(); nd = len(x); rng = np.random.default_rng(seed)
    H1 = t.H1.to_numpy(); s = np.clip(t.s.to_numpy(), -crit.SMAX, crit.SMAX); C = (x * x).sum(1)
    sd = (t.atr / t.p0).to_numpy()[:, None] * np.sqrt(STEP_MIN / 390)[None, :]
    out = []
    for name, f, g in [("as scored (forecasts clipped 0.2-3)", crit.clip_f(H1), crit.clip_f(H1 + .3 * s)), ("no forecast clip (code check)", H1, H1 + .3 * s)]:
        r = np.clip((H1 + .3 * s)[:, None] * x[di] + rng.normal(0, 1, sd.shape) * sd, -F.CLIP, F.CLIP)       # planted truth is the same in both rows
        d, D, _ = crit.delta(f, g, r, x, di); assert np.isclose(d, crit.E(f, r, x, di) - crit.E(g, r, x, di), rtol=1e-8, atol=1e-12)
        want = .09 * (crit.day_mean(s * s, di, nd) * C).sum() / C.sum()
        exact = (crit.day_mean((f - H1 - .3 * s) ** 2 - (g - H1 - .3 * s) ** 2, di, nd) * C).sum() / C.sum()       # what Delta must be without noise, given the clip
        out.append(dict(row=name, delta_returned=d, target_0p09_mean_s2=want, ratio=d / want, expected_given_clip=exact, ratio_to_expected=d / exact,
                        se_day_redraw=float(crit.day_se(D, C)), share_forecasts_clipped=float(((f != H1) | (g != H1 + .3 * s)).mean()), **{"pass": bool(abs(d / want - 1) <= .2)}))
    return out

def placebo(P, seed):
    t, r, x, di = P["t"], P["aft"].astype(float), P["spy_aft"], P["t"].di.to_numpy(); nd = len(x); rng = np.random.default_rng(seed)
    H1, s, q = t.H1.to_numpy(), t.s.to_numpy(), t.q.to_numpy(); f = crit.clip_f(H1); B, Cs = crit.suff(r, x, di); C = (x * x).sum(1)
    cell = di * 5 + crit.fifth(H1, di) - 1; base = np.argsort(cell, kind="stable"); D = np.empty((NSHUF, nd)); moved = 0
    for k in range(NSHUF):
        sp = np.empty_like(s); src = np.lexsort((rng.random(len(s)), cell)); sp[base] = s[src]; moved += (sp != s).mean()
        assert np.array_equal(cell[base], cell[src])                                  # every value stays inside its day and H1 fifth
        D[k] = crit.dparts(f, crit.blend(H1, sp, q, KAPPA), B, Cs, di, nd)
    d = D.sum(1) / C.sum(); Dm = D.mean(0); se1 = crit.day_se(D, C); se_mean = float(crit.day_se(Dm, C)); seb = float(crit.day_se(Dm, C, block=5))
    return dict(placebo_delta=d.mean(), sd_across_shuffles=d.std(ddof=1), share_shuffles_above_0=float((d > 0).mean()), se_of_placebo_mean=se_mean,
                t_of_placebo_mean=d.mean() / se_mean, se_one_shuffle_median=float(np.median(se1)), se_one_shuffle_max=float(se1.max()),
                se_block5_of_mean=seb, power_se=float(np.median(se1)), smallest_visible=2.8 * float(np.median(se1)), share_s_moved=moved / NSHUF,
                **{"pass": bool(d.mean() <= 0)})

if __name__ == "__main__":
    A, Bq = [], []
    for j, per in enumerate(["DEV", "2026", "ALL"]):
        P = F.load_period(per); n = dict(period=per, sessions=len(P["days"]), stock_days=len(P["t"]))
        A += [dict(**n, **o) for o in planted(P, 100 + j)]
        if per != "ALL": Bq.append(dict(**n, kappa=KAPPA, shuffles=NSHUF, **placebo(P, 200 + j)))
    a, b = pd.DataFrame(A), pd.DataFrame(Bq); a.to_csv(RES + "/prefit_planted.csv", index=False); b.to_csv(RES + "/prefit_placebo.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.float_format", lambda v: f"{v:.5f}")
    print("PLANTED (simulated afternoons)\n", a.to_string(index=False)); print("\nSHUFFLED PLACEBO (kappa 12, H1 base)\n", b.T.to_string())
