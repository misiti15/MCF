#!/usr/bin/env python3
"""KH-10 analyst B — lane B (MATCHED PRECISION) on DEV only.  Educational only — not financial advice.

Bar study on Live session bars with live-ingested Alpaca news stamps.  No trade, no R, no cost line.
Opens ONLY /home/user/kh10-scratch/universe10_dev.parquet (16 DEV sessions).  Never anything under locked/.

Matcher (PREREG section 6, lane B; logic of KH-04 `match_controls`, bins changed as registered):
  unit    = a name-session with the flag = 1
  pool    = same-session eligible names with the flag = 0 in the same per-session
            or20 quintile x gap tercile x rvol20 tercile (45 groups; builder columns or20_q5, gap_t3, rvol_t3)
  control = the 5 pool names nearest by |s9 difference| (ties A-Z); fewer than 5 -> all; none -> unit dropped, counted
  value   = per session: mean y of the units  -  mean over units of (mean y of the unit's controls), in points
Every row: n, sessions, mean, w/o best day, w/o top 2 days, best-day share, day t (mcf.analytics.robust.day_t),
carry t (Newey-West, Bartlett, 3 session lags).  No per-row t.

Usage:  python analyst_b_match.py [--universe PATH] [--out DIR]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
from mcf.analytics.robust import day_t  # noqa: E402

BINS = ["or20_q5", "gap_t3", "rvol_t3"]
NW_LAGS = 3
K = 5
T_GATE, T_LEAD = 2.40, 1.71


# ------------------------------------------------------------------ statistics
def nw_t(x, L=NW_LAGS):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n <= 2:
        return 0.0
    e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(v: pd.Series) -> dict:
    """v = per-session values in points, index = session (date order)."""
    v = v.dropna().astype(float).sort_index()
    out = {"sessions": int(len(v))}
    if len(v) == 0:
        return out
    out["avg"] = float(v.mean())
    if len(v) < 3:
        return out
    s = v.sort_values(ascending=False)
    out["wo_best"] = float(s.iloc[1:].mean())
    out["wo_top2"] = float(s.iloc[2:].mean())
    tot = float(v.sum())
    out["best_share"] = float(s.iloc[0] / tot) if tot > 0 else None
    out["best_day"] = str(s.index[0])
    out["best_day_value"] = float(s.iloc[0])
    out["worst_day"] = str(s.index[-1])
    out["worst_day_value"] = float(s.iloc[-1])
    out["day_t"] = float(day_t(v.values))
    out["carry_t"] = nw_t(v.values)
    out["pos_days"] = int((v > 0).sum())
    out["sd"] = float(v.std(ddof=1))
    return out


# ------------------------------------------------------------------ matcher
def match(u: pd.DataFrame, unit: np.ndarray, pool: np.ndarray, bins=BINS, k: int = K,
          dist: str = "s9") -> pd.DataFrame:
    """Pair table: i = unit row position, ctrl_rank 1..k, j = control row position.  `u` must have a clean
    RangeIndex.  Ties in |distance| are broken A-Z (pool sorted A-Z, stable argsort)."""
    n = len(u)
    cell = u.gidx.to_numpy().astype(np.int64)
    for b in bins:
        cell = cell * 10 + u[b].to_numpy().astype(np.int64)
    x = u[dist].to_numpy(float)
    sym = u.symbol.to_numpy().astype(str)
    rows = []
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[unit[ix]]
        pl = ix[pool[ix]]
        if not len(ev) or not len(pl):
            continue
        pl = pl[np.argsort(sym[pl], kind="stable")]
        D = np.abs(x[ev][:, None] - x[pl][None, :])
        D[ev[:, None] == pl[None, :]] = np.inf  # never its own control
        order = np.argsort(D, axis=1, kind="stable")[:, :k]
        a, b = np.nonzero(np.isfinite(np.take_along_axis(D, order, axis=1)))
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pl[order[a, b]]}))
    if not rows:
        return pd.DataFrame({"i": [], "ctrl_rank": [], "j": []}, dtype=int)
    return pd.concat(rows, ignore_index=True)


def cell_values(u, pairs, y, unit, report=None):
    """Per-session unit rate, control rate (mean over units of the unit's control mean), both in %.
    `report` = optional sub-mask of units whose rows enter the value (DB1 / DB4)."""
    ses = u.session.to_numpy()
    yv = y.astype(float)
    cm = pd.Series(yv[pairs.j.to_numpy()]).groupby(pairs.i.to_numpy()).mean()  # per matched unit
    idx = cm.index.to_numpy()
    if report is not None:
        keep = report[idx]
        cm, idx = cm[keep], idx[keep]
    ur = pd.Series(yv[idx]).groupby(ses[idx]).mean() * 100
    cr = pd.Series(cm.to_numpy()).groupby(ses[idx]).mean() * 100
    n_units = int((unit if report is None else unit & report).sum())
    return ur, cr, int(len(idx)), n_units


def row(cell, label, ur, cr, n_matched, n_units, extra=None):
    d = (ur - cr).sort_index()
    r = {"cell": cell, "label": label, "n_units": n_units, "n_matched": n_matched,
         "dropped_no_control": n_units - n_matched,
         "unit_rate": float(ur.mean()) if len(ur) else None, "ctrl_rate": float(cr.mean()) if len(cr) else None}
    r["ratio"] = (r["unit_rate"] / r["ctrl_rate"]) if r["ctrl_rate"] else None
    r.update(stats(d))
    if extra:
        r.update(extra)
    return r, d


def b1_form(u, flag, ycol="y", pool=None, bins=BINS, report=None, restrict=None):
    unit = u[flag].to_numpy(bool).copy()
    pl = ~u[flag].to_numpy(bool) if pool is None else pool.copy()
    if restrict is not None:
        unit &= restrict
        pl &= restrict
    pairs = match(u, unit, pl, bins=bins)
    ur, cr, nm, nu = cell_values(u, pairs, u[ycol].to_numpy(bool), unit, report=report)
    return ur, cr, nm, nu, pairs, unit


def placebo_cc(u, pairs, y):
    """PB1: each unit's first control against the mean of its other controls (units with >= 2 controls)."""
    ses = u.session.to_numpy()
    yv = y.astype(float)
    nc = pairs.groupby("i").size()
    p = pairs[pairs.i.isin(nc.index[nc >= 2])]
    first = p[p.ctrl_rank == 1].set_index("i").j
    rest = p[p.ctrl_rank > 1]
    rm = pd.Series(yv[rest.j.to_numpy()]).groupby(rest.i.to_numpy()).mean().reindex(first.index)
    s = ses[first.index.to_numpy()]
    ur = pd.Series(yv[first.to_numpy()]).groupby(s).mean() * 100
    cr = pd.Series(rm.to_numpy()).groupby(s).mean() * 100
    return ur, cr, int(len(first))


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--universe", default="/home/user/kh10-scratch/universe10_dev.parquet")
    ap.add_argument("--out", default=os.path.join(HERE, "..", "analyst_b"))
    a = ap.parse_args()
    assert "locked" not in a.universe and "holdout" not in a.universe and "purge" not in a.universe
    os.makedirs(a.out, exist_ok=True)
    u = pd.read_parquet(a.universe).sort_values(["session", "symbol"]).reset_index(drop=True)
    assert set(u.block10.unique()) == {"dev"} and u.session.max() <= "2026-11-10" and u.session.min() >= "2026-10-20"
    assert not u.duplicated(["session", "symbol"]).any()
    ses = u.session.to_numpy()
    hl = u.hl_any.to_numpy(bool)
    y = u.y.to_numpy(bool)
    rows, per_day = [], {}

    def add(r_d):
        r, d = r_d
        rows.append(r)
        per_day[r["cell"]] = d
        return r

    # ---------- counts first (no outcome): units, pool, controls, balance
    ur, cr, nm, nu, pairs, unit = b1_form(u, "hl_any")
    nc = pairs.groupby("i").size()
    counts = {"rows": int(len(u)), "sessions": int(u.session.nunique()), "hl_any_units": int(hl.sum()),
              "matched_units": int(len(nc)), "units_without_control": int(hl.sum() - len(nc)),
              "units_with_fewer_than_5_controls": int((nc < 5).sum()), "pairs": int(len(pairs)),
              "distinct_control_rows": int(pairs.j.nunique()),
              "max_times_one_row_is_a_control": int(pairs.j.value_counts().max()),
              "cells_with_units": int(u[hl].groupby(["session"] + BINS).ngroups),
              "median_pool_per_cell": float(u[~hl].groupby(["session"] + BINS).size().median()),
              "min_pool_per_cell": int(u[~hl].groupby(["session"] + BINS).size().min())}
    bal = []
    for c in ["s9", "or20_pr", "gap_pr", "rvol20_pr", "ladv", "ladv_pr", "atr_pct", "prev_close", "common"]:
        x = u[c].to_numpy(float)
        um = x[nc.index.to_numpy()].mean()
        cmn = pd.Series(x[pairs.j.to_numpy()]).groupby(pairs.i.to_numpy()).mean().mean()
        sd = x.std(ddof=1)
        bal.append({"fact": c, "units": float(um), "controls": float(cmn), "all_no_headline": float(x[~hl].mean()),
                    "std_diff_matched": float((um - cmn) / sd), "std_diff_unmatched": float((um - x[~hl].mean()) / sd)})
    bal = pd.DataFrame(bal)
    dist = np.abs(u.s9.to_numpy()[pairs.i.to_numpy()] - u.s9.to_numpy()[pairs.j.to_numpy()])
    counts["s9_gap_unit_to_control_median"] = float(np.median(dist))
    counts["s9_gap_unit_to_control_p95"] = float(np.quantile(dist, 0.95))
    counts["s9_sd_all_rows"] = float(u.s9.std())

    # ---------- MDE line (before any cell mean is printed): shuffle sd and real sd
    rng = np.random.default_rng(20261231)
    shuf = []
    for seed in range(20):
        f = hl.copy()
        for _, ix in pd.Series(np.arange(len(u))).groupby(ses).indices.items():
            f[ix] = rng.permutation(f[ix])
        p = match(u, f, ~f)
        su, sc, _, _ = cell_values(u, p, y, f)
        shuf.append((su - sc).rename(seed))
    shuf = pd.concat(shuf, axis=1)
    real_d = (ur - cr).sort_index()
    sd_shuf = float(np.sqrt((shuf.var(axis=1, ddof=1)).mean()))   # within-session noise sd of one session value
    sd_shuf_mean = float(shuf.mean(axis=0).std(ddof=1))            # sd over seeds of the 16-session mean
    sd_real = float(real_d.std(ddof=1))
    mde = {"shuffle_seeds": 20, "shuffle_sd_per_session_value": sd_shuf,
           "shuffle_mean_of_16_session_mean": float(shuf.mean(axis=0).mean()),
           "shuffle_sd_of_16_session_mean": sd_shuf_mean, "real_sd_per_session_value_DEV": sd_real}
    for nm_, sd in (("shuffle", sd_shuf), ("real", sd_real)):
        for nses in (16, 24):
            for tb in (T_GATE, T_LEAD):
                mde[f"MDE_{nm_}_sd_{nses}sessions_t{tb}"] = (tb + 0.86) * sd / math.sqrt(nses)

    # ---------- B1 and the placebos
    b1 = add(row("B1", "matched precision, hl_any (gated; DEV read)", ur, cr, nm, nu))
    pu, pc, pn = placebo_cc(u, pairs, y)
    pb1 = add(row("PB1", "placebo: first control against its other controls", pu, pc, pn, pn))
    net = (per_day["B1"] - per_day["PB1"]).sort_index()
    netr = {"cell": "B1-PB1", "label": "B1 net of PB1 (the gate's size number; DEV read)", "n_units": nu, "n_matched": nm}
    netr.update(stats(net))
    rows.append(netr)
    per_day["B1-PB1"] = net

    sd5 = u.shift5_defined.to_numpy(bool)
    ur2, cr2, nm2, nu2, pairs2, _ = b1_form(u, "hl_any_shift5", restrict=sd5)
    pb2 = add(row("PB2", "placebo: units = headline 5 good sessions earlier (11 sessions from 2026-10-27)",
                  ur2, cr2, nm2, nu2))

    # ---------- DB1: inside each matching bin (11)
    for col, kk, nmx in (("or20_q5", 5, "or20 quintile"), ("gap_t3", 3, "gap tercile"), ("rvol_t3", 3, "rvol20 tercile")):
        for q in range(kk):
            rep = u[col].to_numpy() == q
            a_, b_, c_, d_ = cell_values(u, pairs, y, unit, report=rep)
            add(row(f"DB1_{col}_{q}", f"B1 inside {nmx} {q + 1} of {kk} (1 = lowest)", a_, b_, c_, d_))

    # ---------- DB2: ladv tercile added to the match
    a_, b_, c_, d_, p_db2, _ = b1_form(u, "hl_any", bins=BINS + ["ladv_t3"])
    add(row("DB2", "B1 with a ladv tercile added to the match (135 groups)", a_, b_, c_, d_))
    pu2, pc2, pn2 = placebo_cc(u, p_db2, y)
    db2_pb = row("DB2_PB1", "control-against-control for DB2's matcher (control, not a configuration)", pu2, pc2, pn2, pn2)[0]

    # ---------- DB3: unmatched
    g = pd.DataFrame({"s": ses, "hl": hl, "y": y.astype(float)})
    a_ = g[g.hl].groupby("s").y.mean() * 100
    b_ = g[~g.hl].groupby("s").y.mean() * 100
    base = g.groupby("s").y.mean() * 100
    add(row("DB3", "unmatched: P(y | hl_any) - P(y | no headline)", a_, b_, int(hl.sum()), int(hl.sum()),
            extra={"base_rate": float(base.mean())}))

    # ---------- DB4: units inside / outside s9's top 50
    top = u.s9_rank.to_numpy() <= 50
    for tag, rep in (("in", top), ("out", ~top)):
        a_, b_, c_, d_ = cell_values(u, pairs, y, unit, report=rep)
        add(row(f"DB4_{tag}", f"B1, units {'inside' if tag == 'in' else 'outside'} s9's top 50", a_, b_, c_, d_))

    # ---------- DB5: hl_strict (pool = no item before 09:30: the 09:30 batch is not used at all)
    a_, b_, c_, d_, _, _ = b1_form(u, "hl_strict")
    add(row("DB5", "B1 with hl_strict (units hl_strict = 1, pool hl_strict = 0)", a_, b_, c_, d_))

    # ---------- DB6: % label
    a_, b_, c_, d_ = cell_values(u, pairs, u.y_pct.to_numpy(bool), unit)
    add(row("DB6", "B1 against y_pct", a_, b_, c_, d_))

    # ---------- DB7: common names only (units and pool)
    a_, b_, c_, d_, _, _ = b1_form(u, "hl_any", restrict=u.common.to_numpy(bool))
    add(row("DB7", "B1 on common names only (units and controls)", a_, b_, c_, d_))

    # ---------- DB8: the row KH-06 already saw (DEV PART ONLY; the reproduction needs HOLDOUT + 2026-10-19)
    ydn, yup = u.y1530_dn.to_numpy(bool), u.y1530_up.to_numpy(bool)
    f3 = u.f3_kh06.to_numpy(bool)
    p8 = match(u, ydn, ~ydn & ~yup, bins=["or20_q5", "atr_t3", "ladv_t3"], dist="or20")
    a_, b_, c_, d_ = cell_values(u, p8, f3, ydn)
    add(row("DB8", "DEV part only, not fresh: share of KH-06 down-movers with a headline - their KH-06 controls",
            a_, b_, c_, d_))

    # ---------- post-hoc, counted, cannot be finalists
    s11 = sorted(set(ses[sd5]))
    x1 = {"cell": "X1", "label": "post-hoc: B1 on PB2's 11 sessions (same pairs)", "n_units": int((hl & sd5).sum()),
          "n_matched": int((hl & sd5).sum()), "unit_rate": float(ur[s11].mean()), "ctrl_rate": float(cr[s11].mean())}
    x1["ratio"] = x1["unit_rate"] / x1["ctrl_rate"]
    x1.update(stats(per_day["B1"][s11]))
    rows.append(x1)
    per_day["X1"] = per_day["B1"][s11]
    sh = u.hl_any_shift5.to_numpy(bool)
    un = sh & ~hl & sd5
    pl = ~sh & ~hl & sd5
    px = match(u, un, pl)
    a_, b_, c_, d_ = cell_values(u, px, y, un)
    add(row("X2", "post-hoc: headline 5 sessions earlier and NONE today, against names with neither", a_, b_, c_, d_))
    un = hl & ~sh & sd5
    px = match(u, un, pl)
    a_, b_, c_, d_ = cell_values(u, px, y, un)
    add(row("X3", "post-hoc: headline today and NONE 5 sessions earlier, against names with neither", a_, b_, c_, d_))
    a_, b_, c_, d_, _, _ = b1_form(u, "hl_strict", pool=~hl)
    add(row("X4", "post-hoc: DB5 with the pool = no headline at all (hl_any = 0)", a_, b_, c_, d_))

    # ---------- write
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(a.out, "dev_cells.csv"), index=False)
    pdv = pd.DataFrame(per_day).sort_index()
    pdv.index.name = "session"
    pdv.to_csv(os.path.join(a.out, "dev_per_session.csv"))
    lv = pd.DataFrame({"n_E": g.groupby("s").size(), "hl_units": g.groupby("s").hl.sum(), "base_rate": base,
                       "unit_rate": ur, "ctrl_rate": cr, "B1": per_day["B1"], "PB1": per_day["PB1"],
                       "PB2": per_day["PB2"]})
    lv.index.name = "session"
    lv.to_csv(os.path.join(a.out, "dev_levels.csv"))
    bal.to_csv(os.path.join(a.out, "dev_balance.csv"), index=False)
    shuf.to_csv(os.path.join(a.out, "dev_shuffle.csv"))
    ratio_pb2 = (pb2["avg"] / b1["avg"]) if b1.get("avg") else None
    meta = {"source": "bar study on Live session bars with live-ingested Alpaca news stamps; DEV 16 sessions",
            "universe_sha256_12": hashlib.sha256(open(a.universe, "rb").read()).hexdigest()[:12],
            "code_sha256_12": hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()[:12],
            "counts": counts, "mde": mde, "db2_placebo": db2_pb,
            "configurations": {"registered_lane_B": 22, "scored_on_DEV": 22,
                               "note": "DB8 scored on its DEV part only; B1 is a DEV read, its gate is HOLDOUT",
                               "post_hoc": 4, "controls_not_configurations": ["shuffle x 20 seeds", "DB2_PB1"]},
            "dev_rule_reads": {"Y3_DEV_B1_positive": bool(b1["avg"] > 0), "B1_minus_PB1": netr["avg"],
                               "ratio": b1["ratio"], "PB2_over_B1": ratio_pb2,
                               "PB2_over_X1_same_11_sessions": pb2["avg"] / x1["avg"] if x1.get("avg") else None,
                               "DB5": next(r["avg"] for r in rows if r["cell"] == "DB5")}}
    json.dump(meta, open(os.path.join(a.out, "dev_meta.json"), "w"), indent=1, default=str)

    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
    print(json.dumps(counts, indent=1))
    print(bal.round(4).to_string(index=False))
    print(json.dumps(mde, indent=1))
    cols = ["cell", "n_units", "n_matched", "sessions", "unit_rate", "ctrl_rate", "ratio", "avg", "wo_best", "wo_top2",
            "best_share", "day_t", "carry_t", "pos_days", "best_day", "sd"]
    print(res[cols].round(3).to_string(index=False))
    print(json.dumps(meta["dev_rule_reads"], indent=1))
    print(json.dumps(db2_pb, indent=1, default=str))
    print(lv.round(2).to_string())


if __name__ == "__main__":
    main()
