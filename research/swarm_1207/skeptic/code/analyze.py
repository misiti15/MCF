"""SWARM_1207 skeptic: re-compute the SIZE claims from own snapshots (build.py). Educational only - not financial advice."""
import sys, json
import numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/wt_skeptic/research/swarm_1207/harness")
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/wt_skeptic")
import swarmlib as S  # only for the chooser-cube option curve (data), not for features/outcomes

OUT = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/skeptic/out"
ETF = {"SPY", "QQQ", "IWM", "DIA", "TQQQ", "SQQQ", "SPXL", "SPXS", "UVXY", "SOXL", "SOXS", "TNA", "TZA", "XLF", "XLE", "XLK",
       "GLD", "SLV", "TLT", "HYG", "EEM", "EFA", "SMH", "XBI", "ARKK", "KWEB", "FXI", "GDX", "GDXJ", "USO", "UNG", "VXX", "LABU",
       "LABD", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XOP", "KRE", "IBIT", "SPXU", "UPRO", "SDS", "SSO", "QLD", "TSLL", "NVDL"}


def prep(win):
    R = pd.read_parquet(f"{OUT}/snap_{win}.parquet")
    R = R[R.nbars >= 380]
    s = R.date.astype(str)
    assert not ((s >= "2024-11-01") & (s <= "2025-02-28")).any()
    spy = R[(R.sym == "SPY") & (R.tod == 1000)].set_index("date")
    spyrng = (spy.rng / spy.atr).rename("spyrng10")
    R = R[~R.sym.isin(ETF)]
    a = R.atr / R.px
    R = R[(R.px >= 5) & R.atr.notna() & (R.adv20 >= 2e6) & (a >= 0.003) & (a <= 0.25)].copy()
    R["mv"] = (R.px - R.o) / R.atr
    R["rng_atr"] = R.rng / R.atr
    R["gap"] = (R.o - R.pc) / R.atr
    R["r_pc"] = (R.px - R.pc) / R.atr
    R["r60"] = (R.px - R.px10) / R.atr
    R["t05"] = ((R.fH >= R.px + 0.5 * R.atr) | (R.fL <= R.px - 0.5 * R.atr)).astype(float)
    R["t10"] = ((R.fH >= R.px + 1.0 * R.atr) | (R.fL <= R.px - 1.0 * R.atr)).astype(float)
    R["in10"] = 1 - R.t10
    R["upfirst"] = ((R.fu < R.fd)).astype(float)
    R["dnfirst"] = ((R.fd < R.fu)).astype(float)
    R["f"] = (R.p55 - R.px) / R.atr
    R["rodrng"] = (np.maximum(R.fH, R.px) - np.minimum(R.fL, R.px)) / R.atr
    # fresh yardstick: today's range so far replaces ATR when it is larger
    y = np.maximum(R.atr, R.rng)
    R["t05_fresh"] = ((R.fH >= R.px + 0.5 * y) | (R.fL <= R.px - 0.5 * y)).astype(float)
    R = R.merge(spyrng, left_on="date", right_index=True, how="left")
    d10 = R[R.tod == 1000].groupby("date").mv.std().rename("disp")
    R = R.merge(d10, left_on="date", right_index=True, how="left")
    return R


def zday(h, base_by_date, dates):
    res = h - base_by_date
    g = pd.Series(res).groupby(np.asarray(dates)).mean()
    return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) > 2 else np.nan


def strad(f, exp, k=1.0):
    xs, ys = zip(*S.option_ret_curve("A", 0.5, 0, exp))
    f = np.asarray(f, float); f = f[~np.isnan(f)] / k
    c = np.interp(np.clip(f, xs[0], xs[-1]), xs, ys); p = np.interp(np.clip(-f, xs[0], xs[-1]), xs, ys)
    return round(float(((c + p) / 2).mean()), 1)


def ev(R, tod, cond, outc, win, extra=False):
    P = R[R.tod == tod]
    m = cond(P).fillna(False).to_numpy(bool)
    E = P[m]
    if len(E) == 0:
        return {"n": 0}
    base = P[outc].mean()
    dbase = P.groupby("date")[outc].mean()
    r = {"n": int(len(E)), "days": int(E.date.nunique()), "hit": round(E[outc].mean(), 4), "base": round(base, 4),
         "lift": round(E[outc].mean() - base, 4),
         "z_daymatched": round(zday(E[outc].to_numpy(), E.date.map(dbase).to_numpy(), E.date), 2),
         "z_day_vs_slotbase": round(zday(E[outc].to_numpy(), base, E.date), 2),
         "max_day_share_of_events": round(E.groupby("date").size().max() / len(E), 3)}
    if extra:
        r.update({"upfirst": round(E.upfirst.mean(), 3), "dnfirst": round(E.dnfirst.mean(), 3),
                  "base_upfirst": round(P.upfirst.mean(), 3), "base_dnfirst": round(P.dnfirst.mean(), 3),
                  "mean_abs_f": round(E.f.abs().mean(), 3), "base_abs_f": round(P.f.abs().mean(), 3),
                  "mean_f_signed": round(E.f.mean(), 3),
                  "t05_fresh_hit": round(E.t05_fresh.mean(), 3), "t05_fresh_base": round(P.t05_fresh.mean(), 3),
                  "rodrng_over_morning_rng": round((E.rodrng / E.rng_atr).median(), 3),
                  "base_rodrng_over_morning_rng": round((P.rodrng / P.rng_atr.clip(lower=0.05)).median(), 3),
                  "straddle_2dte_k1": strad(E.f, 2, 1.0), "straddle_2dte_k1.5": strad(E.f, 2, 1.5), "straddle_2dte_k2": strad(E.f, 2, 2.0),
                  "straddle_7dte_k1": strad(E.f, 7, 1.0), "straddle_7dte_k1.5": strad(E.f, 7, 1.5),
                  "base_straddle_2dte": strad(P.f, 2, 1.0)})
        if win == "X":
            sub = {}
            for lab, lo, hi in (("X_FIT", "2024-09-16", "2025-09-30"), ("X_CHECK", "2025-10-01", "2026-10-08"), ("X_LIVE", "2026-10-09", "2026-12-03")):
                e = E[(E.date >= lo) & (E.date <= hi)]; p = P[(P.date >= lo) & (P.date <= hi)]
                sub[lab] = {"n": int(len(e)), "hit": round(e[outc].mean(), 3) if len(e) else None, "base": round(p[outc].mean(), 3)}
            r["sub"] = sub
    return r


