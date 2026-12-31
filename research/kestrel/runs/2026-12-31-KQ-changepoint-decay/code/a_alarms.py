"""KQ-07 analyst A - real-record alarm onsets (Block R input) for the CUSUM / Page-Hinkley family, from FROZEN thresholds.
Educational only - not financial advice.

Default run = R-DEV only: Live, LR8 after costs, sessions idx 0..39 (2026-10-06..2026-12-01, before ARENA 12-02).
It writes results/alarms_A.csv (DEV onsets), results/a_rdev_summary.json, results/a_examples.csv and the R-DEV placebo
onsets /tmp/kq07/alarms/perm_A.parquet (scratch). R-DEV is exploratory and IN-SAMPLE (thresholds were set on redraws of
these same sessions). Analyst A computes NO forward statistic (PREREG section 8): this file only lists onsets.

    PYTHONDONTWRITEBYTECODE=1 python research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/a_alarms.py            # R-DEV (default)
    ... a_alarms.py --dry-holdout-path     # runs the HOLDOUT code path on DEV rows with shifted band dates, /tmp only
    ... a_alarms.py --holdout-once         # NOT run by analyst A. For the integration stage, once, after
                                           # results/thresholds_A.json is committed: reads idx 0..59, rewrites alarms_A.csv
                                           # with every band and appends HOLDOUT placebo worlds to the scratch parquet.

An onset is a mark on a chart, never a verdict on a setup (rule 26: no onset before the 16th active session and 30 lots).
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np, pandas as pd
import a_core as A
from kq07_load import load_setup_day, load_sessions

SCRATCH = Path("/tmp/kq07/alarms")
REAL_ALPHAS = ("0.10", "0.20")              # 0.20 = registered alternate, exploratory table only
STYPE_COL = {"X1": "mean_r", "X2": "x2", "X3": "mean_r_madj"}


def frozen_thresholds():
    p = A.RES / "thresholds_A.json"
    J = json.loads(p.read_text())
    assert J["dev_end_idx"] == A.DEV_END_IDX
    assert J["code_sha256"]["a_core.py"] == hashlib.sha256((A.HERE / "a_core.py").read_bytes()).hexdigest(), \
        "a_core.py changed after the thresholds were frozen"
    return J["thresholds"]


def load_panel(through: int, pool: str) -> pd.DataFrame:
    if through == A.DEV_END_IDX:
        return A.load_dev(pool)
    P = load_setup_day(pool=pool)
    P = P[P.session_idx <= through].reset_index(drop=True)
    if pool == "arena":
        P = A.add_x2(P)
    else:
        P["x2"] = np.nan; P["net_thin"] = 0
    return P


def jobs():
    """(config, series type) pairs run on the real record: 6 configurations x {X1, X2} + X3 for the family primary."""
    return [(c, s) for c in A.OWN for s in ("X1", "X2")] + [(A.PRIMARY, "X3")]


def onsets_matrix(S: np.ndarray, thr: float) -> np.ndarray:
    """S [N,T] statistic (-inf where not monitored) -> boolean onsets: >= threshold now and below it (or not yet
    monitored) at the series' previous active session."""
    hit = S >= thr
    prev = np.zeros_like(hit); prev[:, 1:] = hit[:, :-1]
    return hit & ~prev


def band_of(i, b):
    return "DEV" if i <= b["dev_end"] else "ARENA" if i <= b["band_end"] else "HOLDOUT" if i <= b["fire_end"] else "TAIL"


