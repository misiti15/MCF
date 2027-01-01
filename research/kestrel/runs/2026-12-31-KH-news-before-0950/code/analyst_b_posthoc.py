#!/usr/bin/env python3
"""KH-10 analyst B — POST-HOC rows X5-X7 and matcher-fairness counts (DEV only).
Educational only — not financial advice.

Exploratory, post-hoc, counted, cannot be finalists (PREREG section 6).  Bar study on Live session bars with
live-ingested Alpaca news stamps.  Opens only universe10_dev.parquet.
  X5  B1 with the control = 5 nearest by Euclidean distance on the three matching percentiles (or20, gap, rvol20)
      inside the 45 groups (instead of nearest by s9)
  X6  B1 with finer groups: or20 decile x gap quintile x rvol20 quintile (250 groups), nearest by s9
  X7  B1 against y_pct on common names only (units and controls)
Fairness counts (no outcome): raw or20 / gap / rvol20 / s9 of units against their controls inside the open-ended
top bins and for units inside s9's top 50.
"""
from __future__ import annotations
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyst_b_match as M  # noqa: E402

U = "/home/user/kh10-scratch/universe10_dev.parquet"
OUT = os.path.join(HERE, "..", "analyst_b")


def match_nd(u, unit, pool, cols, bins=M.BINS, k=5):
    n = len(u)
    cell = u.gidx.to_numpy().astype(np.int64)
    for b in bins:
        cell = cell * 10 + u[b].to_numpy().astype(np.int64)
    X = u[cols].to_numpy(float)
    sym = u.symbol.to_numpy().astype(str)
    rows = []
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev, pl = ix[unit[ix]], ix[pool[ix]]
        if not len(ev) or not len(pl):
            continue
        pl = pl[np.argsort(sym[pl], kind="stable")]
        D = np.sqrt(((X[ev][:, None, :] - X[pl][None, :, :]) ** 2).sum(axis=2))
        order = np.argsort(D, axis=1, kind="stable")[:, :k]
        a, b = np.nonzero(np.isfinite(np.take_along_axis(D, order, axis=1)))
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pl[order[a, b]]}))
    return pd.concat(rows, ignore_index=True)


