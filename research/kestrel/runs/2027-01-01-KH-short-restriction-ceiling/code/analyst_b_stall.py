"""KH-16 lane B (stall or continue) - analyst B.  Educational only - not financial advice.

Scores the 27 lane-B statistic rows of PREREG.md section 5 on ONE block of the shared panel.  Run by the analyst on
DEV only (`--block dev`).  `score_block()` is the frozen lane-B scorer: the holdout script calls it with the holdout
tables and changes nothing.  Source label of every number: bar study (2-year history bars on DEV).  No trade, no R,
no cost: lane B is a forward-path measurement in atr14 units and bp.  Nothing is fitted.
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

M950, M1500 = 20, 330                      # minutes from 09:30 (bar starts)
HORIZONS = {"5": "c5", "15": "c15", "30": "c30", "60": "c60", "cl": "ccl"}
LADDER = ["0700", "0800", "0900", "1000", "1100", "1200"]
CALIPER, K = 0.25, 3
NW_LAGS = 5


# ---------------------------------------------------------------- statistics (PREREG section 6)
def day_t(x: np.ndarray) -> float:
    """mcf/analytics/robust.py day_t, same formula (0 with <= 2 days or no spread)."""
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x: np.ndarray, lags: int = NW_LAGS) -> float:
    """Newey-West t of the mean of the per-session series in date order (Bartlett, `lags` session lags)."""
    x = np.asarray(x, float)
    n = len(x)
    if n <= lags + 2:
        return 0.0
    d = x - x.mean()
    v = (d * d).sum() / n
    for j in range(1, lags + 1):
        v += 2 * (1 - j / (lags + 1)) * (d[j:] * d[:-j]).sum() / n
    return 0.0 if not v > 0 else float(x.mean() / math.sqrt(v / n))


def stat_row(row: str, label: str, ses_val: pd.Series, n_events: int, pooled: float, bp_ses: pd.Series | None = None,
             pooled_bp: float | None = None, unit: str = "atr14", extra: dict | None = None) -> dict:
    """ses_val: per-session value indexed by session (date order).  'Best day' for a two-sided row = the session
    that adds most in the direction of the mean's sign."""
    s = ses_val.dropna().sort_index()
    x = s.to_numpy(float)
    n = len(x)
    out = {"row": row, "label": label, "unit": unit, "n": int(n_events), "sessions": int(n)}
    if n == 0:
        return {**out, **(extra or {})}
    m = float(x.mean())
    sg = 1.0 if m >= 0 else -1.0
    order = np.argsort(-sg * x, kind="mergesort")
    wo1 = float(np.delete(x, order[:1]).mean()) if n > 1 else float("nan")
    wo2 = float(np.delete(x, order[:2]).mean()) if n > 2 else float("nan")
    tot = float((sg * x).sum())
    share = float(sg * x[order[0]] / tot) if tot > 0 else float("nan")
    sd = float(x.std(ddof=1)) if n > 1 else float("nan")
    se = sd / math.sqrt(n) if n > 1 else float("nan")
    out.update({"mean": m, "pooled": float(pooled), "wo_best_day": wo1, "wo_top2_days": wo2, "best_day_share": share,
                "best_day": str(s.index[order[0]]), "day_t": day_t(x), "nw_t": nw_t(x), "sd_sessions": sd,
                "ci_lo": m - 1.96 * se, "ci_hi": m + 1.96 * se, "mde": 2.49 * se, "median_session": float(np.median(x)),
                "share_sessions_pos": float((x > 0).mean())})
    if bp_ses is not None:
        b = bp_ses.dropna()
        out["mean_bp"] = float(b.mean())
        out["day_t_bp"] = day_t(b.to_numpy(float))
    if pooled_bp is not None:
        out["pooled_bp"] = float(pooled_bp)
    out.update(extra or {})
    return out


# ---------------------------------------------------------------- outcomes
def add_outcomes(ev: pd.DataFrame) -> pd.DataFrame:
    """c_h = (open of the bar at m + 1 - close of the last bar starting <= m + h) / atr14; positive = the move
    CONTINUES (fall on the down side, rise on the up side).  bp = the same over the entry open."""
    ev = ev.copy()
    sg = np.where(ev.side.to_numpy() == "dn", 1.0, -1.0)
    for h, col in HORIZONS.items():
        d = (ev.o_next - ev[col]) * sg
        ev[f"a_{h}"] = d / ev.atr14
        ev[f"b_{h}"] = d / ev.o_next * 1e4
    return ev