def series_onsets(g: pd.DataFrame, thr: dict, pool: str, b: dict, job_list, alphas, idx_mat=None, keep_from=None):
    """Onsets of one series. g = its active rows in date order. idx_mat [N,T] (optional) = per-world orderings of the
    rows (placebo worlds: row order after whole-day permutation, with the session idx each position takes)."""
    T = len(g)
    if T <= A.WARM:
        return []
    order = np.arange(T)[None, :] if idx_mat is None else idx_mat["order"]
    fidx = g.session_idx.to_numpy()[None, :] if idx_mat is None else idx_mat["fire_idx"]
    lots = g.n_lots.to_numpy(float)[order]
    cfg = g.cfg_change.to_numpy(int)[order]
    N = order.shape[0]
    ncum = np.cumsum(lots, axis=1)
    # near_cfg: onset within 3 active sessions after a config change under the same id (the change session included)
    near = np.zeros_like(cfg)
    for k in range(0, 4):
        near[:, k:] |= cfg[:, :T - k] if k else cfg
    first15 = fidx[:, :A.WARM]
    era = np.where((first15 <= b["dev_end"]).all(1), "pre", np.where((first15 > b["dev_end"]).all(1), "post", "straddle"))
    in_band = ((fidx > b["dev_end"]) & (fidx <= b["band_end"])).any(1)
    dates = None
    out = []
    by_type = {}
    for c, stp in job_list:
        if pool != "arena" and stp == "X2":
            continue
        if stp not in by_type:
            by_type[stp] = A.run_stats(g[STYPE_COL[stp]].to_numpy(float)[order], lots, configs=A.OWN)
        S = by_type[stp][c]
        for ak in alphas:
            h = thr["X1" if stp == "X3" else stp][c][ak]
            on = onsets_matrix(S, h)
            for n, j in zip(*np.nonzero(on)):
                fi = int(fidx[n, j])
                if keep_from is not None and fi < keep_from:
                    continue
                out.append(dict(detector=A.CONFIGS[c][0], config=c, setup=g.setup.iloc[0], fire_idx=fi, stat=float(S[n, j]),
                                series_type=stp, pool=pool, threshold=h, alpha=float(ak), n_active_at_fire=int(j + 1),
                                n_lots_at_fire=int(ncum[n, j]), band=band_of(fi, b), near_cfg=int(near[n, j]),
                                ref_era=str(era[n]), carry=int(b["band_end"] < fi <= b["band_end"] + 3 and in_band[n]), world=int(n)))
    return out


def add_repeat(Aa: pd.DataFrame) -> pd.DataFrame:
    """repeat = 1 for an onset within 10 calendar sessions after the last counted onset of the same configuration on
    the same series (same series type, alpha, world)."""
    if Aa.empty:
        Aa["repeat"] = []
        return Aa
    Aa = Aa.sort_values(["world", "config", "series_type", "alpha", "pool", "setup", "fire_idx"]).reset_index(drop=True)
    rep = np.zeros(len(Aa), dtype=int)
    key = (Aa.world.astype(str) + "|" + Aa.config + "|" + Aa.series_type + "|" + Aa.alpha.astype(str) + "|" + Aa.pool + "|" + Aa.setup).to_numpy()
    fi = Aa.fire_idx.to_numpy(); last_k, last_i = None, -10 ** 6
    for i in range(len(Aa)):
        if key[i] != last_k:
            last_k, last_i = key[i], fi[i]
        elif fi[i] - last_i <= 10:
            rep[i] = 1
        else:
            last_i = fi[i]
    Aa["repeat"] = rep
    return Aa


def real_record(through: int, thr: dict, b: dict) -> pd.DataFrame:
    rows = []
    for pool in ("arena", "graveyard"):
        P = load_panel(through, pool)
        assert P.session_idx.max() <= through
        jl = jobs() if pool == "arena" else [(A.PRIMARY, "X1"), (A.PRIMARY, "X3")]   # Graveyard: family primary only
        for _, g in P.groupby("series", sort=True):
            rows += series_onsets(g.sort_values("session_idx"), thr, pool, b, jl, REAL_ALPHAS)
    Aa = add_repeat(pd.DataFrame(rows))
    S = load_sessions()
    Aa["fire_session"] = Aa.fire_idx.map(dict(zip(S.session_idx, S.date)))
    cols = ["detector", "config", "setup", "fire_session", "stat", "series_type", "pool", "fire_idx", "threshold", "alpha",
            "n_active_at_fire", "n_lots_at_fire", "band", "near_cfg", "repeat", "ref_era", "carry"]
    return Aa.sort_values(["alpha", "series_type", "config", "pool", "fire_idx", "setup"])[cols].reset_index(drop=True)


def placebo(through: int, thr: dict, b: dict, seed0: int, n_worlds: int, lo: int, hi: int, block: str) -> pd.DataFrame:
    """Whole-day permutation worlds: the calendar days lo..hi are permuted together for all setups (position k takes
    the data of idx lo + perm[k]); days before lo are kept as they are. Arena only, alpha 10%."""
    P = load_panel(through, "arena")
    assert P.session_idx.max() <= through
    n = hi - lo + 1
    newpos = np.empty((n_worlds, through + 1), dtype=int)       # newpos[p-1, old idx] = idx the day's data sits at
    for p in range(1, n_worlds + 1):
        perm = np.random.default_rng(seed0 + p).permutation(n)
        m = np.arange(through + 1)
        m[lo + perm] = lo + np.arange(n)
        newpos[p - 1] = m
    rows = []
    for _, g in P.groupby("series", sort=True):
        g = g.sort_values("session_idx")
        if len(g) <= A.WARM:
            continue
        ni = newpos[:, g.session_idx.to_numpy()]                # [worlds, T] new session idx of each row
        order = np.argsort(ni, axis=1, kind="stable")
        fire = np.take_along_axis(ni, order, axis=1)
        r = series_onsets(g, thr, "arena", b, jobs(), ("0.10",), idx_mat=dict(order=order, fire_idx=fire),
                          keep_from=(lo if block == "HOLDOUT" else None))
        rows += r
    Aa = pd.DataFrame(rows)
    Aa["world"] = Aa.world + 1
    Aa = add_repeat(Aa)
    S = load_sessions()
    Aa["fire_session"] = Aa.fire_idx.map(dict(zip(S.session_idx, S.date)))   # the calendar slot, not the day whose data it holds
    Aa["block"] = block
    return Aa


