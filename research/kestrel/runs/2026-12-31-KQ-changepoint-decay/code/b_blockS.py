"""KQ-07 analyst B, Block S (PREREG 3): placebo false-alarm calibration and planted-change delay for the 4 BOCPD and
2 Shiryaev-Roberts configurations, plus B's own copy of the anchor B-ROLLZ10. DEV sessions only (idx 0..39).
Educational only - not financial advice.

Source: Live (paper run 1), R after LR8 costs, per-session mean R; redrawn pre-ARENA sessions of the DEV series.
Order (PREREG 8): CAL -> CONFIRM -> thresholds file -> SELECT -> EVAL tables -> robustness worlds.

  PYTHONDONTWRITEBYTECODE=1 python3 research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/b_blockS.py
"""
import json
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

import b_core as bc
from b_core import ALL_CONFIGS, ALPHAS, ANCHOR, MY_CONFIGS, RES, T_MAX

assert bc.through_idx() == bc.DEV_END, "Block S is DEV only"
P = bc.load_panel()
assert P.session_idx.max() <= bc.DEV_END
DEV = bc.dev_series(P)
ACT, X1, X2, LOTS = bc.dev_grids(P, DEV)
S = len(DEV)
GR = {"X1": X1, "X2": X2}
CHUNK = 500
WSETS = {"CAL": (0, 2000), "CONFIRM": (2000, 4000), "SELECT": (4000, 6000), "EVAL": (6000, 8000)}
PLANTS = [("step", -0.05, 26), ("step", -0.10, 26), ("step", -0.20, 26), ("step", -0.40, 26), ("step", -0.60, 26),
          ("step", -0.40, 36), ("ramp", -0.40, 26)]


def half_mean(G, lo, hi):
    a = ACT[:, lo:hi]
    return (G[:, lo:hi] * a).sum(1) / np.maximum(a.sum(1), 1)


def run(job):
    """One (series type, world range, plant) job. Returns per-(world, series) maxima (thr None) or first-alarm
    sessions per (config, alpha) (thr given)."""
    st, lo, hi, kind, skip, plant, e0, thr, sub = job["st"], job["lo"], job["hi"], job.get("kind", "main"), \
        job.get("skip", ()), job.get("plant"), job.get("e0", 0.10), job.get("thr"), job.get("sub")
    sel = np.arange(S) if sub is None else np.array(sub)
    G = GR[st][sel]; act = ACT[sel]; lots = LOTS[sel]
    if kind == "main":
        cen = half_mean(GR[st], 0, 40)[sel]
    elif kind == "early":
        cen = half_mean(GR[st], 0, 20)[sel]
    else:
        cen = half_mean(GR[st], 20, 40)[sel]
    add = np.zeros(T_MAX) if plant is None else bc.plant_add(plant[2], plant[1], plant[0])
    outM = {c: [] for c in ALL_CONFIGS}
    outF = {}
    for a in range(lo, hi, CHUNK):
        ws = range(a, min(a + CHUNK, hi))
        stt = bc.build_streams(act, {"x": G, "lots": lots}, ws, kind=kind, skip=skip)
        W = len(ws); n = len(sel)
        x = stt["x"] - cen[None, :, None] + e0 + add[None, None, :]      # x' (+ plant from tau on)
        x = x.reshape(W * n, T_MAX)
        mon = bc.monitored(stt["lots"].reshape(W * n, T_MAX))
        stats = bc.all_stats(x)
        far_win = mon.copy(); far_win[:, bc.MON_HI:] = False              # t = 16..45
        for c in ALL_CONFIGS:
            s = stats[c]
            if thr is None:
                outM[c].append(np.where(far_win, s, -np.inf).max(1).reshape(W, n))
            else:
                for al in ALPHAS:
                    if (c, al) in thr:
                        outF.setdefault((c, al), []).append(bc.first_alarm(s, mon, thr[(c, al)]).reshape(W, n))
    if thr is None:
        return {c: np.concatenate(v) for c, v in outM.items()}
    return {k: np.concatenate(v) for k, v in outF.items()}


