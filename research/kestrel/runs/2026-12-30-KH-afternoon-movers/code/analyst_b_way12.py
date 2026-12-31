# Educational only — not financial advice
"""KH-05 analyst B (WHICH WAY) — DEV block only.

Reads ONLY universe12_dev.parquet (never the un-suffixed or *_holdout files).
Fits R1200 (F9 + F12 percentile ranks, plain logistic, C = 1.0; KH-04's fit_lr) on DEV-fit, takes the top 50
per DEV-score session, and scores PREREG lane B: the gated cell B1 and the descriptive rows DB1..DB8, DB10, DB11
(DB9 is a holdout-pass row). The MDE line is printed FIRST, before any cell mean.
Matched control = KH-04's matcher (build_kh04.match_controls) with the registered KH-05 keys:
session x rng_am quintile x atr_pct tercile, the 5 nearest by |mv_950 difference|, pool = E12(s) outside the top 50.
Bar study on 2-year history bars (DEV-score 2025-09-09..2026-05-21). Not Live trades, not a 2-year backtest.
No trade form here (lane C). No simulator.

Usage: python analyst_b_way12.py --data /home/user/kh05-scratch --out <run>/analyst_b
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from mcf.analytics.robust import day_t  # noqa: E402

HEAD = "Educational only — not financial advice"
DEV_BAR = 2.79          # sqrt(2 ln 49)
SIZE_FLOOR = 0.05       # ATR
F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
CONFIGS: list[dict] = []


def count(cid: str, kind: str, rows: int = 1):
    CONFIGS.append({"id": cid, "kind": kind, "rows_printed": rows})


def fit_lr(X, y):  # KH-04 analyst_a_who.fit_lr, unchanged
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)
    m.fit(X, y)
    return m


def nw_t(x, L=5):
    """Newey-West (Bartlett) t of the mean of a session series (KH-04 skeptic_stats nw_t)."""
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, min(L, n - 1) + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def sess_stats(df: pd.DataFrame, col: str, label: str, **extra) -> dict:
    """PREREG unit: per-session mean of the event values, then the mean over sessions (sessions in date order).
    'best day' = the session that helps the SIGN of the average most (conservative for a two-sided cell)."""
    d = df[["session", col]].dropna()
    out = {"row": label, **extra, "n": len(d), "sessions": d.session.nunique()}
    if len(d) == 0 or out["sessions"] < 3:
        return out
    m = d.groupby("session")[col].mean().sort_index().to_numpy()
    avg = float(m.mean())
    sgn = 1.0 if avg >= 0 else -1.0
    o = np.sort(sgn * m)[::-1]
    out.update(
        avg=avg,
        wo_best=float(sgn * o[1:].mean()),
        wo_top2=float(sgn * o[2:].mean()),
        best_share=float(o[0] / o.sum()) if o.sum() > 0 else float("nan"),
        day_t=float(day_t(m)),
        carry_t=nw_t(m, 5),
        pos_days=float((m > 0).mean()),
        ev_avg=float(d[col].mean()),
    )
    return out


def match(u: pd.DataFrame, valid_col: str, adj_col: str, raw_col: str, top: np.ndarray,
          excl: np.ndarray | None = None):
    """KH-04 build_kh04.match_controls with KH-05's registered keys. Events = top-50 rows valid at the key;
    pool = rows of the same session OUTSIDE the top 50, valid at the key, same rng_am_q5 and atr_t3; the 5
    nearest by |mv_950 difference| (ties A-Z); fewer than 5 -> all; none -> no control.
    Returns per-row arrays (n controls, mean unsigned adj, mean unsigned raw) and the pair table."""
    n = len(u)
    valid = u[valid_col].to_numpy().astype(bool)
    if excl is not None:
        valid = valid & ~excl
    mv = u.mv_950.to_numpy(float)
    adj, raw = u[adj_col].to_numpy(float), u[raw_col].to_numpy(float)
    sym = u.symbol.to_numpy().astype(str)
    nc = np.zeros(n, int)
    ca, cr = np.full(n, np.nan), np.full(n, np.nan)
    rows = []
    cell = u.gidx.to_numpy().astype(np.int64) * 100 + u.rng_am_q5.to_numpy().astype(np.int64) * 10 \
        + u.atr_t3.to_numpy().astype(np.int64)
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[valid[ix] & top[ix]]
        pool = ix[valid[ix] & ~top[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]
        D = np.abs(mv[ev][:, None] - mv[pool][None, :])
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        dd = np.take_along_axis(D, order, axis=1)
        ok = np.isfinite(dd)
        nc[ev] = ok.sum(axis=1)
        with np.errstate(all="ignore"):
            ca[ev] = np.where(ok, adj[pool][order], 0.0).sum(axis=1) / ok.sum(axis=1)
            cr[ev] = np.where(ok, raw[pool][order], 0.0).sum(axis=1) / ok.sum(axis=1)
        a, b = np.nonzero(ok)
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pool[order[a, b]], "d": dd[a, b]}))
    pairs = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["i", "ctrl_rank", "j", "d"])
    return nc, ca, cr, pairs


def save(rows: list[dict], out: Path, name: str) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    with open(out / name, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.5f")
    with pd.option_context("display.width", 260, "display.max_columns", 40, "display.max_colwidth", 90,
                           "display.float_format", "{:.4f}".format):
        print(f"\n=== {name} ===")
        print(t.to_string(index=False))
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    D, out = Path(a.data), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    print(HEAD)

    u = pd.read_parquet(D / "universe12_dev.parquet")
    u["session"] = u.session.astype(str)
    assert u.split.eq("dev").all() and u.session.max() <= "2026-05-21" and u.session.min() >= "2025-04-07", "dev only"
    u = u.sort_values(["session", "symbol"]).reset_index(drop=True)
    cols = [f"{f}_pr" for f in F9 + F12]
    assert u[cols].notna().all().all()
    fit = u[u.dev_part == "fit"]
    sc = u[u.dev_part == "score"].copy().reset_index(drop=True)
    assert fit.session.max() <= "2025-08-29" and sc.session.min() >= "2025-09-09"
    print("fit rows", len(fit), "sessions", fit.session.nunique(), "| score rows", len(sc), "sessions",
          sc.session.nunique(), sc.session.min(), sc.session.max(), "| tiers", sc.tier.unique().tolist())

    # ---------------------------------------------------------------- R1200, top 50 (ties A-Z)
    m = fit_lr(fit[cols].to_numpy(float), fit.y.astype(int).to_numpy())
    sc["score"] = m.predict_proba(sc[cols].to_numpy(float))[:, 1]
    o = sc.sort_values(["session", "score", "symbol"], ascending=[True, False, True])
    sc["rk"] = o.groupby("session").cumcount().reindex(sc.index)
    sc["top"] = sc.rk < 50
    top = sc.top.to_numpy()
    coefs = {"intercept": float(m.intercept_[0]), **{c: float(v) for c, v in zip(cols, m.coef_[0])}}
    json.dump(coefs, open(out / "r1200_devfit_coefs.json", "w"), indent=1)

    # ---------------------------------------------------------------- funnel (counts only)
    T = sc[sc.top]
    no_entry = ~(T.p_e > 0)
    zero = (T.side12 == 0) & ~no_entry
    no_exit = ~T.validcl.astype(bool) & ~no_entry & ~zero
    nc, ca, cr, pairs = match(sc, "validcl", "adjcl", "rawcl", top)
    sc["ctrl_n"], sc["ctrl_adj"], sc["ctrl_raw"] = nc, ca, cr
    good = sc.top & sc.validcl.astype(bool) & (sc.side12 != 0) & (sc.p_e > 0)
    unmatched = int((good & (sc.ctrl_n == 0)).sum())
    ev = sc[good & (sc.ctrl_n > 0)].copy()
    funnel = {
        "top50_rows": int(len(T)), "sessions": int(T.session.nunique()),
        "dropped_no_entry": int(no_entry.sum()), "dropped_zero_side": int(zero.sum()),
        "dropped_no_exit": int(no_exit.sum()),
        "dropped_share": float((no_entry.sum() + zero.sum() + no_exit.sum()) / len(T)),
        "valid_events_before_match": int(good.sum()), "unmatched": unmatched,
        "unmatched_share": float(unmatched / max(1, good.sum())),
        "events_B1": int(len(ev)), "events_with_5_controls": int((ev.ctrl_n == 5).sum()),
        "events_with_lt5_controls": int((ev.ctrl_n < 5).sum()),
        "median_ctrl_dist_mv950_atr": float(pairs.d.median()),
        "p90_ctrl_dist_mv950_atr": float(pairs.d.quantile(0.9)),
        "INFRA_events_ge_6000": bool(len(ev) >= 6000),
        "INFRA_dropped_le_10pct": bool((no_entry.sum() + zero.sum() + no_exit.sum()) / len(T) <= 0.10),
        "INFRA_unmatched_le_20pct": bool(unmatched / max(1, good.sum()) <= 0.20),
        "entry_minute_counts": {str(int(k)): int(v) for k, v in ev.m_e.value_counts().sort_index().items()},
        "entries_before_1201": int((ev.m_e < 151).sum()),
    }
    json.dump(funnel, open(out / "00_funnel.json", "w"), indent=1)
    print("\n=== funnel (counts) ===")
    print(json.dumps(funnel, indent=1))
    assert funnel["entries_before_1201"] == 0

    side = sc.side12.to_numpy(float)
    adj = sc.adjcl.to_numpy(float)
    raw = sc.rawcl.to_numpy(float)

    # ---------------------------------------------------------------- MDE line (before any cell mean)
    p = pairs[pairs.i.isin(ev.index)].copy()
    p["v"] = side[p.i.to_numpy()] * adj[p.j.to_numpy()]
    first = p[p.ctrl_rank == 1].set_index("i").v
    rest = p[p.ctrl_rank > 1].groupby("i").v.mean()
    pl = (first - rest).dropna()
    pm = pl.groupby(sc.session.reindex(pl.index)).mean().sort_index()
    sd = float(pm.std(ddof=1))
    mde = 2.49 * sd / math.sqrt(len(pm))
    mde_row = {"placebo_events": int(len(pl)), "sessions": int(len(pm)), "sd_session_mean_atr": sd,
               "MDE_atr": mde, "MDE_R": mde * 4, "size_floor_atr": SIZE_FLOOR,
               "underpowered_for_tradable_lean": bool(mde > SIZE_FLOOR),
               "placebo_mean_atr": float(pm.mean()), "placebo_day_t": float(day_t(pm.to_numpy())),
               "placebo_carry_t": nw_t(pm.to_numpy()),
               "median_cost_quote_R": float(ev.cost_quote_R.median()),
               "median_cost_strict_R": float(ev.cost_strict_R.median()),
               "median_cost_lr8_R": float(ev.cost_lr8_R.median()),
               "median_cost_quote_bp": float(ev.cost_quote_bp.median()),
               "median_cost_strict_bp": float(ev.cost_strict_bp.median()),
               "median_cost_lr8_bp": float(ev.cost_lr8_bp.median()),
               "median_atr_pct": float(ev.atr_pct.median())}
    save([mde_row], out, "01_mde.csv")

    # ---------------------------------------------------------------- B1 (gated)
    ev["s_adj"] = ev.side12 * ev.adjcl
    ev["s_raw"] = ev.side12 * ev.rawcl
    ev["s_ctrl"] = ev.side12 * ev.ctrl_adj
    ev["s_ctrl_raw"] = ev.side12 * ev.ctrl_raw
    ev["e"] = ev.s_adj - ev.s_ctrl
    b1 = sess_stats(ev, "e", "B1 P0-WAY top 50 of R1200, 12:01 open to CLOSE, excess e (ATR; + = continuation)")
    b1["avg_R"] = b1["avg"] * 4
    b1["t_bar"] = DEV_BAR
    b1["clears_t"] = bool(abs(b1["day_t"]) >= DEV_BAR and abs(b1["carry_t"]) >= DEV_BAR)
    b1["meets_size_floor"] = bool(abs(b1["avg"]) >= SIZE_FLOOR)
    b1["dev_sign"] = "continuation" if b1["avg"] > 0 else "reversal"
    b1["dev_condition_Y1"] = "MET" if b1["clears_t"] else "NOT MET"
    count("B1", "gated")
    save([b1], out, "02_B1_gated.csv")
    per = ev.groupby("session").agg(n=("e", "size"), e=("e", "mean"), own_adj=("s_adj", "mean"),
                                    ctrl=("s_ctrl", "mean"), own_raw=("s_raw", "mean")).reset_index()
    with open(out / "02_B1_per_session.csv", "w") as f:
        f.write("# " + HEAD + "\n")
        per.to_csv(f, index=False, float_format="%.5f")

    rows = []
    # ---------------------------------------------------------------- DB1 continuation share
    p["pos"] = (p.v > 0).astype(float)
    ev["ctrl_pos"] = p.groupby("i").pos.mean().reindex(ev.index)
    ev["pos"] = (ev.s_adj > 0).astype(float)
    ev["pos_m50"] = ev.pos - 0.5
    ev["ctrl_m50"] = ev.ctrl_pos - 0.5
    ev["pos_m_ctrl"] = ev.pos - ev.ctrl_pos
    rows += [sess_stats(ev, "pos_m50", "DB1 continuation share (hedged move > 0) − 50%", level=float(ev.groupby("session").pos.mean().mean())),
             sess_stats(ev, "ctrl_m50", "DB1 control share on the event's side − 50%", level=float(ev.groupby("session").ctrl_pos.mean().mean())),
             sess_stats(ev, "pos_m_ctrl", "DB1 continuation share − control share")]
    count("DB1", "descriptive", 3)

    # ---------------------------------------------------------------- DB2 90-minute horizon
    nc9, ca9, cr9, _ = match(sc, "valid90", "adj90", "raw90", top)
    g9 = sc.top & sc.valid90.astype(bool) & (sc.side12 != 0) & (sc.p_e > 0) & (nc9 > 0)
    e9 = sc[g9].copy()
    e9["e"] = e9.side12 * (e9.adj90 - ca9[g9.to_numpy()])
    e9["s_adj"] = e9.side12 * e9.adj90
    rows += [sess_stats(e9, "e", "DB2 90-minute horizon, excess e"),
             sess_stats(e9, "s_adj", "DB2 beside: own hedged move, 90 minutes")]
    count("DB2", "descriptive", 2)

    # ---------------------------------------------------------------- DB3 own moves, no control
    rows += [sess_stats(ev, "s_adj", "DB3 event's own SPY-hedged move to CLOSE (no control)"),
             sess_stats(ev, "s_raw", "DB3 event's own raw move to CLOSE (no control)"),
             sess_stats(ev, "s_ctrl", "DB3 beside: control's hedged move on the event's side"),
             sess_stats(ev, "s_ctrl_raw", "DB3 beside: control's raw move on the event's side")]
    count("DB3", "descriptive", 4)

    # ---------------------------------------------------------------- DB4 control signed by its OWN morning move
    p["own"] = side[p.j.to_numpy()] * adj[p.j.to_numpy()]
    p4 = p[side[p.j.to_numpy()] != 0]
    ev["ctrl_own"] = p4.groupby("i").own.mean().reindex(ev.index)
    ev["e_vs_own"] = ev.s_adj - ev.ctrl_own
    rest_u = sc[~sc.top & sc.validcl.astype(bool) & (sc.side12 != 0)].copy()
    rest_u["own"] = rest_u.side12 * rest_u.adjcl
    rows += [sess_stats(ev, "ctrl_own", "DB4 matched controls signed by their OWN morning move, hedged to CLOSE"),
             sess_stats(ev, "e_vs_own", "DB4 event's own hedged move − controls' own-signed move"),
             sess_stats(rest_u, "own", "DB4 beside: every eligible name outside the top 50, own-signed hedged move")]
    count("DB4", "descriptive", 3)

    # ---------------------------------------------------------------- DB5 terciles of mv_950 (among the events, per session)
    ev["mv_t3"] = ev.groupby("session").mv_950.transform(lambda s: np.floor(3 * (s.rank(method="first") - 0.5) / len(s))).astype(int)
    for k, nm in enumerate(("small", "middle", "large")):
        d = ev[ev.mv_t3 == k]
        rows.append(sess_stats(d, "e", f"DB5 morning move |mv_950| tercile: {nm}", level=float(d.mv_950.median())))
    count("DB5", "descriptive", 3)

    # ---------------------------------------------------------------- DB6 morning-up vs morning-down
    for s, nm in ((1, "morning up (continuation = long)"), (-1, "morning down (continuation = short)")):
        d = ev[ev.side12 == s]
        rows += [sess_stats(d, "e", f"DB6 {nm}, excess e"), sess_stats(d, "s_adj", f"DB6 {nm}, own hedged"),
                 sess_stats(d, "s_raw", f"DB6 {nm}, own raw")]
    count("DB6", "descriptive", 6)

    # ---------------------------------------------------------------- DB7 without leveraged / inverse funds
    lev = sc.lev.to_numpy().astype(bool)
    nc7, ca7, _, _ = match(sc, "validcl", "adjcl", "rawcl", top, excl=lev)
    g7 = good & ~sc.lev.astype(bool) & (nc7 > 0)
    e7 = sc[g7].copy()
    e7["e"] = e7.side12 * (e7.adjcl - ca7[g7.to_numpy()])
    rows += [sess_stats(e7, "e", "DB7 without leveraged / inverse funds (events and control pool)"),
             sess_stats(ev[ev.lev.astype(bool)], "e", "DB7 beside: leveraged / inverse fund events only (registered controls)")]
    count("DB7", "descriptive", 2)

    # ---------------------------------------------------------------- DB8 FOMC vs others
    rows += [sess_stats(ev[ev.fomc.astype(bool)], "e", "DB8 FOMC sessions"),
             sess_stats(ev[~ev.fomc.astype(bool)], "e", "DB8 other sessions")]
    count("DB8", "descriptive", 2)

    # ---------------------------------------------------------------- DB10 entry at the first bar starting 12:05..12:09
    nc5, ca5, _, _ = match(sc, "validcl_5", "adjcl_5", "rawcl_5", top)
    g5 = sc.top & sc.validcl_5.astype(bool) & (sc.side12 != 0) & (sc.p_e_5 > 0) & (nc5 > 0)
    e5 = sc[g5].copy()
    e5["e"] = e5.side12 * (e5.adjcl_5 - ca5[g5.to_numpy()])
    rows.append(sess_stats(e5, "e", "DB10 entry at the open of the first bar starting 12:05..12:09, to CLOSE"))
    count("DB10", "descriptive", 1)

    # ---------------------------------------------------------------- DB11 list side vs morning side (conditions on the outcome)
    def db11(d, tag):
        d = d[d.y.astype(bool) & (d.side12 != 0)].copy()
        both = d.y_up.astype(bool) & d.y_dn.astype(bool)
        ls = np.where(both, np.where(d.aft_mv_u_atr >= d.aft_mv_d_atr, 1, -1), np.where(d.y_up.astype(bool), 1, -1))
        d["same_m50"] = (ls == d.side12).astype(float) - 0.5
        return sess_stats(d, "same_m50", f"DB11 afternoon-list names, {tag}: list side = morning side, − 50%",
                          level=float(d.groupby("session").same_m50.mean().mean() + 0.5))
    rows += [db11(sc[sc.top], "in the top 50"), db11(sc[~sc.top], "outside the top 50"), db11(sc, "all")]
    count("DB11", "descriptive", 3)

    for r in rows:
        if "avg" in r and not r["row"].startswith(("DB1 ", "DB11")):
            r["avg_R"] = r["avg"] * 4
    save(rows, out, "03_descriptive_DB1_DB11.csv")

    json.dump({"registered_lane_B": 12, "scored_on_dev": len(CONFIGS), "not_scored_on_dev": ["DB9 (holdout pass only)"],
               "posthoc": 0, "configs": CONFIGS, "rows_printed": int(sum(c["rows_printed"] for c in CONFIGS))},
              open(out / "configs.json", "w"), indent=1)
    print("\nconfigs scored:", len(CONFIGS), "rows printed:", sum(c["rows_printed"] for c in CONFIGS))


if __name__ == "__main__":
    main()
