"""KQ-07 analyst C, Block R alarms: the 8 baselines on the real Live record from frozen thresholds, plus the placebo
(whole-day permutation) onsets for the two baseline configurations that get a forward statistic.
Educational only - not financial advice.

Source: Live (paper run 1), LR8 after costs. An alarm is a mark on a chart, never a verdict on a setup (rule 26:
no alarm before a series' 16th active session and 30 cumulative lots).

  python code/c_alarms.py --block RDEV       analyst C: DEV sessions only (idx 0..39); asserts the cut
  KQ07_ALLOW_HOLDOUT=1 python code/c_alarms.py --block HOLDOUT
                                             integration stage ONLY, once: whole record, HOLDOUT placebo worlds
Thresholds come from results/thresholds_C.json (DEV noise only) and are never refitted here.
"""
import argparse, json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c_core as cc  # noqa: E402

FOUR_C = ["B-ROLL10", "B-ROLLZ10"]       # C's configurations that get a forward statistic (PREREG section 5)
SCRATCH = Path("/tmp/kq07/alarms")
ALPH = {"a10": 0.10, "a20": 0.20}


def posmap(block, p, ndays):
    """Position of each real session idx in placebo world p (0 = the real record)."""
    pos = np.arange(ndays)
    if p == 0:
        return pos
    if block == "RDEV":        # position k takes the data of idx perm[k], whole days, idx 0..39
        perm = np.random.default_rng(70850000 + p).permutation(40)
        pos[perm] = np.arange(40)
    else:                      # HOLDOUT: history through idx 42 kept; idx 43..59 permuted as whole days
        perm = np.random.default_rng(70800000 + p).permutation(17)
        pos[43 + perm] = 43 + np.arange(17)
    return pos


def panel_onsets(A, thr, plan, worlds, block, ndays, min_fire=0):
    """Run detectors on every series of panel A in each world. plan = list of (series_type, config, label).
    Returns one row per onset: world, setup, series_type, config, alpha label, fire_idx (position in that world's
    calendar), stat, threshold, n_active_at_fire, n_lots_at_fire."""
    PM = np.stack([posmap(block, p, ndays) for p in worlds])            # (worlds, ndays)
    col = {"X1": "mean_r", "X2": "x2", "X3": "x3"}
    types = sorted({st for st, _, _ in plan})
    rows = []
    for s, g in A.groupby("series", sort=True):
        if len(g) <= cc.WARM or g.n_lots.sum() < cc.MIN_LOTS:
            continue
        g = g.sort_values("session_idx")
        pos = PM[:, g.session_idx.values]                               # (worlds, n)
        order = np.argsort(pos, axis=1, kind="stable")
        fpos = np.take_along_axis(pos, order, 1)
        N = g.n_lots.values.astype(float)[order]
        cumN = np.cumsum(N, 1)
        for st in types:
            X = g[col[st]].values[order]
            cfgs = sorted({c for t, c, _ in plan if t == st})
            S = cc.baseline_stats(X, N, cfgs)
            for t, c, lab in plan:
                if t != st:
                    continue
                th = thr["X1" if st == "X3" else st][c][lab]
                if not np.isfinite(th):
                    continue
                on = cc.onsets(S[c], th)
                wi, ti = np.nonzero(on)
                for w, j in zip(wi, ti):
                    if fpos[w, j] >= min_fire:
                        rows.append((worlds[w], s, st, c, ALPH[lab], int(fpos[w, j]), float(S[c][w, j]), th, j + 1, int(cumN[w, j])))
    return pd.DataFrame(rows, columns=["world", "setup", "series_type", "config", "alpha", "fire_idx", "stat", "threshold",
                                       "n_active_at_fire", "n_lots_at_fire"])


def monitored(A):
    """Monitored setup-sessions: active session t >= 16 with cumulative lots >= 30."""
    g = A.sort_values(["series", "session_idx"]).copy()
    g["t"] = g.groupby("series").cumcount() + 1
    g["cl"] = g.groupby("series").n_lots.cumsum()
    return g[(g.t > cc.WARM) & (g.cl >= cc.MIN_LOTS)]


