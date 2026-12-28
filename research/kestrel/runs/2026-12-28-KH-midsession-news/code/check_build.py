#!/usr/bin/env python3
"""KH-02 build checks (task step 4).  Educational only - not financial advice.

Counts and pass / fail only: no forward-return statistic is printed.

  1 perturb     for sampled sessions and EVERY event window in them: change every bar at / after the decision
                minute (H, L, C, V of all bars m >= m_d; O of every bar after the row's entry bar, SPY's opens
                m_d..m_d+4 excepted because they are the SPY price at a row's own entry minute; 10% of the bars
                from m_d + 5 deleted) and rebuild the window frame -> every FEATURE column must be identical,
                the control matching must be identical, and the outcome columns must move.
  2 recompute   3 random event rows + 1 control row recomputed from RE-DOWNLOADED raw packs with separate
                (pandas, loop) code: daily features, beta, prices, X / D / R, carry, fwd90, T1.
  3 costs       the vectorised LR8 cost against mcf.costs.lot_costs.
  4 tables      duplicates, split hygiene, excluded sessions, controls' cleanliness, earliest decision.
  5 splits      split-adjustment sanity (internal consistency): a session's last 1-minute close against the
                NEXT session's prior daily close; decision price against the prior close.
  6 counts      rows by month / class / split; stamp minutes.
  7 catalogue   rebuilt top-25 lists against research/bdi/moves/moves.csv (set `all`) on the shared sessions.

Usage: check_build.py --out DIR [--n-perturb 8] [--seed 20261228]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_events as B  # noqa: E402

RES: dict = {}


def perturb_bars(z: dict, S: B.Sess, m_d: int, rng) -> dict:
    """A copy of the session's bars with everything after the decision changed."""
    syms = z["syms"].astype(str)
    out = {k: z[k].astype(float).copy() for k in ("O", "H", "L", "C", "V")}
    out["syms"] = z["syms"]
    n = len(syms)
    pres = ~np.isnan(out["C"])
    sub = pres[:, m_d:m_d + 5]
    m_ent = np.where(sub.any(axis=1), m_d + sub.argmax(axis=1), B.NMIN)
    mm = np.arange(B.NMIN)[None, :]
    after = mm >= m_d
    for k in ("H", "L", "C", "V"):
        f = np.exp(rng.normal(0, 0.05, size=(n, B.NMIN)))
        out[k] = np.where(after, out[k] * f, out[k])
    f = np.exp(rng.normal(0, 0.05, size=(n, B.NMIN)))
    out["O"] = np.where(mm > m_ent[:, None], out["O"] * f, out["O"])
    # A row's information time is the OPEN of its own entry bar m_ent (m_d <= m_ent <= m_d + 4, PREREG P_dec
    # rule); SPY's open at that same minute is used as SPY_dec, so SPY's opens m_d..m_d+4 stay as they are
    # (SPY's H / L / C from m_d on and its later opens are changed like every other symbol's).
    i_spy = int(np.flatnonzero(syms == "SPY")[0])
    out["O"][i_spy, m_d:m_d + 5] = z["O"][i_spy, m_d:m_d + 5]
    kill = (mm >= m_d + 5) & (rng.random((n, B.NMIN)) < 0.10)
    for k in ("O", "H", "L", "C"):
        out[k][kill] = np.nan
    out["V"][kill] = 0.0
    return out


