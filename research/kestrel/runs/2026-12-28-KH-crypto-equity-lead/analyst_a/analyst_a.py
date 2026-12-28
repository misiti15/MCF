"""KH-03 Analyst A: the registered cells on DEV only. Educational only - not financial advice.

Opens ONLY *_dev.parquet tables. Bar study on 2-year history bars (DEV 2025-03-31..2026-05-21), not Live trades.
Order of work: (1) MDE from the placebo rows alone -> mde_first.json, (2) event means -> results.json.
Usage: python analyst_a.py --scratch /home/user/kh03-scratch --out <run>/analyst_a
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

H = (5, 15, 30)
GROUPS = {
    "EX": ["COIN", "HOOD", "CRCL", "GLXY", "FIGR", "BLSH"],
    "MIN": ["MARA", "RIOT", "CLSK", "HUT", "CIFR", "IREN", "WULF", "CORZ", "BTDR"],
    "TRE": ["MSTR", "BMNR", "SBET"],
    "LEV": ["BITX", "MSTU", "MSTX", "CONL"],
    "CTL": ["FBTC", "GBTC", "BITO"],
}
SETS = dict(GROUPS)
SETS["STK"] = GROUPS["EX"] + GROUPS["MIN"] + GROUPS["TRE"]
SETS["ETH"] = ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]
MINF = {"STK": 3, "MIN": 3, "LEV": 2, "ETH": 2, "EX": 3, "TRE": 2, "CTL": 2}
CELLS = []  # (cell no, def, set, h)
for base, d, s in [(1, "IBIT_1m_K3", "STK"), (4, "IBIT_1m_K3", "MIN"), (7, "IBIT_1m_K4", "STK"),
                   (10, "IBIT_1m_K4", "MIN"), (13, "IBIT_5m_K3", "STK"), (16, "IBIT_5m_K3", "MIN"),
                   (19, "IBIT_1m_K3", "LEV"), (22, "ETHA_1m_K3", "ETH")]:
    for i, h in enumerate(H):
        CELLS.append((base + i, d, s, h))
N_GATED = 24
BAR = max(1.5, math.sqrt(2 * math.log(N_GATED)))
DEV_LO, DEV_HI = "2025-03-31", "2026-05-21"


def day_t(x):
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def stats(ev: pd.DataFrame, col: str = "v") -> dict:
    """ev: one row per event with `session` and value col. PREREG 6: per-session mean first, then over sessions.
    w/o best day / top 2 / share follow mcf/analytics/robust.py (sessions ranked by summed value)."""
    ev = ev[["session", col]].dropna()
    if not len(ev):
        return {"n": 0}
    g = ev.groupby("session")[col]
    dm, tot, cnt = g.mean(), g.sum(), g.count()
    order = tot.sort_values(ascending=False).index
    total = float(tot.sum())

    def wo(k):
        if len(order) <= k:
            return None
        keep = order[k:]
        return float(tot[keep].sum() / cnt[keep].sum())

    def wo_dm(k):
        if len(order) <= k:
            return None
        return float(dm[order[k:]].mean())

    return {
        "n": int(len(ev)), "sessions": int(len(dm)),
        "avg_day": float(dm.mean()), "avg_event": float(ev[col].mean()), "median_event": float(ev[col].median()),
        "median_day": float(dm.median()),
        "wo_best": wo(1), "wo_top2": wo(2), "wo_best_daymean": wo_dm(1), "wo_top2_daymean": wo_dm(2),
        "best_day": str(order[0]), "best_day_total": float(tot[order[0]]), "total": total,
        "best_share": (float(tot[order[0]] / total) if total > 0 else None),
        "day_t": day_t(dm.values), "sd_day": float(dm.std(ddof=1)) if len(dm) > 1 else None,
        "pct_days_pos": float((dm > 0).mean()), "pct_events_pos": float((ev[col] > 0).mean()),
    }


def event_values(rows: pd.DataFrame, names, h: int, minf: int, cols=("H_bp",), key="event_id") -> pd.DataFrame:
    r = rows[rows.symbol.isin(names) & rows[f"valid_{h}"].astype(bool)]
    agg = {f"{c}_{h}": "mean" for c in cols}
    g = r.groupby(key).agg(session=("session", "first"), k=("symbol", "size"),
                           **{c: (f"{c}_{h}", "mean") for c in cols})
    return g[g.k >= minf].reset_index()


def cell_row(rows, names, h, minf, extra_cols=("raw_bp", "trig_bp", "spy_bp")):
    ev = event_values(rows, names, h, minf, cols=("H_bp",) + tuple(extra_cols))
    s = stats(ev, "H_bp")
    for c in extra_cols:
        if len(ev):
            s[c + "_avg_day"] = float(ev.groupby("session")[c].mean().mean())
            s[c + "_day_t"] = day_t(ev.groupby("session")[c].mean().values)
    s["follower_rows"] = int(ev.k.sum()) if len(ev) else 0
    return s, ev


def passes(s):
    return bool(s.get("n", 0) >= 150 and s["sessions"] >= 60 and s["day_t"] >= BAR
                and (s["wo_top2"] or -1) > 0 and s["best_share"] is not None and s["best_share"] < 0.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    S = a.scratch
    os.makedirs(a.out, exist_ok=True)

    # ---------------- step 1: MDE from placebo rows ALONE (no event outcome loaded yet) -----------------
    shocks = pd.read_parquet(f"{S}/shocks_dev.parquet")
    assert set(shocks.split) == {"dev"} and shocks.session.min() >= DEV_LO and shocks.session.max() <= DEV_HI
    pcols = ["split", "parent_event_id", "def_id", "session", "symbol", "group", "t", "delay", "cost_strict_bp",
             "cost_lr8_bp", "cost_tier"] + [f"{c}_{h}" for c in ("valid", "H_bp") for h in H]
    pl = pd.read_parquet(f"{S}/placebo_dev.parquet", columns=pcols)
    assert set(pl.split) == {"dev"} and pl.session.min() >= "2025-03-31" and pl.session.max() <= DEV_HI
    pl = pl[pl.delay == 2].drop_duplicates(["def_id", "session", "t", "symbol"]).copy()
    pl["pm"] = pl.def_id + "|" + pl.session + "|" + pl.t.astype(str)
    mde = {"note": "sd of the per-session mean of placebo-minute cell values (placebo rows only, de-duplicated "
                   "placebo minutes, clustered on the placebo's own session); MDE = 2.49*sd/sqrt(T), T = DEV "
                   "sessions with an event in the cell (from shocks_dev counts, no outcome).", "cells": {}}
    for no, d, sname, h in CELLS:
        ev = shocks[(shocks.def_id == d) & (shocks[f"n_valid_{sname}_{h}"] >= MINF[sname])]
        T = int(ev.session.nunique())
        pe = event_values(pl[pl.def_id == d], SETS[sname], h, MINF[sname], key="pm")
        dm = pe.groupby("session").H_bp.mean()
        sd = float(dm.std(ddof=1))
        mde["cells"][str(no)] = {"def": d, "set": sname, "h": h, "T": T, "events": int(len(ev)),
                                 "placebo_minutes": int(len(pe)), "placebo_sessions": int(len(dm)),
                                 "sd_day": sd, "mde_bp": 2.49 * sd / math.sqrt(T)}
    # P0 cost tiers (entry-time facts, no outcome): placebo rows only
    p0 = pl[(pl.def_id == "IBIT_1m_K3") & pl.symbol.isin(SETS["STK"])]
    mde["p0_cost_strict_bp_placebo_rows"] = {t: {"mean": float(g.cost_strict_bp.mean()),
                                                  "median": float(g.cost_strict_bp.median()), "rows": int(len(g))}
                                             for t, g in p0.groupby("cost_tier")}
    mde["p0_cost_strict_bp_placebo_rows"]["all"] = {"mean": float(p0.cost_strict_bp.mean()),
                                                    "median": float(p0.cost_strict_bp.median())}
    lo = mde["p0_cost_strict_bp_placebo_rows"]["low"]["mean"]
    mde["p0_underpowered"] = bool(mde["cells"]["2"]["mde_bp"] > 2 * lo)
    with open(f"{a.out}/mde_first.json", "w") as f:
        json.dump(mde, f, indent=1)
    print("MDE written (placebo only). P0:", mde["cells"]["2"], "low-tier cost", lo)

    # placebo means (after the MDE file is on disk)
    plac = {}
    for no, d, sname, h in CELLS:
        pe = event_values(pl[pl.def_id == d], SETS[sname], h, MINF[sname], key="pm")
        st = stats(pe, "H_bp")
        plac[str(no)] = {k: st[k] for k in ("n", "sessions", "avg_day", "avg_event", "day_t")}

    # ---------------- step 2: event rows ----------------
    rows = pd.read_parquet(f"{S}/rows_dev.parquet")
    assert set(rows.split) == {"dev"} and rows.session.min() >= DEV_LO and rows.session.max() <= DEV_HI
    r2 = rows[rows.delay == 2]
    out = {"bar_dev": BAR, "n_gated": N_GATED, "cells": {}, "placebo_cells": plac}
    evs = {}
    for no, d, sname, h in CELLS:
        s, ev = cell_row(r2[r2.def_id == d], SETS[sname], h, MINF[sname])
        s.update({"def": d, "set": sname, "h": h, "pass_dev": passes(s),
                  "realised_mde_bp": 2.49 * s["sd_day"] / math.sqrt(s["sessions"])})
        out["cells"][str(no)] = s
        evs[no] = ev
    # cross-check event counts against the builder's shocks table
    for no, d, sname, h in CELLS:
        nb = int(((shocks.def_id == d) & (shocks[f"n_valid_{sname}_{h}"] >= MINF[sname])).sum())
        assert nb == out["cells"][str(no)]["n"], (no, nb, out["cells"][str(no)]["n"])

    p0r = r2[r2.def_id == "IBIT_1m_K3"]
    desc = {}
    # D1 / D2 up / down, all three horizons, STK
    for nm, sd in (("D1_up", 1), ("D2_down", -1)):
        desc[nm] = {str(h): cell_row(p0r[p0r.side == sd], SETS["STK"], h, 3)[0] for h in H}
    # D3 EX, D4 TRE (+ MIN for the group comparison is cell 5)
    desc["D3_EX"] = {str(h): cell_row(p0r, SETS["EX"], h, MINF["EX"])[0] for h in H}
    desc["D4_TRE"] = {str(h): cell_row(p0r, SETS["TRE"], h, MINF["TRE"])[0] for h in H}
    # D5 per name (one configuration): each name's rows, session-clustered
    d5 = {}
    for sym in SETS["STK"] + SETS["LEV"] + SETS["CTL"]:
        r = p0r[(p0r.symbol == sym) & p0r.valid_15.astype(bool)]
        if not len(r):
            continue
        e = r[["session", "H_bp_15", "raw_bp_15", "H_bp_5", "H_bp_30"]].rename(columns={"H_bp_15": "v"})
        s = stats(e, "v")
        s["raw_avg_day"] = float(r.groupby("session").raw_bp_15.mean().mean())
        s["H5_avg_day"] = float(r[r.valid_5.astype(bool)].groupby("session").H_bp_5.mean().mean())
        s["H30_avg_day"] = float(r[r.valid_30.astype(bool)].groupby("session").H_bp_30.mean().mean())
        s["cost_strict_bp"] = float(r.cost_strict_bp.mean())
        s["bT_mean"] = float(r.bT.mean()); s["bS_mean"] = float(r.bS.mean())
        s["group"] = r.group.iloc[0]
        d5[sym] = s
    desc["D5_per_name"] = d5
    # top-5 names' share of the P0 sum (one-name carry)
    ev_p0 = evs[2]
    rr = p0r[p0r.symbol.isin(SETS["STK"]) & p0r.valid_15.astype(bool) & p0r.event_id.isin(ev_p0.event_id)].copy()
    kk = rr.groupby("event_id").symbol.transform("size")
    rr["contrib"] = rr.H_bp_15 / kk
    by = rr.groupby("symbol").contrib.sum().sort_values(ascending=False)
    desc["D5_name_contrib_sum_bp"] = {k: float(v) for k, v in by.items()}
    # D14 without April 2025
    desc["D14_ex_apr2025"] = {str(h): cell_row(p0r[~p0r.session.str.startswith("2025-04")], SETS["STK"], h, 3)[0]
                              for h in H}
    # D16 raw carry, trigger continuation, unhedged, with LR8-strict cost beside it
    d16 = {}
    for h in H:
        r = p0r[p0r.symbol.isin(SETS["STK"]) & p0r[f"valid_{h}"].astype(bool)].copy()
        r["net_strict"] = r[f"raw_bp_{h}"] - r.cost_strict_bp
        r["net_lr8"] = r[f"raw_bp_{h}"] - r.cost_lr8_bp
        g = r.groupby("event_id").agg(session=("session", "first"), k=("symbol", "size"),
                                      raw=(f"raw_bp_{h}", "mean"), trig=(f"trig_bp_{h}", "mean"),
                                      spy=(f"spy_bp_{h}", "mean"), net_strict=("net_strict", "mean"),
                                      net_lr8=("net_lr8", "mean"), cost_strict=("cost_strict_bp", "mean"),
                                      cost_lr8=("cost_lr8_bp", "mean"), side=("side", "first"))
        g = g[g.k >= 3].reset_index()
        d16[str(h)] = {c: stats(g, c) for c in ("raw", "trig", "spy", "net_strict", "net_lr8")}
        d16[str(h)]["cost_strict_bp_avg"] = float(g.cost_strict.mean())
        d16[str(h)]["cost_lr8_bp_avg"] = float(g.cost_lr8.mean())
        for nm, sd in (("up", 1), ("down", -1)):
            d16[str(h)][nm] = {c: stats(g[g.side == sd], c) for c in ("raw", "trig", "net_strict")}
    desc["D16_raw"] = d16
    # D17 cost tiers
    d17 = {}
    for tier in ("low", "high"):
        d17[tier] = {}
        for h in H:
            r = p0r[(p0r.cost_tier == tier)]
            s, _ = cell_row(r, SETS["STK"], h, 3)
            rv = r[r.symbol.isin(SETS["STK"]) & r[f"valid_{h}"].astype(bool)]
            s["cost_strict_bp"] = float(rv.cost_strict_bp.mean())
            s["cost_lr8_bp"] = float(rv.cost_lr8_bp.mean())
            d17[tier][str(h)] = s
    desc["D17_tiers"] = d17
    out["desc"] = desc

    # ---------------- repricing speed (PREREG 6.2), P0 definition, by group ----------------
    speed = {}
    stages = [("t", "fmv_t_bp", "imp_t_bp", None), ("entry", "fmv_e_bp", "imp_e_bp", None)] + \
             [(f"+{h}", f"fmv_bp_{h}", f"imp_bp_{h}", h) for h in H]

    def speed_tab(rws, label):
        res = {}
        for g, names in [("EX", SETS["EX"]), ("MIN", SETS["MIN"]), ("TRE", SETS["TRE"]), ("STK", SETS["STK"]),
                         ("LEV", SETS["LEV"]), ("CTL", SETS["CTL"])]:
            r = rws[rws.symbol.isin(names) & rws.valid_30.astype(bool) & rws.valid_15.astype(bool)
                    & rws.valid_5.astype(bool)]
            o = {"rows": int(len(r)), "events": int(r.event_id.nunique())}
            for nm, fc, ic, _ in stages:
                num = (r.side * r[fc]); den = (r.side * r[ic])
                o[nm] = {"pooled_share": float(num.sum() / den.sum()),
                         "mean_fmv_bp": float(num.mean()), "mean_imp_bp": float(den.mean())}
                e = pd.DataFrame({"event_id": r.event_id, "num": num, "den": den}).groupby("event_id").sum()
                e = e[e.den > 0]
                o[nm]["median_event_share"] = float((e.num / e.den).median())
                # session-clustered spread of the pooled share: leave-one-session-out is heavy; give day-level share
                dd = pd.DataFrame({"session": r.session, "num": num, "den": den}).groupby("session").sum()
                dd = dd[dd.den > 0]
                o[nm]["median_day_share"] = float((dd.num / dd.den).median())
            res[g] = o
        speed[label] = res

    speed_tab(p0r, "IBIT_1m_K3")
    out["speed"] = speed
    # per-name speed at t and entry (part of the D15 / D5 tables)
    pn = {}
    for sym in SETS["STK"] + SETS["LEV"] + SETS["CTL"]:
        r = p0r[(p0r.symbol == sym) & p0r.valid_15.astype(bool)]
        if len(r):
            pn[sym] = {"rows": int(len(r)),
                       "share_t": float((r.side * r.fmv_t_bp).sum() / (r.side * r.imp_t_bp).sum()),
                       "share_entry": float((r.side * r.fmv_e_bp).sum() / (r.side * r.imp_e_bp).sum()),
                       "share_15": float((r.side * r.fmv_bp_15).sum() / (r.side * r.imp_bp_15).sum())}
    out["speed_per_name"] = pn

    # ---------------- EXPLORATORY (post-hoc, counted, never finalists) ----------------
    expl = {}
    half = sorted(ev_p0.session.unique())
    mid = half[len(half) // 2]
    expl["X1_P0_first_half"] = stats(ev_p0[ev_p0.session < mid].rename(columns={"H_bp": "v"}), "v")
    expl["X1_P0_second_half"] = stats(ev_p0[ev_p0.session >= mid].rename(columns={"H_bp": "v"}), "v")
    expl["X1_split_session"] = mid
    out["exploratory"] = expl
    out["counts"] = {"gated": 24, "descriptive_A": 8, "speed_table": 1, "exploratory": 1}
    with open(f"{a.out}/results.json", "w") as f:
        json.dump(out, f, indent=1, default=float)

    # ---------------- print ----------------
    def f(x, d=2):
        return "n/a" if x is None else f"{x:+.{d}f}"

    def sh(x):
        return "n/a (total <= 0)" if x is None else f"{100 * x:.0f}%"

    print(f"\nDEV bar t >= {BAR:.3f}")
    print("| cell | def | set | h | n | sess | avg (day means) bp | avg/event | median event | w/o best | w/o top2 | "
          "best share | day t | raw carry | trig cont | placebo avg | MDE bp | pass |")
    for no, d, sname, h in CELLS:
        s = out["cells"][str(no)]
        print(f"| {no} | {d} | {sname} | {h} | {s['n']} | {s['sessions']} | {f(s['avg_day'])} | {f(s['avg_event'])} | "
              f"{f(s['median_event'])} | {f(s['wo_best'])} | {f(s['wo_top2'])} | {sh(s['best_share'])} | "
              f"{f(s['day_t'])} | {f(s['raw_bp_avg_day'])} | {f(s['trig_bp_avg_day'])} | "
              f"{f(plac[str(no)]['avg_day'])} | {mde['cells'][str(no)]['mde_bp']:.2f} | {s['pass_dev']} |")
    for k in ("D1_up", "D2_down", "D3_EX", "D4_TRE", "D14_ex_apr2025"):
        for h in H:
            s = desc[k][str(h)]
            print(k, h, s["n"], s["sessions"], f(s["avg_day"]), f(s["avg_event"]), f(s["median_event"]),
                  f(s["wo_best"]), f(s["wo_top2"]), sh(s["best_share"]), f(s["day_t"]), "raw", f(s["raw_bp_avg_day"]),
                  "trig", f(s["trig_bp_avg_day"]))
    for tier in ("low", "high"):
        for h in H:
            s = d17[tier][str(h)]
            print("D17", tier, h, s["n"], s["sessions"], f(s["avg_day"]), f(s["avg_event"]), f(s["median_event"]),
                  f(s["wo_best"]), f(s["wo_top2"]), sh(s["best_share"]), f(s["day_t"]), "raw", f(s["raw_bp_avg_day"]),
                  "cost", f(s["cost_strict_bp"]), f(s["cost_lr8_bp"]))
    for h in H:
        for c in ("raw", "trig", "spy", "net_strict", "net_lr8"):
            s = d16[str(h)][c]
            print("D16", h, c, s["n"], s["sessions"], f(s["avg_day"]), f(s["avg_event"]), f(s["median_event"]),
                  f(s["wo_best"]), f(s["wo_top2"]), sh(s["best_share"]), f(s["day_t"]))
        print("D16 cost", h, d16[str(h)]["cost_strict_bp_avg"], d16[str(h)]["cost_lr8_bp_avg"])
        for nm in ("up", "down"):
            for c in ("raw", "trig", "net_strict"):
                s = d16[str(h)][nm][c]
                print("D16", h, nm, c, s["n"], s["sessions"], f(s["avg_day"]), f(s["avg_event"]), f(s["wo_best"]),
                      f(s["wo_top2"]), sh(s["best_share"]), f(s["day_t"]))
    print("D5 per name (H15)")
    for sym, s in d5.items():
        print(sym, s["group"], s["n"], s["sessions"], f(s["avg_day"]), f(s["avg_event"]), f(s["median_event"]),
              f(s["wo_best"]), f(s["wo_top2"]), sh(s["best_share"]), f(s["day_t"]), "raw", f(s["raw_avg_day"]),
              "H5", f(s["H5_avg_day"]), "H30", f(s["H30_avg_day"]), "cost", f(s["cost_strict_bp"], 1),
              "bT", f(s["bT_mean"]), "bS", f(s["bS_mean"]),
              "spd", f(pn[sym]["share_t"]), f(pn[sym]["share_entry"]), f(pn[sym]["share_15"]))
    print("name contrib", desc["D5_name_contrib_sum_bp"])
    print("SPEED")
    for g, o in speed["IBIT_1m_K3"].items():
        print(g, o["rows"], o["events"], " | ".join(
            f"{nm}: {o[nm]['pooled_share']:.3f} med-ev {o[nm]['median_event_share']:.3f} med-day "
            f"{o[nm]['median_day_share']:.3f} (f {o[nm]['mean_fmv_bp']:.1f} / imp {o[nm]['mean_imp_bp']:.1f})"
            for nm, *_ in stages))
    print("EXPL halves", mid, {k: (v["n"], v["sessions"], f(v["avg_day"]), f(v["day_t"]), f(v["wo_best"]))
                              for k, v in expl.items() if isinstance(v, dict)})
    print("MDE cells", {k: (round(v["mde_bp"], 2), v["T"], v["placebo_minutes"]) for k, v in mde["cells"].items()})
    print("realised MDE", {k: round(v["realised_mde_bp"], 2) for k, v in out["cells"].items()})
    print("costs", mde["p0_cost_strict_bp_placebo_rows"], "underpowered", mde["p0_underpowered"])
    print("P0 extra", {k: out["cells"]["2"][k] for k in ("best_day", "best_day_total", "total", "pct_days_pos",
                                                         "pct_events_pos", "median_day", "wo_best_daymean",
                                                         "wo_top2_daymean", "follower_rows", "spy_bp_avg_day")})


if __name__ == "__main__":
    main()
