#!/usr/bin/env python3
"""KH-03 build checks -> <out>/check_build.json.  Educational only - not financial advice.

Prints / writes COUNTS, shares and numerical differences only - never a forward-return statistic.

  lookahead   perturb every bar after the decision minute (and every later session): priors, shock lists up to
              the decision, feature columns, entry columns and placebo matching must not change
  indep       recompute a few rows from re-downloaded packs with separate, plain pandas / loop code
  counts      sessions, events and follower-rows by block and cell vs the PREREG INFRA floors
  crypto      BTC/USD, ETH/USD coverage, quote-built and stale bars at shock minutes, clock check vs IBIT / ETHA
  stamps      pack time-stamp convention (bar START, UTC -> ET across both clock changes), duplicates, half-days
  misc        duplicates, split dates, entries before 09:50, split-adjustment jumps, LR8 formula, catalogue overlap
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh03 as B  # noqa: E402

RES: dict = {}
NMIN = B.NMIN


def same(a, b) -> bool:
    if isinstance(a, float) and isinstance(b, float):
        return a == b or (np.isnan(a) and np.isnan(b))
    return a == b


def dict_equal(a: dict, b: dict) -> bool:
    if a.keys() != b.keys():
        return False
    for k in a:
        if isinstance(a[k], dict):
            if not dict_equal(a[k], b[k]):
                return False
        elif not same(a[k], b[k]):
            return False
    return True


def frames_equal(a: pd.DataFrame, b: pd.DataFrame) -> int:
    """Number of differing cells (NaN == NaN); -1 when the shapes / keys differ."""
    if a.shape != b.shape or list(a.columns) != list(b.columns):
        return -1
    n = 0
    for c in a.columns:
        x, y = a[c].to_numpy(), b[c].to_numpy()
        if x.dtype.kind == "f":
            n += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
        else:
            n += int((x != y).sum())
    return n


def perturb(S: B.Sess, t: int, rng, entry_only: bool = False) -> B.Sess:
    """Copy of S with every bar after minute t changed (prices x random, 10% of bars deleted).
    entry_only: keep the OPEN of minute t + 2 and the existence of that bar; change everything else after t + 1's
    bar (H / L / C from t + 2, opens from t + 3)."""
    z = {k: getattr(S, k).copy() for k in "OHLC"}
    n = len(S.syms)
    f = np.exp(rng.normal(0, 0.03, size=(n, NMIN)))
    kill = rng.random((n, NMIN)) < 0.10
    for k in "OHLC":
        a = z[k]
        lo = t + 1
        if entry_only:
            lo = t + 3 if k == "O" else t + 2
        a[:, lo:] *= f[:, lo:]
        if entry_only:
            a[:, t + 3:][kill[:, t + 3:]] = np.nan
        else:
            a[:, lo:][kill[:, lo:]] = np.nan
    z["syms"] = np.array(S.syms)
    return B.Sess(S.day, z)


def check_lookahead(out: str, W: dict, n_sess: int = 12) -> None:
    good, sess, stats, daily, st, priors, shocks, spot, etb, blk, tier = (W[k] for k in (
        "good", "sess", "stats", "daily", "st", "priors", "shocks", "spot", "etb", "blk", "tier"))
    rng = np.random.default_rng(20261228)
    scored = [d for d in good if blk[d] in ("dev", "holdout")]
    dev = [d for d in scored if blk[d] == "dev"]
    hold = [d for d in scored if blk[d] == "holdout"]
    pick = [dev[0]] + list(rng.choice(dev[1:], n_sess // 2, replace=False)) + \
        list(rng.choice(hold, n_sess - n_sess // 2 - 1, replace=False))
    listed = set(B.BTC_NAMES + B.ETH_NAMES)
    dl = daily[daily.symbol.isin(listed)]
    res = {"sessions": sorted(str(x) for x in pick), "priors_changed": 0, "events": 0, "shock_lists_changed": 0,
           "shock_features_changed": 0, "feature_cells": 0, "feature_cells_changed": 0, "entry_cells": 0,
           "entry_cells_changed": 0, "outcome_rows": 0, "outcome_rows_changed": 0, "placebo_minutes": 0,
           "placebo_minutes_changed": 0, "placebo_row_cells_changed": 0}
    for d in pick:
        d = str(d)
        i = good.index(d)
        S, P = sess[d], priors[d]
        # (1) priors: garble this session and every later one (bars -> stats, daily bars) and rebuild
        stats2 = dict(stats)
        for dd in good[i:]:
            stats2[dd] = B.session_stats(perturb(sess[dd], -1, rng))
        d2 = dl.copy()
        later = (d2.session >= d).to_numpy()
        for c in ("open", "high", "low", "close", "dv"):
            d2.loc[later, c] = d2.loc[later, c].to_numpy() * np.exp(rng.normal(0, 0.3, int(later.sum())))
        P2 = B.build_priors(good, stats2, B.dfeat_lookup(B.daily_features(d2)), i)
        if not dict_equal(P, P2):
            res["priors_changed"] += 1
        # (2) shocks, features, entry columns, placebo matching
        for def_id, (shock_sym, hedge, form, K, names, delays) in B.DEFS.items():
            for (t, side, z, ret) in shocks[d][def_id]:
                res["events"] += 1
                S2 = perturb(S, t, rng)
                sp2 = {k: (dict(v) if isinstance(v, dict) else v) for k, v in spot.items()}
                for sym in ("BTC/USD", "ETH/USD"):
                    if d in spot.get(sym, {}):
                        b = {k: v.copy() for k, v in spot[sym][d].items()}
                        for k in b:
                            b[k][t + 1:] = rng.normal(size=NMIN - t - 1)
                        sp2[sym][d] = b
                sh2 = B.session_shocks(S2, P)
                if [e for e in sh2[def_id] if e[0] <= t] != [e for e in shocks[d][def_id] if e[0] <= t]:
                    res["shock_lists_changed"] += 1
                f1 = B.shock_features(S, P, shock_sym, form, t, side, ret, spot, def_id)
                f2 = B.shock_features(S2, P, shock_sym, form, t, side, ret, sp2, def_id)
                if not dict_equal(f1, f2):
                    res["shock_features_changed"] += 1
                r1 = B.rows_for(S, P, hedge, form, t, side, 2, names, etb)
                r2 = B.rows_for(S2, P, hedge, form, t, side, 2, names, etb)
                if len(r1):
                    k = frames_equal(r1[B.FEATURE_COLS], r2[B.FEATURE_COLS])
                    res["feature_cells"] += r1[B.FEATURE_COLS].size
                    res["feature_cells_changed"] += r1[B.FEATURE_COLS].size if k < 0 else k
                    v = r1.valid_15.to_numpy()
                    a, b = r1.H_bp_15.to_numpy()[v], r2.H_bp_15.to_numpy()[v]
                    res["outcome_rows"] += int(v.sum())
                    res["outcome_rows_changed"] += int((~(a == b)).sum())
                    S3 = perturb(S, t, rng, entry_only=True)
                    r3 = B.rows_for(S3, P, hedge, form, t, side, 2, names, etb)
                    ok = (~r1.entry_late & r1.has_entry).to_numpy()
                    k = frames_equal(r1.loc[ok, B.ENTRY_COLS], r3.loc[ok, B.ENTRY_COLS])
                    res["entry_cells"] += int(ok.sum()) * len(B.ENTRY_COLS)
                    res["entry_cells_changed"] += int(ok.sum()) * len(B.ENTRY_COLS) if k < 0 else k
                if def_id in B.PLACEBO_DEFS:
                    # world in which session d is changed after t and every later session is garbled
                    sess2, shocks2 = dict(sess), dict(shocks)
                    sess2[d], shocks2[d] = S2, sh2
                    for dd in good[i + 1:i + 4]:
                        sess2[dd] = perturb(sess[dd], -1, rng)
                        shocks2[dd] = B.session_shocks(sess2[dd], priors[dd])
                    pm1, pl1 = B.placebo_for(d, scored, sess, priors, shocks, etb, blk, tier)
                    pm2, pl2 = B.placebo_for(d, scored, sess2, priors, shocks2, etb, blk, tier)
                    eid = f"{d}_{def_id}_{t:03d}"
                    a = [x for x in pm1 if x["parent_event_id"] == eid]
                    b = [x for x in pm2 if x["parent_event_id"] == eid]
                    res["placebo_minutes"] += len(a)
                    if len(a) != len(b) or any(not dict_equal(x, y) for x, y in zip(a, b)):
                        res["placebo_minutes_changed"] += 1
                    a = [x for x in pl1 if x.parent_event_id.iloc[0] == eid]
                    b = [x for x in pl2 if x.parent_event_id.iloc[0] == eid]
                    if len(a) != len(b):
                        res["placebo_row_cells_changed"] += 1
                    else:
                        res["placebo_row_cells_changed"] += sum(abs(frames_equal(x, y)) for x, y in zip(a, b))
    res["outcome_rows_changed_share"] = res["outcome_rows_changed"] / max(res["outcome_rows"], 1)
    res["pass"] = bool(res["priors_changed"] == 0 and res["shock_lists_changed"] == 0
                       and res["shock_features_changed"] == 0 and res["feature_cells_changed"] == 0
                       and res["entry_cells_changed"] == 0 and res["placebo_minutes_changed"] == 0
                       and res["placebo_row_cells_changed"] == 0 and res["outcome_rows_changed_share"] > 0.95)
    RES["lookahead"] = res


# ----------------------------------------------------------------------------------------------------------
# independent recomputation (plain pandas / loops, raw packs re-downloaded; shares no code with rows_for)
# ----------------------------------------------------------------------------------------------------------
_PACK: dict = {}


def raw_minutes(out: str, assets: dict, day: str, syms: list[str]) -> dict:
    """{symbol: DataFrame indexed by minute-of-session} straight from the release asset."""
    if day not in _PACK:
        p = B.download(assets, dt.date.fromisoformat(day), os.path.join(out, "raw_check", f"1min-{day}.parquet"))
        lo, _ = B.footer_range(p)
        assert lo.tz_convert(B.ET).date() >= B.FOOTER_MIN
        t = pq.read_table(p, filters=[("symbol", "in", sorted(B.KEEP))]).to_pandas()
        os.remove(p)
        t["symbol"] = t.symbol.astype(str)
        loc = t.ts.dt.tz_convert("America/New_York")
        t["m"] = (loc.dt.hour - 9) * 60 + loc.dt.minute - 30
        _PACK[day] = {s: g.drop_duplicates("m", keep="last").set_index("m").sort_index() for s, g in t.groupby("symbol")}
    return {s: _PACK[day][s] for s in syms if s in _PACK[day]}


def last_close(b: pd.DataFrame, k: int) -> float:
    x = b[b.index <= k]
    return float(x.close.iloc[-1]) if len(x) else float("nan")


def px_open(b: pd.DataFrame, m: int) -> float:
    return float(b.open.loc[m]) if m in b.index else last_close(b, m - 1)


def indep_row(out: str, assets: dict, good: list[str], row, def_id: str) -> dict:
    from mcf.features import atr as mcf_atr
    from mcf import costs as MC
    shock_sym, hedge, form, K, names, _ = B.DEFS[def_id]
    d, f, t, side = row.session, row.symbol, int(row.t), int(row.side)
    i = good.index(d)
    win = good[i - 20:i]
    sds, ys, daily = [], [], []
    for dd in win:
        bb = raw_minutes(out, assets, dd, [f, hedge, shock_sym, "SPY"])
        c = bb[shock_sym].close
        r = [np.log(c.loc[m] / c.loc[m - 1]) for m in range(20, 385) if m in c.index and (m - 1) in c.index]
        sds.append(pd.Series(r).std())
        if f in bb:
            x = bb[f]
            daily.append({"open": x.open.iloc[0], "high": x.high.max(), "low": x.low.min(), "close": x.close.iloc[-1],
                          "dv": float((x.close * x.volume).sum())})
            rr = []
            for g in range(25, 386, 5):
                okb = all(len(bb[s][(bb[s].index >= g - 5) & (bb[s].index <= g - 1)]) > 0 for s in (f, hedge, "SPY"))
                v = [np.log(last_close(bb[s], g - 1) / last_close(bb[s], g - 6)) for s in (f, hedge, "SPY")]
                if okb and all(np.isfinite(v)):
                    rr.append(v)
            if len(rr) >= 60:
                ys.append(np.array(rr))
    sigma = float(np.median(sds))
    A = np.concatenate(ys)
    y, X = A[:, 0] - A[:, 0].mean(), A[:, 1:] - A[:, 1:].mean(axis=0)
    b = np.linalg.solve(X.T @ X, X.T @ y)                       # normal equations on demeaned data
    bT, bS = float(np.clip(b[0], 0, 6)), float(np.clip(b[1], -2, 6))
    dd = pd.DataFrame(daily)
    atr14 = float(mcf_atr(dd, 14).iloc[-1])
    one_r = 0.25 * atr14
    bb = raw_minutes(out, assets, d, [f, hedge, shock_sym, "SPY"])
    F, T, Sx, Sh = bb[f], bb[hedge], bb["SPY"], bb[shock_sym]
    ret = float(np.log(Sh.close.loc[t] / Sh.close.loc[t - form]))
    z = ret / (sigma * np.sqrt(form))
    t0 = t if form == 1 else t - 4
    refs = [m for m in (t0 - 1, t0 - 2, t0 - 3) if m in F.index]
    m_ref = refs[0]
    F_ref, T_ref, S_ref = float(F.close.loc[m_ref]), last_close(T, m_ref), last_close(Sx, m_ref)
    G = side * (bT * np.log(last_close(T, t) / T_ref) + bS * np.log(last_close(Sx, t) / S_ref)
                - np.log(F.close.loc[t] / F_ref)) * 1e4
    delay = int(row.delay) if hasattr(row, "delay") else 2
    m_e = t + delay if (t + delay) in F.index else t + delay + 1
    F_e, T_e, S_e = float(F.open.loc[m_e]), px_open(T, m_e), px_open(Sx, m_e)
    o = {"sigma_bp": sigma * 1e4, "z": z, "bT_raw": float(b[0]), "bS_raw": float(b[1]), "bT": bT, "bS": bS,
         "atr14": atr14, "prev_close": float(dd.close.iloc[-1]), "dv_med20": float(dd.dv.median()),
         "F_ref": F_ref, "G_bp": float(G), "F_e": F_e, "T_e": T_e, "S_e": S_e, "m_e": m_e}
    c_strict = 2 * (0.01 + F_e / 1e4) + 1.4 * F_e / 1e4
    model = B._cost_model()
    c_lr8 = MC.lot_costs(1, F_e, 1.0, [(1.0, F_e, "timestop")], None, d, model)["total"]
    o["cost_strict_bp"], o["cost_lr8_bp"] = c_strict / F_e * 1e4, c_lr8 / F_e * 1e4
    stop = F_e - side * one_r
    for h in B.HORIZONS:
        k = m_e + h - 1
        F_h, T_h, S_h = last_close(F[F.index >= m_e], k), last_close(T, k), last_close(Sx, k)
        rf, rt, rs = np.log(F_h / F_e), np.log(T_h / T_e), np.log(S_h / S_e)
        o[f"raw_bp_{h}"], o[f"trig_bp_{h}"] = side * rf * 1e4, side * rt * 1e4
        o[f"H_bp_{h}"] = side * (rf - bT * rt - bS * rs) * 1e4
        exit_px, why = F_h, "timestop"
        for m, bar in F[(F.index >= m_e) & (F.index <= k)].iterrows():
            if (side > 0 and bar.low <= stop) or (side < 0 and bar.high >= stop):
                exit_px = min(bar.open, stop) if side > 0 else max(bar.open, stop)
                why = "stop"
                break
        gross = side * (exit_px - F_e)
        # LR8 as registered (the KH-02 run's one-price formula): entry slip, market-exit slip and the fees at
        # the ENTRY price; a stop exit pays the stop cost on its fill instead of the market-exit slip
        fees_entry_px = sum(MC.fees(-1, F_e, 1.0, [(1.0, F_e, why)], d, model).values())
        lr8 = F_e * float(model["entry_bps"]) / 1e4 + fees_entry_px + (
            max(0.02, 4e-4 * exit_px) if why == "stop" else max(0.01, F_e / 1e4))
        exact = MC.lot_costs(side, F_e, 1.0, [(1.0, exit_px, why)], None, d, model)["total"]
        o["_lr8_exact_gap_R"] = max(o.get("_lr8_exact_gap_R", 0.0), abs(exact - lr8) / one_r)
        o[f"t1_stopped_{h}"] = float(why == "stop")
        o[f"t1_gross_R_{h}"] = gross / one_r
        o[f"t1_R_lr8_{h}"] = (gross - lr8) / one_r
        o[f"t1_R_strict_{h}"] = (gross - c_strict - (max(0.02, 4e-4 * exit_px) if why == "stop" else 0.0)) / one_r
        hs = bT * F_e / T_e
        g2 = side * ((F_h - F_e) - hs * (T_h - T_e))
        o[f"t2_R_strict_{h}"] = (g2 - c_strict - hs * (2 * (0.01 + T_e / 1e4) + 1.4 * T_e / 1e4)) / one_r
    w = F[(F.index >= m_e) & (F.index <= min(m_e + 89, 384))]
    o["fwd90_up_atr"], o["fwd90_dn_atr"] = (w.high.max() - F_e) / atr14, (F_e - w.low.min()) / atr14
    return o


def check_indep(out: str, W: dict) -> None:
    assets = B.list_assets(out)
    rows = pd.read_parquet(os.path.join(out, "rows.parquet"))
    ev = pd.read_parquet(os.path.join(out, "shocks.parquet")).set_index("event_id")
    pl = pd.read_parquet(os.path.join(out, "placebo.parquet"))
    rng = np.random.default_rng(3)
    ok = rows[rows.valid_30 & (rows.delay == 2)]
    picks = []
    for def_id, split, grp, stopped in (("IBIT_1m_K3", "dev", "MIN", None), ("IBIT_1m_K3", "dev", "EX", True),
                                        ("IBIT_5m_K3", "dev", "TRE", None), ("ETHA_1m_K3", "holdout", None, None),
                                        ("IBIT_1m_K3", "holdout", "LEV", None)):
        x = ok[(ok.def_id == def_id) & (ok.split == split)]
        if grp:
            x = x[x.group == grp]
        if stopped:
            x = x[x.t1_stopped_15]
        picks.append(("rows", def_id, x.iloc[int(rng.integers(len(x)))]))
    d5 = rows[rows.valid_15 & (rows.delay == 5) & (rows.def_id == "IBIT_1m_K3") & (rows.split == "dev")]
    picks.append(("rows", "IBIT_1m_K3", d5.iloc[int(rng.integers(len(d5)))]))
    x = pl[pl.valid_30 & (pl.def_id == "IBIT_1m_K3") & (pl.split == "dev")]
    picks.append(("placebo", "IBIT_1m_K3", x.iloc[int(rng.integers(len(x)))]))
    sg = pd.read_parquet(os.path.join(out, "sigma.parquet")).set_index("session")
    res, worst, gap = [], 0.0, 0.0
    for table, def_id, r in picks:
        o = indep_row(out, assets, W["good"], r, def_id)
        shock_sym = B.DEFS[def_id][0]
        ref = r.to_dict()
        ref["sigma_bp"] = float(sg.loc[r.session, f"sigma_{shock_sym}"]) * 1e4
        if table == "rows":
            ref["z"] = float(ev.loc[r.event_id, "z"])
        diffs = {}
        gap = max(gap, o.pop("_lr8_exact_gap_R"))
        for k, v in o.items():
            a = float(ref[k])
            diffs[k] = abs(a - float(v)) / max(1.0, abs(a))
        mx = max(diffs.values())
        worst = max(worst, mx)
        res.append({"table": table, "def_id": def_id, "split": r.split, "session": r.session, "symbol": r.symbol,
                    "t": int(r.t), "delay": int(r.delay), "fields": len(diffs), "max_rel_diff": mx,
                    "worst_field": max(diffs, key=diffs.get),
                    "stopped_15": bool(r.t1_stopped_15)})
    RES["independent"] = {"rows": res, "max_rel_diff": worst, "packs_downloaded": len(_PACK),
                          "lr8_one_price_formula_vs_exact_lot_costs_max_gap_R": gap,
                          "pass": bool(worst < 1e-9)}
    # LR8 formula against mcf.costs.lot_costs (market in, market out, one share)
    from mcf import costs as MC
    worst = 0.0
    for day in ("2025-04-01", "2025-09-02", "2026-02-03", "2026-06-10", "2026-12-01"):
        for p in (6.0, 12.5, 48.0, 190.0, 420.0):
            a = float(B.lr8_cost_per_share(np.array([p]), day)[0])
            b = MC.lot_costs(-1, p, 1.0, [(1.0, p, "timestop")], None, day, B._cost_model())["total"]
            worst = max(worst, abs(a - b))
    RES["lr8_formula_vs_mcf_costs_max_abs_diff_per_share"] = worst


# ----------------------------------------------------------------------------------------------------------
def check_counts(out: str, W: dict) -> None:
    st = W["st"]
    ev = pd.read_parquet(os.path.join(out, "shocks.parquet"))
    rows = pd.read_parquet(os.path.join(out, "rows.parquet"),
                           columns=["event_id", "def_id", "split", "session", "tier", "symbol", "group", "delay",
                                    "valid_5", "valid_15", "valid_30", "has_bar_t", "has_ref", "has_entry",
                                    "entry_late", "cost_tier", "etb", "m_e", "side", "t"])
    pri = pd.read_parquet(os.path.join(out, "priors.parquet"))
    pm = pd.read_parquet(os.path.join(out, "placebo_minutes.parquet"))
    pl = pd.read_parquet(os.path.join(out, "placebo.parquet"), columns=["split", "def_id", "session",
                                                                        "parent_session", "valid_15"])
    c: dict = {}
    c["sessions"] = st.groupby(["block", "excluded"]).size().rename("n").reset_index().to_dict("records")
    c["scored_sessions"] = st[st.scored].groupby("block").size().to_dict()
    c["scored_sessions_by_tier"] = st[st.scored].groupby(["block", "tier"]).size().rename("n").reset_index() \
        .to_dict("records")
    c["excluded_list"] = st[st.excluded != ""][["session", "block", "excluded", "last_minute_any", "spy_bars",
                                                 "n_late330"]].to_dict("records")
    c["shocks_by_def"] = ev.groupby(["def_id", "split"]).agg(n=("t", "size"), sessions=("session", "nunique")) \
        .reset_index().to_dict("records")
    c["shocks_by_def_side"] = ev.groupby(["def_id", "split", "side"]).size().rename("n").reset_index() \
        .to_dict("records")
    cells, num = [], 0
    grid = [("IBIT_1m_K3", "STK"), ("IBIT_1m_K3", "MIN"), ("IBIT_1m_K4", "STK"), ("IBIT_1m_K4", "MIN"),
            ("IBIT_5m_K3", "STK"), ("IBIT_5m_K3", "MIN"), ("IBIT_1m_K3", "LEV"), ("ETHA_1m_K3", "ETH")]
    for def_id, sname in grid:
        for h in B.HORIZONS:
            num += 1
            x = ev[(ev.def_id == def_id) & (ev[f"n_valid_{sname}_{h}"] >= B.MIN_FOLLOWERS[sname])]
            rec = {"cell": num, "def_id": def_id, "set": sname, "h": h, "primary": num == 2}
            for sp in ("dev", "holdout"):
                y = x[x.split == sp]
                rec[f"{sp}_events"], rec[f"{sp}_sessions"] = int(len(y)), int(y.session.nunique())
                rec[f"{sp}_follower_rows"] = int(y[f"n_valid_{sname}_{h}"].sum())
            y = x[x.split == "holdout"]
            rec["holdout_events_2y"], rec["holdout_events_live"] = int((y.tier == "2y").sum()), int((y.tier == "live").sum())
            rec["dev_floor_150_events_60_sessions"] = bool(rec["dev_events"] >= 150 and rec["dev_sessions"] >= 60)
            cells.append(rec)
    c["cells"] = cells
    desc = {}
    for def_id, sname in (("IBIT_1m_K3", "CTL"), ("IBIT_1m_K3", "EX"), ("IBIT_1m_K3", "TRE"),
                          ("SPY_1m_K3", "STK"), ("QQQ_1m_K3", "STK")):
        x = ev[(ev.def_id == def_id) & (ev[f"n_valid_{sname}_15"] >= B.MIN_FOLLOWERS[sname])]
        desc[f"{def_id}|{sname}|15"] = x.groupby("split").agg(n=("t", "size"), sessions=("session", "nunique")) \
            .reset_index().to_dict("records")
    p0 = ev[(ev.def_id == "IBIT_1m_K3") & (ev.n_valid_STK_15 >= 3)]
    desc["P0_up_down"] = p0.groupby(["split", "side"]).size().rename("n").reset_index().to_dict("records")
    desc["P0_spy_absz_ge2_t_or_tm1"] = p0.assign(m=(p0.spy_z_t.abs() >= 2) | (p0.spy_z_tm1.abs() >= 2)) \
        .groupby("split").m.agg(["sum", "size"]).reset_index().to_dict("records")
    desc["P0_spot_eligible_confirmed"] = p0.groupby(["split", "spot_eligible"]).spot_confirm.agg(["sum", "size"]) \
        .reset_index().to_dict("records")
    desc["P0_april_2025"] = int((p0.session.str[:7] == "2025-04").sum())
    desc["P0_by_month"] = p0.groupby(p0.session.str[:7]).size().to_dict()
    desc["P0_first_30min_0950_1020"] = p0.assign(m=p0.t < 50).groupby("split").m.sum().to_dict()
    desc["P0_last_30min_1455_1525"] = p0.assign(m=p0.t >= 326).groupby("split").m.sum().to_dict()
    desc["P0_events_per_session_max"] = int(p0.groupby("session").size().max())
    kept = pm[(pm.def_id == "IBIT_1m_K3")]
    k = kept.groupby(["split", "parent_event_id"]).kept.sum().reset_index()
    desc["P0_placebo_minutes_kept_per_event"] = {sp: g.kept.value_counts().sort_index().to_dict()
                                                 for sp, g in k.groupby("split")}
    desc["placebo_minutes_by_def_reason"] = pm.assign(reason=pm.reason.replace("", "kept")) \
        .groupby(["def_id", "split", "reason"]).size().rename("n").reset_index().to_dict("records")
    desc["placebo_rows_from_other_block"] = int(((pl.split == "holdout") & (pl.session < "2026-06-01")).sum())
    desc["placebo_dev_rows_dated_after_dev"] = int(((pl.split == "dev") & (pl.session > "2026-05-21")).sum())
    for delay in (1, 5):
        x = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == delay) & rows.group.isin(["EX", "MIN", "TRE"])]
        desc[f"P0_delay{delay}_rows_valid15"] = x[x.valid_15].groupby("split").size().to_dict()
    x = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.group.isin(["EX", "MIN", "TRE"])]
    desc["P0_rows_by_cost_tier"] = x[x.valid_15].groupby(["split", "cost_tier"]).size().rename("n").reset_index() \
        .to_dict("records")
    desc["P0_short_rows_etb"] = x[x.valid_15 & (x.side < 0)].groupby(["split", "etb"]).size().rename("n") \
        .reset_index().to_dict("records")
    desc["P0_rows_by_symbol_dev"] = x[x.valid_15 & (x.split == "dev")].groupby("symbol").size().to_dict()
    desc["not_etb_listed_names"] = sorted(s for s in set(B.BTC_NAMES + B.ETH_NAMES) if not W["etb"].get(s, False))
    c["descriptive"] = desc
    # INFRA floors (PREREG section 9)
    drop = {sp: float(1 - g.valid_15.mean()) for sp, g in x.groupby("split")}
    why = {"no_bar_t": int((~x.has_bar_t).sum()), "no_ref_bar": int((~x.has_ref).sum()),
           "no_entry_bar": int((~x.has_entry).sum()), "entry_one_minute_late": int(x.entry_late.sum()),
           "no_exit_bar_15": int((x.has_bar_t & x.has_ref & x.has_entry & ~x.valid_15).sum()), "rows": int(len(x))}
    d = pri[(pri.split == "dev") & pri.symbol.isin(B.STK)]
    nb = d[d.pit_base & d.bT_IBIT.notna()].groupby("session").size().reindex(sorted(d.session.unique())).fillna(0)
    infra = {"dev_scored_sessions": int(c["scored_sessions"].get("dev", 0)), "dev_floor": 200,
             "holdout_scored_sessions": int(c["scored_sessions"].get("holdout", 0)), "holdout_floor": 100,
             "p0_dev_events": int((p0.split == "dev").sum()), "p0_dev_floor": 300,
             "p0_holdout_events": int((p0.split == "holdout").sum()), "p0_holdout_floor": 100,
             "p0_follower_rows_dropped_share": drop, "p0_drop_limit": 0.20, "p0_drop_reasons_all_blocks": why,
             "stk_names_with_beta_median_dev_session": float(nb.median()), "stk_beta_floor": 8,
             "stk_names_with_beta_min_dev_session": float(nb.min())}
    metas = [json.load(open(os.path.join(out, "meta", f"{s}.json"))) for s in st.session]
    infra["min_footer_ts_all_packs"] = min(m["footer_min_utc"] for m in metas)
    infra["crypto_min_ts"] = str(min(B.footer_range(f, "t")[0] for f in
                                     sorted(__import__("glob").glob(os.path.join(out, "crypto_full", "*.parquet")))))
    infra["any_ts_before_2025_03_01"] = bool(infra["min_footer_ts_all_packs"] < "2025-03-01"
                                             or infra["crypto_min_ts"] < "2025-03-01")
    infra["INFRA"] = bool(infra["dev_scored_sessions"] < 200 or infra["holdout_scored_sessions"] < 100
                          or infra["p0_dev_events"] < 300 or infra["p0_holdout_events"] < 100
                          or max(drop.values()) > 0.20 or infra["stk_names_with_beta_median_dev_session"] < 8
                          or infra["any_ts_before_2025_03_01"])
    c["infra"] = infra
    RES["counts"] = c
    # structural checks
    full = pd.read_parquet(os.path.join(out, "rows.parquet"), columns=["event_id", "symbol", "delay", "session",
                                                                       "split", "m_e", "t", "has_entry"])
    bad_sess = set(st[~st.good | (st.block == "warmup")].session)
    m = {"dup_rows": int(full.duplicated(["event_id", "symbol", "delay"]).sum()),
         "dup_shocks": int(ev.duplicated(["event_id"]).sum()),
         "rows_in_excluded_or_warmup_sessions": int(full.session.isin(bad_sess).sum()),
         "shocks_in_excluded_or_warmup_sessions": int(ev.session.isin(bad_sess).sum()),
         "placebo_in_excluded_or_warmup_sessions": int(pl.session.isin(bad_sess).sum()),
         "split_date_errors": int(((full.split == "dev") & ~full.session.between("2025-03-31", "2026-05-21")).sum()
                                  + ((full.split == "holdout") & ~full.session.between("2026-06-01", "2026-12-23")).sum()
                                  + ((full.split == "purge") & ~full.session.between("2026-05-22", "2026-05-29")).sum()),
         "earliest_shock_minute": B.hhmm(int(ev.t.min())), "latest_shock_minute": B.hhmm(int(ev.t.max())),
         "earliest_entry_delay2": B.hhmm(int(full.m_e[full.has_entry & (full.delay == 2)].min())),
         "earliest_entry_any_delay": B.hhmm(int(full.m_e[full.has_entry].min())),
         "entries_before_0950": int((full.has_entry & (full.m_e < 20)).sum()),
         "shocks_before_0950": int((ev.t < 20).sum()),
         "refractory_violations": int(sum((g.t.sort_values().diff().dropna() < B.REFRACT).sum()
                                          for _, g in ev.groupby(["def_id", "session"])))}
    for stem in ("shocks", "rows", "placebo", "placebo_minutes", "catalogue", "priors", "sigma"):
        dv = pd.read_parquet(os.path.join(out, f"{stem}_dev.parquet"), columns=["split"] + (
            ["parent_session"] if stem.startswith("placebo") else ["session"]))
        ho = pd.read_parquet(os.path.join(out, f"{stem}_holdout.parquet"), columns=["split"] + (
            ["parent_session"] if stem.startswith("placebo") else ["session"]))
        col = "parent_session" if stem.startswith("placebo") else "session"
        m[f"{stem}_dev_max_session"], m[f"{stem}_holdout_min_session"] = str(dv[col].max()), str(ho[col].min())
        m[f"{stem}_dev_only_dev"] = bool((dv.split == "dev").all() and dv[col].max() <= "2026-05-21")
    RES["structure"] = m


def check_crypto(out: str, W: dict) -> None:
    good, sess, spot, blk = W["good"], W["sess"], W["spot"], W["blk"]
    ev = pd.read_parquet(os.path.join(out, "shocks.parquet"))
    res: dict = {"duplicate_bars_dropped": int(spot["_dup"])}
    for sym, eq in (("BTC/USD", "IBIT"), ("ETH/USD", "ETHA")):
        cov, lag_rows = [], []
        for d in good:
            b = spot[sym].get(d)
            if b is None:
                cov.append((d, 0.0, np.nan))
                continue
            c = b["c"]
            cv = float(np.isfinite(c[20:385]).mean())
            cov.append((d, cv, float(np.nanmean(b["n"][20:385] == 0)) if cv else np.nan))
            if cv >= 0.99 and eq in sess[d].ix:
                e = sess[d].C[sess[d].ix[eq]]
                with np.errstate(invalid="ignore", divide="ignore"):
                    rc, re = np.diff(np.log(c)), np.diff(np.log(e))
                rec = {"session": d}
                for lag in (-2, -1, 0, 1, 2):          # corr(spot return at minute m + lag, fund return at m)
                    a = rc[20 + lag:384 + lag]
                    bb = re[20:384]
                    ok = np.isfinite(a) & np.isfinite(bb)
                    rec[lag] = float(np.corrcoef(a[ok], bb[ok])[0, 1]) if ok.sum() > 100 else np.nan
                lag_rows.append(rec)
        cv = pd.DataFrame(cov, columns=["session", "cov", "no_trade_share"])
        cv["block"] = cv.session.map(blk)
        lg = pd.DataFrame(lag_rows)
        # US clock: EDT (UTC-4) vs EST (UTC-5) sessions
        off = pd.to_datetime(lg.session).dt.tz_localize(B.ET).dt.strftime("%z")
        k = sym[:3].lower()
        res[k] = {
            "sessions_with_bars": int((cv["cov"] > 0).sum()), "good_sessions": len(good),
            "minutes_with_bar_0950_1554_median": float(cv["cov"].median()),
            "minutes_with_bar_mean": float(cv["cov"].mean()),
            "sessions_ge_95pct_by_block": cv[cv["cov"] >= 0.95].groupby("block").size().to_dict(),
            "sessions_lt_95pct_by_block": cv[cv["cov"] < 0.95].groupby("block").size().to_dict(),
            "sessions_lt_95pct_from_2025_09_16": cv[(cv["cov"] < 0.95) & (cv.session >= "2025-09-16")].session.tolist()[:20],
            "bars_with_no_trade_share_median": float(cv.no_trade_share.median()),
            "clock_check_sessions": int(len(lg)),
            "clock_check_median_corr_by_lag_minutes": {str(l): float(lg[l].median()) for l in (-2, -1, 0, 1, 2)},
            "clock_check_sessions_where_lag0_is_best": float((lg[[-2, -1, 0, 1, 2]].idxmax(axis=1) == 0).mean()),
            "clock_check_lag0_median_by_utc_offset": {o: float(g[0].median()) for o, g in lg.groupby(off.to_numpy())},
            "clock_check_lag0_best_share_by_utc_offset": {
                o: float((g[[-2, -1, 0, 1, 2]].idxmax(axis=1) == 0).mean()) for o, g in lg.groupby(off.to_numpy())},
            "clock_check_sessions_by_utc_offset": {o: int(len(g)) for o, g in lg.groupby(off.to_numpy())},
        }
    for def_id in ("IBIT_1m_K3", "IBIT_1m_K4", "IBIT_5m_K3", "ETHA_1m_K3"):
        x = ev[ev.def_id == def_id]
        rec = {}
        for el, g in x.groupby("spot_eligible"):
            rec["eligible" if el else "not_eligible"] = {
                "shocks": int(len(g)), "spot_bar_in_minute_t": float(g.spot_bar_t.mean()),
                "spot_bar_in_minute_t_minus_1": float(g.spot_bar_tm1.mean()),
                "spot_bar_t_built_from_quotes_no_trade": float((g.spot_n_t == 0).mean()),
                "spot_bar_t_flat_high_eq_low": float((g.spot_flat_t == 1).mean()),
                "confirmed": int(g.spot_confirm.sum()), "unconfirmed": int((~g.spot_confirm).sum())}
        rec["eligible_by_split"] = x[x.spot_eligible].groupby("split").spot_confirm.agg(["sum", "size"]) \
            .reset_index().to_dict("records")
        res[f"shock_minutes_{def_id}"] = rec
    # follower / trigger staleness at shock minutes (delay-2 rows, every definition)
    r = pd.read_parquet(os.path.join(out, "rows.parquet"), columns=["def_id", "group", "delay", "has_bar_t",
                                                                    "has_ref", "has_entry", "entry_late",
                                                                    "T_e_is_open", "S_e_is_open", "valid_5",
                                                                    "valid_15", "valid_30"])
    r = r[r.delay == 2]
    res["follower_rows_delay2"] = {
        "rows": int(len(r)), "no_bar_in_shock_minute": float((~r.has_bar_t).mean()),
        "no_reference_bar": float((~r.has_ref).mean()), "no_entry_bar_t2_or_t3": float((~r.has_entry).mean()),
        "entry_at_t3": float(r.entry_late.mean()), "trigger_entry_price_not_an_open": float((~r.T_e_is_open).mean()),
        "spy_entry_price_not_an_open": float((~r.S_e_is_open).mean()),
        "invalid_5": float((~r.valid_5).mean()), "invalid_15": float((~r.valid_15).mean()),
        "invalid_30": float((~r.valid_30).mean()),
        "invalid_15_by_group": (1 - r.groupby("group").valid_15.mean()).round(5).to_dict()}
    RES["crypto_and_stale"] = res


def check_stamps(out: str, W: dict) -> None:
    st, sess, good = W["st"], W["sess"], W["good"]
    metas = {s: json.load(open(os.path.join(out, "meta", f"{s}.json"))) for s in st.session}
    res = {"packs": len(metas),
           "first_bar_et_values": pd.Series([m["first_bar_et"] for m in metas.values()]).value_counts().to_dict(),
           "last_bar_et_values": pd.Series([m["last_bar_et"] for m in metas.values()]).value_counts().to_dict(),
           "bars_outside_0930_1559_et": int(sum(m["n_outside_rth"] for m in metas.values())),
           "bars_not_on_a_whole_minute": int(sum(m["n_not_on_minute"] for m in metas.values())),
           "duplicate_bars": int(sum(m["n_dup"] for m in metas.values())),
           "bad_price_bars": int(sum(m["n_badpx"] for m in metas.values())),
           "bars_read": int(sum(m["n_bars_raw"] for m in metas.values())),
           "utc_first_bar_hour_values": pd.Series([m["footer_min_utc"][11:16] for m in metas.values()])
           .value_counts().to_dict(),
           "half_days_last_bar": {s: metas[s]["last_bar_et"] for s, why in B.FIXED_EXCL.items()},
           "not_full_outside_fixed_list": st[(st.excluded == "not FULL")].session.tolist()}
    # bar START evidence: SPY's 09:30 bar carries the opening burst and the 15:59 bar the closing one; with
    # bar-END stamps the first bar would be stamped 09:31 and the last 16:00.
    rows = []
    for d in good:
        z = np.load(os.path.join(out, "bars", f"{d}.npz"), allow_pickle=False)
        syms = [str(s) for s in z["syms"]]
        v = z["V"][syms.index("SPY")].astype(float)
        off = pd.Timestamp(d).tz_localize(B.ET).strftime("%z")
        rows.append((d, off, v[0] > np.nanmedian(v[1:30]), v[389] > np.nanmedian(v[360:389]),
                     int(np.nanargmax(v[300:])) + 300 == 389))
    x = pd.DataFrame(rows, columns=["session", "utc_offset", "open_burst", "close_burst", "close_is_max_after_1430"])
    # half-days: the packs still carry thin bars to 15:59, so the test is SPY's share of volume after 13:00
    hd = {}
    for d in st.session:
        z = np.load(os.path.join(out, "bars", f"{d}.npz"), allow_pickle=False)
        syms = [str(s) for s in z["syms"]]
        v = np.nan_to_num(z["V"][syms.index("SPY")].astype(float))
        hd[d] = float(v[210:].sum() / max(v.sum(), 1.0))
    res["spy_volume_share_after_1300_fixed_exclusions"] = {s: round(hd[s], 4) for s in B.FIXED_EXCL}
    res["spy_volume_share_after_1300_good_sessions_min"] = float(min(hd[d] for d in good))
    res["good_sessions_that_look_like_half_days_share_lt_10pct"] = sorted(d for d in good if hd[d] < 0.10)
    res["spy_0930_bar_volume_above_median_of_next_29"] = {o: [int(g.open_burst.sum()), int(len(g))]
                                                          for o, g in x.groupby("utc_offset")}
    res["spy_1559_bar_volume_above_median_of_prior_29"] = {o: [int(g.close_burst.sum()), int(len(g))]
                                                           for o, g in x.groupby("utc_offset")}
    res["spy_1559_bar_is_largest_after_1430"] = {o: [int(g.close_is_max_after_1430.sum()), int(len(g))]
                                                 for o, g in x.groupby("utc_offset")}
    res["bar_start_convention"] = bool(set(res["first_bar_et_values"]) == {"09:30:00"}
                                       and res["bars_outside_0930_1559_et"] == 0
                                       and x.open_burst.mean() > 0.95 and x.close_burst.mean() > 0.95)
    RES["stamps"] = res


def check_adjust_and_catalogue(out: str, W: dict) -> None:
    daily, good = W["daily"], W["good"]
    listed = sorted(set(B.KEEP))
    d = daily[daily.symbol.isin(listed)].sort_values(["symbol", "session"])
    d["pc"] = d.groupby("symbol").close.shift()
    d["gap"] = np.log(d.open / d.pc)
    big = d[d.gap.abs() > 0.25]
    RES["split_adjustment"] = {"listed_symbol_sessions": int(len(d)),
                               "overnight_gaps_gt_25pct": big[["symbol", "session"]].assign(
                                   gap_pct=(np.exp(big.gap) - 1).round(3) * 100).to_dict("records"),
                               "overnight_gaps_gt_15pct": int((d.gap.abs() > np.log(1.15)).sum())}
    mv = pd.read_csv(os.path.join(B.ROOT, "research", "bdi", "moves", "moves.csv"))
    mv = mv[mv["set"] == "all"]
    for stem, key in (("catalogue", "catalogue"), ("catalogue_alt75", "catalogue_alt75_exploratory")):
        cat = pd.read_parquet(os.path.join(out, f"{stem}.parquet"))
        top = cat[cat.top25]
        rows = []
        for (dd, side), g in mv.groupby(["date", "side"]):
            t = top[(top.session == dd) & (top.side == side)]
            if len(t):
                rows.append({"session": dd, "shared": len(set(g.symbol) & set(t.symbol)), "rebuilt": len(t)})
        r = pd.DataFrame(rows)
        ps = r.groupby("session")[["shared", "rebuilt"]].sum()
        share = ps.shared / ps.rebuilt
        mv2 = mv[mv.decision >= "09:50"]
        sh2 = []
        for (dd, side), g in mv2.groupby(["date", "side"]):
            t = top[(top.session == dd) & (top.side == side)]
            if len(t) and len(g):
                sh2.append(len(set(g.symbol) & set(t.symbol)) / len(g))
        tp = top.groupby(["session", "side"]).size()
        RES[key] = {"stored_all_set_sessions": int(mv.date.nunique()), "shared_sessions": int(len(ps)),
                    "share_of_rebuilt_top25_names_in_stored_all_set": float(ps.shared.sum() / ps.rebuilt.sum()),
                    "per_session_share_min": float(share.min()), "per_session_share_median": float(share.median()),
                    "share_of_stored_rows_decided_from_0950_found_in_rebuilt": float(np.mean(sh2)),
                    "stored_rows_decided_before_0950_share": float((mv.decision < "09:50").mean()),
                    "catalogue_sessions": int(cat.session.nunique()),
                    "top25_rows_per_session_side_min": int(tp.min()),
                    "universe_names_per_session_median": float(cat.groupby(["session", "side"]).n_universe.first().median()),
                    "listed_names_in_top25_rows_by_split": top[top.listed].groupby("split").size().to_dict(),
                    "listed_names_in_top25_sessions_by_split": top[top.listed].groupby("split").session.nunique().to_dict(),
                    "pass_60pct": bool(ps.shared.sum() / ps.rebuilt.sum() >= 0.60)}
    # why the rebuilt universe is smaller: dollar volume summed from 1-minute bars vs the stored daily figure
    feat = B.daily_features(daily[daily.session >= "2026-09-01"])
    m = mv.merge(feat, left_on=["date", "symbol"], right_on=["session", "symbol"], how="inner")
    ratio = (m.adv20 / 1e6 / m.adv_musd).dropna()
    RES["catalogue"]["minute_built_adv_over_stored_adv"] = {"rows": int(len(ratio)), "median": float(ratio.median()),
                                                            "p25": float(ratio.quantile(0.25)),
                                                            "p75": float(ratio.quantile(0.75))}
    RES["catalogue"]["stored_rows_below_95M_on_minute_built_adv_share"] = float((m.adv20 < B.ADV_CAT).mean())


def file_hashes(out: str) -> None:
    h = {}
    for stem in ("shocks", "rows", "placebo", "placebo_minutes", "catalogue", "catalogue_alt75", "priors", "sigma"):
        for suf in ("", "_dev", "_holdout"):
            p = os.path.join(out, f"{stem}{suf}.parquet")
            md = pq.ParquetFile(p).metadata
            h[f"{stem}{suf}.parquet"] = {"rows": md.num_rows, "columns": md.num_columns,
                                         "sha256_12": hashlib.sha256(open(p, "rb").read()).hexdigest()[:12]}
    h["sessions.csv"] = {"rows": sum(1 for _ in open(os.path.join(out, "sessions.csv"))) - 1,
                         "sha256_12": hashlib.sha256(open(os.path.join(out, "sessions.csv"), "rb").read()).hexdigest()[:12]}
    for f in ("build_kh03.py", "check_build.py"):
        h[f"code/{f}"] = {"sha256": hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()}
    RES["files"] = h


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip", default="")
    a = ap.parse_args()
    out = a.out
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    good, sess, stats, daily = B.load_world(out, st)
    dfl = B.dfeat_lookup(B.daily_features(daily))
    blk, tier = dict(zip(st.session, st.block)), dict(zip(st.session, st.tier))
    priors, shocks = {}, {}
    for i, d in enumerate(good):
        P = B.build_priors(good, stats, dfl, i)
        if P is not None:
            priors[d], shocks[d] = P, B.session_shocks(sess[d], P)
    W = {"good": good, "sess": sess, "stats": stats, "daily": daily, "st": st, "priors": priors, "shocks": shocks,
         "spot": B.load_crypto(out, good), "etb": B.load_etb(), "blk": blk, "tier": tier}
    for name, fn in (("counts", check_counts), ("stamps", check_stamps), ("crypto", check_crypto),
                     ("misc", check_adjust_and_catalogue), ("lookahead", check_lookahead), ("indep", check_indep)):
        if name in a.skip.split(","):
            continue
        B.log(f"check: {name}")
        fn(out, W)
    file_hashes(out)
    RES["note"] = "counts, shares and numerical differences only; no forward-return statistic is computed here"
    json.dump(RES, open(os.path.join(out, "check_build.json"), "w"), indent=1, default=str)
    B.log("check: written")
    brief = {"lookahead_pass": RES.get("lookahead", {}).get("pass"), "indep_pass": RES.get("independent", {}).get("pass"),
             "indep_max_rel_diff": RES.get("independent", {}).get("max_rel_diff"),
             "INFRA": RES.get("counts", {}).get("infra", {}).get("INFRA"),
             "catalogue_pass": RES.get("catalogue", {}).get("pass_60pct"),
             "bar_start": RES.get("stamps", {}).get("bar_start_convention")}
    print(json.dumps(brief))


if __name__ == "__main__":
    main()