def record_stats(g: pd.DataFrame) -> dict:
    """The seven figures every cited setup must carry (Live, LR8 after costs; rows = active sessions given)."""
    n = int(g.n_lots.sum()); tot = float(g.sum_r.sum()); d = g.sort_values("sum_r", ascending=False)
    m = g.mean_r.to_numpy(); k = len(m)
    sd = m.std(ddof=1) if k > 2 else 0.0
    wo = lambda q: (float((tot - d.sum_r.iloc[:q].sum()) / (n - d.n_lots.iloc[:q].sum())) if k > q and n > d.n_lots.iloc[:q].sum() else np.nan)
    return dict(n=n, sessions=k, avg_r=tot / n, avg_r_wo_best_day=wo(1),
                best_day_share=(float(d.sum_r.iloc[0] / tot) if tot > 0 else np.nan), best_day=d.date.iloc[0],
                day_t=(float(m.mean() / (sd / np.sqrt(k))) if sd > 0 else 0.0), avg_r_wo_top2_days=wo(2),
                cfg_changes=int(g.cfg_change.sum()))


def main():
    A.self_test()
    thr = frozen_thresholds()
    SCRATCH.mkdir(parents=True, exist_ok=True)
    if "--dry-holdout-path" in sys.argv:
        # code-path test only: pretend the band is idx 20..22 and the "holdout" idx 23..39, all inside DEV
        b = dict(dev_end=19, band_end=22, fire_end=35)
        R = real_record(A.DEV_END_IDX, thr, b)
        Pl = placebo(A.DEV_END_IDX, thr, b, 70800000, 20, 23, 39, "HOLDOUT")
        assert Pl.fire_idx.min() >= 23 and set(R.band) <= {"DEV", "ARENA", "HOLDOUT", "TAIL"}
        Pl.to_parquet("/tmp/kq07/a/dry_holdout_perm.parquet"); R.to_csv("/tmp/kq07/a/dry_holdout_alarms.csv", index=False)
        print("dry holdout path OK (DEV rows only, shifted bands):", len(R), "onsets;", len(Pl), "placebo onsets in 20 worlds;",
              "carry", int(R.carry.sum()), "eras", R.ref_era.value_counts().to_dict(), "bands", R.band.value_counts().to_dict())
        return
    b = dict(dev_end=39, band_end=42, fire_end=55)
    if "--holdout-once" in sys.argv:
        marker = A.RES / "a_holdout_run.json"
        assert not marker.exists(), "the HOLDOUT alarm list was already produced once"
        R = real_record(59, thr, b)
        Pl = placebo(59, thr, b, 70800000, 1000, 43, 59, "HOLDOUT")
        old = pd.read_parquet(SCRATCH / "perm_A.parquet") if (SCRATCH / "perm_A.parquet").exists() else None
        pd.concat([x for x in (old, Pl) if x is not None], ignore_index=True).to_parquet(SCRATCH / "perm_A.parquet")
        R.to_csv(A.RES / "alarms_A.csv", index=False, float_format="%.6f")
        marker.write_text(json.dumps(dict(onsets=len(R), by_band=R.band.value_counts().to_dict(), placebo_onsets=len(Pl))))
        print("HOLDOUT onsets written once:", R.band.value_counts().to_dict())
        return

    through = A.DEV_END_IDX
    R = real_record(through, thr, b)
    assert R.fire_idx.max() <= A.DEV_END_IDX and set(R.band) == {"DEV"} and R.carry.sum() == 0
    R.to_csv(A.RES / "alarms_A.csv", index=False, float_format="%.6f")
    Pl = placebo(through, thr, b, 70850000, 500, 0, 39, "RDEV")
    Pl.to_parquet(SCRATCH / "perm_A.parquet")

    # ---- R-DEV summary (counts only; no forward statistic)
    S = load_sessions(); S = S[S.session_idx <= through]
    P = A.load_dev("arena")
    P["cum"] = P.groupby("series").n_lots.cumsum()
    mon = P[(P.active_idx >= A.WARM) & (P.cum >= A.MIN_LOTS)]
    led = dict(zip(S.session_idx, S.ledger_entries_effective))
    dts = dict(zip(S.session_idx, S.date))
    near_led = set()
    for d in ("2026-11-12", "2026-11-17", "2026-11-19"):
        i = int(S.loc[S.date == d, "session_idx"].iloc[0]); near_led |= {i - 1, i, i + 1}
    dom = {36: "2026-11-25", 7: "2026-10-15", 34: "2026-11-23"}
    summ = dict(note="R-DEV, exploratory and in-sample. Live, LR8 after costs, arena series, idx 0..39. Rule changes inside: "
                     "per-setup -2R latch in testing 10-20 / off 10-23, cost filter 10-30, LR8 booked 11-12, half-size lots 11-17, "
                     "EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23.",
                monitored_setup_sessions=int(len(mon)), monitored_series=int(mon.series.nunique()),
                expected_chance_onsets_per_config_alpha10=round(len(mon) * 0.0035, 2), configs={})
    pm = Pl[Pl.repeat == 0].groupby(["config", "series_type", "world"]).size()
    for (c, stp) in jobs():
        for ak in REAL_ALPHAS:
            a = R[(R.config == c) & (R.series_type == stp) & (R.alpha == float(ak)) & (R.pool == "arena")]
            a0 = a[a.repeat == 0]
            e = dict(onsets=int(len(a)), counted=int(len(a0)), setups=int(a0.setup.nunique()), fire_dates=int(a0.fire_idx.nunique()),
                     near_cfg=int(a0.near_cfg.sum()),
                     on_dominant={v: int((a0.fire_idx == k).sum()) for k, v in dom.items()},
                     within1_of_1112_1117_1119=int(a0.fire_idx.isin(near_led).sum()),
                     on_ledger_dates=int(a0.fire_idx.map(led).fillna(0).gt(0).sum()),
                     by_date={dts[k]: int(v) for k, v in a0.fire_idx.value_counts().sort_index().items()})
            if ak == "0.10":
                w = pm.get((c, stp)) if (c, stp) in pm.index.droplevel(2) else None
                cnt = np.zeros(500) if w is None else w.reindex(range(1, 501), fill_value=0).to_numpy()
                e["placebo_counted_mean"] = float(cnt.mean()); e["placebo_counted_p05"] = float(np.quantile(cnt, .05))
                e["placebo_counted_p95"] = float(np.quantile(cnt, .95))
                e["placebo_share_worlds_ge_real"] = float((cnt >= len(a0)).mean())
            summ["configs"][f"{c}|{stp}|{ak}"] = e
    g = R[(R.pool == "graveyard")]
    summ["graveyard_primary"] = {f"{stp}|{ak}": int(((g.series_type == stp) & (g.alpha == float(ak)) & (g.repeat == 0)).sum())
                                 for stp in ("X1", "X3") for ak in REAL_ALPHAS}
    Gp = A.load_dev("graveyard"); Gp["cum"] = Gp.groupby("series").n_lots.cumsum()
    summ["graveyard_monitored_setup_sessions"] = int(((Gp.active_idx >= A.WARM) & (Gp.cum >= A.MIN_LOTS)).sum())
    summ["ledger_entries_by_date"] = {dts[k]: int(v) for k, v in led.items() if v}
    (A.RES / "a_rdev_summary.json").write_text(json.dumps(summ, indent=1))

    # ---- example table (at most 10 setups; behaviour of the tool, not a verdict): primary, X1, alpha 10%, arena
    ex = R[(R.config == A.PRIMARY) & (R.series_type == "X1") & (R.alpha == 0.10) & (R.pool == "arena") & (R.repeat == 0)]
    rows = []
    for _, a in ex.sort_values(["fire_idx", "setup"]).head(10).iterrows():
        g = P[P.series == a.setup]
        pre = g[g.session_idx <= a.fire_idx]
        rows.append(dict(setup=a.setup, pool="arena", fire_session=a.fire_session, stat=a.stat, threshold=a.threshold,
                         near_cfg=a.near_cfg, **{"at_fire_" + k: v for k, v in record_stats(pre).items()},
                         **{"dev_" + k: v for k, v in record_stats(g).items()}))
    pd.DataFrame(rows).to_csv(A.RES / "a_examples.csv", index=False, float_format="%.4f")
    print(json.dumps({k: v for k, v in summ.items() if k != "configs"}, indent=1))
    for k, v in summ["configs"].items():
        print(k, {q: v[q] for q in v if q != "by_date"}, v["by_date"])
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    print("placebo onsets", len(Pl), "worlds", Pl.world.nunique())


if __name__ == "__main__":
    main()
