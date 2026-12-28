"""KH-03 frozen-cell scorer. Educational only - not financial advice.

Scores ONLY the cells frozen in FROZEN.md (P0 = cell 2, cell 22, cell 7) with the statistics the DEV analysts used
(Analyst A `stats`, Analyst B `tstats`, Analyst C's controls / capture rebuilt on the builder's tables).
Bar study ("KH-03 bar-return event study with costs"), not Live trades, not the MCF backtest engine.

  --split dev      reproduces the DEV numbers (check of this script against ANALYST_A / B / C; opens *_dev only)
  --split holdout  the ONE holdout run. Refuses to run if holdout_results.json already exists.

Usage: python score_frozen.py --split dev|holdout --scratch /home/user/kh03-scratch --out <run>/holdout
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
# frozen cells: key -> (cell no, def_id, follower set, horizon, min followers)
FROZEN = {
    "P0_cell2": (2, "IBIT_1m_K3", "STK", 15, 3),
    "F1_cell22": (22, "ETHA_1m_K3", "ETH", 5, 2),
    "F2_cell7": (7, "IBIT_1m_K4", "STK", 5, 3),
}
HOLDOUT_BAR = max(1.5, math.sqrt(2 * math.log(3)))  # k <= 3 cells -> 1.5
RANGE = {"dev": ("2025-03-31", "2026-05-21"), "holdout": ("2026-06-01", "2026-12-23")}


def day_t(x):
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def stats(ev: pd.DataFrame, col: str = "v", by: str = "session") -> dict:
    """Analyst A / C convention (= mcf/analytics/robust.py): avg = mean of per-session means, day t on those;
    per-event avg; w/o best day / top 2 = per-event average after dropping the sessions with the largest summed
    value; best-day share = best session's sum / total (None when the total is <= 0)."""
    ev = ev[[by, col]].dropna()
    ev = ev[np.isfinite(ev[col].astype(float))]
    if not len(ev):
        return {"n": 0, "sessions": 0}
    g = ev.groupby(by)[col]
    dm, tot, cnt = g.mean(), g.sum(), g.count()
    order = tot.sort_values(ascending=False).index
    total = float(tot.sum())

    def wo(k):
        if len(order) <= k:
            return None
        keep = order[k:]
        return float(tot[keep].sum() / cnt[keep].sum())

    return {"n": int(len(ev)), "sessions": int(len(dm)), "avg_day": float(dm.mean()),
            "avg_event": float(ev[col].mean()), "wo_best": wo(1), "wo_top2": wo(2),
            "best_day": str(order[0]), "best_share": (float(tot[order[0]] / total) if total > 0 else None),
            "day_t": day_t(dm.values), "pct_days_pos": float((dm > 0).mean())}


def tstats(df: pd.DataFrame, col: str) -> dict:
    """Analyst B convention for trade forms: avg = per trade, session = cluster, day t = t of per-session means."""
    s = stats(df, col)
    if s.get("n"):
        s["avg_trade"] = s["avg_event"]
    return s