def pair_table(pr: pd.DataFrame, ev: pd.DataFrame, kind: str, side: str) -> pd.DataFrame:
    """One row per (X, control) with both sides' outcomes.  X rows without a control are dropped here (counted)."""
    p = pr[(pr.kind == kind) & (pr.ctl_rank > 0)]
    oc = [f"{u}_{h}" for h in HORIZONS for u in "ab"]
    e = ev[ev.side == side][["session", "symbol", "line", "m", "possible_halt", "common", "t10", "tu10", "tier"] + oc]
    x = e.rename(columns={c: "x_" + c for c in e.columns if c not in ("session",)})
    c = e.rename(columns={c: "c_" + c for c in e.columns if c not in ("session",)})
    p = p.merge(x, left_on=["session", "x_symbol", "x_line"], right_on=["session", "x_symbol", "x_line"], how="left",
                suffixes=("", "_ev"))
    p = p.merge(c, left_on=["session", "ctl_symbol", "ctl_line"], right_on=["session", "c_symbol", "c_line"],
                how="left")
    assert p.x_m_ev.notna().all() and p.c_m.notna().all(), "pair without an event row"
    assert (p.x_m_ev == p.x_m).all() and (p.c_m == p.ctl_m).all()
    return p


def pair_values(p: pd.DataFrame, h: str) -> pd.DataFrame:
    """Per X: c_h(X) - mean c_h(controls with an outcome).  X needs its own outcome and >= 1 control outcome."""
    q = p[p[f"x_a_{h}"].notna() & p[f"c_a_{h}"].notna()]
    g = q.groupby(["session", "x_symbol"], sort=True)
    v = g.agg(x_a=(f"x_a_{h}", "first"), c_a=(f"c_a_{h}", "mean"), x_b=(f"x_b_{h}", "first"),
              c_b=(f"c_b_{h}", "mean"), n_ctl=("ctl_symbol", "size")).reset_index()
    v["d_a"] = v.x_a - v.c_a
    v["d_b"] = v.x_b - v.c_b
    return v


def pair_row(row: str, label: str, p: pd.DataFrame, h: str = "30", n_x_all: int | None = None) -> tuple[dict, pd.Series]:
    v = pair_values(p, h)
    g = v.groupby("session")
    ses = g.d_a.mean()
    extra = {"x_level": float(g.x_a.mean().mean()) if len(v) else float("nan"),
             "ctl_level": float(g.c_a.mean().mean()) if len(v) else float("nan"),
             "x_level_bp": float(g.x_b.mean().mean()) if len(v) else float("nan"),
             "ctl_level_bp": float(g.c_b.mean().mean()) if len(v) else float("nan"),
             "n_ctl_rows": int(v.n_ctl.sum()), "h": h}
    if n_x_all is not None:
        extra["x_dropped_no_control_or_price"] = int(n_x_all - len(v))
    return stat_row(row, label, ses, len(v), v.d_a.mean() if len(v) else float("nan"), g.d_b.mean(),
                    v.d_b.mean() if len(v) else float("nan"), extra=extra), ses