def label_real(on, A, pool):
    """Add the PREREG alarm columns to real-record onsets."""
    if not len(on):
        return on.assign(detector=[], fire_session=[], pool=[], band=[], near_cfg=[], repeat=[], ref_era=[], carry=[])
    dates = dict(zip(A.session_idx, A.date))
    on = on.sort_values(["series_type", "config", "alpha", "setup", "fire_idx"]).reset_index(drop=True)
    on["fire_session"] = on.fire_idx.map(dates)
    on["pool"] = pool
    on["detector"] = on.config.map(lambda c: "FOOTRACE-EXIT shape" if c == "B-FOOT" else "cumulative R" if c == "B-CUM"
                                   else "rolling mean vs early level" if "ROLLZ" in c else "rolling mean (level)")
    on["band"] = np.select([on.fire_idx <= 39, on.fire_idx <= 42, on.fire_idx <= 55], ["DEV", "ARENA", "HOLDOUT"], "TAIL")
    info = {}
    for s, g in A.groupby("series"):
        g = g.sort_values("session_idx")
        idx = g.session_idx.values
        first15 = idx[:15]
        era = "pre" if first15.max() < 40 else ("post" if first15.min() >= 40 else "straddle")
        info[s] = (idx, np.nonzero(g.cfg_change.values == 1)[0] + 1, era, bool(((idx >= 40) & (idx <= 42)).any()))
    near, rep, era, carry = [], [], [], []
    last = {}
    for r in on.itertuples():
        idx, cfgt, e, inband = info[r.setup]
        near.append(int(any(0 <= r.n_active_at_fire - c <= 3 for c in cfgt)))
        k = (r.series_type, r.config, r.alpha, r.setup)
        if k in last and r.fire_idx - last[k] <= 10:
            rep.append(1)
        else:
            rep.append(0); last[k] = r.fire_idx
        era.append(e)
        carry.append(int(43 <= r.fire_idx <= 45 and inband))
    on["near_cfg"], on["repeat"], on["ref_era"], on["carry"] = near, rep, era, carry
    return on


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--block", choices=["RDEV", "HOLDOUT"], default="RDEV")
    a = ap.parse_args()
    if a.block == "HOLDOUT" and not cc.ALLOW_HOLDOUT:
        sys.exit("HOLDOUT is scored once by the integration stage (KQ07_ALLOW_HOLDOUT=1); analyst C stops at idx 39")
    max_idx = 39 if a.block == "RDEV" else 59
    ndays = max_idx + 1
    js = json.loads((cc.RES / "thresholds_C.json").read_text())
    thr = js["thresholds"]
    A = cc.load_panel(max_idx=max_idx)
    if a.block == "RDEV":
        assert A.session_idx.max() <= cc.DEV_END
    plan = [(st, c, lab) for st in ("X1", "X2") for c in cc.BASE for lab in ALPH] + \
           [("X3", c, lab) for c in FOUR_C for lab in ALPH]
    real = label_real(panel_onsets(A, thr, plan, [0], a.block, ndays), A, "arena")
    Gy = cc.load_panel(pool="graveyard", max_idx=max_idx)
    gy = label_real(panel_onsets(Gy, thr, [("X1", c, "a10") for c in FOUR_C], [0], a.block, ndays), Gy, "graveyard")
    cols = ["detector", "config", "setup", "fire_session", "stat", "series_type", "pool", "fire_idx", "threshold", "alpha",
            "n_active_at_fire", "n_lots_at_fire", "band", "near_cfg", "repeat", "ref_era", "carry"]
    out = pd.concat([real, gy], ignore_index=True)[cols]
    f = cc.RES / "alarms_C.csv"
    if a.block == "HOLDOUT" and f.exists():      # the DEV part must be unchanged by the later, longer run
        old = pd.read_csv(f)
        new_dev = out[out.band == "DEV"].reset_index(drop=True)
        old_dev = old[old.band == "DEV"].reset_index(drop=True)
        assert len(old_dev) == len(new_dev) and (old_dev[["config", "setup", "fire_idx", "series_type", "alpha"]].values ==
                                                new_dev[["config", "setup", "fire_idx", "series_type", "alpha"]].values).all(), \
            "DEV alarms changed between the DEV run and the full run"
    out.to_csv(f, index=False, float_format="%.6g")

    # monitored setup-sessions and the per-date table (X1, 10%, onsets with repeat = 0)
    S = cc.load_sessions()
    S = S[S.session_idx <= max_idx]
    mon = monitored(A)
    tab = S[["date", "session_idx", "weekday", "half_day", "ledger_entries_effective", "arena_setups"]].copy()
    tab["monitored_series"] = tab.session_idx.map(mon.groupby("session_idx").size()).fillna(0).astype(int)
    r1 = real[(real.series_type == "X1") & (real.alpha == 0.10) & (real.repeat == 0)]
    for c in cc.BASE:
        tab[c] = tab.session_idx.map(r1[r1.config == c].groupby("fire_idx").size()).fillna(0).astype(int)
    tab.to_csv(cc.RES / ("c_alarm_dates.csv" if a.block == "RDEV" else "c_alarm_dates_full.csv"), index=False)

    # placebo onsets, scratch only
    SCRATCH.mkdir(parents=True, exist_ok=True)
    nw = 500 if a.block == "RDEV" else 1000
    pplan = [(st, c, "a10") for st in ("X1", "X2", "X3") for c in FOUR_C]
    parts = []
    for w0 in range(1, nw + 1, 100):
        parts.append(panel_onsets(A, thr, pplan, list(range(w0, min(w0 + 100, nw + 1))), a.block, ndays,
                                  min_fire=0 if a.block == "RDEV" else 43))
    perm = pd.concat(parts, ignore_index=True)
    perm["block"] = a.block; perm["pool"] = "arena"
    pf = SCRATCH / "perm_C.parquet"
    if pf.exists():
        old = pd.read_parquet(pf)
        perm = pd.concat([old[old.block != a.block], perm], ignore_index=True)
    perm.to_parquet(pf, index=False)
    print(a.block, "real onsets", len(real), "(arena)", len(gy), "(graveyard); monitored setup-sessions", len(mon), "on",
          mon.series.nunique(), "series; placebo onsets", int((perm.block == a.block).sum()), "in", nw, "worlds")
    print(real[(real.alpha == 0.10) & (real.repeat == 0)].groupby(["series_type", "config", "band"]).size().unstack(fill_value=0))


if __name__ == "__main__":
    main()