def event_values(rows, names, h, minf, cols=("H_bp",), key="event_id"):
    r = rows[rows.symbol.isin(names) & rows[f"valid_{h}"].astype(bool)]
    g = r.groupby(key).agg(session=("session", "first"), k=("symbol", "size"), side=("side", "first"),
                           **{c: (f"{c}_{h}", "mean") for c in cols})
    return g[g.k >= minf].reset_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True, choices=["dev", "holdout"])
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    S, sp = a.scratch, a.split
    outp = f"{a.out}/{sp}_results.json"
    if sp == "holdout" and os.path.exists(outp):
        sys.exit("holdout already scored once: refusing to run again")
    lo, hi = RANGE[sp]

    def load(name):
        d = pd.read_parquet(f"{S}/{name}_{sp}.parquet")
        assert set(d["split"]) == {sp}, (name, set(d["split"]))
        return d

    shocks, rows, pl, pm, cat = load("shocks"), load("rows"), load("placebo"), load("placebo_minutes"), load("catalogue")
    for d in (shocks, rows):
        assert d.session.min() >= lo and d.session.max() <= hi, (d.session.min(), d.session.max())
    assert pl.parent_session.min() >= lo and pl.parent_session.max() <= hi and pl.session.min() >= "2025-03-31"
    # placebo minutes of the first holdout events lie in late DEV / purge sessions (builder note): their catalogue
    # thresholds (capture base rate only) come from the full catalogue file, restricted to those sessions.
    need = sorted(set(pl.session) - set(cat.session))
    cat_pl = cat
    if need:
        full = pd.read_parquet(f"{S}/catalogue.parquet")
        cat_pl = pd.concat([cat, full[full.session.isin(need)]], ignore_index=True)
    r2 = rows[rows.delay == 2]
    OUT = {"split": sp, "range": [lo, hi], "bar": HOLDOUT_BAR, "script_sha256": hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
           "sessions_with_any_shock": int(shocks.session.nunique()), "cells": {}}

    def cell_rows(def_id, sset, h, minf, delay=2, df=None):
        """Analyst B: follower-rows of the cell's events (events defined at the registered delay 2)."""
        ev = shocks[(shocks.def_id == def_id) & (shocks[f"n_valid_{sset}_{h}"] >= minf)].event_id
        d = rows if df is None else df
        r = d[(d.def_id == def_id) & (d.delay == delay) & d.event_id.isin(ev) & d[f"valid_{h}"].astype(bool)]
        return r[r.symbol.isin(SETS[sset])]

    def placebo_excess(def_id, names, h, minf, ev):
        p = pl[(pl.def_id == def_id) & pl.symbol.isin(names) & pl[f"valid_{h}"].astype(bool)]
        pv = p.groupby(["parent_event_id", "session", "placebo_rank"])[f"H_bp_{h}"].agg(["mean", "count"]).reset_index()
        pv = pv[pv["count"] >= minf]
        pmn = pv.groupby("parent_event_id")["mean"].mean().rename("pl")
        ex = ev.merge(pmn, left_on="event_id", right_index=True, how="inner")
        ex["excess"] = ex.H_bp - ex.pl
        return {"excess": stats(ex, "excess"), "events_with_placebo": stats(ex, "H_bp"),
                "events_without_placebo": stats(ev[~ev.event_id.isin(ex.event_id)], "H_bp"),
                "placebo_level_paired": stats(ex, "pl")}

    def trade_forms(def_id, sset, h, minf):
        res = {}
        for delay in (2, 5, 1):
            r = cell_rows(def_id, sset, h, minf, delay)
            forms = {"T1_long": ("t1", r[r.side > 0]), "T1_short_etb": ("t1", r[(r.side < 0) & r.etb]),
                     "T1_short_all": ("t1", r[r.side < 0]), "T2_both": ("t2", r), "T2_long": ("t2", r[r.side > 0]),
                     "T2_short_etb": ("t2", r[(r.side < 0) & r.etb]), "T2_short_all": ("t2", r[r.side < 0])}
            res[f"delay{delay}"] = {k: {c: tstats(d, f"{f}_{c}_{h}") for c in ("gross_R", "R_lr8", "R_strict")}
                                    for k, (f, d) in forms.items()}
        r = cell_rows(def_id, sset, h, minf, 2)
        res["cost"] = {"strict_bp_mean": float(r.cost_strict_bp.mean()), "lr8_bp_mean": float(r.cost_lr8_bp.mean()),
                       "strict_R_mean": float(r.cost_strict_R.mean()), "lr8_R_mean": float(r.cost_lr8_R.mean()),
                       "strict_bp_by_tier": r.groupby("cost_tier").cost_strict_bp.mean().to_dict(),
                       "stop_rate": float(r[f"t1_stopped_{h}"].mean()), "rows": int(len(r)),
                       "etb_share_rows": float(r.etb.mean())}
        return res

    for key, (no, d, sset, h, minf) in FROZEN.items():
        names = SETS[sset]
        rd = r2[r2.def_id == d]
        ev = event_values(rd, names, h, minf, cols=("H_bp", "raw_bp", "trig_bp", "spy_bp"))
        nb = int(((shocks.def_id == d) & (shocks[f"n_valid_{sset}_{h}"] >= minf)).sum())
        assert nb == len(ev), (key, nb, len(ev))
        c = {"cell": no, "def": d, "set": sset, "h": h, "min_followers": minf, "follower_rows": int(ev.k.sum())}
        c["H"] = stats(ev, "H_bp")
        for x in ("raw_bp", "trig_bp", "spy_bp"):
            c[x] = stats(ev, x)
        c["up"] = stats(ev[ev.side > 0], "H_bp")
        c["down"] = stats(ev[ev.side < 0], "H_bp")
        tier = shocks.set_index("event_id").tier
        ev["tier"] = ev.event_id.map(tier)
        c["by_bar_tier"] = {t: stats(g, "H_bp") for t, g in ev.groupby("tier")}
        # D12 placebo excess (the builder's placebo minutes for this definition)
        c["D12_placebo"] = placebo_excess(d, names, h, minf, ev)
        # D6 1x-fund control (FBTC, GBTC, BITO; all three needed) - only where the builder made control rows
        ctl = event_values(rd, SETS["CTL"], h, 3)
        if len(ctl):
            c["D6_ctl"] = stats(ctl, "H_bp")
            m = ev.merge(ctl[["event_id", "H_bp"]].rename(columns={"H_bp": "ctl"}), on="event_id")
            c["D6_cell_minus_ctl"] = stats(m.assign(x=m.H_bp - m.ctl), "x")
        else:
            c["D6_ctl"] = None
        # D10 / D18 market shocks, same followers, horizon and hedge - only when the builder's market-shock rows
        # carry this cell's hedge (IBIT) and its full follower set
        hedge = shocks[shocks.def_id == d].hedge.iloc[0]
        for tag, md in (("D10_SPY", "SPY_1m_K3"), ("D18_QQQ", "QQQ_1m_K3")):
            mh = shocks[shocks.def_id == md].hedge
            rm = r2[r2.def_id == md]
            if len(mh) and mh.iloc[0] == hedge:
                c[tag] = stats(event_values(rm, names, h, minf), "H_bp")
            else:
                c[tag] = None
        # D11 without market-shock minutes
        mk = (rd.spy_z_t.abs() >= 2) | (rd.spy_z_tm1.abs() >= 2)
        mkev = set(rd[mk].event_id)
        c["D11_no_spy2"] = stats(ev[~ev.event_id.isin(mkev)], "H_bp")
        c["D11_with_spy2"] = stats(ev[ev.event_id.isin(mkev)], "H_bp")
        # D8 / D9 entry delay, event level (Analyst B: same events, rows valid at that delay)
        c["delay"] = {}
        for delay in (1, 2, 5):
            r = cell_rows(d, sset, h, minf, delay)
            e = r.groupby(["session", "event_id"])[[f"H_bp_{h}", f"raw_bp_{h}"]].mean().reset_index()
            c["delay"][str(delay)] = {"H": stats(e, f"H_bp_{h}"), "raw": stats(e, f"raw_bp_{h}")}
        # D16 raw carry minus the follower-leg cost; D17 cost tiers
        r = rd[rd.symbol.isin(names) & rd[f"valid_{h}"].astype(bool)].copy()
        r["net_strict"] = r[f"raw_bp_{h}"] - r.cost_strict_bp
        r["net_lr8"] = r[f"raw_bp_{h}"] - r.cost_lr8_bp
        g = r.groupby("event_id").agg(session=("session", "first"), k=("symbol", "size"), net_strict=("net_strict", "mean"),
                                      net_lr8=("net_lr8", "mean"), cost_strict=("cost_strict_bp", "mean"),
                                      cost_lr8=("cost_lr8_bp", "mean"))
        g = g[g.k >= minf].reset_index()
        c["D16"] = {"raw_minus_strict": stats(g, "net_strict"), "raw_minus_lr8": stats(g, "net_lr8"),
                    "cost_strict_bp_avg": float(g.cost_strict.mean()), "cost_lr8_bp_avg": float(g.cost_lr8.mean())}
        c["D17"] = {}
        for ct in ("low", "high"):
            rt = rd[rd.cost_tier == ct]
            e = event_values(rt, names, h, minf)
            c["D17"][ct] = stats(e, "H_bp")
            rv = rt[rt.symbol.isin(names) & rt[f"valid_{h}"].astype(bool)]
            c["D17"][ct]["cost_strict_bp"] = float(rv.cost_strict_bp.mean()) if len(rv) else None
        c["trade"] = trade_forms(d, sset, h, minf)
        OUT["cells"][key] = c

    # ---------------- P0-only registered descriptive rows ----------------
    d, names, h = "IBIT_1m_K3", SETS["STK"], 15
    p0r = r2[r2.def_id == d]
    P = {}
    P["D3_EX"] = {str(x): stats(event_values(p0r, SETS["EX"], x, 3), "H_bp") for x in (5, 15, 30)}
    P["D4_TRE_min2"] = {str(x): stats(event_values(p0r, SETS["TRE"], x, 2), "H_bp") for x in (5, 15, 30)}
    P["MIN_15"] = stats(event_values(p0r, SETS["MIN"], 15, 3), "H_bp")
    ev = event_values(p0r, names, h, 3)
    sh0 = shocks[shocks.def_id == d].set_index("event_id")
    el = ev[ev.event_id.map(sh0.spot_eligible).astype(bool)]
    conf = el.event_id.map(sh0.spot_confirm).astype(bool)
    P["D7_confirmed"] = stats(el[conf], "H_bp")
    P["D7_unconfirmed_n"] = int((~conf).sum())
    r13 = p0r[p0r.symbol.isin(names) & p0r.valid_15.astype(bool) & np.isfinite(p0r.G_bp)].copy()
    gg = r13.assign(pos=r13.G_bp > 0).groupby(["session", "event_id", "pos"]).H_bp_15.mean().unstack("pos").reset_index()
    gg["diff"] = gg[True] - gg[False]
    P["D13"] = {"G_pos": stats(gg.rename(columns={True: "v"}), "v"), "G_nonpos": stats(gg.rename(columns={False: "v"}), "v"),
                "diff": stats(gg, "diff"), "fill_slope": float((r13.H_bp_15 * r13.G_bp).sum() / (r13.G_bp ** 2).sum())}
    d5 = {}
    for sym in SETS["STK"] + SETS["LEV"] + SETS["CTL"]:
        r = p0r[(p0r.symbol == sym) & p0r.valid_15.astype(bool)]
        if len(r):
            s = stats(r.rename(columns={"H_bp_15": "v"}), "v")
            s["cost_strict_bp"] = float(r.cost_strict_bp.mean())
            d5[sym] = s
    P["D5_per_name"] = d5
    speed = {}
    stages = [("t", "fmv_t_bp", "imp_t_bp"), ("entry", "fmv_e_bp", "imp_e_bp")] + [(f"+{x}", f"fmv_bp_{x}", f"imp_bp_{x}") for x in (5, 15, 30)]
    for gname in ("CTL", "EX", "MIN", "TRE", "STK", "LEV"):
        r = p0r[p0r.symbol.isin(SETS[gname]) & p0r.valid_30.astype(bool) & p0r.valid_15.astype(bool) & p0r.valid_5.astype(bool)]
        o = {"rows": int(len(r))}
        for nm, fc, ic in stages:
            num, den = r.side * r[fc], r.side * r[ic]
            o[nm] = float(num.sum() / den.sum())
            if nm == "entry":
                o["implied_bp_at_entry"] = float(den.mean())
        speed[gname] = o
    P["D15_speed"] = speed
    P["events_by_month"] = shocks[shocks.def_id == d].groupby(shocks.session.str[:7]).size().to_dict()

    # ---------------- capture C1 / C2 for P0 (catalogue failed its 60% overlap check: INFRA, shown only) -----------
    def c1():
        mv = cat_pl[cat_pl.top25.astype(bool) & cat_pl.symbol.isin(names)].copy()
        mv["mid"] = np.arange(len(mv))
        mv["sgn"] = np.where(mv.side == "long", 1, -1)
        mv_s = mv[mv.session.isin(cat.session.unique())]

        def flag(df, idc):
            e = df[(df.def_id == d) & (df.delay == 2) & df.symbol.isin(names) & df.has_entry.astype(bool)]
            m = e.merge(mv[["session", "symbol", "sgn", "m_ext", "ext_px", "atr14", "move_atr", "mid"]], on=["session", "symbol"],
                        suffixes=("", "_mv"))
            m = m[(m.sgn == m.side) & (m.m_e < m.m_ext) & (m.side * (m.ext_px - m.F_e) / m.atr14_mv >= 0.5 * m.move_atr)]
            return m[idc + ["mid"]].drop_duplicates()
        fe = flag(rows, ["event_id"])
        evs = shocks[shocks.def_id == d][["event_id", "session"]].copy()
        evs["nf"] = evs.event_id.map(fe.groupby("event_id").size()).fillna(0.0)
        fp = flag(pl, ["parent_event_id", "session"])
        pk = pm[(pm.def_id == d) & pm.kept.astype(bool)][["parent_event_id", "placebo_session"]].copy()
        cnt = fp.groupby(["parent_event_id", "session"]).size()
        pk["nf"] = [cnt.get((e_, s_), 0.0) for e_, s_ in zip(pk.parent_event_id, pk.placebo_session)]
        q = evs.merge(pk.groupby("parent_event_id").nf.mean().rename("pl"), left_on="event_id", right_index=True)
        nsess = int(cat.session.nunique())
        return {"top25_moves_all": int(cat.top25.sum()), "catalogue_sessions": nsess, "moves_in_STK_names": int(len(mv_s)),
                "flagged_moves": int(fe.mid.nunique()), "recall": float(fe.mid.nunique() / max(len(mv_s), 1)),
                "flagged_per_session": float(fe.mid.nunique() / nsess),
                "flags_per_event": stats(evs, "nf"), "flags_per_placebo_minute": float(pk.nf.mean()),
                "event_minus_placebo": stats(q.assign(x=q.nf - q.pl), "x")}

    def c2():
        thr = cat_pl.drop_duplicates(["session", "side"]).set_index(["session", "side"]).thr25

        def share(df):
            e = df[(df.def_id == d) & (df.delay == 2) & df.symbol.isin(names) & df.has_entry.astype(bool) & (df.fwd90_bars > 0)].copy()
            e["mv"] = np.where(e.side > 0, e.fwd90_up_atr, e.fwd90_dn_atr)
            e["thr"] = [thr.get((s_, "long" if sd > 0 else "short"), np.nan) for s_, sd in zip(e.session, e.side)]
            e["hit"] = (e.mv >= e.thr).astype(float)
            return e
        e, p = share(rows), share(pl)
        ee = e.groupby(["session", "event_id"]).hit.mean().reset_index()
        q = ee.merge(p.groupby("parent_event_id").hit.mean().rename("pl"), left_on="event_id", right_index=True)
        return {"rows_events": int(len(e)), "rows_placebo": int(len(p)), "precision_events": stats(ee, "hit"),
                "base_rate_placebo_rows": float(p.hit.mean()), "lift": stats(q.assign(x=q.hit - q.pl), "x")}
    P["capture_INFRA"] = {"C1": c1(), "C2": c2()}
    OUT["P0_descriptive"] = P

    # ---------------- mechanical verdict (holdout only; DEV sign from FROZEN.md) ----------------
    if sp == "holdout":
        V = {}
        for key, c in OUT["cells"].items():
            H = c["H"]
            c1_ = bool(H["avg_day"] > 0 and H["day_t"] >= HOLDOUT_BAR)
            c2_ = bool((H["wo_best"] or -1) > 0 and (H["wo_top2"] or -1) > 0 and H["best_share"] is not None and H["best_share"] < 0.5)
            tiers = c["by_bar_tier"]
            c3_ = bool(H["avg_day"] > 0 and H["n"] >= 100 and H["sessions"] >= 40 and len(tiers) == 2
                       and all(t["avg_day"] > 0 for t in tiers.values()))   # DEV sign of all three frozen cells is +
            ex = c["D12_placebo"]["excess"]
            p4a = bool(ex.get("n", 0) and ex["avg_day"] > 0 and ex["day_t"] >= 1.5)
            p4b = bool(c["D6_ctl"] is not None and H["avg_day"] > c["D6_ctl"]["avg_day"])
            p4c = bool(c["D10_SPY"] is not None and H["avg_day"] > c["D10_SPY"]["avg_day"])
            t2, t5 = c["trade"]["delay2"], c["trade"]["delay5"]
            ok = {}
            for f in ("T1_long", "T1_short_etb", "T2_both", "T2_long", "T2_short_etb"):
                x, y = t2[f]["R_strict"], t5[f]["R_strict"]
                ok[f] = bool(x.get("n", 0) and x["avg_event"] > 0 and (x["wo_best"] or -1) > 0 and y.get("n", 0) and y["avg_event"] > 0)
            c5_ = any(ok.values())
            c4_ = p4a and p4b and p4c
            if c1_ and c2_ and c3_ and c4_ and c5_:
                v = "PASS"
            elif (c1_ and c2_ and c3_ and c4_ and not c5_) or (c1_ and c2_ and c3_ and c5_ and (p4a + p4b + p4c) == 2):
                v = "PROMISING"
            else:
                v = "FAIL"
            V[key] = {"c1_drift_t": c1_, "c2_robust": c2_, "c3_sign_counts_tiers": c3_, "c4a_placebo": p4a, "c4b_gt_1x_funds": p4b,
                      "c4c_gt_spy_shocks": p4c, "c5_tradable": c5_, "c5_forms": ok, "verdict": v}
        vs = [x["verdict"] for x in V.values()]
        ses = pd.read_csv(f"{S}/sessions.csv")
        n_hold = int(((ses.block == "holdout") & ses.scored.astype(bool)).sum())
        OUT["scored_sessions"] = n_hold
        infra = bool(n_hold < 100 or OUT["cells"]["P0_cell2"]["H"]["n"] < 100)
        V["run"] = "INFRA" if infra else ("PASS" if "PASS" in vs else "PROMISING" if "PROMISING" in vs else "FAIL")
        OUT["verdict"] = V
    os.makedirs(a.out, exist_ok=True)
    with open(outp, "w") as f:
        json.dump(OUT, f, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print("written", outp)


if __name__ == "__main__":
    main()
