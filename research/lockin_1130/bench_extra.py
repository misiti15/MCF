"""LOCKIN-1130 extra checks (written AFTER the first bench_score run; post-hoc, labelled as such in REPORT.md):
(a) time-matched placebo (giveback_1119 Addendum A): each fired day's action at the same clock minute applied to random
    non-fired days of the same split (20 per fired day); excess = actual - placebo;
(b) winners cut, threshold base R >= +0.5R (bench_score's +1R threshold had no lots: targets net of cost sit < 1R);
(c) L3 robustness: fill one minute later, +0.05R extra cost per flattened lot, CHECK / T2 halves, and give-back fraction
    0.3 / 0.7 (2 sensitivity configs, counted);
(d) one-big-day check per setup for L3.
Usage: python bench_extra.py BUILD_DIR OUTDIR. Educational only - not financial advice."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bench_score as BS  # noqa: E402
import mechanics as MC  # noqa: E402
from engine import Lots  # noqa: E402

OUT = sys.argv[2]
X25 = BS.X25
TRIG = {"L1-k0.25": (MC.L1, MC.act_block, lambda cu: MC.first_cross(cu, X25)),
        "L3-k0.25-50": (MC.L3, MC.act_flatten, lambda cu: MC.L3_fire(cu, X25, 0.5)),
        "S1": (MC.S1, None, lambda cu: MC.first_cross(cu, X25)),
        "H1": (MC.H1, None, lambda cu: MC.first_cross(cu, X25))}


def lots_of(d):
    g = BS.C[BS.C.date == d]; ix = np.flatnonzero(BS.TAKEN[g.index.to_numpy()])
    return Lots(g, BS.PC, BS.PA), ix


def actual(d):
    L, T = lots_of(d); cu = BS.CURVE[d]; base = L.r[T]; out = {"date": d, "base": base.sum(), "per": BS.PER[d]}
    for name, (fn, act, tf) in TRIG.items():
        (R, w, xm), t = fn(L, T, cu, X25)
        out[name] = (R.sum() - base.sum(), t, int(((base >= 0.5) & (R < base - 1e-9)).sum()), int((base >= 0.5).sum()))
    # L3 robustness
    t = MC.L3_fire(cu, X25, 0.5)
    if t is not None:
        R1, _, _ = MC.act_flatten(L, T, t + 1)
        R2, w2, _ = MC.act_flatten(L, T, t)
        nflat = int(((L.em[T] <= t) & (L.xm[T] > t + 1)).sum())
        out["L3_delay"] = R1.sum() - base.sum(); out["L3_cost"] = R2.sum() - base.sum() - 0.05 * nflat
        out["L3_set"] = np.bincount(L.si[T], weights=R2 - base, minlength=4)
    else:
        out["L3_delay"] = out["L3_cost"] = 0.0; out["L3_set"] = np.zeros(4)
    for fr in (0.3, 0.7):
        tt = MC.L3_fire(cu, X25, fr)
        out[f"L3_f{fr}"] = (MC.act_flatten(L, T, tt)[0].sum() - base.sum()) if tt is not None else 0.0
    return out


def placebo(args):
    d, t, name = args
    L, T = lots_of(d); base = L.r[T]
    if name == "L1-k0.25" or name in ("S1", "H1"):
        R, _, _ = MC.act_block(L, T, t)
    else:
        R, _, _ = MC.act_flatten(L, T, t)
    return R.sum() - base.sum()


def tstat(x):
    x = np.asarray(x, float)
    return x.mean() / (x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else np.nan


if __name__ == "__main__":
    dates = sorted(BS.CURVE)
    with Pool(3) as p:
        A = list(p.imap(actual, dates, chunksize=4))
    rng = np.random.default_rng(7)
    rows = []
    for name in TRIG:
        for per in ("FIT", "CHECK", "T2"):
            aa = [a for a in A if a["per"] == per]
            fired = [a for a in aa if a[name][1] is not None]; nonf = [a["date"] for a in aa if a[name][1] is None]
            jobs = []
            for a in fired:
                for d2 in rng.choice(nonf, min(20, len(nonf)), replace=False):
                    jobs.append((d2, a[name][1], name))
            with Pool(3) as p:
                pv = np.array(p.map(placebo, jobs, chunksize=16)).reshape(len(fired), -1) if jobs else np.zeros((0, 1))
            act = np.array([a[name][0] for a in fired]); exc = act - pv.mean(1) if len(fired) else np.array([])
            wc = sum(a[name][2] for a in aa); wn = sum(a[name][3] for a in aa)
            rows.append(dict(cfg=name, per=per, fired=len(fired), actual_per_fired=act.mean() if len(act) else np.nan,
                             placebo_per_fired=pv.mean() if len(fired) else np.nan, excess_per_fired=exc.mean() if len(exc) else np.nan,
                             excess_t=tstat(exc), excess_total=exc.sum(), winners_cut=wc, winners=wn, winners_cut_share=wc / wn if wn else np.nan))
    P = pd.DataFrame(rows)
    rob = []
    for per in ("FIT", "CHECK", "T2"):
        aa = pd.DataFrame([{k: v for k, v in a.items() if not isinstance(v, (tuple, np.ndarray))} | {"L3": a["L3-k0.25-50"][0]} for a in A if a["per"] == per]).sort_values("date")
        h = len(aa) // 2
        rob.append(dict(per=per, L3=aa.L3.mean(), t=tstat(aa.L3), delay1=aa.L3_delay.mean(), extra_cost=aa.L3_cost.mean(),
                        half1=aa.L3.iloc[:h].mean(), half1_t=tstat(aa.L3.iloc[:h]), half2=aa.L3.iloc[h:].mean(), half2_t=tstat(aa.L3.iloc[h:]),
                        frac0_3=aa["L3_f0.3"].mean(), frac0_7=aa["L3_f0.7"].mean(),
                        best_day_share=aa.L3.max() / aa.L3.sum() if aa.L3.sum() > 0 else np.nan))
    RB = pd.DataFrame(rob)
    srows = []
    for per in ("CHECK", "T2"):
        aa = [a for a in A if a["per"] == per]
        M = np.array([a["L3_set"] for a in aa])
        for s in range(4):
            col = M[:, s]; tot = col.sum()
            srows.append(dict(per=per, setup=BS.P4[s], dR=tot, days_better=int((col > 1e-9).sum()), days_worse=int((col < -1e-9).sum()),
                              best_day_share=col.max() / tot if tot > 0 else np.nan, dR_wo_best=tot - col.max()))
    SS = pd.DataFrame(srows)
    os.makedirs(OUT, exist_ok=True); P.to_csv(f"{OUT}/bench_placebo.csv", index=False); RB.to_csv(f"{OUT}/bench_L3_robust.csv", index=False)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    txt = "POST-HOC: time-matched placebo (same action, same clock minute, on non-fired days of the split) and winners cut (base R >= +0.5R)\n"
    txt += P.round(3).to_string(index=False)
    txt += "\n\nL3-k0.25-50 robustness (dR per day)\n" + RB.round(3).to_string(index=False)
    txt += "\n\nL3-k0.25-50 per setup (one-big-day check)\n" + SS.round(2).to_string(index=False)
    open(f"{OUT}/bench_extra_out.txt", "w").write(txt + "\n\nEducational only - not financial advice.\n"); print(txt)