def check_perturb(out: str, n_sess: int, seed: int) -> None:
    rng = np.random.default_rng(seed)
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    ev = pd.read_parquet(os.path.join(out, "events.parquet"), columns=["session", "symbol", "m_s", "m_d0", "delay",
                                                                      "event_id"])
    sess = sorted(ev.session.unique())
    pick = sorted(rng.choice(sess, size=min(n_sess, len(sess)), replace=False))
    U = B.load_classes()
    n_win = n_rows = n_feat_bad = n_match_bad = 0
    out_changed = []
    for s in pick:
        day = dt.date.fromisoformat(s)
        z = dict(np.load(os.path.join(out, "bars", f"{s}.npz"), allow_pickle=False))
        S0 = B.Sess(out, day, U, z)
        e = ev[ev.session == s]
        for (m_s, m_d0, delay), ge in e.groupby(["m_s", "m_d0", "delay"]):
            W0 = B.window_frame(S0, int(m_s), int(m_d0), int(delay))
            S1 = B.Sess(out, day, U, perturb_bars(z, S0, int(m_d0) + int(delay), rng))
            W1 = B.window_frame(S1, int(m_s), int(m_d0), int(delay))
            n_win += 1
            n_rows += len(W0)
            if len(W0) != len(W1) or not (W0.symbol.to_numpy() == W1.symbol.to_numpy()).all():
                n_feat_bad += 1
                continue
            for c in B.FEATURE_COLS:
                a, b = W0[c].to_numpy(), W1[c].to_numpy()
                same = (a == b) | ((a != a) & (b != b)) if a.dtype.kind == "f" else (a == b)
                if not same.all():
                    n_feat_bad += 1
                    print("FEATURE CHANGED", s, m_s, m_d0, delay, c, int((~same).sum()))
            a, b = W0["adj_60"].to_numpy(), W1["adj_60"].to_numpy()
            out_changed.append(float(np.mean(a != b)))
            elig = (W0.in_u & (W0.dv_terc >= 0)).to_numpy()
            for sym in ge.symbol:
                if sym in set(W0.symbol):
                    r0 = W0[W0.symbol == sym].iloc[0]
                    r1 = W1[W1.symbol == sym].iloc[0]
                    if r0.side == 0:
                        continue
                    i0 = B.match_controls(r0, W0, elig, False)
                    i1 = B.match_controls(r1, W1, elig, False)
                    if list(i0) != list(i1):
                        n_match_bad += 1
    RES["perturb"] = {"sessions": [str(x) for x in pick], "windows": n_win, "rows_compared": n_rows,
                      "feature_columns": len(B.FEATURE_COLS), "feature_mismatches": n_feat_bad,
                      "matching_mismatches": n_match_bad,
                      "share_of_rows_whose_60m_outcome_changed_min": float(min(out_changed)),
                      "pass": n_feat_bad == 0 and n_match_bad == 0 and min(out_changed) > 0.95}
    del st