def main():
    u = pd.read_parquet(U).sort_values(["session", "symbol"]).reset_index(drop=True)
    assert set(u.block10.unique()) == {"dev"}
    hl, y = u.hl_any.to_numpy(bool), u.y.to_numpy(bool)
    rows = []
    # X5
    p = match_nd(u, hl, ~hl, ["or20_pr", "gap_pr", "rvol20_pr"])
    a, b, c, d = M.cell_values(u, p, y, hl)
    rows.append(M.row("X5", "post-hoc: controls nearest on the three matching percentiles (not s9)", a, b, c, d)[0])
    pu, pc, pn = M.placebo_cc(u, p, y)
    rows.append(M.row("X5_PB1", "control-against-control for X5's matcher (control)", pu, pc, pn, pn)[0])
    # X6
    u["or20_d10"] = np.minimum((u.or20_pr * 10).astype(int), 9)
    u["gap_q5"] = np.minimum((u.gap_pr * 5).astype(int), 4)
    u["rvol_q5"] = np.minimum((u.rvol20_pr * 5).astype(int), 4)
    fb = ["or20_d10", "gap_q5", "rvol_q5"]
    cell = u.gidx.to_numpy().astype(np.int64)
    for bcol in fb:                                   # two-digit safe cell id
        cell = cell * 100 + u[bcol].to_numpy().astype(np.int64)
    u2 = u.copy()
    u2["gidx"], u2["one"] = cell, 0
    p6 = M.match(u2, hl, ~hl, bins=["one"])
    a, b, c, d = M.cell_values(u, p6, y, hl)
    rows.append(M.row("X6", "post-hoc: 250 groups (or20 decile x gap quintile x rvol20 quintile), nearest s9", a, b, c, d)[0])
    pu, pc, pn = M.placebo_cc(u, p6, y)
    rows.append(M.row("X6_PB1", "control-against-control for X6's matcher (control)", pu, pc, pn, pn)[0])
    # X7
    com = u.common.to_numpy(bool)
    p7 = M.match(u, hl & com, ~hl & com)
    a, b, c, d = M.cell_values(u, p7, u.y_pct.to_numpy(bool), hl & com)
    rows.append(M.row("X7", "post-hoc: B1 against y_pct, common names only", a, b, c, d)[0])
    res = pd.DataFrame(rows)
    res.to_csv(os.path.join(OUT, "dev_posthoc.csv"), index=False)

    # fairness counts inside open-ended bins (registered matcher)
    p = M.match(u, hl, ~hl)
    fair = []
    subs = {"all units": np.ones(len(u), bool), "or20 top quintile": u.or20_q5.to_numpy() == 4,
            "gap top tercile": u.gap_t3.to_numpy() == 2, "rvol20 top tercile": u.rvol_t3.to_numpy() == 2,
            "units in s9 top 50": u.s9_rank.to_numpy() <= 50, "units outside s9 top 50": u.s9_rank.to_numpy() > 50}
    for nm, m in subs.items():
        pp = p[m[p.i.to_numpy()]]
        r = {"subset": nm, "units": int(pp.i.nunique())}
        for c in ["s9", "or20", "gap", "rvol20", "or20_pr", "gap_pr", "rvol20_pr", "ladv_pr", "common", "lev_inv"]:
            x = u[c].to_numpy(float)
            ui = np.unique(pp.i.to_numpy())
            cm = pd.Series(x[pp.j.to_numpy()]).groupby(pp.i.to_numpy()).mean()
            r[c + "_unit"] = float(np.median(x[ui])) if c in ("or20", "gap", "rvol20") else float(x[ui].mean())
            r[c + "_ctrl"] = float(cm.median()) if c in ("or20", "gap", "rvol20") else float(cm.mean())
        fair.append(r)
    fair = pd.DataFrame(fair)
    fair.to_csv(os.path.join(OUT, "dev_fairness.csv"), index=False)
    # base rate of y_pct and of y by class (levels, DEV)
    lv = {"base_rate_y": float(u.groupby("session").y.mean().mean() * 100),
          "base_rate_y_pct": float(u.groupby("session").y_pct.mean().mean() * 100),
          "y_rate_common": float(u[com].groupby("session").y.mean().mean() * 100),
          "y_rate_not_common": float(u[~com].groupby("session").y.mean().mean() * 100),
          "y_pct_rate_common": float(u[com].groupby("session").y_pct.mean().mean() * 100),
          "y_pct_rate_not_common": float(u[~com].groupby("session").y_pct.mean().mean() * 100),
          "y_pct_rate_lev_inv": float(u[u.lev_inv.astype(bool)].groupby("session").y_pct.mean().mean() * 100),
          "share_lev_inv_among_no_headline": float(u[~hl].lev_inv.astype(bool).mean()),
          "median_atr_pct_units": float(u[hl].atr_pct.median()), "median_atr_pct_no_headline": float(u[~hl].atr_pct.median()),
          "hl_res_share_of_units": float(u[hl].hl_res.mean()),
          "only_0930_batch_units": int((hl & ~u.hl_strict.to_numpy(bool)).sum())}
    json.dump(lv, open(os.path.join(OUT, "dev_posthoc_levels.json"), "w"), indent=1)
    pd.set_option("display.width", 250, "display.max_columns", 40)
    cols = ["cell", "n_units", "n_matched", "sessions", "unit_rate", "ctrl_rate", "ratio", "avg", "wo_best", "wo_top2",
            "best_share", "day_t", "carry_t", "pos_days", "best_day"]
    print(res[cols].round(3).to_string(index=False))
    print(fair.round(3).T.to_string())
    print(json.dumps(lv, indent=1))


if __name__ == "__main__":
    main()
