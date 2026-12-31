"""KQ-07 analyst A - Block S (synthetic calibration on DEV noise only) for the CUSUM / Page-Hinkley family.
Educational only - not financial advice.

Order (PREREG section 8): world check -> CAL thresholds -> CONFIRM false-alarm rates -> thresholds files written ->
SELECT -> EVAL planted tables -> robustness (dominant session out, EARLY/LATE transfer). Source: Live, LR8 after costs,
DEV sessions idx 0..39 only (2026-10-06..2026-12-01, all before ARENA 2026-12-02). No HOLDOUT row is read.

    PYTHONDONTWRITEBYTECODE=1 python research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/a_blockS.py
"""
import json, time, hashlib
from multiprocessing import Pool
import numpy as np, pandas as pd
import a_core as A

WS = {"CAL": (0, 2000), "CONFIRM": (2000, 4000), "SELECT": (4000, 6000), "EVAL": (6000, 8000)}
PLANTS = [("step", -0.05, 26), ("step", -0.10, 26), ("step", -0.20, 26), ("step", -0.40, 26), ("step", -0.60, 26),
          ("step", -0.40, 36), ("ramp", -0.40, 26)]
COLS = {"X1": "mean_r", "X2": "x2"}
NONE = 999

_G = {}


def _init():
    P = A.load_dev()
    dev = A.dev_series(P)
    _G.update(P=P, dev=dev)
    for st_, col in COLS.items():
        _G[st_] = A.series_tables(P, dev, col)
        _G[st_ + "_mean"] = {s: float(P.loc[P.series == s, col].mean()) for s in dev}


def plant_name(p):
    kind, size, tau = p
    return "none" if kind == "none" else f"{kind}{size:+.2f}"


def _stats(task):
    """One (series type, world range, plant, e0, skip) task -> per-config statistic summaries for all series."""
    if not _G:
        _init()
    stype, (w0, w1), plant, e0, skip, mode, thr = task
    D = A.draws(range(w0, w1))
    kind, size, tau = plant
    path = A.plant_path(kind, size, tau)
    out = {}
    for si, s in enumerate(_G["dev"]):
        x, lots, _ = A.stream(D, _G[stype][s], skip=skip)
        xp = x - _G[stype + "_mean"][s] + e0 + path[None, :]
        S = A.run_stats(xp, lots)
        for c, arr in S.items():
            if mode == "max":                                   # M = max over the false-alarm window
                out.setdefault(c, []).append(arr[:, A.FA_LO - 1:A.FA_HI].max(1))
            else:                                               # first alarm session (1-based) per threshold
                for key, h in thr[c].items():
                    hit = arr >= h
                    fa = np.where(hit.any(1), hit.argmax(1) + 1, NONE).astype(np.int16)
                    out.setdefault((c, key), []).append(fa)
    return task[:6], {k: np.stack(v) for k, v in out.items()}


def far_of(M, thr):
    """(pooled rate, Monte-Carlo se clustered by world, per-series rates)."""
    a = M >= thr                                                # [series, world]
    per_world = a.mean(0)
    return float(a.mean()), float(per_world.std(ddof=1) / np.sqrt(a.shape[1])), a.mean(1)


def summarise(fa, tau):
    """fa [series, world] first alarm session -> per-series table (PREREG section 3 estimators)."""
    rows = []
    for i in range(fa.shape[0]):
        f = fa[i].astype(int)
        valid = f >= tau
        d = f[valid] - tau + 1
        dc = np.where(d > 20, 21, d)                            # 21 = not detected within 20 sessions (censored)
        rows.append(dict(n_valid=int(valid.sum()), pre_tau_alarm_share=float(1 - valid.mean()),
                         rmd20=float(np.minimum(d, 20).mean()) if valid.any() else np.nan,
                         pd10=float((d <= 10).mean()) if valid.any() else np.nan,
                         pd20=float((d <= 20).mean()) if valid.any() else np.nan,
                         median_delay_cens=float(np.median(dc)) if valid.any() else np.nan))
    S = pd.DataFrame(rows)
    f = fa.astype(int); valid = f >= tau
    d = np.where(f - tau + 1 > 20, 21, f - tau + 1)[valid]
    pooled = dict(n_valid=int(S.n_valid.sum()), pre_tau_alarm_share=float(S.pre_tau_alarm_share.mean()),
                  rmd20=float(S.rmd20.mean()), pd10=float(S.pd10.mean()), pd20=float(S.pd20.mean()),
                  median_delay_cens=float(np.median(d)), delay_q25=float(np.quantile(d, 0.25)),
                  delay_q75=float(np.quantile(d, 0.75)), rmd20_se_series=float(S.rmd20.std(ddof=1) / np.sqrt(len(S))))
    return S, pooled


