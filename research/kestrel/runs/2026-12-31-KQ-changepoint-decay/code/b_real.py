"""KQ-07 analyst B, Block R real-record alarms (PREREG 5): onsets of the 4 BOCPD + 2 Shiryaev-Roberts configurations
on each arena series' own Live record, from frozen thresholds (results/thresholds_B.csv), and the placebo-world onsets
for the forward test. NO forward statistic is computed here (analyst C's forward_test.py does that).
Educational only - not financial advice.

Default = DEV only: every row with session_idx > 39 is cut by b_core.load_panel() before anything is computed, so
the output is the R-DEV (exploratory, in-sample) alarm list. The integration stage scores the HOLDOUT once by running
this same file with KQ07_UNLOCK_HOLDOUT=1 after thresholds are committed; analyst B never does.

  PYTHONDONTWRITEBYTECODE=1 python3 research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/b_real.py
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

import b_core as bc
from b_core import DETECTOR, MY_CONFIGS, PRIMARY, RES

CUT = bc.through_idx()
UNLOCKED = CUT > bc.DEV_END
TAG = "" if not UNLOCKED else "_full"
BAND_LO, BAND_HI, HOLD_LO, HOLD_HI = 40, 42, 43, 55


def band_of(i):
    return "DEV" if i <= 39 else "ARENA" if i <= BAND_HI else "HOLDOUT" if i <= HOLD_HI else "TAIL"


def onsets_matrix(stat, mon, thr):
    above = mon & (stat >= thr)
    prev = np.zeros_like(above); prev[:, 1:] = above[:, :-1]
    return above & ~prev


def mark_repeat(fire_idx):
    """One alarm per forward window: an onset within the next 10 calendar sessions after an alarm is a repeat."""
    rep, last = [], None
    for f in fire_idx:
        if last is not None and f - last <= 10:
            rep.append(1)
        else:
            rep.append(0); last = f
    return rep


def series_runs(g, pool, thr, alphas, pos=None, world=None, block=None, min_fire=None):
    """g: one series' rows in date order (real) -> list of onset rows. pos: (N, T_real) optional matrix of calendar
    positions per world (placebo); rows are then re-ordered per world."""
    T = len(g)
    if T < 16:
        return []
    idx = g.session_idx.to_numpy()
    cols = {"X1": g.x1.to_numpy(), "X2": g.x2.to_numpy(), "X3": g.x3.to_numpy()}
    lots = g.n_lots.to_numpy(float); cfg = g.cfg_change.to_numpy(int)
    if pos is None:
        order = np.arange(T)[None, :]; P_ = idx[None, :]
    else:
        order = np.argsort(pos, axis=1, kind="stable"); P_ = np.take_along_axis(pos, order, axis=1)
    N = order.shape[0]
    L = lots[order]; C = cfg[order]; SRC = idx[order]
    mon = bc.monitored(L)
    if not mon.any():
        return []
    cl = np.cumsum(L, axis=1)
    era_n = (SRC[:, :15] >= BAND_LO).sum(1) if pos is None else (P_[:, :15] >= BAND_LO).sum(1)
    in_band = ((P_ >= BAND_LO) & (P_ <= BAND_HI)).any(1)
    out = []
    types = ["X1"] if pool == "graveyard" else ["X1", "X2"]
    for st in types + ["X3"]:
        confs = [PRIMARY] if (st == "X3" or pool == "graveyard") else MY_CONFIGS
        x = cols[st][order]
        if np.isnan(x).any():
            continue
        stats = bc.all_stats(x, configs=confs)
        for c in confs:
            for al in alphas:
                th = thr[("X1" if st == "X3" else st, c, al)]
                on = onsets_matrix(stats[c], mon, th)
                for n, t in zip(*np.nonzero(on)):
                    f = int(P_[n, t])
                    if min_fire is not None and f < min_fire:
                        continue
                    out.append(dict(detector=DETECTOR[c], config=c, setup=g.setup.iloc[0], fire_idx=f,
                                    stat=float(stats[c][n, t]), series_type=st, pool=pool, threshold=th, alpha=al,
                                    n_active_at_fire=int(t + 1), n_lots_at_fire=int(cl[n, t]), band=band_of(f),
                                    near_cfg=int(C[n, max(0, t - 3) : t + 1].any()),
                                    ref_era="pre" if era_n[n] == 0 else "post" if era_n[n] == 15 else "straddle",
                                    carry=int(HOLD_LO <= f <= 45 and in_band[n]), src_idx=int(SRC[n, t]),
                                    world=0 if world is None else int(world[n]), block=block or "REAL"))
    return out


def finish(rows, dates):
    A = pd.DataFrame(rows)
    if A.empty:
        return A
    A = A.sort_values(["world", "block", "config", "series_type", "alpha", "pool", "setup", "fire_idx"]).reset_index(drop=True)
    A["repeat"] = A.groupby(["world", "block", "config", "series_type", "alpha", "pool", "setup"]).fire_idx.transform(
        lambda s: mark_repeat(list(s)))
    A["fire_session"] = A.fire_idx.map(dates)
    return A


COLS = ["detector", "config", "setup", "fire_session", "stat", "series_type", "pool", "fire_idx", "threshold", "alpha",
        "n_active_at_fire", "n_lots_at_fire", "band", "near_cfg", "repeat", "ref_era", "carry"]


def robust_row(g):
    """n, sessions, avg R, avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2 days (mcf/analytics/
    robust.py definitions; best day = highest total R)."""
    n = int(g.n_lots.sum()); tot = float(g.sum_r.sum()); k = len(g)
    o = g.sort_values(["sum_r", "date"], ascending=[False, True])
    wo1 = (tot - o.sum_r.iloc[0]) / (n - o.n_lots.iloc[0]) if n > o.n_lots.iloc[0] else np.nan
    wo2 = (tot - o.sum_r.iloc[:2].sum()) / (n - o.n_lots.iloc[:2].sum()) if k > 2 and n > o.n_lots.iloc[:2].sum() else np.nan
    m = g.mean_r.to_numpy(); sd = m.std(ddof=1) if k > 2 else 0
    return dict(n=n, sessions=k, avg_r=tot / n, avg_r_wo_best_day=wo1,
                best_day_share=(o.sum_r.iloc[0] / tot if tot > 0 else np.nan), best_day=o.date.iloc[0],
                day_t=(m.mean() / (sd / math.sqrt(k)) if sd > 0 else 0.0), avg_r_wo_top2=wo2,
                cfg_change_days=int(g.cfg_change.sum()))


def main():
    TH = pd.read_csv(RES / "thresholds_B.csv")
    thr = {(r.series_type, r.config, round(r.alpha, 2)): r.threshold for r in TH.itertuples()}
    S = bc.sessions_cut(); dates = dict(zip(S.session_idx, S.date))
    P = bc.load_panel("arena"); G = bc.load_panel("graveyard")
    assert P.session_idx.max() <= CUT and G.session_idx.max() <= CUT
    if not UNLOCKED:
        assert P.session_idx.max() <= bc.DEV_END and G.session_idx.max() <= bc.DEV_END
    rows = []
    for pool, Q in (("arena", P), ("graveyard", G)):
        for _, g in Q.groupby("series", sort=True):
            rows += series_runs(g, pool, thr, (0.10, 0.20))
    A = finish(rows, dates)
    A[A.alpha == 0.10][COLS].to_csv(RES / f"alarms_B{TAG}.csv", index=False, float_format="%.8g")
    A[A.alpha == 0.20][COLS].to_csv(RES / f"b_alarms_alpha20{TAG}.csv", index=False, float_format="%.8g")

    # monitored setup-sessions (the base for "expected chance alarms" = count x 0.35%)
    monrows = []
    for pool, Q in (("arena", P), ("graveyard", G)):
        for s, g in Q.groupby("series"):
            m = bc.monitored(g.n_lots.to_numpy(float)[None, :])[0]
            for i in g.session_idx.to_numpy()[m]:
                monrows.append((pool, s, int(i)))
    MON = pd.DataFrame(monrows, columns=["pool", "series", "idx"]); MON["band"] = MON.idx.map(band_of)

    # placebo worlds: whole days permuted, all setups together (PREREG 5). Onsets only; scratch, not git.
    pr = []
    Pd = P[P.session_idx <= bc.DEV_END]
    for _, g in Pd.groupby("series", sort=True):
        if len(g) < 16:
            continue
        idx = g.session_idx.to_numpy()
        pos = np.empty((500, len(g)), dtype=int)
        for p in range(1, 501):
            perm = np.random.default_rng(70850000 + p).permutation(40)      # position k takes the data of idx perm[k]
            pos[p - 1] = np.argsort(perm)[idx]
        pr += series_runs(g, "arena", thr, (0.10,), pos=pos, world=np.arange(1, 501), block="RDEV")
    if UNLOCKED:
        for _, g in P.groupby("series", sort=True):
            if len(g) < 16:
                continue
            idx = g.session_idx.to_numpy()
            pos = np.tile(idx, (1000, 1))
            late = idx >= HOLD_LO
            for p in range(1, 1001):
                perm = np.random.default_rng(70800000 + p).permutation(17)  # position 43 + k takes idx 43 + perm[k]
                pos[p - 1, late] = HOLD_LO + np.argsort(perm)[idx[late] - HOLD_LO]
            pr += series_runs(g, "arena", thr, (0.10,), pos=pos, world=np.arange(1, 1001), block="HOLDOUT", min_fire=HOLD_LO)
    PR = finish(pr, dates)
    Path("/tmp/kq07/alarms").mkdir(parents=True, exist_ok=True)
    PR[COLS + ["world", "block", "src_idx"]].to_parquet(f"/tmp/kq07/alarms/perm_B{TAG}.parquet", index=False)

    # ---- descriptive tables (no forward outcome anywhere)
    a = A[(A.alpha == 0.10)]
    summ = {"cut_idx": int(CUT), "cut_date": dates[CUT], "monitored_setup_sessions": MON.groupby(["pool", "band"]).size().rename("n").reset_index().to_dict("records"),
            "monitored_series": MON.groupby(["pool", "band"]).series.nunique().rename("n").reset_index().to_dict("records"),
            "per_config": []}
    n_mon_dev = int(((MON.pool == "arena") & (MON.band == "DEV")).sum())
    rd = PR[(PR.block == "RDEV")]
    for (c, st), g in a[a.pool == "arena"].groupby(["config", "series_type"]):
        d = g[g.band == "DEV"]; al = d[d.repeat == 0]
        w = rd[(rd.config == c) & (rd.series_type == st) & (rd.repeat == 0)].groupby("world").size().reindex(range(1, 501), fill_value=0)
        sh = lambda ix: float(al.fire_idx.isin(ix).mean()) if len(al) else float("nan")
        summ["per_config"].append(dict(config=c, series_type=st, onsets_dev=int(len(d)), alarms_dev_repeat0=int(len(al)),
            setups=int(al.setup.nunique()), fire_dates=int(al.fire_idx.nunique()), near_cfg=int(al.near_cfg.sum()),
            expected_chance=round(n_mon_dev * 0.0035, 2), placebo_mean=float(w.mean()), placebo_p05=float(w.quantile(0.05)),
            placebo_p95=float(w.quantile(0.95)), placebo_share_ge_real=float((w >= len(al)).mean()),
            share_1125=sh([36]), share_1015=sh([7]), share_1123=sh([34]),
            share_pm1_1112_1117_1119=sh(sorted({i + k for i in S[S.date.isin(["2026-11-12", "2026-11-17", "2026-11-19"])].session_idx for k in (-1, 0, 1)})),
            top_dates=al.fire_session.value_counts().head(4).to_dict()))
    summ["graveyard_primary"] = a[a.pool == "graveyard"].groupby(["config", "series_type", "band"]).agg(
        onsets=("setup", "size"), alarms_repeat0=("repeat", lambda s: int((s == 0).sum())), setups=("setup", "nunique")).reset_index().to_dict("records")
    (RES / f"b_real_summary{TAG}.json").write_text(json.dumps(summ, indent=1, default=str))

    bd = a[(a.pool == "arena") & (a.repeat == 0)].groupby(["fire_session", "fire_idx", "series_type", "config"]).size().unstack("config", fill_value=0).reset_index()
    bd = bd.merge(S[["date", "ledger_entries_effective", "arena_setups", "half_day"]], left_on="fire_session", right_on="date", how="left").drop(columns="date")
    bd["monitored_arena_series"] = bd.fire_idx.map(MON[MON.pool == "arena"].groupby("idx").size())
    bd.to_csv(RES / f"b_alarm_dates{TAG}.csv", index=False)

    ex = a[(a.config == PRIMARY) & (a.series_type == "X1") & (a.repeat == 0)].sort_values(["pool", "fire_idx", "setup"]).head(10)
    er = []
    for r in ex.itertuples():
        Q = P if r.pool == "arena" else G
        g = Q[(Q.series == r.setup) & (Q.session_idx <= r.fire_idx)]
        er.append(dict(setup=r.setup, pool=r.pool, fire_session=r.fire_session, stat=r.stat, record="Live, LR8, through the fire date",
                       **robust_row(g), near_cfg=r.near_cfg, ref_era=r.ref_era, note="not a verdict"))
    pd.DataFrame(er).to_csv(RES / f"b_setup_examples{TAG}.csv", index=False, float_format="%.4g")
    print(json.dumps(summ, indent=1, default=str)[:6000])
    print(bd.to_string())
    print(pd.DataFrame(er).to_string())


if __name__ == "__main__":
    main()