def far_from_first(F):
    """F (W, S) first-alarm sessions -> pooled rate (series weighted equally), MC s.e. over worlds, per-series rates."""
    hit = (F > 0) & (F <= bc.MON_HI)
    per_series = hit.mean(0)
    per_world = hit.mean(1)
    return float(per_series.mean()), float(per_world.std(ddof=1) / np.sqrt(len(per_world))), per_series


def delay_tables(F, tau):
    """Per series: n_valid, pre-tau alarm share, RMD20, PD10, PD20, censored median (21 = not detected by tau+19)."""
    pre = (F > 0) & (F < tau)
    valid = ~pre
    det = valid & (F >= tau) & (F <= tau + 19)
    delay = np.where(det, F - tau + 1, 21).astype(float)
    d20 = np.minimum(delay, 20.0)
    nv = valid.sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        rmd = np.where(nv > 0, (d20 * valid).sum(0) / nv, np.nan)
        pd10 = np.where(nv > 0, ((delay <= 10) & valid).sum(0) / nv, np.nan)
        pd20 = np.where(nv > 0, (det).sum(0) / nv, np.nan)
    med = np.array([np.median(delay[valid[:, i], i]) if nv[i] else np.nan for i in range(F.shape[1])])
    q1 = np.array([np.quantile(delay[valid[:, i], i], 0.25) if nv[i] else np.nan for i in range(F.shape[1])])
    q3 = np.array([np.quantile(delay[valid[:, i], i], 0.75) if nv[i] else np.nan for i in range(F.shape[1])])
    pooled = delay[valid]
    return dict(n_valid=nv, pre=pre.mean(0), rmd20=rmd, pd10=pd10, pd20=pd20, med=med, q1=q1, q3=q3,
                pooled_q=np.quantile(pooled, [0.25, 0.5, 0.75]) if pooled.size else [np.nan] * 3)


def boot_ci(d, B=2000, seed=70901):
    d = np.asarray(d, float); d = d[~np.isnan(d)]
    rng = np.random.default_rng(seed)
    m = d[rng.integers(0, len(d), size=(B, len(d)))].mean(1)
    return float(d.mean()), float(np.quantile(m, 0.025)), float(np.quantile(m, 0.975))