# ---------------------------------------------------------------- B19 (the 09:50 state)
def b19_pairs(nm: pd.DataFrame) -> pd.DataFrame:
    """X = U-liq, ref_ok, not CARRY, restricted at the 09:50 bar's open by today's own trip (OPEN-UNDER or
    rfrom <= 20).  Control = same session, same class group, U-liq, ref_ok, not CARRY, not restricted at 09:50, lowest
    low of 09:30-09:49 between 7.0% and 9.5% under pc (0.905 x pc <= lo20 <= 0.93 x pc).  Match on the fall in atr14
    units: X = 0.10 x pc / atr14 (the line, as in the main matcher), control = (pc - lo20) / atr14; caliper 25%;
    the 3 nearest, ties A-Z; with replacement.  Outcome = (09:50 bar open - close of the last bar starting <= 10:19)
    / atr14, positive = the fall continues."""
    b = nm[nm.in_uliq & nm.ref_ok & ~nm.carry & np.isfinite(nm.atr14) & (nm.atr14 > 0)].copy()
    r = (b.rfrom.to_numpy() >= 0) & (b.rfrom.to_numpy() <= M950)
    b["y_a"] = (b.o950x - b.c1019) / b.atr14
    b["y_b"] = (b.o950x - b.c1019) / b.o950x * 1e4
    X = b[r].assign(fall=lambda d: 0.10 * d.pc / d.atr14)
    C = b[~r & (b.lo20 >= 0.905 * b.pc) & (b.lo20 <= 0.93 * b.pc)].assign(fall=lambda d: (d.pc - d.lo20) / d.atr14)
    cg = {k: g for k, g in C.groupby(["session", "common"], sort=False)}
    out = []
    for (s, com), gx in X.groupby(["session", "common"], sort=True):
        g = cg.get((s, com))
        for x in gx.itertuples():
            if g is None:
                continue
            c = g[g.symbol != x.symbol].assign(_d=lambda d: (d.fall - x.fall).abs())
            c = c[c._d <= CALIPER * x.fall].sort_values(["_d", "symbol"], kind="mergesort").head(K)
            c = c[c.y_a.notna()]
            if not len(c) or not np.isfinite(x.y_a):
                continue
            out.append({"session": s, "x_symbol": x.symbol, "x_a": x.y_a, "c_a": c.y_a.mean(), "x_b": x.y_b,
                        "c_b": c.y_b.mean(), "n_ctl": len(c)})
    v = pd.DataFrame(out, columns=["session", "x_symbol", "x_a", "c_a", "x_b", "c_b", "n_ctl"])
    v["d_a"], v["d_b"] = v.x_a - v.c_a, v.x_b - v.c_b
    v.attrs["n_x_all"] = int(len(X))
    return v


# ---------------------------------------------------------------- B2 / B14 (day 2)
def day2_row(row: str, label: str, nm: pd.DataFrame, up: bool) -> dict:
    """U-liq, ref_ok, both closes present.  Outcome = (close of the 15:54 bar - close of the 09:49 bar) / atr14
    (positive = up).  Down: CARRY against yesterday's low in (0.90, 0.93] x the close before it.  Up mirror:
    yesterday's high >= 1.10 x the close before it against [1.07, 1.10).  Sessions with >= 2 names in each group."""
    b = nm[nm.in_uliq & nm.ref_ok & nm.c950.notna() & nm.c1554.notna() & (nm.atr14 > 0)].copy()
    b["y_a"] = (b.c1554 - b.c950) / b.atr14
    b["y_b"] = (b.c1554 - b.c950) / b.c950 * 1e4
    if up:
        ga = b[b.carry_up.fillna(False).astype(bool)]
        gb = b[(b.pd_high_ratio >= 1.07) & (b.pd_high_ratio < 1.10)]
    else:
        ga = b[b.carry.astype(bool)]
        gb = b[(b.pd_low_ratio > 0.90) & (b.pd_low_ratio <= 0.93)]
    a = ga.groupby("session").agg(a=("y_a", "mean"), ab=("y_b", "mean"), na=("y_a", "size"))
    c = gb.groupby("session").agg(c=("y_a", "mean"), cb=("y_b", "mean"), nc=("y_a", "size"))
    j = a.join(c, how="inner")
    j = j[(j.na >= 2) & (j.nc >= 2)]
    ok = j.index
    pa, pc_ = ga[ga.session.isin(ok)], gb[gb.session.isin(ok)]
    return stat_row(row, label, j.a - j.c, int(j.na.sum()), pa.y_a.mean() - pc_.y_a.mean(), j.ab - j.cb,
                    pa.y_b.mean() - pc_.y_b.mean(),
                    extra={"x_level": float(j.a.mean()), "ctl_level": float(j.c.mean()),
                           "x_level_bp": float(j.ab.mean()), "ctl_level_bp": float(j.cb.mean()),
                           "n_ctl_rows": int(j.nc.sum())})


