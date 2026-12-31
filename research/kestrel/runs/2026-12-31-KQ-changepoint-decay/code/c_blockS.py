"""KQ-07 analyst C, Block S: placebo calibration (CAL), CONFIRM, planted-change delay (SELECT then EVAL), the
dominant-session-out and date-transfer checks, and the three as-is rule points, for the 8 baselines (PREREG 3, 4).
Educational only - not financial advice.

Source: Live (paper run 1), LR8 after costs, DEV sessions idx 0..39 (2026-10-06..12-01, all before ARENA) only.
Order enforced in code: CAL -> CONFIRM -> thresholds files -> SELECT -> c_select.csv -> EVAL -> robustness.
Run from anywhere: python code/c_blockS.py   (3 processes, a few minutes).
"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c_core as cc  # noqa: E402

SETS = {"CAL": (0, 2000), "CONFIRM": (2000, 4000), "SELECT": (4000, 6000), "EVAL": (6000, 8000)}
ALPHAS = {"a10": 0.10, "a05": 0.05, "a20": 0.20}
PLANTS = [("step", -0.05, 26), ("step", -0.10, 26), ("step", -0.20, 26), ("step", -0.40, 26), ("step", -0.60, 26),
          ("step", -0.40, 36), ("ramp", -0.40, 26)]
PRIMARY = ("step", -0.40, 26)
SKIPS = {"": (), "_no1125": (36,), "_no3": (36, 7, 34)}
FAMILY = {"B-ROLL": "rolling mean (level)", "B-ROLLZ": "rolling mean vs early level", "B-CUM": "cumulative R",
          "B-FOOT": "FOOTRACE-EXIT shape", "A-CUS": "CUSUM (C re-implementation)", "B-BOC": "BOCPD (C re-implementation)"}

_G = {}


def _init():
    P = cc.load_panel()
    _G["dev"] = cc.dev_series(P)
    _G["pools"] = cc.pools(P, _G["dev"])
    _G["P"] = P
    _G["D"] = {}


def _draws(name):
    if name not in _G["D"]:
        if name in SETS:
            _G["D"][name] = cc.draws(*SETS[name])
        elif name == "EARLY":
            _G["D"][name] = cc.draws(0, 1000, seed0=70750000, lo=0, hi=20)
        elif name == "LATE":
            _G["D"][name] = cc.draws(0, 1000, seed0=70760000, lo=20, hi=40)
    return _G["D"][name]


def _configs(stype, e0, pl, skip):
    cfg = list(cc.BASE)
    if stype == "X1" and e0 == 0.10 and not skip and pl in (("none", 0, 0), PRIMARY):
        cfg += cc.OUTSIDE
    return cfg


def work_cal(s):
    """Per series: maximum of each statistic over sessions 16..45 in CAL worlds (no change, e0 = +0.10)."""
    out = {}
    for st in ("X1", "X2"):
        X, N = cc.stream(_draws("CAL"), _G["pools"][s], st, e0=0.10)
        S = cc.all_stats(X, N, _configs(st, 0.10, ("none", 0, 0), ()))
        for c, v in S.items():
            out[(st, c)] = v[:, cc.FAR_LO - 1:cc.FAR_HI].max(1)
    return s, out


def work_jobs(args):
    """Per series: first-alarm session per job x config x threshold label."""
    s, jobs, thr = args
    out = {}
    for job in jobs:
        ws, st, e0, pl, skipname = job
        X, N = cc.stream(_draws(ws), _G["pools"][s], st, e0=e0, skip=SKIPS[skipname])
        X = cc.plant(X, pl[0], pl[1], pl[2])
        S = cc.all_stats(X, N, _configs(st, e0, pl, SKIPS[skipname]))
        for c, v in S.items():
            for lab, th in thr[(st, c)].items():
                if np.isfinite(th):
                    out[job + (c, lab)] = cc.first_alarm(v, th)
    return s, out


def work_transfer(s):
    """Per series: max statistic over 16..45 in EARLY-half and LATE-half worlds (X1, e0 = +0.10, half means)."""
    pool = _G["pools"][s]
    out = {}
    for name, lo, hi in (("EARLY", 0, 20), ("LATE", 20, 40)):
        act = pool["act"].copy(); act[:lo] = False; act[hi:] = False
        p2 = dict(pool, act=act)
        X, N = cc.stream(_draws(name), p2, "X1", e0=0.10, centre=pool["X1"][act].mean())
        S = cc.baseline_stats(X, N)
        for c, v in S.items():
            out[(name, c)] = v[:, cc.FAR_LO - 1:cc.FAR_HI].max(1)
    return s, out


def far_summary(F):
    """F: (series, worlds) first-alarm sessions in a no-change world."""
    hit = (F > 0) & (F <= cc.FAR_HI)
    per_s = hit.mean(1)
    return dict(far=per_s.mean(), se=hit.mean(0).std(ddof=1) / np.sqrt(hit.shape[1]),
                p10=np.quantile(per_s, .1), p50=np.quantile(per_s, .5), p90=np.quantile(per_s, .9))


def delay_summary(F, tau):
    """F: (series, worlds). Returns the per-series table and the equal-weight summary (PREREG section 3)."""
    rows = []
    pooled = []
    worldsum = np.zeros(F.shape[1]); worldn = np.zeros(F.shape[1])
    for i in range(F.shape[0]):
        f = F[i].astype(float)
        pre = (f > 0) & (f < tau)
        ok = ~pre
        d = np.where(f[ok] >= tau, f[ok] - tau + 1, np.inf)
        d20 = np.minimum(d, 20.0)
        dc = np.where(d <= 20, d, 21.0)
        rows.append(dict(n_valid=int(ok.sum()), pre_tau_alarm_share=pre.mean(), rmd20=d20.mean(), pd10=(d <= 10).mean(),
                         pd20=(d <= 20).mean(), median_delay_cens=np.median(dc)))
        pooled.append(dc)
        worldsum[ok] += d20; worldn[ok] += 1
    per = pd.DataFrame(rows)
    pooled = np.concatenate(pooled)
    wm = worldsum[worldn > 0] / worldn[worldn > 0]
    summ = dict(n_valid=int(per.n_valid.sum()), pre_tau_alarm_share=per.pre_tau_alarm_share.mean(), rmd20=per.rmd20.mean(),
                pd10=per.pd10.mean(), pd20=per.pd20.mean(), median_delay_cens=per.median_delay_cens.mean(),
                rmd20_se=wm.std(ddof=1) / np.sqrt(len(wm)), delay_q25=np.quantile(pooled, .25),
                delay_q50=np.quantile(pooled, .5), delay_q75=np.quantile(pooled, .75))
    return per, summ


def family(c):
    for k in sorted(FAMILY, key=len, reverse=True):
        if c.startswith(k):
            return FAMILY[k]
    return c


def main():
    t0 = time.time()
    cc.RES.mkdir(exist_ok=True)
    _init()
    dev = _G["dev"]
    assert len(dev) == 42 and dev[0] == "CWT05-flush-m05-v3-long", (len(dev), dev[0])
    nS = len(dev)
    pool = Pool(3, initializer=_init)

    # ---------------------------------------------------------------- 1. CAL -> thresholds
    M = {}
    for s, out in pool.imap_unordered(work_cal, dev):
        for k, v in out.items():
            M.setdefault(k, {})[s] = v
    M = {k: np.stack([v[s] for s in dev]) for k, v in M.items()}
    thr = {}
    asis_nat_cal = {}
    for (st, c), m in M.items():
        thr[(st, c)] = {lab: float(cc.q_higher(m, 1 - a)) for lab, a in ALPHAS.items()}
        if c in cc.OUTSIDE:
            thr[(st, c)] = {"a10": thr[(st, c)]["a10"]}
    for c, v in cc.ASIS.items():
        thr[("X1", c)]["asis"] = v
        asis_nat_cal[c] = float((M[("X1", c)] >= v).mean())
    rethr = []
    for c, far in asis_nat_cal.items():
        for o in cc.OUTSIDE:
            ok = 0.01 <= far <= 0.50
            th = float(cc.q_higher(M[("X1", o)], 1 - far)) if ok else float("nan")
            thr[("X1", o)]["asis_" + c] = th if ok else float("inf")
            rethr.append(dict(asis_rule=c, asis_threshold=cc.ASIS[c], natural_far_cal=far, outside=o, threshold=th,
                              matchable=int(ok), far_cal=float((M[("X1", o)] >= th).mean()) if ok else np.nan))
    print("CAL done", round(time.time() - t0), "s; anchor B-ROLLZ10 X1 a10 threshold", thr[("X1", "B-ROLLZ10")]["a10"])

    def run(jobs):
        res = {}
        for s, out in pool.imap_unordered(work_jobs, [(s, jobs, thr) for s in dev]):
            for k, v in out.items():
                res.setdefault(k, {})[s] = v
        return {k: np.stack([v[s] for s in dev]) for k, v in res.items()}

    NONE = ("none", 0, 0)
    # ---------------------------------------------------------------- 2. CONFIRM (+ e0 sensitivity)
    conf = run([("CONFIRM", st, e0, NONE, "") for st in ("X1", "X2") for e0 in (0.10, 0.0, -0.10)])
    trows = []
    flags = {}
    for (st, c), labs in sorted(thr.items()):
        if c in cc.OUTSIDE:
            continue
        for lab, a in ALPHAS.items():
            th = labs[lab]
            fin = np.isfinite(th)
            fs = far_summary(conf[("CONFIRM", st, 0.10, NONE, "", c, lab)]) if fin else dict(far=np.nan, se=np.nan, p10=np.nan, p50=np.nan, p90=np.nan)
            f0 = far_summary(conf[("CONFIRM", st, 0.0, NONE, "", c, lab)])["far"] if fin else np.nan
            fm = far_summary(conf[("CONFIRM", st, -0.10, NONE, "", c, lab)])["far"] if fin else np.nan
            matchable = int(fin and 0.7 * a <= fs["far"] <= 1.3 * a)
            uneven = int(fin and fs["p90"] > 0.25)
            flags[(st, c, lab)] = (matchable, uneven)
            trows.append(dict(series_type=st, detector=family(c), config=c, alpha=a, threshold=th,
                              far_cal=float((M[(st, c)] >= th).mean()) if fin else np.nan, far_confirm=fs["far"],
                              far_p10=fs["p10"], far_p50=fs["p50"], far_p90=fs["p90"], far_e0_0=f0, far_e0_m010=fm,
                              matchable=matchable, uneven=uneven, far_confirm_se=fs["se"]))
    TH = pd.DataFrame(trows)
    TH.to_csv(cc.RES / "thresholds_C.csv", index=False, float_format="%.6g")
    # as-is natural rates, CONFIRM worlds, three e0
    arows = []
    for c, v in cc.ASIS.items():
        r = dict(config=c, asis_threshold=v, natural_far_cal_e0p010=asis_nat_cal[c])
        for e0, nm in ((0.10, "e0p010"), (0.0, "e0_0"), (-0.10, "e0m010")):
            fs = far_summary(conf[("CONFIRM", "X1", e0, NONE, "", c, "asis")])
            r["natural_far_confirm_" + nm] = fs["far"]; r["se_" + nm] = fs["se"]
            if e0 == 0.10:
                r["far_p10"], r["far_p50"], r["far_p90"] = fs["p10"], fs["p50"], fs["p90"]
        r["matchable"] = int(0.01 <= asis_nat_cal[c] <= 0.50)
        arows.append(r)
    for r in rethr:
        k = ("CONFIRM", "X1", 0.10, NONE, "", r["outside"], "asis_" + r["asis_rule"])
        r["far_confirm"] = far_summary(conf[k])["far"] if k in conf else np.nan
    out_conf = {o: dict(threshold_a10=thr[("X1", o)]["a10"],
                        far_confirm=float(far_summary(conf[("CONFIRM", "X1", 0.10, NONE, "", o, "a10")])["far"]))
                for o in cc.OUTSIDE}
    js = dict(
        note="Educational only - not financial advice. Live, LR8 after costs. Thresholds calibrated on DEV noise only "
             "(sessions idx 0..39, 2026-10-06..12-01, before ARENA), CAL worlds 0..1999, e0 = +0.10R. Frozen: the "
             "HOLDOUT is scored from these values.",
        rule="alarm = statistic >= threshold at a monitored session (t >= 16 and cumulative lots >= 30)",
        thresholds={st: {c: {lab: thr[(st, c)][lab] for lab in ALPHAS} for c in cc.BASE} for st in ("X1", "X2")},
        x3_uses="X1 thresholds", asis_points=cc.ASIS, asis_natural_far_cal=asis_nat_cal,
        outside_reimplementation_by_C={"warning": "C's own re-implementation of the two outside primaries, used only for the "
                                       "as-is comparison; compare threshold_a10 with analysts A / B before relying on it",
                                       "a10": out_conf, "rethresholds": rethr},
        anchor_B_ROLLZ10_X1=dict(threshold_cal=thr[("X1", "B-ROLLZ10")]["a10"],
                                 far_confirm=float(TH[(TH.series_type == "X1") & (TH.config == "B-ROLLZ10") & (TH.alpha == 0.10)].far_confirm.iloc[0])),
        counts=dict(configurations=8, alpha_levels=3, series_types=2, thresholds_main=48, outside_rethresholds=6),
        dev_series=dev)
    (cc.RES / "thresholds_C.json").write_text(json.dumps(js, indent=1, default=float))
    pd.DataFrame(arows).to_csv(cc.RES / "c_asis_far.csv", index=False, float_format="%.6g")
    print("CONFIRM done, thresholds written", round(time.time() - t0), "s")

    # ---------------------------------------------------------------- 3. SELECT -> pick -> EVAL
    brow, srow, asis_delay = [], [], []

    def table(res, ws, skipname=""):
        for key, F in res.items():
            _, st, e0, pl, sk, c, lab = key
            if pl == NONE:
                continue
            per, summ = delay_summary(F, pl[2])
            plant = f"{pl[0]}{pl[1]:+.2f}"
            base = dict(series_type=st, config=c, alpha=ALPHAS.get(lab, np.nan), plant=plant, tau=pl[2], world_set=ws + sk)
            if lab in ALPHAS and c in cc.BASE:
                brow.append({**base, **summ})
                per = per.assign(series=dev, **base)
                srow.append(per)
            else:
                asis_delay.append({**base, "label": lab, **summ})
                srow.append(per.assign(series=dev, **{**base, "config": c + "@" + lab}))

    sel = run([("SELECT", st, 0.10, pl, "") for st in ("X1", "X2") for pl in PLANTS])
    table(sel, "SELECT")
    B = pd.DataFrame(brow)
    cand = B[(B.series_type == "X1") & (B.alpha == 0.10) & (B.plant == "step-0.40") & (B.tau == 26) & (B.world_set == "SELECT")].copy()
    cand["matchable"] = [flags[("X1", c, "a10")][0] for c in cand.config]
    cand["uneven"] = [flags[("X1", c, "a10")][1] for c in cand.config]
    cand["eligible"] = (cand.matchable == 1) & (cand.uneven == 0)
    cand = cand.sort_values(["rmd20", "config"])
    elig = cand[cand.eligible]
    pick = elig.sort_values(["rmd20", "config"]).config.iloc[0] if len(elig) else ""
    cand["picked_best_baseline"] = (cand.config == pick).astype(int)
    cand[["config", "rmd20", "rmd20_se", "pd10", "pd20", "matchable", "uneven", "eligible", "picked_best_baseline"]].to_csv(
        cc.RES / "c_select.csv", index=False, float_format="%.6g")
    print("SELECT done; best baseline picked BEFORE EVAL is read:", pick, round(time.time() - t0), "s")

    ev = run([("EVAL", st, 0.10, pl, "") for st in ("X1", "X2") for pl in PLANTS])
    table(ev, "EVAL")

    # ---------------------------------------------------------------- 4. robustness: dominant sessions out
    rob = run([("CONFIRM", "X1", 0.10, NONE, sk) for sk in ("_no1125", "_no3")] +
              [("EVAL", "X1", 0.10, PRIMARY, sk) for sk in ("_no1125", "_no3")])
    R = {c: dict(config=c) for c in cc.BASE}
    nb = len(brow)
    for key, F in rob.items():
        _, st, e0, pl, sk, c, lab = key
        if lab != "a10" or c not in cc.BASE:
            continue
        if pl == NONE:
            R[c]["far" + sk] = far_summary(F)["far"]
        else:
            per, summ = delay_summary(F, pl[2])
            R[c]["rmd20" + sk] = summ["rmd20"]
            base = dict(series_type=st, config=c, alpha=0.10, plant="step-0.40", tau=26, world_set="EVAL" + sk)
            brow.append({**base, **summ})
            if sk == "_no1125":
                srow.append(per.assign(series=dev, **base))

    # ---------------------------------------------------------------- 5. robustness: date transfer EARLY <-> LATE
    P = _G["P"]
    cnt = P[P.series.isin(dev)].assign(h=lambda d: d.session_idx >= 20).groupby(["series", "h"]).size().unstack(fill_value=0)
    tser = sorted(cnt[(cnt[False] >= 6) & (cnt[True] >= 6)].index)
    TM = {}
    for s, out in pool.imap_unordered(work_transfer, tser):
        for k, v in out.items():
            TM.setdefault(k, {})[s] = v
    TM = {k: np.stack([v[s] for s in tser]) for k, v in TM.items()}
    for c in cc.BASE:
        te = float(cc.q_higher(TM[("EARLY", c)], 0.90)); tl = float(cc.q_higher(TM[("LATE", c)], 0.90))
        R[c].update(n_transfer_series=len(tser), thr_early=te, far_early_to_late=float((TM[("LATE", c)] >= te).mean()) if np.isfinite(te) else np.nan,
                    thr_late=tl, far_late_to_early=float((TM[("EARLY", c)] >= tl).mean()) if np.isfinite(tl) else np.nan,
                    far_early_own=float((TM[("EARLY", c)] >= te).mean()) if np.isfinite(te) else np.nan,
                    thr_full_a10=thr[("X1", c)]["a10"])
    cols = ["config", "far_no1125", "far_no3", "rmd20_no1125", "rmd20_no3", "n_transfer_series", "thr_early",
            "far_early_to_late", "thr_late", "far_late_to_early", "far_early_own", "thr_full_a10"]
    pd.DataFrame(R.values())[cols].to_csv(cc.RES / "robust_C.csv", index=False, float_format="%.6g")
    js["transfer"] = dict(series=tser, early_thresholds={c: R[c]["thr_early"] for c in cc.BASE},
                          late_thresholds_reverse={c: R[c]["thr_late"] for c in cc.BASE})
    js["best_baseline_select"] = pick
    (cc.RES / "thresholds_C.json").write_text(json.dumps(js, indent=1, default=float))

    # ---------------------------------------------------------------- 6. files
    bcols = ["series_type", "config", "alpha", "plant", "tau", "world_set", "n_valid", "pre_tau_alarm_share", "rmd20",
             "pd10", "pd20", "median_delay_cens", "rmd20_se", "delay_q25", "delay_q50", "delay_q75"]
    B = pd.DataFrame(brow)[bcols].sort_values(["series_type", "alpha", "world_set", "tau", "plant", "config"])
    B.to_csv(cc.RES / "blockS_C.csv", index=False, float_format="%.5g")
    SS = pd.concat(srow, ignore_index=True)
    scols = ["series", "series_type", "config", "alpha", "plant", "tau", "world_set", "n_valid", "pre_tau_alarm_share",
             "rmd20", "pd10", "pd20", "median_delay_cens"]
    SS[scols].to_csv(cc.RES / "blockS_series_C.csv", index=False, float_format="%.5g")
    AD = pd.DataFrame(asis_delay)
    AD.to_csv(cc.RES / "c_asis_delay.csv", index=False, float_format="%.5g")

    # paired series bootstrap (seed 70901): as-is rule vs the outside primaries re-thresholded to its natural rate, and
    # the picked baseline vs C's re-implementation of the outside primaries at a10 (PREVIEW, not bar (a))
    rng = np.random.default_rng(70901)
    bidx = rng.integers(0, nS, size=(2000, nS))
    S1 = SS[(SS.series_type == "X1") & (SS.plant == "step-0.40") & (SS.tau == 26)]

    def paired(ws, a, b, alpha_a=0.10, alpha_b=np.nan):
        A = S1[(S1.world_set == ws) & (S1.config == a)]
        A = A[A.alpha == alpha_a] if alpha_a == alpha_a else A
        Bq = S1[(S1.world_set == ws) & (S1.config == b)]
        Bq = Bq[Bq.alpha == alpha_b] if alpha_b == alpha_b else Bq
        if len(A) != nS or len(Bq) != nS:
            return None
        d = A.set_index("series").rmd20.reindex(dev).values - Bq.set_index("series").rmd20.reindex(dev).values
        bs = d[bidx].mean(1)
        return dict(world_set=ws, a=a, b=b, rmd20_a=A.rmd20.mean(), rmd20_b=Bq.rmd20.mean(), delta_a_minus_b=d.mean(),
                    lo95=np.quantile(bs, .025), hi95=np.quantile(bs, .975), series_a_slower=int((d > 0).sum()), n_series=nS)

    prow = []
    for ws in ("SELECT", "EVAL"):
        for o in cc.OUTSIDE:
            if pick:
                r = paired(ws, pick, o + "@a10")
                if r: prow.append({**r, "kind": "PREVIEW picked baseline vs C re-implementation at 10%"})
            r = paired(ws, "B-ROLLZ10", o + "@a10")
            if r: prow.append({**r, "kind": "PREVIEW anchor vs C re-implementation at 10%"})
            for c in cc.ASIS:
                r = paired(ws, c + "@asis", o + "@asis_" + c)
                if r: prow.append({**r, "kind": "as-is rule vs outside primary at the rule's natural rate"})
        for c in cc.BASE:
            if c != "B-ROLLZ10":
                r = paired(ws, c, "B-ROLLZ10", 0.10, 0.10)
                if r: prow.append({**r, "kind": "baseline vs anchor B-ROLLZ10 at 10%"})
    pd.DataFrame(prow).to_csv(cc.RES / "c_paired.csv", index=False, float_format="%.5g")
    pd.DataFrame(rethr).to_csv(cc.RES / "c_asis_rethreshold.csv", index=False, float_format="%.6g")
    pool.close()
    print("done", round(time.time() - t0), "s; rows blockS", len(B), "series rows", len(SS))


if __name__ == "__main__":
    main()