def main():
    t0 = time.time()
    RES.mkdir(exist_ok=True)
    assert S >= 30, "fewer than 30 DEV series = INFRA"
    print("DEV series", S, DEV[0], "rows", len(P), "max idx", int(P.session_idx.max()))
    # ---- world check (same layout as analyst A's file; B's own values, for the integration stage to compare)
    wc = bc.build_streams(ACT[:5], {"x": X1[:5]}, range(0, 5))
    rows = []
    for w in range(5):
        for i in range(5):
            v = wc["x"][w, i]
            rows.append(dict(series=DEV[i], world=w, **{f"t{k + 1}": v[k] for k in range(5)}, sum_t1_60=v.sum()))
    pd.DataFrame(rows).to_csv(RES / "b_world_check.csv", index=False, float_format="%.12g")

    pool = Pool(3)
    # ---- CAL: one threshold per (series type, config, alpha)
    cal = pool.map(run, [dict(st=st, lo=0, hi=2000) for st in ("X1", "X2")])
    THR = {}
    for st, M in zip(("X1", "X2"), cal):
        for c in ALL_CONFIGS:
            for al in ALPHAS:
                THR[(st, c, al)] = float(np.quantile(M[c].ravel(), 1 - al, method="higher"))
    thr_of = lambda st: {(c, al): THR[(st, c, al)] for c in ALL_CONFIGS for al in ALPHAS}
    print("CAL done", round(time.time() - t0), "s")
    # ---- CONFIRM (+ e0 sensitivity, thresholds unchanged)
    jobs = [dict(st=st, lo=2000, hi=4000, e0=e0, thr=thr_of(st)) for st in ("X1", "X2") for e0 in (0.10, 0.0, -0.10)]
    jobs += [dict(st=st, lo=0, hi=2000, thr=thr_of(st)) for st in ("X1", "X2")]          # far_cal from first alarms
    conf = pool.map(run, jobs)
    CONF = {(j["st"], j["e0"]): r for j, r in zip(jobs[:6], conf[:6])}
    CALF = {j["st"]: r for j, r in zip(jobs[6:], conf[6:])}
    trow = []
    for st in ("X1", "X2"):
        for c in ALL_CONFIGS:
            for al in ALPHAS:
                fc, se_c, _ = far_from_first(CALF[st][(c, al)])
                f, se, ps = far_from_first(CONF[(st, 0.10)][(c, al)])
                f0 = far_from_first(CONF[(st, 0.0)][(c, al)])[0]
                fm = far_from_first(CONF[(st, -0.10)][(c, al)])[0]
                trow.append(dict(series_type=st, detector=bc.DETECTOR[c], config=c, alpha=al, threshold=THR[(st, c, al)],
                                 far_cal=fc, far_confirm=f, far_p10=float(np.quantile(ps, 0.1)),
                                 far_p50=float(np.quantile(ps, 0.5)), far_p90=float(np.quantile(ps, 0.9)),
                                 far_e0_0=f0, far_e0_m010=fm, matchable=int(0.7 * al <= f <= 1.3 * al),
                                 uneven=int(np.quantile(ps, 0.9) > 0.25), far_confirm_mc_se=se, far_cal_mc_se=se_c,
                                 far_series_min=float(ps.min()), far_series_max=float(ps.max())))
    TH = pd.DataFrame(trow)
    cols = ["series_type", "detector", "config", "alpha", "threshold", "far_cal", "far_confirm", "far_p10", "far_p50",
            "far_p90", "far_e0_0", "far_e0_m010", "matchable", "uneven"]
    mine = TH[TH.config.isin(MY_CONFIGS)]
    mine[cols].to_csv(RES / "thresholds_B.csv", index=False, float_format="%.10g")
    TH.to_csv(RES / "b_far_detail.csv", index=False, float_format="%.10g")
    js = dict(note="Educational only - not financial advice. Analyst B thresholds, calibrated on CAL worlds 0..1999 "
                   "(redraws of DEV sessions idx 0..39, Live, LR8 after costs). alarm = statistic >= threshold on a "
                   "monitored session (t >= 16 and cumulative lots >= 30). X3 uses the X1 threshold. Frozen: the "
                   "HOLDOUT is scored once from these values.",
              dev_end_idx=bc.DEV_END, dev_series=DEV, n_dev_series=S, seeds="worlds 70700000 + w",
              thresholds=[{k: (r[k] if not isinstance(r[k], (np.floating, np.integer)) else r[k].item()) for k in cols}
                          for _, r in mine.iterrows()],
              anchor_copy=[{k: (r[k] if not isinstance(r[k], (np.floating, np.integer)) else r[k].item()) for k in cols}
                           for _, r in TH[TH.config == ANCHOR].iterrows()])
    (RES / "thresholds_B.json").write_text(json.dumps(js, indent=1))
    a = TH[(TH.config == ANCHOR) & (TH.series_type == "X1") & (TH.alpha == 0.10)].iloc[0]
    (RES / "b_anchor.json").write_text(json.dumps(dict(config=ANCHOR, series_type="X1", alpha=0.10,
        cal_threshold=float(a.threshold), far_cal=float(a.far_cal), far_confirm=float(a.far_confirm),
        far_confirm_mc_se=float(a.far_confirm_mc_se), n_series=S), indent=1))
    print("CONFIRM done, thresholds written", round(time.time() - t0), "s")
    print(TH[TH.alpha == 0.10][["series_type", "config", "threshold", "far_cal", "far_confirm", "far_confirm_mc_se",
                                "far_p10", "far_p50", "far_p90", "far_e0_0", "far_e0_m010", "uneven"]].to_string())

    # ---- SELECT then EVAL planted worlds
    agg, ser, diffs = [], [], []

    def score(tag, jobs_):
        res = pool.map(run, jobs_)
        for j, r in zip(jobs_, res):
            kind, size, tau = j["plant"]
            pname = f"{kind}{size:+.2f}" + ("_late" if tau == 36 else "")
            per = {}
            for (c, al), F in r.items():
                d = delay_tables(F, tau)
                per[(c, al)] = d
                agg.append(dict(series_type=j["st"], config=c, alpha=al, plant=pname, tau=tau, world_set=tag,
                                n_valid=int(d["n_valid"].sum()), pre_tau_alarm_share=float(d["pre"].mean()),
                                rmd20=float(np.nanmean(d["rmd20"])), pd10=float(np.nanmean(d["pd10"])),
                                pd20=float(np.nanmean(d["pd20"])), median_delay_cens=float(np.nanmean(d["med"])),
                                delay_q1_series_mean=float(np.nanmean(d["q1"])), delay_q3_series_mean=float(np.nanmean(d["q3"])),
                                pooled_q1=float(d["pooled_q"][0]), pooled_median=float(d["pooled_q"][1]),
                                pooled_q3=float(d["pooled_q"][2])))
                for i, s in enumerate(j["names"]):
                    ser.append(dict(series_type=j["st"], config=c, alpha=al, plant=pname, tau=tau, world_set=tag,
                                    series=s, n_valid=int(d["n_valid"][i]), pre_tau_alarm_share=float(d["pre"][i]),
                                    rmd20=float(d["rmd20"][i]), pd10=float(d["pd10"][i]), pd20=float(d["pd20"][i]),
                                    median_delay_cens=float(d["med"][i])))
            for al in ALPHAS:                                         # interim: each B configuration vs B's anchor copy
                for c in MY_CONFIGS:
                    m, lo_, hi_ = boot_ci(per[(ANCHOR, al)]["rmd20"] - per[(c, al)]["rmd20"])
                    diffs.append(dict(series_type=j["st"], config=c, vs=ANCHOR, alpha=al, plant=pname, tau=tau,
                                      world_set=tag, delta_rmd20=m, ci_lo=lo_, ci_hi=hi_))

    for tag in ("SELECT", "EVAL"):
        lo, hi = WSETS[tag]
        score(tag, [dict(st=st, lo=lo, hi=hi, plant=pl, thr=thr_of(st), names=DEV) for st in ("X1", "X2") for pl in PLANTS])
        print(tag, "done", round(time.time() - t0), "s")

    # ---- robustness 1: dominant session(s) out (X1, thresholds unchanged)
    rob = {c: dict(config=c) for c in ALL_CONFIGS}
    t1 = {(c, al): v for (c, al), v in thr_of("X1").items() if al == 0.10}
    for name, skip in (("no1125", (36,)), ("no3", (36, 7, 34))):
        r = pool.map(run, [dict(st="X1", lo=2000, hi=4000, skip=skip, thr=t1),
                           dict(st="X1", lo=6000, hi=8000, skip=skip, thr=t1, plant=("step", -0.40, 26))])
        for c in ALL_CONFIGS:
            f, se, ps = far_from_first(r[0][(c, 0.10)])
            d = delay_tables(r[1][(c, 0.10)], 26)
            rob[c][f"far_{name}"] = f; rob[c][f"far_{name}_mc_se"] = se
            rob[c][f"rmd20_{name}"] = float(np.nanmean(d["rmd20"]))
            for i, s in enumerate(DEV):
                ser.append(dict(series_type="X1", config=c, alpha=0.10, plant="step-0.40", tau=26, world_set=f"EVAL_{name}",
                                series=s, n_valid=int(d["n_valid"][i]), pre_tau_alarm_share=float(d["pre"][i]),
                                rmd20=float(d["rmd20"][i]), pd10=float(d["pd10"][i]), pd20=float(d["pd20"][i]),
                                median_delay_cens=float(d["med"][i])))
            agg.append(dict(series_type="X1", config=c, alpha=0.10, plant="step-0.40", tau=26, world_set=f"EVAL_{name}",
                            n_valid=int(d["n_valid"].sum()), pre_tau_alarm_share=float(d["pre"].mean()),
                            rmd20=float(np.nanmean(d["rmd20"])), pd10=float(np.nanmean(d["pd10"])),
                            pd20=float(np.nanmean(d["pd20"])), median_delay_cens=float(np.nanmean(d["med"])),
                            pooled_q1=float(d["pooled_q"][0]), pooled_median=float(d["pooled_q"][1]),
                            pooled_q3=float(d["pooled_q"][2])))
    # ---- robustness 2: date transfer of the false-alarm rate (EARLY idx 0..19 <-> LATE idx 20..39)
    sub = [i for i in range(S) if ACT[i, :20].sum() >= 6 and ACT[i, 20:].sum() >= 6]
    M = pool.map(run, [dict(st="X1", lo=0, hi=1000, kind=k, sub=sub) for k in ("early", "late")])
    thE = {(c, 0.10): float(np.quantile(M[0][c].ravel(), 0.90, method="higher")) for c in ALL_CONFIGS}
    thL = {(c, 0.10): float(np.quantile(M[1][c].ravel(), 0.90, method="higher")) for c in ALL_CONFIGS}
    for c in ALL_CONFIGS:
        rob[c].update(n_transfer_series=len(sub), thr_early=thE[(c, 0.10)], thr_late=thL[(c, 0.10)],
                      far_early_to_late=float((M[1][c] >= thE[(c, 0.10)]).mean(0).mean()),
                      far_late_to_early=float((M[0][c] >= thL[(c, 0.10)]).mean(0).mean()),
                      far_early_on_early=float((M[0][c] >= thE[(c, 0.10)]).mean(0).mean()),
                      far_late_on_late=float((M[1][c] >= thL[(c, 0.10)]).mean(0).mean()),
                      thr_full_cal=THR[("X1", c, 0.10)],
                      far_fullthr_on_early=float((M[0][c] >= THR[("X1", c, 0.10)]).mean(0).mean()),
                      far_fullthr_on_late=float((M[1][c] >= THR[("X1", c, 0.10)]).mean(0).mean()))
    R = pd.DataFrame(list(rob.values()))
    rc = ["config", "far_no1125", "far_no3", "rmd20_no1125", "rmd20_no3", "n_transfer_series", "thr_early",
          "far_early_to_late", "thr_late", "far_late_to_early"]
    R[R.config.isin(MY_CONFIGS)][rc].to_csv(RES / "robust_B.csv", index=False, float_format="%.8g")
    R.to_csv(RES / "b_robust_detail.csv", index=False, float_format="%.8g")
    pool.close()

    A = pd.DataFrame(agg); SE = pd.DataFrame(ser); DF = pd.DataFrame(diffs)
    bcols = ["series_type", "config", "alpha", "plant", "tau", "world_set", "n_valid", "pre_tau_alarm_share", "rmd20",
             "pd10", "pd20", "median_delay_cens"]
    A[A.config.isin(MY_CONFIGS)][bcols].to_csv(RES / "blockS_B.csv", index=False, float_format="%.6g")
    A.to_csv(RES / "b_blockS_detail.csv", index=False, float_format="%.6g")       # + anchor copy, IQR columns
    SE.to_csv(RES / "blockS_series_B.csv", index=False, float_format="%.5g")      # includes B's anchor copy rows
    DF.to_csv(RES / "b_diff_vs_anchor.csv", index=False, float_format="%.6g")
    print(R.to_string())
    print("all done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