def claims():
    BUSY = lambda P: ((P.mv.abs() >= 1).astype(int) + (P.rvol >= 1.5).astype(int) + (P.gap.abs() >= 0.84).astype(int)
                      + (P.rng_atr >= 1.5).astype(int) + (P.spyrng10 >= 0.386).astype(int) + (P.disp >= 0.395).astype(int))
    return {
        "SIZE:F22_F03_1_9+rvol": (1000, lambda P: (P.mv >= 1) & (P.mv < 9) & (P.rvol >= 1.5), "t05"),
        "SIZE:F02_1100_-9_-1": (1100, lambda P: (P.r60 >= -9) & (P.r60 < -1), "t05"),
        "SIZE:F20_1100_ext_dn": (1100, lambda P: P.r_pc <= -2, "t05"),
        "SIZE:F12_1030_rv3_up": (1030, lambda P: (P.rvol >= 3) & (P.mv > 0), "t05"),
        "D23_spyrng_hi_stk_wider": (1000, lambda P: P.spyrng10 >= 0.386, "wider"),
        "D23_spyrng_lo_stk_narrower": (1000, lambda P: P.spyrng10 <= 0.268, "narrower"),
        "D23_disp_hi_stk_wider": (1000, lambda P: P.disp >= 0.395, "wider"),
        "L1_busy|count=0": (1000, lambda P: BUSY(P) == 0, "t05"),
        "L1_busy|count=1": (1000, lambda P: BUSY(P) == 1, "t05"),
        "L1_busy|count=2": (1000, lambda P: BUSY(P) == 2, "t05"),
        "L1_busy|count=3": (1000, lambda P: BUSY(P) == 3, "t05"),
        "L1_busy|count=4+|t05": (1000, lambda P: BUSY(P) >= 4, "t05"),
        "L1_busy|GAPBIG+RNGWIDE+SPYRNG_HI|t05": (1000, lambda P: (P.gap.abs() >= 0.84) & (P.rng_atr >= 1.5) & (P.spyrng10 >= 0.386), "t05"),
        "L1_busy|RVOL15+GAPBIG+RNGWIDE|t05": (1000, lambda P: (P.rvol >= 1.5) & (P.gap.abs() >= 0.84) & (P.rng_atr >= 1.5), "t05"),
        "L1b_busy11|SHOCKHR+EXT+RVOL15|t05": (1100, lambda P: (P.r60.abs() >= 1) & (P.r_pc.abs() >= 2) & (P.rvol >= 1.5), "t05"),
        "L1_quiet|SPYRNG_LO+RNGQUIET+RVOLLO|t10": (1000, lambda P: (P.spyrng10 <= 0.268) & (P.rng_atr < 0.47) & (P.rvol < 0.63), "in10"),
        # skeptic control: the simplest single size reading
        "CTRL_rng_atr>=1.5": (1000, lambda P: P.rng_atr >= 1.5, "t05"),
    }


if __name__ == "__main__":
    out = {}
    for win in sys.argv[1:]:
        R = prep(win)
        R["wider"] = (R.rodrng > 0.681).astype(float)     # D23 stk median (T3, lane D)
        R["narrower"] = 1 - R.wider
        for cid, (tod, fn, oc) in claims().items():
            r = ev(R, tod, fn, oc, win, extra=(oc != "wider" and oc != "narrower"))
            if oc in ("wider", "narrower"):
                P = R[R.tod == tod]; E = P[fn(P).fillna(False).to_numpy(bool)]
                r["mean_rodrng_atr"] = round(E.rodrng.mean(), 3); r["base_rodrng_atr"] = round(P.rodrng.mean(), 3)
                r["median_rodrng_atr"] = round(E.rodrng.median(), 3); r["base_median_rodrng"] = round(P.rodrng.median(), 3)
                r["n_days_trigger"] = int(E.date.nunique())
            out[f"{cid}|{win}"] = r
            print(cid, win, r, flush=True)
    json.dump(out, open(f"{OUT}/size_{'_'.join(sys.argv[1:])}.json", "w"), indent=0, default=float)