# ---------------------------------------------------------------- the 27 rows
def score_block(ev: pd.DataFrame, pr: pd.DataFrame, nm: pd.DataFrame, tiers: bool = False) -> tuple[list, dict]:
    ev = add_outcomes(ev)
    rows: list[dict] = []
    diag: dict = {}
    pm = pair_table(pr, ev, "main", "dn")
    n_x = int(pr[pr.kind == "main"].groupby(["session", "x_symbol"]).ngroups)
    diag["main_x_events"] = n_x
    diag["main_x_without_control"] = int((pr[pr.kind == "main"].ctl_rank == 0).sum())
    diag["main_balance"] = {"x_fall_atr_mean": float(pm.drop_duplicates(["session", "x_symbol"]).x_fall_atr.mean()),
                            "ctl_fall_atr_mean": float(pm.ctl_fall_atr.mean()),
                            "ctl_minus_x_minute_mean": float((pm.ctl_m - pm.x_m).mean()),
                            "ctl_line_counts": {k: int(v) for k, v in pm.ctl_line.value_counts().sort_index().items()},
                            "distinct_controls": int(pm.groupby(["session", "ctl_symbol"]).ngroups),
                            "control_rows": int(len(pm))}
    # B1, B3-B6
    b1, b1_ses = pair_row("B1", "P0-STALL trip vs matched near-line falls, 30 min", pm, "30", n_x)
    rows.append(b1)
    for rid, h in (("B3", "5"), ("B4", "15"), ("B5", "60"), ("B6", "cl")):
        rows.append(pair_row(rid, f"B1 at h = {h}", pm, h, n_x)[0])
    # B2, B14
    rows.append(day2_row("B2", "day 2: CARRY minus near-miss (0.90,0.93], 09:49 close to 15:54 close", nm, False))
    # B7-B12 ladder, B13
    lad = ev[(ev.side == "dn") & ev.in_uliq & ev.ref_ok & ~ev.carry & (ev.m >= M950) & ev.a_30.notna()]
    lad_ses = {}
    for rid, ln in zip(("B7", "B8", "B9", "B10", "B11", "B12"), LADDER):
        e = lad[lad.line == ln]
        g = e.groupby("session")
        lad_ses[ln] = g.a_30.mean()
        rows.append(stat_row(rid, f"ladder: c_30 after the first cross of -{int(ln) / 100:g}%", lad_ses[ln], len(e),
                             e.a_30.mean(), g.b_30.mean(), e.b_30.mean()))
    j = pd.concat([lad_ses["1000"], lad_ses["0900"], lad_ses["0800"]], axis=1, keys=["a", "b", "c"]).dropna()
    pooled13 = (lad[lad.line == "1000"].a_30.mean() - 2 * lad[lad.line == "0900"].a_30.mean()
                + lad[lad.line == "0800"].a_30.mean())
    rows.append(stat_row("B13", "ladder break: c30(-10) - [2 c30(-9) - c30(-8)]", j.a - (2 * j.b - j.c),
                         int((lad.line == "1000").sum()), pooled13))
    rows.append(day2_row("B14", "day-2 mirror: yesterday high >= 1.10 minus [1.07,1.10), signed for the rise", nm, True))
    # B15-B18
    for rid, lab, msk in (("B15", "B1 on common", pm.common.astype(bool)), ("B16", "B1 on other names", ~pm.common.astype(bool)),
                          ("B17", "B1 for T 09:50..10:29", pm.x_m < 60), ("B18", "B1 for T 10:30..15:00", pm.x_m >= 60)):
        rows.append(pair_row(rid, lab, pm[msk], "30")[0])
    # B19
    v19 = b19_pairs(nm)
    g = v19.groupby("session")
    rows.append(stat_row("B19", "09:50 state: restricted at 09:50 vs low 7.0-9.5% under, 09:50 open to 10:19 close",
                         g.d_a.mean(), len(v19), v19.d_a.mean(), g.d_b.mean(), v19.d_b.mean(),
                         extra={"x_level": float(g.x_a.mean().mean()), "ctl_level": float(g.c_a.mean().mean()),
                                "x_dropped_no_control_or_price": v19.attrs["n_x_all"] - len(v19),
                                "n_ctl_rows": int(v19.n_ctl.sum())}))
    # B20
    if tiers:
        parts = [pair_row("B20", f"B1 on tier {t}", pm[pm.x_tier == t], "30")[0] for t in sorted(pm.x_tier.dropna().unique())]
        for k, r in enumerate(parts):
            r["row"] = "B20" + "ab"[k] if len(parts) > 1 else "B20"
        rows.extend(parts)
    else:
        rows.append({"row": "B20", "label": "B1 by bar tier: holdout pass only (DEV is one tier = B1)", "unit": "atr14",
                     "n": b1["n"], "sessions": b1["sessions"], "mean": b1["mean"], "day_t": b1["day_t"]})
    # B21
    rows.append(pair_row("B21", "B1 without possible-halt events on either side",
                         pm[~pm.x_possible_halt.astype(bool) & ~pm.c_possible_halt.astype(bool)], "30")[0])
    diag["main_possible_halt"] = {"x_events": int(pm[pm.x_possible_halt.astype(bool)].groupby(["session", "x_symbol"]).ngroups),
                                  "control_rows": int(pm.c_possible_halt.astype(bool).sum())}
    # B22
    pw = pair_table(pr, ev, "wide", "dn")
    rows.append(pair_row("B22", "B1 on U-wide names outside U-liq", pw, "30",
                         int(pr[pr.kind == "wide"].groupby(["session", "x_symbol"]).ngroups))[0])
    # B23
    q = pm[pm.x_a_30.notna() & pm.c_a_30.notna()]
    trip = ((q.c_t10 > q.ctl_m) & (q.c_t10 <= q.ctl_m + 30)).astype(float)
    rows.append(stat_row("B23", "share of B1 controls that trip within 30 minutes", trip.groupby(q.session).mean(),
                         len(q), trip.mean(), unit="share"))
    # B24, B25, B26
    pp = pair_table(pr, ev, "placebo", "dn")
    rows.append(pair_row("B24", "NC-P: -7% placebo pair value, 30 min", pp, "30",
                         int(pr[pr.kind == "placebo"].groupby(["session", "x_symbol"]).ngroups))[0])
    pu = pair_table(pr, ev, "mirror", "up")
    b25, b25_ses = pair_row("B25", "NC-M: +10% mirror pair value, 30 min (positive = the rise continues)", pu, "30",
                            int(pr[pr.kind == "mirror"].groupby(["session", "x_symbol"]).ngroups))
    rows.append(b25)
    jj = pd.concat([b1_ses, b25_ses], axis=1, keys=["a", "b"]).dropna()
    rows.append(stat_row("B26", "B1 - B25 per session (sessions with both)", jj.a - jj.b, b1["n"],
                         b1["pooled"] - b25["pooled"], extra={"x_level": float(jj.a.mean()), "ctl_level": float(jj.b.mean())}))
    # B27
    q = pm[pm.c_a_30.notna()]
    first = q[q.ctl_rank == 1].set_index(["session", "x_symbol"])[["c_a_30", "c_b_30"]]
    oth = q[q.ctl_rank > 1].groupby(["session", "x_symbol"])[["c_a_30", "c_b_30"]].mean()
    d = first.join(oth, how="inner", lsuffix="_1", rsuffix="_o")
    d["d_a"], d["d_b"] = d.c_a_30_1 - d.c_a_30_o, d.c_b_30_1 - d.c_b_30_o
    g = d.groupby(level="session")
    rows.append(stat_row("B27", "control against control: first control - mean of its other controls, 30 min",
                         g.d_a.mean(), len(d), d.d_a.mean(), g.d_b.mean(), d.d_b.mean()))
    diag["b1_session_values"] = {k: float(v) for k, v in b1_ses.items()}
    return rows, diag


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default="/home/user/kh16-scratch/panel/")
    ap.add_argument("--block", default="dev", choices=["dev"])          # the analyst never opens the holdout files
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "analyst_b"))
    a = ap.parse_args()
    ev = pd.read_parquet(a.panel + "events_dev.parquet")
    pr = pd.read_parquet(a.panel + "pairs_dev.parquet")
    cols = ["session", "symbol", "in_uliq", "ref_ok", "carry", "carry_up", "common", "atr14", "pc", "lo20", "rfrom",
            "o950x", "c1019", "c950", "c1554", "pd_low_ratio", "pd_high_ratio", "tier"]
    nm = pd.read_parquet(a.panel + "names_dev.parquet", columns=cols)
    assert ev.session.max() <= "2026-05-21" and nm.session.max() <= "2026-05-21" and pr.session.max() <= "2026-05-21"
    rows, diag = score_block(ev, pr, nm, tiers=False)
    os.makedirs(a.out, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(a.out, "dev_rows.csv"), index=False, float_format="%.5f")
    json.dump(diag, open(os.path.join(a.out, "dev_diag.json"), "w"), indent=1)
    b1 = df[df.row == "B1"].iloc[0]
    print(f"B1 DEV: sessions {b1.sessions}, sd of session values {b1.sd_sessions:.4f}, MDE {b1.mde:.4f} atr14")
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 60)
    show = ["row", "n", "sessions", "mean", "pooled", "wo_best_day", "wo_top2_days", "best_day_share", "day_t", "nw_t",
            "ci_lo", "ci_hi", "mean_bp", "x_level", "ctl_level"]
    print(df[show].round(4).to_string(index=False))
    print(json.dumps({k: v for k, v in diag.items() if k != "b1_session_values"}, indent=1))
    print("configurations scored:", len(df))


if __name__ == "__main__":
    main()