# -------------------------------------------------------------------------------- independent recomputation
def indep_row(out: str, assets: dict, row, tmp: str) -> dict:
    """Recompute one table row from re-downloaded raw packs.  Separate code path: pandas frames + loops."""
    from mcf.features import atr as sys_atr
    day = dt.date.fromisoformat(row.session)
    p1d = B.download(assets, "1day", day, os.path.join(tmp, f"1day-{day}.parquet"))
    assert B.footer_min_date(p1d) >= B.FOOTER_MIN
    p1m = B.download(assets, "1min", day, os.path.join(tmp, f"1min-{day}.parquet"))
    d = pd.read_parquet(p1d)
    d["date"] = d.ts.dt.tz_convert("America/New_York").dt.date
    d = d[d.date < day]
    g = d[d.symbol == row.symbol].sort_values("date").set_index("date")
    sp = d[d.symbol == "SPY"].sort_values("date").set_index("date")
    prev_close = float(g.close.iloc[-1])
    atr14 = float(sys_atr(g.tail(30), 14).iloc[-1])
    dv = float((g.close * g.volume).tail(20).median())
    r = pd.concat([g.close.pct_change().rename("y"), sp.close.pct_change().rename("x")], axis=1).dropna()
    beta = float(np.polyfit(r.x.to_numpy(), r.y.to_numpy(), 1)[0]) if len(r) >= 30 else 1.0
    beta = min(2.5, max(0.2, beta)) if len(r) >= 30 else 1.0
    m = pd.read_parquet(p1m)
    m = m[m.symbol.isin([row.symbol, "SPY"])].copy()
    et = m.ts.dt.tz_convert("America/New_York")
    m["m"] = et.dt.hour * 60 + et.dt.minute - 570
    b = m[m.symbol == row.symbol].set_index("m").sort_index()
    s = m[m.symbol == "SPY"].set_index("m").sort_index()
    os.remove(p1d)
    os.remove(p1m)
    c_et = pd.Timestamp(row.created_at).tz_convert("America/New_York")
    sec = (c_et - c_et.normalize()).total_seconds() - 570 * 60
    m_s = int(sec // 60)
    m_d = int(np.ceil((sec + 60) / 60)) + int(row.delay)

    def last_close(fr, k):
        x = fr[fr.index <= k]
        return float(x.close.iloc[-1]) if len(x) else None

    ent = b[(b.index >= m_d) & (b.index <= m_d + 4)]
    m_ent = int(ent.index[0])
    p_dec = float(ent.open.iloc[0])
    p_s = last_close(b, m_s - 1)
    p_0 = last_close(b, m_s - 36)
    used_open = p_0 is None
    if used_open:
        p_0 = float(b.open.iloc[0])
    spy_0 = float(s.open.iloc[0]) if (used_open or m_s - 36 < 0) else last_close(s, m_s - 36)
    spy_s = last_close(s, m_s - 1)
    spy_dec = float(s.open.loc[m_ent])
    k = p_dec / atr14
    X = (np.log(p_dec / p_0) - beta * np.log(spy_dec / spy_0)) * k
    D = (np.log(p_s / p_0) - beta * np.log(spy_s / spy_0)) * k
    R = (np.log(p_dec / p_s) - beta * np.log(spy_dec / spy_s)) * k
    side = float(np.sign(X))
    res = {"prev_close": prev_close, "atr14": atr14, "dv_med20": dv, "beta": beta, "m_s": m_s, "m_d": m_d,
           "m_ent": m_ent, "p_dec": p_dec, "p_0": p_0, "p_s": p_s, "X": X, "D": D, "R": R, "side": side}
    for h, mins in B.HORIZONS:
        kk = 384 if mins is None else min(m_d + mins - 1, 384)
        ph, sh = last_close(b, kk), last_close(s, kk)
        res[f"raw_{h}"] = side * np.log(ph / p_dec)
        res[f"adj_{h}"] = side * (np.log(ph / p_dec) - beta * np.log(sh / spy_dec))
        res[f"adj_atr_{h}"] = res[f"adj_{h}"] * k
    w = b[(b.index >= m_ent) & (b.index <= min(m_d + 89, 384))]
    res["fwd90_up_atr"] = (float(w.high.max()) - p_dec) / atr14
    res["fwd90_dn_atr"] = (p_dec - float(w.low.min())) / atr14
    # T1, 60 minutes, bar by bar
    one_r = 0.25 * atr14
    stop = p_dec - side * one_r
    exit_px, stopped = None, False
    for mm, bar in b[(b.index >= m_ent) & (b.index <= min(m_d + 59, 384))].iterrows():
        if side > 0 and bar.low <= stop:
            exit_px, stopped = min(bar.open, stop), True
            break
        if side < 0 and bar.high >= stop:
            exit_px, stopped = max(bar.open, stop), True
            break
    if not stopped:
        exit_px = last_close(b, min(m_d + 59, 384))
    cost = 2 * (0.01 + 1e-4 * p_dec) + 1.4e-4 * p_dec + (max(0.02, 4e-4 * exit_px) if stopped else 0.0)
    res["t1_gross_R_60"] = side * (exit_px - p_dec) / one_r
    res["t1_R_60"] = (side * (exit_px - p_dec) - cost) / one_r
    res["t1_stopped_60"] = float(stopped)
    return res


def check_recompute(out: str, seed: int) -> None:
    rng = np.random.default_rng(seed + 1)
    assets = B.list_assets(out)
    ev = pd.read_parquet(os.path.join(out, "events.parquet"))
    ct = pd.read_parquet(os.path.join(out, "controls.parquet"))
    picks = [ev[(ev.split == "dev") & (ev.delay == 0)].sample(2, random_state=int(rng.integers(1 << 30))),
             ev[(ev.split == "holdout") & (ev.delay == 5)].sample(1, random_state=int(rng.integers(1 << 30)))]
    crow = ct[(ct.split == "dev") & (ct.variant == "P") & (ct.delay == 0)].sample(
        1, random_state=int(rng.integers(1 << 30)))
    crow = crow.merge(ev[ev.delay == 0][["event_id", "created_at"]], on="event_id")
    rows = pd.concat(picks + [crow], ignore_index=True)
    tmp = os.path.join(out, "raw", "check")
    os.makedirs(tmp, exist_ok=True)
    worst, detail = 0.0, []
    for r in rows.itertuples():
        ind = indep_row(out, assets, r, tmp)
        diffs = {}
        for k, v in ind.items():
            tv = float(getattr(r, k))
            diffs[k] = abs(tv - v) / max(1.0, abs(v)) if k in ("dv_med20",) else abs(tv - v)
        mx = max(diffs.values())
        worst = max(worst, mx)
        detail.append({"session": r.session, "symbol": r.symbol, "delay": int(r.delay),
                       "kind": "control" if isinstance(getattr(r, "variant", None), str) else "event",
                       "fields_compared": len(diffs), "max_abs_diff": mx, "worst_field": max(diffs, key=diffs.get)})
    RES["recompute"] = {"rows": detail, "max_abs_diff": worst, "pass": worst < 1e-6}


def check_costs(out: str) -> None:
    from mcf.costs import lot_costs
    m = B._cost_model()
    worst = 0.0
    for p in (5.5, 12.34, 48.0, 99.99, 100.01, 250.0, 1234.5):
        for day in (dt.date(2026, 5, 13), dt.date(2026, 12, 23)):
            for side in (1, -1):
                ref = lot_costs(side, p, 100, [(100, p, "timestop")], None, day, m)["total"] / 100
                worst = max(worst, abs(ref - float(B.lr8_cost_per_share(np.array([p]), day)[0])))
    RES["costs"] = {"max_abs_diff_per_share_vs_mcf_costs_lot_costs": worst, "pass": worst < 1e-12,
                    "lr8_strict_formula": "2 x ($0.01 + 1 bp) + 1.4 bp, per share at the decision price"}


def check_tables(out: str) -> None:
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    ev = pd.read_parquet(os.path.join(out, "events.parquet"))
    ct = pd.read_parquet(os.path.join(out, "controls.parquet"))
    t = {}
    t["event_dups"] = int(ev.duplicated(["event_id", "delay"]).sum())
    t["event_symbol_session_dups"] = int(ev.duplicated(["symbol", "session", "delay"]).sum())
    t["control_dups"] = int(ct.duplicated(["event_id", "delay", "variant", "symbol"]).sum())
    t["control_is_event_symbol"] = int((ct.symbol == ct.event_symbol).sum())
    t["control_P_with_item_that_day"] = int(((ct.variant != "S4") & (ct.n_tag_day > 0)).sum())
    t["control_S4_with_item_before_md"] = int(((ct.variant == "S4") & (ct.n_tag_to_md > 0)).sum())
    t["control_earnings"] = int(ct.is_earn.sum())
    t["control_not_feed_covered"] = int((~ct.feed_cov).sum())
    t["control_not_in_U"] = int((~ct.in_u).sum())
    k = ct.merge(ev[["event_id", "delay", "side", "absX", "dv_terc", "atr_terc", "m_s", "m_d", "session"]],
                 on=["event_id", "delay"], suffixes=("", "_e"))
    ratio = k.absX / k.absX_e
    t["control_rule_violations"] = int(((k.side != k.side_e) | (ratio < 0.8) | (ratio > 1.25)
                                        | (k.dv_terc != k.dv_terc_e) | (k.atr_terc != k.atr_terc_e)
                                        | (k.m_s != k.m_s_e) | (k.m_d != k.m_d_e) | (k.session != k.session_e)).sum())
    t["control_rank_gt5"] = int((ct.ctrl_rank > 5).sum())
    n_c = ct[ct.variant == "P"].groupby(["event_id", "delay"]).size()
    e2 = ev.set_index(["event_id", "delay"])
    t["n_ctrl_P_mismatch"] = int((e2.n_ctrl_P.reindex(n_c.index) != n_c).sum())
    bad = set(st.session[~st.scored & (st.split != "purge")]) | set(st.session[st.excluded.isin(
        ["half-day", "short pack", "not FULL", "not NEWS-OK", "warm-up"])])
    t["rows_in_excluded_sessions"] = int(ev.session.isin(bad).sum() + ct.session.isin(bad).sum())
    t["split_date_errors"] = int(((ev.split == "dev") & ~ev.session.between("2026-05-13", "2026-09-30")).sum()
                                 + ((ev.split == "holdout") & ~ev.session.between("2026-10-06", "2026-12-24")).sum()
                                 + ((ev.split == "purge") & ~ev.session.between("2026-10-01", "2026-10-05")).sum())
    for stem in ("events", "controls", "catalogue", "pool"):
        a = pd.read_parquet(os.path.join(out, f"{stem}_dev.parquet"), columns=["session", "split"])
        b = pd.read_parquet(os.path.join(out, f"{stem}_holdout.parquet"), columns=["session", "split"])
        t[f"{stem}_dev_max_session"] = a.session.max()
        t[f"{stem}_holdout_min_session"] = b.session.min()
        t[f"{stem}_copy_split_errors"] = int((a.split != "dev").sum() + (b.split != "holdout").sum()
                                             + (a.session > "2026-09-30").sum() + (b.session < "2026-10-06").sum())
    t["earliest_created_et"] = ev.created_et.min()
    t["latest_created_et"] = ev.created_et.max()
    t["earliest_decision_minute"] = int(ev.m_d.min())          # 20 = 09:50
    t["entries_before_0950"] = int((ev.m_ent < 20).sum() + (ct.m_ent < 20).sum())
    t["events_60m_window_capped_at_1554"] = int((ev.mins_avail < 60).sum())
    t["event_side_zero"] = int((ev.side == 0).sum())
    t["nan_X"] = int(ev.X.isna().sum() + ct.X.isna().sum())
    t["nan_adj_60"] = int(ev.adj_60.isna().sum() + ct.adj_60.isna().sum())
    # UTC -> ET across the November DST change: every stamp inside 09:50-15:00 ET on its own session date
    loc = pd.to_datetime(ev.created_at, utc=True).dt.tz_convert("America/New_York")
    t["dst_errors"] = int((loc.dt.strftime("%Y-%m-%d") != ev.session).sum()
                          + ((loc.dt.hour * 60 + loc.dt.minute - 570) != ev.m_s).sum())
    zero_keys = [k for k in t if isinstance(t[k], int) and k not in ("earliest_decision_minute",
                                                                     "events_60m_window_capped_at_1554")]
    t["pass"] = all(t[k] == 0 for k in zero_keys) and t["earliest_decision_minute"] >= 20
    RES["tables"] = t


def check_splits(out: str) -> None:
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    ss = [s for s in st.session if os.path.exists(os.path.join(out, "symsum", f"{s}.parquet"))]
    n_cmp = n_5pct = n_20pct = 0
    for a, b in zip(ss[:-1], ss[1:]):
        if st.loc[st.session == b, "prev_session"].iloc[0] != a:
            continue
        x = pd.read_parquet(os.path.join(out, "symsum", f"{a}.parquet"), columns=["symbol", "last_close", "m_last"])
        y = pd.read_parquet(os.path.join(out, "daily", f"{b}.parquet"),
                            columns=["symbol", "prev_close", "last_daily_date"])
        y = y[y.last_daily_date == pd.Timestamp(a)]
        k = x[x.m_last >= 385].merge(y, on="symbol")
        r = np.abs(np.log(k.last_close / k.prev_close))
        n_cmp += len(k)
        n_5pct += int((r > 0.05).sum())
        n_20pct += int((r > 0.20).sum())
    ev = pd.read_parquet(os.path.join(out, "events.parquet"), columns=["ln_from_prev_close", "delay"])
    RES["split_adjust"] = {"symbol_sessions_compared": n_cmp, "last_1min_close_vs_next_prior_daily_close_gt5pct": n_5pct,
                           "gt20pct": n_20pct,
                           "events_abs_move_from_prior_close_gt_ln1.5": int((ev.ln_from_prev_close.abs()
                                                                            > np.log(1.5)).sum()),
                           "note": "bars are split-adjusted as of the pull date; internal consistency only",
                           "pass": n_cmp > 0 and n_20pct / max(n_cmp, 1) < 0.001}


def check_counts(out: str) -> None:
    st = pd.read_csv(os.path.join(out, "sessions.csv"))
    ev = pd.read_parquet(os.path.join(out, "events.parquet"))
    ct = pd.read_parquet(os.path.join(out, "controls.parquet"), columns=["split", "delay", "variant", "event_id",
                                                                         "session", "symbol"])
    e0 = ev[ev.delay == 0]
    c = {"sessions": st.groupby(["split", "excluded"]).size().rename("n").reset_index().to_dict("records"),
         "scored_sessions": st[st.scored].groupby("split").size().to_dict(),
         "events_by_split_delay": ev.groupby(["split", "delay"]).size().rename("n").reset_index().to_dict("records"),
         "events_d0_by_split": e0.split.value_counts().to_dict(),
         "events_d0_sessions_by_split": e0.groupby("split").session.nunique().to_dict(),
         "events_d0_nonearn_absX_ge_010": e0[~e0.is_earn & (e0.absX >= 0.10)].split.value_counts().to_dict(),
         "events_d0_nonearn_absX_ge_010_matched": e0[~e0.is_earn & (e0.absX >= 0.10) & (e0.n_ctrl_P > 0)]
         .split.value_counts().to_dict(),
         "events_d0_nonearn_absX_ge_020_matched": e0[~e0.is_earn & (e0.absX >= 0.20) & (e0.n_ctrl_P > 0)]
         .split.value_counts().to_dict(),
         "events_d0_earn": e0[e0.is_earn].split.value_counts().to_dict(),
         "controls_by_split_variant_delay": ct.groupby(["split", "variant", "delay"]).size().rename("n")
         .reset_index().to_dict("records"),
         "events_d0_by_month": e0.groupby(e0.session.str[:7]).size().to_dict(),
         "events_d0_by_class": e0.groupby(["split", "hclass"]).size().unstack(0).fillna(0).astype(int)
         .to_dict("index"),
         "events_d0_p0_by_class": e0[~e0.is_earn & (e0.absX >= 0.10) & (e0.n_ctrl_P > 0)]
         .groupby(["split", "hclass"]).size().unstack(0).fillna(0).astype(int).to_dict("index"),
         "events_d0_by_stamp_halfhour": e0.groupby(e0.created_et.str[:2] + ":" + np.where(
             e0.created_et.str[3:5].astype(int) < 30, "00", "30")).size().to_dict(),
         "events_d0_side": e0.groupby(["split", "side"]).size().rename("n").reset_index().to_dict("records"),
         "events_d0_short_etb": int(((e0.side < 0) & e0.etb).sum()),
         "unmatched_share_p0": {sp: float(1 - ((g.n_ctrl_P > 0).mean())) for sp, g in
                                e0[~e0.is_earn & (e0.absX >= 0.10)].groupby("split")},
         "n_ctrl_P_distribution_p0": e0[~e0.is_earn & (e0.absX >= 0.10)].n_ctrl_P.value_counts().sort_index()
         .to_dict()}
    RES["counts"] = c


def check_catalogue(out: str) -> None:
    cat = pd.read_parquet(os.path.join(out, "catalogue.parquet"))
    mv = pd.read_csv(os.path.join(B.ROOT, "research", "bdi", "moves", "moves.csv"))
    mv = mv[mv["set"] == "all"]
    top = cat[cat.top25]
    rows = []
    for (d, side), g in mv.groupby(["date", "side"]):
        t = top[(top.session == d) & (top.side == side)]
        if not len(t):
            continue
        rows.append({"session": d, "side": side, "stored": len(g), "rebuilt": len(t),
                     "shared": len(set(g.symbol) & set(t.symbol))})
    r = pd.DataFrame(rows)
    per_sess = r.groupby("session")[["shared", "rebuilt"]].sum()
    share = per_sess.shared / per_sess.rebuilt
    # like-for-like: stored rows whose decision is at / after 09:50
    mv2 = mv[mv.decision >= "09:50"]
    sh2 = []
    for (d, side), g in mv2.groupby(["date", "side"]):
        t = top[(top.session == d) & (top.side == side)]
        if len(t) and len(g):
            sh2.append(len(set(g.symbol) & set(t.symbol)) / len(g))
    RES["catalogue"] = {"stored_sessions": int(mv.date.nunique()), "shared_sessions": int(len(per_sess)),
                        "share_of_rebuilt_names_in_stored_all_set": float(per_sess.shared.sum() / per_sess.rebuilt.sum()),
                        "per_session_share_min": float(share.min()), "per_session_share_median": float(share.median()),
                        "share_of_stored_rows_decided_from_0950_found_in_rebuilt": float(np.mean(sh2)) if sh2 else None,
                        "stored_rows_decided_before_0950_share": float((mv.decision < "09:50").mean()),
                        "catalogue_sessions": int(cat.session.nunique()),
                        "top25_rows_per_session_side_min": int(top.groupby(["session", "side"]).size().min()),
                        "universe_names_per_session_median": float(cat.groupby("session").symbol.nunique().median()),
                        "pass_60pct": bool(per_sess.shared.sum() / per_sess.rebuilt.sum() >= 0.60)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--n-perturb", type=int, default=8)
    ap.add_argument("--seed", type=int, default=20261228)
    ap.add_argument("--skip", default="")
    a = ap.parse_args()
    steps = [("costs", lambda: check_costs(a.out)), ("tables", lambda: check_tables(a.out)),
             ("splits", lambda: check_splits(a.out)), ("counts", lambda: check_counts(a.out)),
             ("catalogue", lambda: check_catalogue(a.out)),
             ("perturb", lambda: check_perturb(a.out, a.n_perturb, a.seed)),
             ("recompute", lambda: check_recompute(a.out, a.seed))]
    for name, fn in steps:
        if name in a.skip.split(","):
            continue
        fn()
        print(f"== {name}: done", flush=True)
    json.dump(RES, open(os.path.join(a.out, "meta", "check_build.json"), "w"), indent=1, default=str)
    print(json.dumps(RES, indent=1, default=str))


if __name__ == "__main__":
    main()