def main():
    t0 = time.time()
    A.self_test()
    _init()
    P, dev = _G["P"], _G["dev"]
    assert P.session_idx.max() <= A.DEV_END_IDX
    assert len(dev) >= 30, "INFRA: fewer than 30 DEV series"
    A.RES.mkdir(exist_ok=True)
    print("DEV rows", len(P), "DEV series", len(dev), "first", dev[0], "net_thin rows", int(P.net_thin.sum()))

    # ---- engine check file: 5 alphabetically first series x worlds 0..4, X1 before centring
    D5 = A.draws(range(5)); rows = []
    for s in dev[:5]:
        x, _, _ = A.stream(D5, _G["X1"][s])
        for w in range(5):
            rows.append(dict(series=s, world=w, **{f"t{t}": x[w, t - 1] for t in range(1, 6)}, sum_t1_60=x[w].sum()))
    pd.DataFrame(rows).to_csv(A.RES / "world_check.csv", index=False, float_format="%.12g")

    pool = Pool(3)
    none = ("none", 0.0, 26)
    # ---- CAL: thresholds
    cal = dict((k[0], v) for k, v in pool.map(_stats, [(stp, WS["CAL"], none, A.E0, (), "max", None) for stp in COLS]))
    thr = {stp: {c: {a: float(np.quantile(cal[stp][c], 1 - a, method="higher")) for a in A.ALPHAS} for c in A.CONFIGS} for stp in COLS}
    # ---- CONFIRM (e0 = +0.10, 0, -0.10; thresholds fixed)
    tasks = [(stp, WS["CONFIRM"], none, e0, (), "max", None) for stp in COLS for e0 in (A.E0, 0.0, -0.10)]
    conf = {(k[0], k[3]): v for k, v in pool.map(_stats, tasks)}
    trows = []
    for stp in COLS:
        for c in A.CONFIGS:
            for a in A.ALPHAS:
                h = thr[stp][c][a]
                fc, _, _ = far_of(cal[stp][c], h)
                f1, se, ps = far_of(conf[(stp, A.E0)][c], h)
                f0 = far_of(conf[(stp, 0.0)][c], h)[0]; fm = far_of(conf[(stp, -0.10)][c], h)[0]
                trows.append(dict(series_type=stp, detector=A.CONFIGS[c][0], config=c, alpha=a, threshold=h, far_cal=fc,
                                  far_confirm=f1, far_confirm_se=se, far_p10=float(np.quantile(ps, .1)),
                                  far_p50=float(np.quantile(ps, .5)), far_p90=float(np.quantile(ps, .9)),
                                  far_e0_0=f0, far_e0_m010=fm, matchable=int(0.7 * a <= f1 <= 1.3 * a),
                                  uneven=int(np.quantile(ps, .9) > 0.25), far_series_min=float(ps.min()), far_series_max=float(ps.max())))
    T = pd.DataFrame(trows)
    T.to_csv(A.RES / "thresholds_A.csv", index=False, float_format="%.6f")
    hashes = json.loads((A.RUN / "data" / "hashes.json").read_text())["files"]
    frozen = dict(
        note="Educational only - not financial advice. Frozen thresholds, analyst A (CUSUM / Page-Hinkley + own copy of the "
             "anchor B-ROLLZ10). Calibrated on DEV noise only: Live, LR8 after costs, sessions idx 0..39 "
             "(2026-10-06..2026-12-01, before ARENA 2026-12-02), CAL worlds 0..1999 (seed 70700000 + w), e0 = +0.10R, "
             "statistic maximum over monitored sessions 16..45, numpy.quantile(M, 1 - alpha, method='higher'). "
             "Alarm = statistic >= threshold on a monitored session (t >= 16 and cumulative lots >= 30). "
             "HOLDOUT (idx >= 40) was NOT read by any analyst-A script.",
        dev_end_idx=A.DEV_END_IDX, dev_end_date=A.DEV_END_DATE, n_dev_series=len(dev), dev_series=dev,
        panel_sha256={k: v["sha256"] for k, v in hashes.items() if k in ("setup_day.csv", "sessions.csv")},
        code_sha256={f: hashlib.sha256((A.HERE / f).read_bytes()).hexdigest() for f in ("a_core.py",)},
        thresholds={stp: {c: {f"{a:.2f}": thr[stp][c][a] for a in A.ALPHAS} for c in A.CONFIGS} for stp in COLS},
        x3_rule="X3 (market-adjusted) uses the X1 threshold (PREREG section 5)",
        far_confirm={stp: {c: {f"{a:.2f}": float(T[(T.series_type == stp) & (T.config == c) & (T.alpha == a)].far_confirm.iloc[0]) for a in A.ALPHAS} for c in A.CONFIGS} for stp in COLS})
    print(T[T.alpha == 0.10].to_string(index=False))
    print("CAL+CONFIRM done", round(time.time() - t0), "s")

    # ---- as-is hand-off curve (primary + anchor, X1): threshold per alpha grid, CONFIRM rate
    grid = [round(g, 3) for g in list(np.arange(0.01, 0.105, 0.005)) + list(np.arange(0.11, 0.51, 0.01))]
    curve_thr = {c: {f"g{g:.3f}": float(np.quantile(cal["X1"][c], 1 - g, method="higher")) for g in grid} for c in (A.PRIMARY, A.ANCHOR)}

    # ---- transfer check (EARLY idx 0..19 -> LATE idx 20..39 and the reverse), X1, alpha 10%
    cnt = P.assign(h=(P.session_idx >= 20).astype(int)).groupby(["series", "h"]).size().unstack(fill_value=0)
    tser = [s for s in dev if cnt.loc[s, 0] >= 6 and cnt.loc[s, 1] >= 6]
    Mh = {}
    for name, seed0, lo, hi in (("EARLY", 70750000, 0, 20), ("LATE", 70760000, 20, 40)):
        D = A.draws(range(1000), seed0=seed0, lo=lo, hi=hi)
        acc = {}
        for s in tser:
            v, n, a = _G["X1"][s]
            a2 = a.copy(); a2[:lo] = False; a2[hi:] = False
            x, lots, sess = A.stream(D, (v, n, a2))
            assert sess.min() >= lo and sess.max() < hi
            xp = x - np.nanmean(v[lo:hi][a2[lo:hi]]) + A.E0
            for c, arr in A.run_stats(xp, lots).items():
                acc.setdefault(c, []).append(arr[:, A.FA_LO - 1:A.FA_HI].max(1))
        Mh[name] = {c: np.stack(v) for c, v in acc.items()}
    transfer = {}
    for c in A.CONFIGS:
        he = float(np.quantile(Mh["EARLY"][c], 0.90, method="higher")); hl = float(np.quantile(Mh["LATE"][c], 0.90, method="higher"))
        fel, se_el, _ = far_of(Mh["LATE"][c], he); fle, se_le, _ = far_of(Mh["EARLY"][c], hl)
        transfer[c] = dict(n_transfer_series=len(tser), thr_early=he, far_early_to_late=fel, far_early_to_late_se=se_el,
                           thr_late=hl, far_late_to_early=fle, far_late_to_early_se=se_le)
    frozen["transfer_thresholds_X1_alpha10"] = {c: dict(thr_early=v["thr_early"], thr_late=v["thr_late"]) for c, v in transfer.items()}
    frozen["asis_curve_thresholds_X1"] = curve_thr
    (A.RES / "thresholds_A.json").write_text(json.dumps(frozen, indent=1))
    print("thresholds_A.csv / thresholds_A.json written (frozen) before any planted world;", round(time.time() - t0), "s")

    # ---- SELECT then EVAL planted worlds
    thr_k = {stp: {c: {f"{a:.2f}": thr[stp][c][a] for a in A.ALPHAS} for c in A.CONFIGS} for stp in COLS}
    for c in (A.PRIMARY, A.ANCHOR):
        thr_k["X1"][c] = dict(thr_k["X1"][c], **curve_thr[c])
    brows, srows, keep, curve = [], [], {}, {}
    for wset in ("SELECT", "EVAL"):
        tasks = [(stp, WS[wset], p, A.E0, (), "first", thr_k[stp]) for stp in COLS for p in PLANTS]
        for key, res in pool.imap(_stats, tasks):
            stp, _, p = key[0], key[1], key[2]
            for (c, ak), fa in res.items():
                if ak.startswith("g"):
                    if wset == "EVAL" and p == ("step", -0.40, 26):
                        curve[(c, ak)] = fa
                    continue
                S, pooled = summarise(fa, p[2])
                base = dict(series_type=stp, config=c, alpha=float(ak), plant=plant_name(p), tau=p[2], world_set=wset)
                brows.append(dict(base, **pooled))
                for i, s in enumerate(dev):
                    srows.append(dict(base, series=s, **S.iloc[i].to_dict()))
                if ak == "0.10":
                    keep[(stp, wset, plant_name(p), p[2], c)] = S.rmd20.to_numpy()
        print(wset, "done", round(time.time() - t0), "s")

    # ---- robustness: dominant session out (idx 36 = 2026-11-25; idx 36, 7, 34 = 11-25, 10-15, 11-23), X1, alpha 10%
    S_ = A.load_sessions()
    assert list(S_.loc[[36, 7, 34], "date"]) == ["2026-11-25", "2026-10-15", "2026-11-23"]
    rob = {c: dict(config=c) for c in A.CONFIGS}
    t10 = {c: {"0.10": thr["X1"][c][0.10]} for c in A.CONFIGS}
    for tag, skip in (("no1125", (36,)), ("no3", (36, 7, 34))):
        (_, m), (_, f) = pool.map(_stats, [("X1", WS["CONFIRM"], none, A.E0, skip, "max", None),
                                           ("X1", WS["EVAL"], ("step", -0.40, 26), A.E0, skip, "first", t10)])
        for c in A.CONFIGS:
            fr, se, _ = far_of(m[c], thr["X1"][c][0.10])
            S, pooled = summarise(f[(c, "0.10")], 26)
            rob[c].update({f"far_{tag}": fr, f"far_{tag}_se": se, f"rmd20_{tag}": pooled["rmd20"]})
            base = dict(series_type="X1", config=c, alpha=0.10, plant="step-0.40", tau=26, world_set=f"EVAL_{tag}")
            brows.append(dict(base, **pooled))
            for i, s in enumerate(dev):
                srows.append(dict(base, series=s, **S.iloc[i].to_dict()))
            keep[("X1", f"EVAL_{tag}", "step-0.40", 26, c)] = S.rmd20.to_numpy()
    for c in A.CONFIGS:
        rob[c].update(transfer[c])
    pool.close()
    pd.DataFrame(list(rob.values())).to_csv(A.RES / "robust_A.csv", index=False, float_format="%.6f")
    B = pd.DataFrame(brows); B.to_csv(A.RES / "blockS_A.csv", index=False, float_format="%.5f")
    pd.DataFrame(srows).to_csv(A.RES / "blockS_series_A.csv", index=False, float_format="%.5f")

    # ---- paired differences against A's own copy of the anchor (NOT bar (a): that pair is picked across families)
    rng = np.random.default_rng(70901); bi = rng.integers(0, len(dev), size=(2000, len(dev)))
    drows = []
    for (stp, wset, pl, tau, c), r in keep.items():
        if c == A.ANCHOR or not wset.startswith("EVAL"):
            continue
        d = keep[(stp, wset, pl, tau, A.ANCHOR)] - r           # anchor RMD20 - config RMD20 (positive = config faster)
        bs = d[bi].mean(1)
        drows.append(dict(series_type=stp, world_set=wset, plant=pl, tau=tau, config=c, vs=A.ANCHOR, alpha=0.10,
                          delta_sessions=float(d.mean()), ci_lo=float(np.quantile(bs, .025)), ci_hi=float(np.quantile(bs, .975)),
                          n_series=len(d), series_faster=int((d > 0).sum()), series_slower=int((d < 0).sum())))
    pd.DataFrame(drows).to_csv(A.RES / "a_delta_vs_anchor.csv", index=False, float_format="%.4f")

    # ---- as-is hand-off curve: RMD20 of the primary and the anchor at any matched rate (EVAL, step -0.40, tau 26, X1)
    crow = []
    for c in (A.PRIMARY, A.ANCHOR):
        for g in grid:
            k = f"g{g:.3f}"; h = curve_thr[c][k]
            _, pooled = summarise(curve[(c, k)], 26)
            crow.append(dict(config=c, series_type="X1", alpha_target=g, threshold=h, far_cal=far_of(cal["X1"][c], h)[0],
                             far_confirm=far_of(conf[("X1", A.E0)][c], h)[0], rmd20_eval_step040=pooled["rmd20"],
                             pd10=pooled["pd10"], pd20=pooled["pd20"], pre_tau_alarm_share=pooled["pre_tau_alarm_share"]))
    pd.DataFrame(crow).to_csv(A.RES / "a_asis_curve.csv", index=False, float_format="%.5f")

    meta = dict(configs_own=len(A.OWN), anchor_copy=1, series_types=list(COLS), alphas=list(A.ALPHAS),
                thresholds_calibrated=dict(own=len(A.OWN) * 2 * 3, anchor_copy=6, transfer_early=len(A.OWN), transfer_late_reverse=len(A.OWN)),
                n_dev_series=len(dev), n_transfer_series=len(tser), dev_rows=int(len(P)), net_thin_rows=int(P.net_thin.sum()),
                worlds=WS, plants=[plant_name(p) + f"@{p[2]}" for p in PLANTS], seconds=round(time.time() - t0))
    (A.RES / "a_blockS_meta.json").write_text(json.dumps(meta, indent=1))
    print(pd.DataFrame(list(rob.values())).round(4).to_string(index=False))
    print(B[(B.alpha == 0.10) & (B.world_set == "EVAL")].round(3).to_string(index=False))
    print(pd.DataFrame(drows).round(3).to_string(index=False))
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
