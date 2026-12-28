"""KH-02 analyst C (tradability and cost) - DEVELOPMENT data only.

Educational only - not financial advice.

Reads ONLY events_dev.parquet, controls_dev.parquet, catalogue_dev.parquet (never a holdout / combined file).
Engine label of every costed number: "KH-02 bar-return event study with costs" (PREREG section 6, trade form T1,
columns built by code/build_events.py). No new simulator: this file only aggregates the builder's columns.
Bars: 2-year history bars (DEV 2026-05-13..09-30). Not Live trades.

Usage: python3 analyst_c.py --data /home/user/kh02-scratch --out <run folder>/analyst_c
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..")))
from mcf.analytics.robust import day_t  # noqa: E402

CONFIGS = []  # every cell computed: (section, label, in_prereg)


def stats(df: pd.DataFrame, col: str, section: str, label: str, prereg: bool = False) -> dict:
    """n / sessions / avg / avg w/o best day / w/o top 2 / best-day share / day-clustered t for one column."""
    CONFIGS.append((section, label, prereg))
    d = df[["session", col]].dropna()
    out = {"section": section, "cell": label, "col": col, "n": int(len(d)), "sessions": int(d.session.nunique())}
    if len(d) == 0:
        return out
    g = d.groupby("session")[col].agg(["sum", "count", "mean"]).sort_values("sum", ascending=False)
    tot, n = g["sum"].sum(), g["count"].sum()
    out["avg"] = tot / n
    out["wo_best"] = (tot - g["sum"].iloc[0]) / (n - g["count"].iloc[0]) if len(g) > 1 else None
    out["wo_top2"] = (tot - g["sum"].iloc[:2].sum()) / (n - g["count"].iloc[:2].sum()) if len(g) > 2 else None
    out["best_share"] = g["sum"].iloc[0] / tot if tot > 0 else None
    out["best_day"] = g.index[0]
    out["day_mean"] = g["mean"].mean()
    out["day_t"] = day_t(g["mean"].tolist())
    return out


def fmt(rows: list[dict], unit: str = "", digits: int = 3) -> str:
    h = "| cell | n | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |\n|---|---|---|---|---|---|---|---|\n"
    f = lambda v: "n/a" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:+.{digits}f}{unit}"
    s = ""
    for r in rows:
        if r["n"] == 0:
            s += f"| {r['cell']} | 0 | 0 | | | | | |\n"
            continue
        bs = "n/a (total <= 0)" if r.get("best_share") is None else f"{100 * r['best_share']:.0f}%"
        s += (f"| {r['cell']} | {r['n']} | {r['sessions']} | {f(r['avg'])} | {f(r.get('wo_best'))} | "
              f"{f(r.get('wo_top2'))} | {bs} | {r['day_t']:+.2f} |\n")
    return h + s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ev = pd.read_parquet(os.path.join(a.data, "events_dev.parquet"))
    ct = pd.read_parquet(os.path.join(a.data, "controls_dev.parquet"))
    assert set(ev.split) == {"dev"} and set(ct.split) == {"dev"} and ev.session.max() <= "2026-09-30"
    md: list[str] = []
    res: dict = {}

    def emit(title: str, rows: list[dict], unit: str = "", digits: int = 3) -> None:
        md.append(f"\n### {title}\n\n" + fmt(rows, unit, digits))
        res[title] = rows

    HARD = ["EARN", "MNA", "OFFER", "FDA", "LEGAL", "DEAL"]
    ev["month"] = ev.session.str[:7]
    ev["hh"] = (ev.m_s // 30) * 30
    ev["batch"] = ev.hh.map(lambda m: f"{9 + (m + 30) // 60:02d}:{(m + 30) % 60:02d}")
    ev["batch3"] = np.where(ev.hh == 270, "14:00", np.where(ev.hh == 90, "11:00", "other"))
    for h in ("5", "15", "30", "60", "close"):
        ev[f"raw_bp_{h}"] = ev[f"raw_{h}"] * 1e4
        ev[f"net_lr8_bp_{h}"] = ev[f"raw_bp_{h}"] - ev.cost_lr8_bp
        ev[f"net_strict_bp_{h}"] = ev[f"raw_bp_{h}"] - ev.cost_strict_bp
        ct[f"raw_bp_{h}"] = ct[f"raw_{h}"] * 1e4
        ct[f"net_strict_bp_{h}"] = ct[f"raw_bp_{h}"] - ct.cost_strict_bp
    e0 = ev[(ev.delay == 0) & (~ev.is_earn) & (ev.absX >= 0.10) & (ev.n_ctrl_P > 0)].copy()   # the P0 set
    e5 = ev[(ev.delay == 5) & (~ev.is_earn) & (ev.absX >= 0.10) & (ev.n_ctrl_P > 0)].copy()
    cP = ct[(ct.variant == "P")]
    numc = [c for c in ct.columns if ct[c].dtype.kind in "fib" and c not in ("delay", "ctrl_rank")]
    cm = cP.groupby(["session", "event_symbol", "delay"])[numc].mean().add_prefix("c_").reset_index() \
        .rename(columns={"event_symbol": "symbol"})
    e0 = e0.merge(cm[cm.delay == 0].drop(columns="delay"), on=["session", "symbol"], how="left")
    e5 = e5.merge(cm[cm.delay == 5].drop(columns="delay"), on=["session", "symbol"], how="left")
    assert e0.c_raw_60.notna().all()
    c0 = cP[cP.delay == 0].merge(e0[["session", "symbol"]].rename(columns={"symbol": "event_symbol"}),
                                 on=["session", "event_symbol"])
    res["counts"] = {"p0_events": len(e0), "p0_sessions": int(e0.session.nunique()), "p0_symbols": int(e0.symbol.nunique()),
                     "p0_delay5_events": len(e5), "control_rows_p0": len(c0)}

    # ---------- 0. MDE from control-vs-control placebo pairs (before any event mean) ----------
    pl = c0[c0.ctrl_rank == 1].merge(
        c0[c0.ctrl_rank > 1].groupby(["session", "event_symbol"])[["adj_atr_60", "t1_R_60", "raw_bp_60"]].mean()
        .add_suffix("_oth").reset_index(), on=["session", "event_symbol"])
    mde = {}
    for col in ("adj_atr_60", "t1_R_60", "raw_bp_60"):
        pl["d"] = pl[col] - pl[col + "_oth"]
        g = pl.groupby("session")["d"].mean()
        mde[col] = {"pairs": len(pl), "T": len(g), "placebo_mean": g.mean(), "placebo_day_t": day_t(g.tolist()),
                    "sd_session_mean": g.std(ddof=1), "mde": 2.49 * g.std(ddof=1) / np.sqrt(len(g))}
    CONFIGS.append(("0 MDE", "placebo control-vs-control (3 units)", False))
    mde["cost_strict_atr_mean"] = e0.cost_strict_atr.mean()
    mde["cost_strict_R_mean"] = e0.cost_strict_R.mean()
    mde["cost_strict_bp_mean"] = e0.cost_strict_bp.mean()
    # MDE of the trade form itself (own-carry T1 R): sd of the per-session mean of CONTROL T1 R (no event outcome)
    g = c0.groupby("session")["t1_R_60"].mean()
    mde["t1_ctrl_sd_session_mean"] = g.std(ddof=1)
    mde["t1_mde_R"] = 2.49 * g.std(ddof=1) / np.sqrt(len(g))
    res["mde"] = mde

    # ---------- 1. T1 trade form on P0 (PREREG) + per class / side / time (exploratory) ----------
    rows = [stats(e0, "t1_R_60", "1 T1", "EVENTS T1 net R (LR8-strict) h=60 [PREREG T1]", True),
            stats(e0, "t1_gross_R_60", "1 T1", "EVENTS T1 gross R h=60 (same config, before cost)", True),
            stats(e0, "c_t1_R_60", "1 T1", "matched CONTROLS T1 net R h=60 (reference)", True),
            stats(e0, "c_t1_gross_R_60", "1 T1", "matched CONTROLS T1 gross R h=60", True)]
    e0["t1_ex_60"] = e0.t1_R_60 - e0.c_t1_R_60
    rows.append(stats(e0, "t1_ex_60", "1 T1", "EVENT minus CONTROL T1 net R h=60", False))
    emit("1a. Trade form T1 on the P0 set (R; 1R = 0.25 x ATR14)", rows)
    res["t1_extra"] = {"stopped_share_60": float(e0.t1_stopped_60.mean()), "c_stopped_share_60": float(e0.c_t1_stopped_60.mean()),
                       "win_share_net": float((e0.t1_R_60 > 0).mean()), "cost_R_mean": float((e0.t1_gross_R_60 - e0.t1_R_60).mean()),
                       "cost_R_median": float((e0.t1_gross_R_60 - e0.t1_R_60).median())}
    rows = []
    for h in ("5", "15", "30", "60", "close"):
        rows.append(stats(e0, f"t1_gross_R_{h}", "1 T1 horizons", f"T1 gross R, time exit {h}"))
        CONFIGS.pop()
        rows.append(stats(e0, f"t1_R_{h}", "1 T1 horizons", f"T1 net R, time exit {h}", h == "60"))
        if h == "60":
            CONFIGS.pop()
    emit("1b. T1 by time exit (exploratory except 60)", rows)

    def cuts(df, col, section, also_gross=None):
        rows = []
        sets = [("class ALL", df), ("class HARD", df[df.hclass.isin(HARD)]), ("class ANALYST", df[df.hclass == "ANALYST"])]
        sets += [(f"class {k}", df[df.hclass == k]) for k in ["EARN", "MNA", "OFFER", "FDA", "LEGAL", "DEAL", "OTHER"]]
        sets += [("side long (up move)", df[df.side > 0]), ("side short (down move)", df[df.side < 0]),
                 ("side short, ETB names only", df[(df.side < 0) & df.etb])]
        sets += [(f"batch {b}", df[df.batch == b]) for b in sorted(df.batch.unique())]
        sets += [("size S1 0.10-0.20", df[df.absX < 0.20]), ("size S2 >= 0.20", df[df.absX >= 0.20])]
        sets += [(f"month {m}", df[df.month == m]) for m in sorted(df.month.unique())]
        for lab, d in sets:
            rows.append(stats(d, col, section, lab))
        return rows

    emit("1c. T1 net R h=60 by class / side / batch / size / month (exploratory cuts of the PREREG trade form)",
         cuts(e0, "t1_R_60", "1c"))
    r = cuts(e0, "t1_gross_R_60", "1c-gross")
    del CONFIGS[-len(r):]
    emit("1d. Same cuts, T1 GROSS R h=60 (before cost; not extra configurations)", r)
    r = cuts(e0, "t1_ex_60", "1e")
    emit("1e. Same cuts, EVENT minus matched-CONTROL T1 net R h=60", r)
    # class x side x batch3 grid
    rows = []
    for cs, dcs in (("ALL", e0), ("HARD", e0[e0.hclass.isin(HARD)]), ("ANALYST", e0[e0.hclass == "ANALYST"])):
        for sd, dsd in (("long", dcs[dcs.side > 0]), ("short", dcs[dcs.side < 0])):
            for b in ("11:00", "14:00", "other"):
                rows.append(stats(dsd[dsd.batch3 == b], "t1_R_60", "1f", f"{cs} / {sd} / batch {b}"))
    emit("1f. T1 net R h=60, class set x side x batch (18 exploratory cells)", rows)

    # ---------- 2. Raw carry in bp, costs, cost share ----------
    rows = []
    for h in ("5", "15", "30", "60", "close"):
        rows.append(stats(e0, f"raw_bp_{h}", "2 raw", f"EVENT raw carry bp, h={h} (before cost)"))
        CONFIGS.pop()
        rows.append(stats(e0, f"net_lr8_bp_{h}", "2 raw", f"... minus LR8, h={h}"))
        rows.append(stats(e0, f"net_strict_bp_{h}", "2 raw", f"... minus LR8-strict, h={h}"))
    emit("2a. Event's own raw carry (no stop), basis points", rows, " bp", 2)
    rows = []
    for h in ("5", "15", "30", "60", "close"):
        rows.append(stats(e0, f"c_raw_bp_{h}", "2 raw ctrl", f"CONTROL raw carry bp, h={h} (before cost)"))
        CONFIGS.pop()
        e0[f"ex_bp_{h}"] = e0[f"raw_bp_{h}"] - e0[f"c_raw_bp_{h}"]
        rows.append(stats(e0, f"ex_bp_{h}", "2 raw ctrl", f"EVENT minus CONTROL raw bp, h={h}"))
        e0[f"exadj_{h}"] = e0[f"adj_atr_{h}"] - e0[f"c_adj_atr_{h}"]
    emit("2b. Controls' raw carry and the raw excess, basis points", rows, " bp", 2)
    rows = [stats(e0, f"exadj_{h}", "2 adj", f"excess adj carry, ATR units, h={h}", h in ("15", "30", "60", "close"))
            for h in ("5", "15", "30", "60", "close")]
    emit("2c. Excess market-adjusted carry in ATR units, trade-weighted (PREREG statistic is `day_mean`, see json)", rows, "", 4)

    def med(d, c):
        return float(d[c].median())

    def mean(d, c):
        return float(d[c].mean())
    cost = {}
    for lab, d in [("ALL", e0), ("long", e0[e0.side > 0]), ("short", e0[e0.side < 0]), ("HARD", e0[e0.hclass.isin(HARD)]),
                   ("ANALYST", e0[e0.hclass == "ANALYST"]), ("batch 11:00", e0[e0.batch3 == "11:00"]),
                   ("batch 14:00", e0[e0.batch3 == "14:00"]), ("batch other", e0[e0.batch3 == "other"]),
                   ("S1", e0[e0.absX < 0.2]), ("S2", e0[e0.absX >= 0.2])]:
        cost[lab] = {"n": len(d), "lr8_bp_mean": mean(d, "cost_lr8_bp"), "lr8_bp_med": med(d, "cost_lr8_bp"),
                     "strict_bp_mean": mean(d, "cost_strict_bp"), "strict_bp_med": med(d, "cost_strict_bp"),
                     "lr8_R_mean": mean(d, "cost_lr8_R"), "strict_R_mean": mean(d, "cost_strict_R"),
                     "strict_R_med": med(d, "cost_strict_R"), "t1_cost_R_mean": float((d.t1_gross_R_60 - d.t1_R_60).mean()),
                     "spread_proxy_bp_med": med(d, "spread_proxy_bp"), "spread_proxy_bp_mean": mean(d, "spread_proxy_bp"),
                     "one_r_bp_med": float((d.one_r / d.p_dec * 1e4).median()),
                     "absX_bp_mean": float(d.X_raw_bp.abs().mean()), "absX_bp_med": float(d.X_raw_bp.abs().median()),
                     "gross_raw60_bp_mean": mean(d, "raw_bp_60"), "gross_t1_R_mean": mean(d, "t1_gross_R_60"),
                     "abs_raw60_bp_mean": float(d.raw_bp_60.abs().mean()), "abs_raw60_bp_med": float(d.raw_bp_60.abs().median()),
                     "strict_share_of_abs60": mean(d, "cost_strict_bp") / float(d.raw_bp_60.abs().mean()),
                     "strict_share_of_absX": mean(d, "cost_strict_bp") / float(d.X_raw_bp.abs().mean()),
                     "strict_share_of_gross60": (mean(d, "cost_strict_bp") / mean(d, "raw_bp_60")) if mean(d, "raw_bp_60") > 0 else None,
                     "t1cost_share_of_gross_t1": (float((d.t1_gross_R_60 - d.t1_R_60).mean()) / mean(d, "t1_gross_R_60"))
                     if mean(d, "t1_gross_R_60") > 0 else None}
    res["cost"] = cost
    CONFIGS.append(("2 cost", "cost share tables (descriptive, 10 cuts)", False))
    pb = {}
    e0["pxb"] = pd.cut(e0.p_dec, [0, 10, 20, 50, 100, 1e9], labels=["<10", "10-20", "20-50", "50-100", ">100"])
    for k, d in e0.groupby("pxb", observed=True):
        s = stats(d, "t1_R_60", "2 price", f"price {k}")
        s.update({"lr8_bp": mean(d, "cost_lr8_bp"), "strict_bp": mean(d, "cost_strict_bp"), "strict_R": mean(d, "cost_strict_R"),
                  "spread_proxy_bp_med": med(d, "spread_proxy_bp"), "gross_R": mean(d, "t1_gross_R_60")})
        pb[str(k)] = s
    res["price_buckets"] = pb
    emit("2d. T1 net R h=60 by price bucket (exploratory)", list(pb.values()))
    e0["dvb"] = e0.dv_terc.astype(str)
    emit("2e. T1 net R h=60 by dollar-volume tercile of the session (exploratory)",
         [stats(d, "t1_R_60", "2 dv", f"dv tercile {k}") for k, d in e0.groupby("dvb")])

    # ---------- 3. Spread / liquidity at the decision minute: events vs their matched controls ----------
    liq = {}
    for c in ("spread_proxy_bp", "cost_strict_bp", "cost_lr8_bp", "cost_strict_R", "turnover", "p_dec", "dv_med20", "atr_pct",
              "absX", "fresh_share", "n_bars_before"):
        e0["dl"] = e0[c] - e0["c_" + c]
        e0["rl"] = np.log(e0[c].where(e0[c] > 0) / e0["c_" + c].where(e0["c_" + c] > 0))   # NaN when either is <= 0
        g = e0.groupby("session")["dl"].mean()
        gr = e0.groupby("session")["rl"].mean().dropna()
        liq[c] = {"event_mean": mean(e0, c), "event_med": med(e0, c), "ctrl_mean": mean(e0, "c_" + c), "ctrl_med": med(e0, "c_" + c),
                  "diff_mean": float(e0.dl.mean()), "diff_day_t": day_t(g.tolist()),
                  "ratio_geo": float(np.exp(e0.rl.mean())), "logratio_day_t": day_t(gr.tolist()),
                  "share_event_higher": float((e0.dl > 0).mean())}
    res["liquidity"] = liq
    CONFIGS.append(("3 liquidity", "event vs control at the decision minute (11 fields, no outcome)", False))
    sp = {}
    for lab, d in [("ALL", e0), ("HARD", e0[e0.hclass.isin(HARD)]), ("ANALYST", e0[e0.hclass == "ANALYST"]),
                   ("OTHER", e0[e0.hclass == "OTHER"]), ("11:00", e0[e0.batch3 == "11:00"]), ("14:00", e0[e0.batch3 == "14:00"]),
                   ("other batches", e0[e0.batch3 == "other"]), ("S1", e0[e0.absX < 0.2]), ("S2", e0[e0.absX >= 0.2]),
                   ("fresh >= 50%", e0[e0.fresh_share >= 0.5]), ("fresh < 50%", e0[e0.fresh_share < 0.5])]:
        ok = (d.spread_proxy_bp > 0) & (d.c_spread_proxy_bp > 0)   # zero-range rows would blow up a log ratio
        rl = np.log(d.spread_proxy_bp[ok] / d.c_spread_proxy_bp[ok])
        rt = np.log(d.turnover.clip(lower=1e-9) / d.c_turnover.clip(lower=1e-9))
        sp[lab] = {"n": len(d), "ev_spread_med": med(d, "spread_proxy_bp"), "ct_spread_med": med(d, "c_spread_proxy_bp"),
                   "spread_ratio_geo": float(np.exp(rl.mean())), "spread_ratio_day_t": day_t(rl.groupby(d.session[ok]).mean().tolist()),
                   "spread_ratio_median": float((d.spread_proxy_bp[ok] / d.c_spread_proxy_bp[ok]).median()),
                   "zero_range_share": float((d.spread_proxy_bp <= 0).mean()),
                   "ev_turn_med": med(d, "turnover"), "ct_turn_med": med(d, "c_turnover"), "turn_ratio_geo": float(np.exp(rt.mean())),
                   "ev_strict_bp": mean(d, "cost_strict_bp"), "ct_strict_bp": mean(d, "c_cost_strict_bp"),
                   "spread_over_strict": med(d, "spread_proxy_bp") / med(d, "cost_strict_bp")}
    res["spread_by_cut"] = sp
    # cost model vs the range proxy: T1 re-costed with the spread proxy as the round trip (half per side) - exploratory
    e0["t1_R_60_proxycost"] = e0.t1_gross_R_60 - np.maximum(e0.spread_proxy_bp, e0.cost_strict_bp) / 1e4 * e0.p_dec / e0.one_r
    e0["t1_R_60_lr8"] = e0.t1_gross_R_60 - e0.cost_lr8_R
    emit("3. T1 h=60 under three cost levels (same trades; exploratory re-costing, no new fills)",
         [stats(e0, "t1_R_60_lr8", "3 cost levels", "gross minus LR8 (no stop surcharge)"),
          stats(e0, "t1_R_60", "3 cost levels", "PREREG: LR8-strict + stop surcharge"),
          stats(e0, "t1_R_60_proxycost", "3 cost levels", "gross minus max(LR8-strict, 1-min range proxy)")])
    del CONFIGS[-2]

    # ---------- 4. Speed of accrual and entry delay ----------
    acc = {}
    for h in ("5", "15", "30", "60", "close"):
        acc[h] = {"event_raw_bp": mean(e0, f"raw_bp_{h}"), "ctrl_raw_bp": mean(e0, f"c_raw_bp_{h}"),
                  "event_adj_atr": mean(e0, f"adj_atr_{h}"), "ctrl_adj_atr": mean(e0, f"c_adj_atr_{h}"),
                  "excess_adj_atr_daymean": float(e0.groupby("session")[f"exadj_{h}"].mean().mean()),
                  "excess_adj_atr_day_t": day_t(e0.groupby("session")[f"exadj_{h}"].mean().tolist())}
    res["accrual"] = acc
    # pre-entry: what the reaction already was (known at decision; no outcome)
    res["reaction"] = {"absX_atr_mean": mean(e0, "absX"), "absX_atr_med": med(e0, "absX"),
                       "pre_stamp_share_med": float((e0.D / e0.X).median()), "pre_stamp_share_mean_clip": float((e0.D / e0.X).clip(-1, 2).mean()),
                       "fresh_share_med": med(e0, "fresh_share"),
                       "share_busy5_gt5min_before_stamp": float((e0.busy5_start + 5 < e0.m_s - 5).mean()),
                       "share_busy5_gt30min_before_stamp": float((e0.busy5_start + 5 < e0.m_s - 30).mean()),
                       "mins_stamp_to_entry_med": float((e0.m_ent - e0.m_s).median())}
    # same events, entered later: segments of the delay-0 path
    rows = []
    for a_, b_ in (("5", "60"), ("15", "60"), ("30", "60"), ("5", "30"), ("5", "close")):
        e0[f"seg_{a_}_{b_}"] = (e0[f"raw_{b_}"] - e0[f"raw_{a_}"]) * 1e4
        rows.append(stats(e0, f"seg_{a_}_{b_}", "4 delay", f"same events, enter at +{a_} min price, exit at +{b_}: raw bp before cost"))
        e0[f"segn_{a_}_{b_}"] = e0[f"seg_{a_}_{b_}"] - e0.cost_strict_bp
        rows.append(stats(e0, f"segn_{a_}_{b_}", "4 delay", f"... minus LR8-strict"))
        CONFIGS.pop()
    emit("4a. Later entry on the SAME delay-0 events (raw carry segments, no stop), basis points", rows, " bp", 2)
    rows = [stats(e5, "t1_gross_R_60", "4 delay", "D16 build (decision + 5 min, X re-measured, re-matched): T1 gross R h=60"),
            stats(e5, "t1_R_60", "4 delay", "D16 build: T1 net R h=60", True)]
    del CONFIGS[-2]
    e5["t1_ex_60"] = e5.t1_R_60 - e5.c_t1_R_60
    e5["exadj_60"] = e5.adj_atr_60 - e5.c_adj_atr_60
    rows.append(stats(e5, "c_t1_R_60", "4 delay", "D16 build: matched controls T1 net R h=60"))
    CONFIGS.pop()
    rows.append(stats(e5, "t1_ex_60", "4 delay", "D16 build: event minus control T1 net R"))
    CONFIGS.pop()
    emit("4b. PREREG D16 (5-minute delayed decision), trade form T1", rows)
    rows = [stats(e5, "exadj_60", "4 delay", "D16 excess adj carry ATR h=60", True)]
    rows += [stats(e5, c, "4 delay", l) for c, l in (("raw_bp_60", "D16 event raw bp h=60 before cost"), ("net_strict_bp_60", "D16 event raw bp minus LR8-strict"))]
    CONFIGS.pop()
    CONFIGS.pop()
    emit("4c. D16 excess and raw carry", rows, "", 4)
    # events whose entry bar was late (m_ent > m_d): 1-4 minutes later by construction
    e0["late"] = e0.m_ent - e0.m_d
    res["late_entry_counts"] = e0.late.value_counts().sort_index().to_dict()
    emit("4d. T1 net R h=60 by minutes from decision minute to the first tradable bar (exploratory; thin names, not a delay test)",
         [stats(e0[e0.late == 0], "t1_R_60", "4 late", "entry bar = decision minute"),
          stats(e0[e0.late > 0], "t1_R_60", "4 late", "entry bar 1-4 minutes later")])
    # fresh split (D17) in trade form
    emit("4e. T1 net R h=60 by share of |X| made in the last 10 minutes (PREREG D17 split, trade form)",
         [stats(e0[e0.fresh_share >= 0.5], "t1_R_60", "4 fresh", "fresh >= 50%"),
          stats(e0[e0.fresh_share < 0.5], "t1_R_60", "4 fresh", "fresh < 50%"),
          stats(e0[e0.fresh_share >= 0.5], "t1_ex_60", "4 fresh", "fresh >= 50%: event minus control"),
          stats(e0[e0.fresh_share < 0.5], "t1_ex_60", "4 fresh", "fresh < 50%: event minus control")])

    # ---------- 5. Concentration ----------
    con = {}
    tot = e0.t1_R_60.sum()
    gs = e0.groupby("symbol").t1_R_60.agg(["sum", "count"]).sort_values("sum", ascending=False)
    gd = e0.groupby("session").t1_R_60.agg(["sum", "count"]).sort_values("sum", ascending=False)
    gm = e0.groupby("month").agg(n=("t1_R_60", "count"), sessions=("session", "nunique"), total_R=("t1_R_60", "sum"),
                                 avg_R=("t1_R_60", "mean"), gross_R=("t1_gross_R_60", "mean"), ex_R=("t1_ex_60", "mean"))
    con["total_R"] = float(tot)
    con["gross_total_R"] = float(e0.t1_gross_R_60.sum())
    con["best_days"] = gd.head(5).reset_index().to_dict("records")
    con["worst_days"] = gd.tail(5).reset_index().to_dict("records")
    con["green_day_share"] = float((gd["sum"] > 0).mean())
    con["best_symbols"] = gs.head(5).reset_index().to_dict("records")
    con["worst_symbols"] = gs.tail(5).reset_index().to_dict("records")
    con["n_symbols"] = int(len(gs))
    con["top5_symbols_sum"] = float(gs["sum"].head(5).sum())
    con["wo_top5_symbols_avg"] = float(gs["sum"].iloc[5:].sum() / gs["count"].iloc[5:].sum())
    con["gross_wo_top5_symbols_avg"] = float(e0[~e0.symbol.isin(gs.index[:5])].t1_gross_R_60.mean())
    con["months"] = gm.reset_index().to_dict("records")
    con["max_events_per_symbol"] = int(gs["count"].max())
    con["events_per_session_med"] = float(gd["count"].median())
    con["events_per_session_max"] = int(gd["count"].max())
    con["positive_gross_sum"] = float(e0.t1_gross_R_60.clip(lower=0).sum())
    res["concentration"] = con
    CONFIGS.append(("5 concentration", "best day / symbol / month tables of T1 (descriptive)", False))
    # earnings season: sessions inside 2026-07-14..2026-08-14 (Q2 reporting peak) vs the rest; fixed before looking
    e0["season"] = np.where((e0.session >= "2026-07-14") & (e0.session <= "2026-08-14"), "earnings season 07-14..08-14", "outside")
    rows = [stats(d, "t1_R_60", "5 season", k) for k, d in e0.groupby("season")]
    rows += [stats(d, "t1_ex_60", "5 season", k + ": event minus control") for k, d in e0.groupby("season")]
    ee = ev[(ev.delay == 0) & (ev.is_earn) & (ev.absX >= 0.10)]
    rows.append(stats(ee, "t1_R_60", "5 season", "D15 earnings symbol-sessions (not in P0), T1 net R", True))
    rows.append(stats(ee, "t1_gross_R_60", "5 season", "D15 earnings symbol-sessions, T1 gross R"))
    CONFIGS.pop()
    emit("5. Earnings-season clustering, T1 h=60", rows)
    res["season_counts"] = {"events_per_session_in": float(e0[e0.season != "outside"].groupby("session").size().mean()),
                            "events_per_session_out": float(e0[e0.season == "outside"].groupby("session").size().mean())}

    # ---------- 6. Short side / ETB ----------
    sh = e0[e0.side < 0]
    res["etb"] = {"short_events": len(sh), "short_etb": int(sh.etb.sum()), "short_not_etb": int((~sh.etb).sum()),
                  "all_events_not_etb": int((~e0.etb).sum())}
    emit("6. Short side (down-move events), T1 h=60",
         [stats(sh, "t1_gross_R_60", "6 short", "short, all names, gross R"),
          stats(sh, "t1_R_60", "6 short", "short, all names, net R"),
          stats(sh[sh.etb], "t1_R_60", "6 short", "short, ETB names only, net R (PREREG D12 in trade form)"),
          stats(sh, "t1_ex_60", "6 short", "short: event minus control net R"),
          stats(e0[e0.side > 0], "t1_gross_R_60", "6 short", "long, gross R"),
          stats(e0[e0.side > 0], "t1_ex_60", "6 short", "long: event minus control net R")])
    del CONFIGS[-6]
    del CONFIGS[-5]
    del CONFIGS[-2]

    # ---------- 7. Capture: T1 on headline-flagged catalogue names ----------
    cat = pd.read_parquet(os.path.join(a.data, "catalogue_dev.parquet"))
    assert set(cat.split) == {"dev"} if "split" in cat.columns else cat.session.max() <= "2026-09-30"
    top = cat[cat.top25]
    allnon = ev[(ev.delay == 0) & (~ev.is_earn)].copy()
    k = allnon.merge(top[["session", "symbol", "side", "move_atr", "m_ext", "ext_px"]].rename(columns={"side": "cside"}),
                     on=["session", "symbol"], how="inner")
    k["cs"] = k.cside.map({"long": 1, "short": -1, "L": 1, "S": -1, 1: 1, -1: -1}).astype(float)
    assert k.cs.notna().all()
    k["cside"] = k.cs
    k["togo"] = k.cside * (k.ext_px - k.p_dec) / k.atr14
    k["flag"] = (k.m_d < k.m_ext) & (k.togo >= 0.5 * k.move_atr)
    fl = k[k.flag]
    cap = {"sessions": int(top.session.nunique()), "catalogue_moves": len(top), "flagged_moves_any_size": int(len(fl)),
           "flagged_per_session_of_50": len(fl) / top.session.nunique(),
           "flagged_dir_matched_x010": int(((fl.absX >= 0.10) & (fl.side == fl.cside)).sum()),
           "flagged_x010_wrong_side": int(((fl.absX >= 0.10) & (fl.side != fl.cside)).sum()),
           "flagged_headline_only": int((fl.absX < 0.10).sum())}
    res["capture"] = cap
    CONFIGS.append(("7 capture", "C1 recall count (PREREG capture 1)", True))
    f1 = fl[(fl.absX >= 0.10)].drop_duplicates(["session", "symbol"])
    rows = [stats(f1[f1.side == f1.cside], "t1_R_60", "7 capture", "HINDSIGHT: |X|>=0.10 events on a flagged catalogue move, same side: T1 net R"),
            stats(f1[f1.side != f1.cside], "t1_R_60", "7 capture", "HINDSIGHT: ... flagged move was the OTHER side: T1 net R"),
            stats(f1, "t1_R_60", "7 capture", "HINDSIGHT: all |X|>=0.10 events on a flagged catalogue name: T1 net R")]
    # C2 precision (label known only afterwards): forward 90-minute move either side >= thr25
    thr = cat.groupby(["session", "side"]).thr25.first().unstack()
    thr.columns = [f"thr_{int(c)}" if not isinstance(c, str) else f"thr_{c}" for c in thr.columns]
    res["thr_cols"] = list(thr.columns)
    emit("7. Capture: trade form on headline-flagged catalogue names (hindsight selection - descriptive only)", rows)

    # ---------- 8. Exploratory salvage scan (not counted toward a pass) ----------
    rows = []
    for lab, d in [("ANALYST short", e0[(e0.hclass == "ANALYST") & (e0.side < 0)]), ("ANALYST long", e0[(e0.hclass == "ANALYST") & (e0.side > 0)]),
                   ("HARD short", e0[e0.hclass.isin(HARD) & (e0.side < 0)]), ("HARD long", e0[e0.hclass.isin(HARD) & (e0.side > 0)]),
                   ("OTHER short", e0[(e0.hclass == "OTHER") & (e0.side < 0)]), ("OTHER long", e0[(e0.hclass == "OTHER") & (e0.side > 0)]),
                   ("S2 long", e0[(e0.absX >= 0.2) & (e0.side > 0)]), ("S2 short", e0[(e0.absX >= 0.2) & (e0.side < 0)]),
                   ("S2 HARD", e0[(e0.absX >= 0.2) & e0.hclass.isin(HARD)]), ("S2 fresh>=50%", e0[(e0.absX >= 0.2) & (e0.fresh_share >= 0.5)]),
                   ("price >= 20 & dv top tercile", e0[(e0.p_dec >= 20) & (e0.dv_terc == e0.dv_terc.max())]),
                   ("cost_strict_R <= 0.05", e0[e0.cost_strict_R <= 0.05]), ("cost_strict_R > 0.10", e0[e0.cost_strict_R > 0.10])]:
        rows.append(stats(d, "t1_R_60", "8 salvage", lab))
    emit("8a. Exploratory salvage scan, T1 net R h=60 (post-hoc, NOT counted toward a pass)", rows)
    rows = []
    e0["fade_R_60"] = -e0.t1_gross_R_60 - e0.cost_strict_R  # NOT a trade form: sign-flipped gross minus cost, no stop logic of its own
    rows.append(stats(e0, "fade_R_60", "8 fade", "fade lead (sign-flipped T1 gross minus LR8-strict; indicative only, stop not re-simulated)"))
    e0["fade_bp_60"] = -e0.raw_bp_60 - e0.cost_strict_bp
    rows.append(stats(e0, "fade_bp_60", "8 fade", "fade lead: minus raw carry h=60 minus LR8-strict, in bp/100 (no stop)"))
    emit("8b. Fade lead (post-hoc; needs its own pre-registration; cannot pass here)", rows)

    # ---------- wrap up ----------
    res["configs"] = {"total_cells": len(CONFIGS), "inside_prereg": sum(1 for c in CONFIGS if c[2]),
                      "exploratory": sum(1 for c in CONFIGS if not c[2]),
                      "by_section": pd.Series([c[0] for c in CONFIGS]).value_counts().sort_index().to_dict()}
    with open(os.path.join(a.out, "analyst_c_results.json"), "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    with open(os.path.join(a.out, "analyst_c_tables.md"), "w") as f:
        f.write("Educational only — not financial advice\n\n# KH-02 analyst C — raw tables (DEV, 2-year history bars; "
                "engine: KH-02 bar-return event study with costs)\n" + "".join(md))
    print(json.dumps({k: res[k] for k in ("counts", "mde", "configs")}, indent=1, default=float))


if __name__ == "__main__":
    main()
