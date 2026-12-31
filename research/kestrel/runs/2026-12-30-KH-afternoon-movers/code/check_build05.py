# Educational only — not financial advice
"""Educational only — not financial advice

KH-05 build checks -> <out>/check_build.json (copied to the run folder's build/).

Prints / writes COUNTS, shares of missing data and numerical differences only - never an outcome statistic (no
mean of a move, no membership rate by feature or flag, no recall, no R).

  counts     sessions by block, list sizes, dropped-row shares vs the PREREG INFRA floors; tier seam; hist_gap
  structure  duplicates, split dates, clock (no entry before 12:01, labels from bars >= 12:00), LR8 = mcf.costs,
             percentile ranks and the half-spread lookup recomputed with separate code, sha256
  seam       re-downloaded packs: (a) every bar starting >= 12:00 REMOVED, (b) removed for half of the names and
             CHANGED for the other half, every later session cut -> no feature column may change;
             (c) every bar starting < 12:00 removed except the decision reference -> no label may change
  indep      recompute sample rows and whole lists from re-downloaded packs with separate, plain pandas / loop code
  dead       names eligible early and gone from the late packs (survivorship)
  overlap    stored Live Move Hunt catalogue rows decided at or after 12:00 vs the rebuilt afternoon list (names only)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh05 as B  # noqa: E402
import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location("check_build_kh04", os.path.join(B.K4DIR, "code", "check_build.py"))
C4 = importlib.util.module_from_spec(_spec)      # KH-04's checks: sha, n_diff, read_pack_plain, plain_daily
_spec.loader.exec_module(C4)

B4, K3 = B.B4, B.K3
RES: dict = {}
log = B.log
sha, n_diff = C4.sha, C4.n_diff
TARGETS = ["y", "y_up", "y_dn", "y_pct", "y95", "y_net", "wd_y", "aft_rank_u", "aft_rank_d", "carried", "fresh"]


# ----------------------------------------------------------------------------------------------------------
def check_counts(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    bc = json.load(open(os.path.join(out, "build_counts.json")))["counts"]
    sc = u[u.split.isin(["dev", "holdout"])]
    per = sc.groupby(["split", "dev_part", "tier", "session"], sort=False).agg(
        n_E12=("symbol", "size"), n_up=("y_up", "sum"), n_dn=("y_dn", "sum"), n_y=("y", "sum"),
        n_pu=("y_pct_up", "sum"), n_pd=("y_pct_dn", "sum"), n_nu=("y_net_up", "sum"), n_nd=("y_net_dn", "sum"),
        n_95u=("y95_up", "sum"), n_95d=("y95_dn", "sum"), n_amu=("am_up", "sum"), n_amd=("am_dn", "sum"),
        n_wu=("wd_up", "sum"), n_wd=("wd_dn", "sum"), n_fresh=("fresh", "sum")).reset_index()
    blocks = st[st.good].groupby("block").size().to_dict()
    dp = st[st.good & (st.block == "dev")].groupby("dev_part").size().to_dict()
    tiers = st[st.good & (st.block == "holdout")].groupby("tier").size().to_dict()
    k4 = bc["kh04_rows_by_split"]
    lost = bc["lost_to_1200_coverage_by_split"]
    lost_share = {sp: round(lost.get(sp, 0) / k4[sp], 5) for sp in ("dev", "holdout")}
    full25 = lambda a, b: int(((per[a] == 25) & (per[b] == 25)).sum())  # noqa: E731
    sco = per[(per.split == "holdout") | (per.dev_part == "score")]
    fresh5 = {"dev_score": int(((per.dev_part == "score") & (per.n_fresh >= 5)).sum()),
              "holdout": int(((per.split == "holdout") & (per.n_fresh >= 5)).sum())}
    r = {"pack_sessions": int(len(st)), "good_sessions": int(st.good.sum()),
         "excluded": st[~st.good][["session", "block", "excluded"]].to_dict("records"),
         "good_by_block": blocks, "dev_parts": dp, "holdout_by_tier": tiers,
         "rows_by_split": u.split.value_counts().to_dict(),
         "rows_dev_by_part": sc[sc.split == "dev"].dev_part.value_counts().to_dict(),
         "rows_holdout_by_tier": sc[sc.split == "holdout"].tier.value_counts().to_dict(),
         "symbols": int(u.symbol.nunique()),
         "kh04_eligible_rows_by_split (before the 12:00 coverage rule)": k4,
         "kh04_BUILD_reference": {"dev": 296363, "holdout": 164756, "all": 472227},
         "kh04_rows_match_BUILD": bool(k4.get("dev") == 296363 and k4.get("holdout") == 164756
                                       and bc["kh04_eligible_rows"] == 472227),
         "lost_to_1200_coverage_rows": lost, "lost_to_1200_coverage_share": lost_share,
         "lost_fewer_than_120_bars": bc["lost_fewer_than_120_bars"],
         "lost_no_bar_1155_1159_only": bc["lost_no_bar_1155_1159_only"],
         "median_n_E12": per.groupby("split").n_E12.median().to_dict(),
         "min_n_E12": per.groupby("split").n_E12.min().to_dict(),
         "median_n_E12_95": sc.groupby(["split", "session"]).elig95.sum().groupby("split").median().to_dict(),
         "scored_sessions": int(len(per)),
         "sessions_with_25_up_and_25_down": {"AFT (y)": full25("n_up", "n_dn"), "AFT % (y_pct)": full25("n_pu", "n_pd"),
                                             "AFT net (y_net)": full25("n_nu", "n_nd"), "AFT $95M (y95)": full25("n_95u", "n_95d"),
                                             "AM": full25("n_amu", "n_amd"), "whole day": full25("n_wu", "n_wd")},
         "distinct_afternoon_movers_per_session_min_max": [int(per.n_y.min()), int(per.n_y.max())],
         "sessions_with_at_least_5_fresh_movers": fresh5,
         "feature_missing_cells": {f: int(sc[f"{f}_miss"].sum()) for f in B.BASE9 + B.F12},
         "prev_bar_not_lag1_rows": int((~sc.prev_is_lag1).sum()),
         "hist_gap_rows": sc.groupby("split").hist_gap.sum().to_dict(),
         "hist_gap_share": {k: round(float(v), 5) for k, v in sc.groupby("split").hist_gap.mean().items()},
         "hist_gap_symbols": int(sc.symbol[sc.hist_gap].nunique()),
         "hist_gap_rows_by_tier": sc[sc.hist_gap].groupby("tier").size().to_dict(),
         "hist_gap_rows_on_the_afternoon_list": sc[sc.hist_gap].groupby("split").y.sum().to_dict(),
         "beta_default_1_rows": int((sc.beta_n < 30).sum()),
         "class_unknown_rows": int((~sc.class_known).sum()), "lev_rows": sc.groupby("split").lev.sum().to_dict(),
         "etb_rows": sc.groupby("split").etb.sum().to_dict(), "ssr12_rows": sc.groupby("split").ssr12.sum().to_dict(),
         "ssr_am_rows": sc.groupby("split").ssr_am.sum().to_dict(),
         "fomc_good_sessions": {"dev_fit": int(((per.dev_part == "fit") & per.session.isin(B.FOMC)).sum()),
                                "dev_score": int(((per.dev_part == "score") & per.session.isin(B.FOMC)).sum()),
                                "holdout": int(((per.split == "holdout") & per.session.isin(B.FOMC)).sum())},
         "shock_sessions_in_dev_fit": int(st[st.good & (st.session >= B4.SHOCK[0]) & (st.session <= B4.SHOCK[1])
                                             & (st.dev_part == "fit")].shape[0]),
         "earn_win_rows": sc.groupby("split").earn_win.sum().to_dict(),
         "in_last20_packs_false_rows": {k: int(v) for k, v in (~sc.in_last20_packs).groupby(sc.split).sum().items()},
         "half_spread_missing_rows": int(sc.hs_x_bp.isna().sum()),
         "entry_minute_counts": {K3.hhmm(int(k)) if k >= 0 else "none": int(v)
                                 for k, v in sc.m_e.value_counts().sort_index().items()}}
    # ---- lane B / C: the top 50 of R1200 is not known at build; drop shares are given for ALL of E12 ----
    lane = {}
    for name, x in (("dev_score", sc[sc.dev_part == "score"]), ("holdout", sc[sc.split == "holdout"])):
        ok = x.validcl & (x.side12 != 0)
        cell = x[x.validcl].groupby(["session", "rng_am_q5", "atr_t3"]).size()
        lane[name] = {"sessions": int(x.session.nunique()), "max_events_top50": int(50 * x.session.nunique()),
                      "E12_rows": int(len(x)), "no_entry_bar": int((x.m_e < 0).sum()),
                      "entry_but_no_valid_CLOSE_exit": int(((x.m_e >= 0) & ~x.validcl).sum()),
                      "zero_side": int((x.side12 == 0).sum()),
                      "dropped_share_all_E12": round(float(1 - ok.mean()), 5),
                      "valid_90min_exit_rows": int(x.valid90.sum()), "valid_1205_entry_CLOSE_rows": int(x.validcl_5.sum()),
                      "matching_cells (session x rng_am quintile x atr tercile)": int(len(cell)),
                      "smallest_cell_valid_names": int(cell.min()), "cells_with_fewer_than_56_valid_names": int((cell < 56).sum()),
                      "trade_form_valid_rows": int(x.tl_valid.sum()),
                      "short_etb_and_not_ssr12_rows": int((x.tl_valid & x.etb & ~x.ssr12).sum())}
    r["lane_B_C_inputs"] = lane
    floors = {
        "dev_fit_sessions>=90": [dp.get("fit", 0), dp.get("fit", 0) >= 90],
        "dev_score_sessions>=150": [dp.get("score", 0), dp.get("score", 0) >= 150],
        "holdout_sessions>=120": [blocks.get("holdout", 0), blocks.get("holdout", 0) >= 120],
        "median_n_E12>=800": [r["median_n_E12"], min(r["median_n_E12"].values()) >= 800],
        "every_scored_session_has_25+25_AFT_names": [r["sessions_with_25_up_and_25_down"]["AFT (y)"],
                                                     r["sessions_with_25_up_and_25_down"]["AFT (y)"] == len(per)],
        "lost_to_1200_coverage<=10%": [lost_share, max(lost_share.values()) <= 0.10],
        "A5_sessions_with>=5_fresh_movers (dev_score>=120, holdout>=100)": [
            fresh5, fresh5["dev_score"] >= 120 and fresh5["holdout"] >= 100],
        "lane_B_events_possible (50 x sessions; dev_score>=6000, holdout>=5000)": [
            {k: v["max_events_top50"] for k, v in lane.items()},
            lane["dev_score"]["max_events_top50"] >= 6000 and lane["holdout"]["max_events_top50"] >= 5000],
        "lane_B_dropped_share_all_E12<=10% (the top-50 share is the analysts' to re-check)": [
            {k: v["dropped_share_all_E12"] for k, v in lane.items()},
            all(v["dropped_share_all_E12"] <= 0.10 for v in lane.values())],
        "min_footer_ts>=2025-03-01": [str(pd.to_datetime(st.footer_min_utc).min()),
                                     bool(pd.to_datetime(st.footer_min_utc).min() >= pd.Timestamp("2025-03-01", tz="UTC"))],
    }
    r["infra_floors"] = floors
    r["infra_all_pass"] = bool(all(v[1] for v in floors.values()))
    r["sessions_scored_cells"] = int(len(sco))
    RES["counts"] = r
    # ---- tier seam: 2-year history bars -> Live session bars at 2026-10-06 ----
    g = st[st.good].reset_index(drop=True)
    i = int(g.index[g.session >= "2026-10-06"][0])
    win = g.iloc[i - 10:i + 10]
    pe = u.groupby("session").agg(n_E12=("symbol", "size"), hist_gap=("hist_gap", "sum"),
                                  not_lag1=("prev_is_lag1", lambda v: int((~v).sum())),
                                  big_open_gap=("gap_signed", "size"))
    pe["big_open_gap"] = (np.log(u.o930 / u.prev_close).abs() >= 0.10).groupby(u.session).sum()
    k4n = u.groupby("session").n_E_kh04.first()
    rows = []
    for x in win.itertuples():
        rows.append({"session": x.session, "tier": x.tier, "pack_symbols": int(x.n_symbols), "n_late330": int(x.n_late330),
                     "n_E_kh04": int(k4n[x.session]), "n_E12": int(pe.n_E12[x.session]),
                     "lost_to_1200_coverage_share": round(1 - pe.n_E12[x.session] / k4n[x.session], 4),
                     "hist_gap_rows": int(pe.hist_gap[x.session]), "prev_bar_not_lag1": int(pe.not_lag1[x.session]),
                     "rows_with_open_10pct_from_prev_close": int(pe.big_open_gap[x.session])})
    a = set(u.symbol[u.session.isin(g.session.iloc[i - 5:i])])
    b = set(u.symbol[u.session.isin(g.session.iloc[i:i + 5])])
    brk = [x for x in json.load(open(os.path.join(out, "build_counts.json")))["counts"]["break_list"]
           if "2026-10-06" <= x["session"] <= "2026-10-12"]
    miss = {}
    for tier, x in sc[sc.split == "holdout"].groupby("tier"):
        miss[tier] = {"rows": int(len(x)), "sessions": int(x.session.nunique()),
                      "feature_missing_cells": int(sum(x[f"{f}_miss"].sum() for f in B.BASE9 + B.F12)),
                      "no_entry_bar": int((x.m_e < 0).sum()), "no_valid_CLOSE_exit": int((~x.validcl).sum()),
                      "median_n_E12": float(x.groupby("session").size().median()),
                      "median_bars_0930_1159": float(x.n150.median()),
                      "lost_to_1200_coverage_share": round(float(1 - len(x) / x.groupby("session").n_E_kh04.first().sum()), 5)}
    RES["tier_seam"] = {"first_live_session": g.session[i], "last_2y_session": g.session[i - 1],
                        "sessions_around_the_seam": rows,
                        "E12_names_last_5_2y_sessions": len(a), "E12_names_first_5_live_sessions": len(b),
                        "in_both": len(a & b), "only_2y": len(a - b), "only_live": len(b - a),
                        "price_breaks_on_eligible_names_first_5_live_sessions": brk,
                        "holdout_by_tier": miss}


def check_structure(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    r = {}
    r["duplicate_rows"] = int(u.duplicated(["session", "symbol"]).sum())
    r["rows_in_excluded_or_warmup1_sessions"] = int((~u.session.isin(st[st.good & (st.block != "warmup1")].session)).sum())
    r["rows_in_locked_block_or_before_2025_03"] = int((u.session < "2025-03-03").sum())
    r["max_session"] = u.session.max()
    for stem in ("universe12", "aftlist", "amlist", "daylist"):
        d = pd.read_parquet(os.path.join(out, f"{stem}_dev.parquet"), columns=["session"])
        h = pd.read_parquet(os.path.join(out, f"{stem}_holdout.parquet"), columns=["session"])
        r[f"{stem}_dev_range"] = [d.session.min(), d.session.max()]
        r[f"{stem}_holdout_range"] = [h.session.min(), h.session.max()]
    e = u[u.m_e >= 0]
    r["entry_minute_min_max"] = [K3.hhmm(int(e.m_e.min())), K3.hhmm(int(e.m_e.max()))]
    r["entry_before_1201"] = int((e.m_e < 151).sum())
    r["entry5_minute_min_max"] = [K3.hhmm(int(u.m_e_5[u.m_e_5 >= 0].min())), K3.hhmm(int(u.m_e_5.max()))]
    r["exit_before_entry"] = int(sum((u[f"valid{k}"] & (u[f"mx{k}"] < u[f"m_e{'_5' if k.endswith('_5') else ''}"])).sum()
                                     for k in ("60", "90", "cl", "90_5", "cl_5")))
    r["CLOSE_exit_minute_min_max"] = [K3.hhmm(int(u.mxcl[u.validcl].min())), K3.hhmm(int(u.mxcl[u.validcl].max()))]
    r["stop_before_entry"] = int((u.tl_stop_min < u.m_e).sum() + (u.ts_stop_min < u.m_e).sum())
    r["stop_after_1554"] = int((u.tl_stop_min > 384).sum() + (u.ts_stop_min > 384).sum())
    r["spy_entry_not_open_rows"] = int(((u.m_e >= 0) & ~u.spy_e_is_open).sum())
    r["feature_reference_after_1159 (m_c1159 > 149)"] = int((u.m_c1159 > 149).sum())
    r["c1159_older_than_1155"] = int((u.m_c1159 < 145).sum())
    a = pd.read_parquet(os.path.join(out, "aftlist.parquet"))
    m = pd.read_parquet(os.path.join(out, "amlist.parquet"))
    w = pd.read_parquet(os.path.join(out, "daylist.parquet"))
    r["aftlist_decisions_before_1200"] = int((a.m_dec < 150).sum())
    r["aftlist_extremes_before_1200"] = int((a.m_ext < 150).sum())
    r["aftlist_decisions_after_1530"] = int((a.m_dec > 360).sum())
    r["aftlist_extremes_after_1554"] = int((a.m_ext > 384).sum())
    r["aftlist_extreme_before_decision_or_beyond_90min"] = int(((a.m_ext < a.m_dec) | (a.m_ext > a.m_dec + 89)).sum())
    r["amlist_extremes_after_1159"] = int((m.m_ext > 149).sum())
    r["amlist_decision_range"] = [K3.hhmm(int(m.m_dec.min())), K3.hhmm(int(m.m_dec.max()))]
    r["daylist_decision_range"] = [K3.hhmm(int(w.m_dec.min())), K3.hhmm(int(w.m_dec.max()))]
    r["aftlist_decision_range"] = [K3.hhmm(int(a.m_dec.min())), K3.hhmm(int(a.m_dec.max()))]
    r["net_move_end_before_1200"] = int(((u.m_net >= 0) & (u.m_net < 150)).sum())
    # ---- percentile ranks recomputed with separate code (scipy) on 12 sessions ----
    from scipy.stats import rankdata
    rng = np.random.default_rng(3)
    worst = 0.0
    ses = rng.choice(u.session.unique(), 12, replace=False)
    for s in ses:
        x = u[u.session == s]
        for f in B.BASE9 + B.F12:
            v = x[f].to_numpy(float)
            ok = np.isfinite(v)
            pr = np.full(len(v), 0.5)
            pr[ok] = (rankdata(v[ok]) - 0.5) / ok.sum()
            worst = max(worst, float(np.abs(pr - x[f"{f}_pr"].to_numpy()).max()))
        q = np.minimum(np.floor(x.rng_am_pr.to_numpy() * 5), 4)
        worst = max(worst, float(np.abs(q - x.rng_am_q5.to_numpy()).max()))
    r["percentile_rank_max_gap_12_sessions"] = worst
    # ---- half-spread lookup recomputed with a merge (separate code path) ----
    k4 = None
    gap = 0.0
    for blk in ("dev", "holdout"):
        tab = pd.read_csv(os.path.join(B.K4DIR, "skeptic_costs", f"04_half_spread_table_{blk}.csv"), comment="#")
        x = u.loc[u.split == blk, ["prev_close", "adv_t", "hs_x_bp", "px_bucket"]].copy()
        x["pb"] = pd.cut(x.prev_close, [0, 10, 20, 50, 100, 250, 1e9],
                         labels=["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"]).astype(str)
        tb = tab.assign(w=tab.hs_x * tab.n).groupby("px_bucket")[["w", "n"]].sum()
        tb["hs_b"] = tb.w / tb.n
        x = x.merge(tab.rename(columns={"px_bucket": "pb"})[["pb", "adv_t", "hs_x", "n"]], on=["pb", "adv_t"], how="left")
        x = x.merge(tb[["hs_b"]], left_on="pb", right_index=True, how="left")
        exp = np.where(x.n.isna() | (x.n < 15), x.hs_b, x.hs_x)
        gap = max(gap, float(np.nanmax(np.abs(exp - x.hs_x_bp.to_numpy()))))
        r[f"adv_third_rows_{blk}"] = {int(k): int(v) for k, v in x.adv_t.value_counts().sort_index().items()}
    r["half_spread_lookup_max_gap_bp"] = gap
    del k4
    t = u[u.tl_valid]
    q = (t.tl_R_lr8 - 2 * t.hs_x_bp * t.p_e / 1e4 / t.one_r - t.tl_R_quote).abs().max()
    r["quote_formula_max_gap_R"] = float(q)
    # ---- LR8 formula against mcf.costs.lot_costs (market in / out at one price, one share) ----
    import yaml
    from mcf import costs as MC
    model = yaml.safe_load(open(os.path.join(B.ROOT, "config", "default.yaml")))["costs"]["live_model"]
    worst_c = 0.0
    for day in ("2025-04-07", "2025-12-01", "2026-06-01", "2026-12-23"):
        dd = dt.date.fromisoformat(day)
        for p in (5.5, 23.17, 99.0, 250.0, 1234.5):
            aa = float(K3.lr8_cost_per_share(np.array([p]), dd)[0])
            bb = MC.lot_costs(1, p, 1.0, [(1.0, p, "timestop")], None, dd, model)["total"]
            worst_c = max(worst_c, abs(aa - bb))
    r["lr8_formula_vs_mcf_costs_lot_costs_max_gap_per_share"] = worst_c
    x = u[u.tl_valid].sample(2000, random_state=1)
    strict = 2 * (0.01 + 1e-4 * x.p_e) + 1.4e-4 * x.p_e
    r["strict_formula_max_gap_R"] = float((strict / x.one_r - x.cost_strict_R).abs().max())
    # every unstopped time exit: gross R minus the LR8 round trip (mcf.costs) equals R_lr8, on a sample of rows
    x = u[u.tl_valid & ~u.tl_stopped & u.split.isin(["dev", "holdout"])].sample(300, random_state=2)
    wg = 0.0
    for row in x.itertuples():
        tot = MC.lot_costs(1, row.p_e, 1.0, [(1.0, row.p_e, "timestop")], None, dt.date.fromisoformat(row.session), model)["total"]
        wg = max(wg, abs((row.tl_gross_R - tot / row.one_r) - row.tl_R_lr8))
    r["unstopped_long_R_lr8_vs_mcf_costs_max_gap_R_300_rows"] = wg
    r["pass"] = bool(r["duplicate_rows"] == 0 and r["rows_in_excluded_or_warmup1_sessions"] == 0
                     and r["rows_in_locked_block_or_before_2025_03"] == 0 and r["max_session"] <= "2026-12-23"
                     and r["entry_before_1201"] == 0 and r["exit_before_entry"] == 0 and r["stop_before_entry"] == 0
                     and r["stop_after_1554"] == 0 and r["feature_reference_after_1159 (m_c1159 > 149)"] == 0
                     and r["aftlist_decisions_before_1200"] == 0 and r["aftlist_extremes_before_1200"] == 0
                     and r["aftlist_decisions_after_1530"] == 0 and r["aftlist_extremes_after_1554"] == 0
                     and r["aftlist_extreme_before_decision_or_beyond_90min"] == 0
                     and r["amlist_extremes_after_1159"] == 0 and r["net_move_end_before_1200"] == 0
                     and all(r[f"{s}_dev_range"][1] <= "2026-05-21" and r[f"{s}_holdout_range"][0] >= "2026-06-01"
                             for s in ("universe12", "aftlist", "amlist", "daylist"))
                     and worst < 1e-12 and gap < 1e-9 and q < 1e-9 and worst_c < 1e-12 and wg < 1e-9)
    RES["structure"] = r
    files = {}
    for stem in ("universe12", "aftlist", "amlist", "daylist"):
        for sfx in ("", "_dev", "_holdout"):
            p = os.path.join(out, f"{stem}{sfx}.parquet")
            files[f"{stem}{sfx}.parquet"] = {"rows": int(len(pd.read_parquet(p, columns=["session"]))), "sha256": sha(p),
                                             "bytes": os.path.getsize(p)}
    files["sessions.csv"] = {"rows": int(len(st)), "sha256": sha(os.path.join(out, "sessions.csv"))}
    for f in ("build_kh05.py", "check_build05.py"):
        files[f"code/{f}"] = {"sha256": sha(os.path.join(HERE, f))}
    files["reused code/build_kh04.py"] = {"sha256": sha(os.path.join(B.K4DIR, "code", "build_kh04.py"))}
    files["reused code/build_kh03.py"] = {"sha256": sha(K3.__file__)}
    RES["files"] = files


# ----------------------------------------------------------------------------------------------------------
def sub(syms, arr, keep):
    return syms[keep], {k: v[keep] for k, v in arr.items()}


def cut_from(arr: dict, m: int) -> dict:
    a = {k: v.copy() for k, v in arr.items()}
    for k in a:
        a[k][:, m:] = np.nan
    return a


def cut_and_perturb(arr: dict, rng, m: int = B.M12) -> dict:
    """Bars starting at or after minute m: REMOVED for a random half of the names, CHANGED for the other half
    (prices x 0.5..1.5, volume x 0..3, 10% of the bars deleted)."""
    a = {k: v.copy() for k, v in arr.items()}
    shape = a["close"][:, m:].shape
    f = rng.uniform(0.5, 1.5, shape)
    for k in ("open", "high", "low", "close"):
        a[k][:, m:] *= f * rng.uniform(0.98, 1.02, shape)
    hi = np.fmax(np.fmax(a["open"][:, m:], a["close"][:, m:]), np.fmax(a["high"][:, m:], a["low"][:, m:]))
    lo = np.fmin(np.fmin(a["open"][:, m:], a["close"][:, m:]), np.fmin(a["high"][:, m:], a["low"][:, m:]))
    a["high"][:, m:], a["low"][:, m:] = hi, lo
    a["volume"][:, m:] *= rng.uniform(0, 3, shape)
    kill = rng.uniform(size=shape) < 0.10
    kill |= (rng.uniform(size=shape[0]) < 0.5)[:, None]
    for k in a:
        a[k][:, m:][kill] = np.nan
    return a


def before_only_reference(arr: dict, rng, m: int = B.M12) -> dict:
    """Remove every bar starting before minute m except each name's LAST one, whose open / high / low / volume are
    scrambled and whose close (the 12:00 decision reference) is kept."""
    a = {k: v.copy() for k, v in arr.items()}
    pres = ~np.isnan(a["close"][:, :m])
    last = K3.last_index(pres)[:, -1]
    rows = np.arange(len(last))
    c = np.where(last >= 0, a["close"][rows, np.maximum(last, 0)], np.nan)
    for k in a:
        a[k][:, :m] = np.nan
    ok = last >= 0
    f = rng.uniform(0.5, 1.5, ok.sum())
    a["close"][rows[ok], last[ok]] = c[ok]
    a["open"][rows[ok], last[ok]] = c[ok] * f
    a["high"][rows[ok], last[ok]] = c[ok] * np.maximum(f, 1.0) * 1.2
    a["low"][rows[ok], last[ok]] = c[ok] * np.minimum(f, 1.0) * 0.8
    a["volume"][rows[ok], last[ok]] = 1.0
    return a


def frame_diff(a: pd.DataFrame, b: pd.DataFrame, cols: list[str]) -> int:
    a = a.set_index("symbol")
    b = b.set_index("symbol").reindex(a.index)
    n = 0
    for c in cols:
        x, y = a[c].to_numpy(float), b[c].to_numpy(float)
        n += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
    return n


def check_seam(out: str, u: pd.DataFrame, st: pd.DataFrame, W: dict, N: dict, feats: list[str]) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    classes = B4.load_classes()
    rng = np.random.default_rng(5)
    tests = ["2025-04-07", "2025-06-12", "2025-09-09", "2025-12-10", "2026-02-11", "2026-05-21", "2026-06-01",
             "2026-09-17", "2026-10-06", "2026-11-10", "2026-12-23"]
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    pre4 = ["n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]
    lab = [c for c in N[good[0]].columns if c.startswith(("aft_", "aftp_"))] + \
          ["c_net", "m_net", "m_e", "p_e", "px60", "mx60", "px90", "mx90", "pxcl", "mxcl", "m_e_5", "p_e_5",
           "px90_5", "mx90_5", "pxcl_5", "mxcl_5"]
    res, tot_cells, tot_diff, tot_earlier = [], 0, 0, 0
    for d in tests:
        assert d in good, d
        i = good.index(d)
        day = dt.date.fromisoformat(d)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{d}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p, day)
        os.remove(p)
        daily0, cat0, _, _ = B4.reduce_arrays(syms, arr)
        noon0 = B.reduce_noon(syms, arr)
        same_reduce = bool(daily0[list(W["daily"][d].columns)].equals(W["daily"][d]) and noon0.equals(N[d])
                           and cat0.equals(W["cat"][d]))
        # cat_raw with KH-04's window is KH-04's catalogue_raw
        k4c = pd.DataFrame(B.cat_raw(arr, 20, 330, B.M_CAP, False, ""))
        same_k4 = bool(k4c.equals(cat0[list(k4c.columns)]))
        # (a) pure cut at the 11:59 bar, reduce level
        ac = cut_from(arr, B.M12)
        keep = ~np.isnan(ac["close"]).all(axis=1)
        sc_, ac_ = sub(syms, ac, keep)
        noon_c = B.reduce_noon(sc_, ac_)
        daily_c = B4.reduce_arrays(sc_, ac_)[0]
        cut_noon = frame_diff(noon_c, noon0, B.NOON_PRE)
        cut_d4 = frame_diff(daily_c, daily0, pre4)
        cut_lost = int(((noon0.n150 > 0) & ~noon0.symbol.isin(noon_c.symbol)).sum())
        cut_labels_left = int(noon_c[[c for c in lab if c.endswith(("mv_u", "mv_d"))] + ["c_net", "p_e"]].notna().to_numpy().sum())
        # (c) labels from bars >= 12:00 only
        ar = before_only_reference(arr, rng)
        noon_r = B.reduce_noon(syms, ar)
        lab_changed = frame_diff(noon_r, noon0, lab)
        # (b) universe level: half removed, half changed, every later session cut
        ap = cut_and_perturb(arr, rng)
        keep = ~np.isnan(ap["close"]).all(axis=1)
        sp_, ap_ = sub(syms, ap, keep)
        daily1, cat1, _, spy1 = B4.reduce_arrays(sp_, ap_)
        noon1 = B.reduce_noon(sp_, ap_)
        pert_noon = frame_diff(noon1, noon0, B.NOON_PRE)
        aft_changed = frame_diff(noon1, noon0, ["aft_mv_u", "aft_mv_d"])
        W2 = {k: {s: W[k][s] for s in good[:i + 1]} for k in ("daily", "cat", "spy")}
        N2 = {s: N[s] for s in good[:i + 1]}
        W2["daily"][d], W2["cat"][d], W2["spy"][d], N2[d] = daily1, cat1, spy1, noon1
        u2, _, _ = B.build_universe12(W2, N2, st[st.session <= d], classes)
        u2 = B.tidy(u2)
        a = u[u.session == d].reset_index(drop=True)
        b = u2[u2.session == d].reset_index(drop=True)
        nd = n_diff(a, b, feats)
        a0 = u[u.session < d].reset_index(drop=True)
        b0 = u2[u2.session < d].reset_index(drop=True)
        nd0 = n_diff(a0, b0, feats + TARGETS)
        tgt_changed = int((a.y.to_numpy() != b.y.to_numpy()).sum()) if len(a) == len(b) else -1
        res.append({"session": d, "block": B4.block_of(d), "tier": K3.tier_tag(day)[0],
                    "stored_reduce_reproduced": same_reduce, "cat_raw_equals_kh04_catalogue_raw": same_k4,
                    "a_cut_at_1159: 12:00-fact reduce cells changed": cut_noon,
                    "a_cut_at_1159: 09:50-fact reduce cells changed": cut_d4,
                    "a_cut_at_1159: names with a morning bar lost": cut_lost,
                    "a_cut_at_1159: label cells still filled": cut_labels_left,
                    "b_rows": int(len(a)), "b_feature_cells": int(len(a) * len(feats)), "b_feature_cells_changed": nd,
                    "b_1200_fact_reduce_cells_changed": pert_noon,
                    "b_afternoon_move_cells_changed_by_the_perturbation": aft_changed,
                    "b_target_y_rows_changed_by_the_perturbation": tgt_changed,
                    "b_earlier_rows": int(len(a0)), "b_earlier_cells_changed_after_cut": nd0,
                    "c_label_cells_changed_when_morning_bars_removed": lab_changed,
                    "c_label_cells": int(len(noon0) * len(lab))})
        tot_cells += len(a) * len(feats)
        tot_diff += nd if nd >= 0 else 10 ** 9
        tot_earlier += nd0 if nd0 >= 0 else 10 ** 9
        log(f"seam {d}: {res[-1]}")
        json.dump(res, open(os.path.join(out, "chk", "seam_partial.json"), "w"), indent=1)
    RES["seam"] = {"tests": res, "feature_columns": len(feats), "feature_cells_checked": int(tot_cells),
                   "feature_cells_changed": int(tot_diff), "earlier_cells_changed_after_cut": int(tot_earlier),
                   "pass": bool(tot_diff == 0 and tot_earlier == 0
                                and all(t["stored_reduce_reproduced"] and t["cat_raw_equals_kh04_catalogue_raw"]
                                        and t["a_cut_at_1159: 12:00-fact reduce cells changed"] == 0
                                        and t["a_cut_at_1159: 09:50-fact reduce cells changed"] == 0
                                        and t["a_cut_at_1159: names with a morning bar lost"] == 0
                                        and t["a_cut_at_1159: label cells still filled"] == 0
                                        and t["b_1200_fact_reduce_cells_changed"] == 0
                                        and t["b_afternoon_move_cells_changed_by_the_perturbation"] > 0
                                        and t["c_label_cells_changed_when_morning_bars_removed"] == 0 for t in res))}


# ----------------------------------------------------------------------------------------------------------
# Independent recomputation (separate, plain pandas / loop code; nothing from build_kh05 / build_kh04 but paths)
# ----------------------------------------------------------------------------------------------------------
def plain_moves(m: pd.DataFrame, syms: list[str], m_start: int, m_end: int, cap: int) -> pd.DataFrame:
    """Best 90-minute move per symbol and side, price units and fraction of the decision price (loop over the
    decision points on wide frames)."""
    x = m[m.symbol.isin(syms)]
    H = x.pivot(index="m", columns="symbol", values="high").reindex(range(390))
    L = x.pivot(index="m", columns="symbol", values="low").reindex(range(390))
    C = x.pivot(index="m", columns="symbol", values="close").reindex(range(390))
    Cf = C.ffill()
    best = {k: pd.Series(-np.inf, index=C.columns) for k in ("up", "dn", "pup", "pdn")}
    for m0 in range(m_start, m_end + 1, 5):
        c = Cf.loc[m0 - 1]
        k = min(m0 + 89, cap)
        ok = (C.loc[m0:k].notna().sum() >= 5) & c.notna()
        up = (H.loc[m0:k].max() - c).where(ok)
        dn = (c - L.loc[m0:k].min()).where(ok)
        for key, v in (("up", up), ("dn", dn), ("pup", up / c), ("pdn", dn / c)):
            best[key] = best[key].where(~(v > best[key]), v)
    return pd.DataFrame({k: v.replace(-np.inf, np.nan) for k, v in best.items()}).reindex(syms)


def top25(v: pd.Series) -> set:
    d = pd.DataFrame({"v": v, "s": v.index}).dropna(subset=["v"])
    return set(d.sort_values(["v", "s"], ascending=[False, True]).s.iloc[:25])


def indep_target(out: str, assets: dict, good: list[str], target: str, u: pd.DataFrame, n_picks_rng) -> list[dict]:
    import yaml
    from mcf import costs as MC
    from mcf.features import atr as mcf_atr
    i = good.index(target)
    win = good[i - 61:i + 1]
    dly, mt = {}, None
    for s in win:
        day = dt.date.fromisoformat(s)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{s}.parquet"))
        m = C4.read_pack_plain(p)
        os.remove(p)
        d = C4.plain_daily(m)
        am = m[m.m < 150]
        d["rng_am"] = (am.groupby("symbol").high.max() - am.groupby("symbol").low.min()).reindex(d.index)
        d["vol_am"] = am.groupby("symbol").volume.sum().reindex(d.index).fillna(0.0)
        d["vol60"] = am[am.m >= 90].groupby("symbol").volume.sum().reindex(d.index).fillna(0.0)
        dly[s] = d
        if s == target:
            mt = m
    panel = pd.concat([dly[s].assign(session=s) for s in win]).reset_index().sort_values(["symbol", "session"])
    j = i
    e20 = mt[mt.m < 20].groupby("symbol").m.agg(n="size", late=lambda v: (v >= 15).any())
    e150 = mt[mt.m < 150].groupby("symbol").m.agg(n="size", late=lambda v: (v >= 145).any())
    F = {}
    for sym, g in panel.groupby("symbol"):
        if g.session.iloc[-1] != target or len(g) < 21:
            continue
        h = g.iloc[:-1]
        pc = h.close.iloc[-1]
        prevc = h.close.shift()
        tr = pd.concat([h.high - h.low, (h.high - prevc).abs(), (h.low - prevc).abs()], axis=1).max(axis=1)
        a14 = tr.iloc[-14:].mean()
        adv = h.dv.iloc[-20:].mean()
        if not (pc >= 5 and a14 / pc >= 0.01 and adv >= 75e6):
            continue
        gg = g[g.session >= good[j - 14]]
        if (np.log(gg.open / g.close.shift().reindex(gg.index)).abs() >= np.log(1.5)).any():
            continue
        if sym not in e20.index or e20.n[sym] < 15 or not e20.late[sym]:
            continue
        if sym not in e150.index or e150.n[sym] < 120 or not e150.late[sym]:
            continue
        F[sym] = {"pc": pc, "atr": a14, "adv": adv, "h": h}
    E = sorted(F)
    atr = pd.Series({s: F[s]["atr"] for s in E})
    aft = plain_moves(mt, E, 150, 360, 384)
    amm = plain_moves(mt, E, 20, 120, 149)
    wdm = plain_moves(mt, E, 20, 360, 384)
    Cw = mt[mt.symbol.isin(E)].pivot(index="m", columns="symbol", values="close").reindex(range(390))
    c1159 = Cw.loc[:149].ffill().iloc[-1].reindex(E)
    last_pm = Cw.loc[150:384].ffill().iloc[-1].reindex(E)
    net = (last_pm - c1159) / atr
    lists = {"aft_up": top25(aft.up / atr), "aft_dn": top25(aft.dn / atr), "pct_up": top25(aft.pup),
             "pct_dn": top25(aft.pdn), "am_up": top25(amm.up / atr), "am_dn": top25(amm.dn / atr),
             "wd_up": top25(wdm.up / atr), "wd_dn": top25(wdm.dn / atr), "net_up": top25(net), "net_dn": top25(-net)}
    b = u[u.session == target]
    seen = b.span20 <= 61                    # a name whose 20 daily rows reach beyond the 62 packs cannot be rebuilt here
    bs = b[seen]
    out_rows = []

    def exp(rank_col):
        return set(bs[bs[rank_col] >= 1].sort_values(rank_col).symbol.iloc[:25])
    cmp = {"aft_up": "aft_rank_u", "aft_dn": "aft_rank_d", "pct_up": "aft_prank_u", "pct_dn": "aft_prank_d",
           "am_up": "am_rank_u", "am_dn": "am_rank_d", "wd_up": "wd_rank_u", "wd_dn": "wd_rank_d",
           "net_up": "net_rank_u", "net_dn": "net_rank_d"}
    out_rows.append({"kind": "list", "session": target, "E12_indep": len(E), "E12_build": int(len(b)),
                     "E12_build_not_rebuildable_in_62_sessions": int((~seen).sum()),
                     "E12_symmetric_difference": int(len(set(E) ^ set(bs.symbol))),
                     **{f"{k}_top25_symmetric_difference": int(len(v ^ exp(cmp[k]))) for k, v in lists.items()}})
    # ---- picks ----
    c = b[seen & b.validcl & b.valid90 & b.validcl_5 & (b.beta_n >= 30) & ~b.hist_gap]
    picks = []
    for mask in (c.fresh, c.carried, c.am_y & ~c.y, c.lev, c.tl_stopped & ~c.ts_stopped,
                 c.ts_stopped & ~c.tl_stopped, ~c.tl_stopped & ~c.ts_stopped, c.wd_y & ~c.y, c.y_net & ~c.y):
        cand = sorted(set(c.symbol[mask]) - set(picks))
        if cand:
            picks.append(str(n_picks_rng.choice(cand)))
    spy_t = mt[mt.symbol == "SPY"].set_index("m")
    spy_hist = panel[panel.symbol == "SPY"].set_index("session").close
    model = yaml.safe_load(open(os.path.join(B.ROOT, "config", "default.yaml")))["costs"]["live_model"]
    day = dt.date.fromisoformat(target)
    for sym in picks:
        row = b[b.symbol == sym].iloc[0]
        f = F[sym]
        h = f["h"]
        bars = mt[mt.symbol == sym].set_index("m")
        a14 = float(mcf_atr(h.set_index("session")[["open", "high", "low", "close"]], 14).iloc[-1])
        o = {"prev_close": f["pc"], "atr14": a14, "adv20": f["adv"]}
        am = bars[bars.index < 150]
        cc = float(am.close.iloc[-1])
        rng_px = am.high.max() - am.low.min()
        o["c1159"] = cc
        o["norm_rng_am"] = h.rng_am.iloc[-20:].mean()
        o["norm_vol_am"], o["norm_vol60"] = h.vol_am.iloc[-20:].mean(), h.vol60.iloc[-20:].mean()
        o["rng_am"], o["rrng_am"] = rng_px / a14, rng_px / o["norm_rng_am"]
        l60, l30 = am[am.index >= 90], am[am.index >= 120]
        o["rng_60"] = (l60.high.max() - l60.low.min()) / a14
        o["rng_30"] = (l30.high.max() - l30.low.min()) / a14
        o["rvol_am"], o["rvol_60"] = am.volume.sum() / o["norm_vol_am"], l60.volume.sum() / o["norm_vol60"]
        o["vshare_60"] = l60.volume.sum() / am.volume.sum()
        o930 = float(am.open.iloc[0])
        c950 = float(am[am.index < 20].close.iloc[-1])
        o["mv_open"], o["mv_950"], o["mv_pc"] = abs(cc - o930) / a14, abs(cc - c950) / a14, abs(cc - f["pc"]) / a14
        o["mv_950_signed"] = (cc - c950) / a14
        o["side12"] = float(np.sign(cc - c950))
        o["dist_ext"] = min(am.high.max() - cc, cc - am.low.min()) / a14
        vw = float((((am.high + am.low + am.close) / 3) * am.volume).sum() / am.volume.sum())
        o["vwap_dist"] = abs(cc - vw) / a14
        o["or20"] = (am[am.index < 20].high.max() - am[am.index < 20].low.min()) / a14
        o["gap"] = abs(o930 - f["pc"]) / a14
        for k, st_ in (("y", lists["aft_up"] | lists["aft_dn"]), ("y_pct", lists["pct_up"] | lists["pct_dn"]),
                       ("am_y", lists["am_up"] | lists["am_dn"]), ("wd_y", lists["wd_up"] | lists["wd_dn"]),
                       ("y_net", lists["net_up"] | lists["net_dn"])):
            o[k] = float(sym in st_)
        o["aft_mv_u_atr"], o["aft_mv_d_atr"] = aft.up[sym] / a14, aft.dn[sym] / a14
        o["aft_pmv_u"], o["aft_pmv_d"] = aft.pup[sym], aft.pdn[sym]
        o["am_mv_u_atr"], o["wd_mv_d_atr"] = amm.up[sym] / a14, wdm.dn[sym] / a14
        o["net_atr"] = float(net[sym] * atr[sym] / a14)
        cl = h.set_index("session").close.reindex(win[:-1])
        rn = np.log(cl / cl.shift())
        rs = np.log(spy_hist.reindex(win[:-1]) / spy_hist.reindex(win[:-1]).shift())
        ok = (rn.notna() & rs.notna()).to_numpy().copy()
        ok[:len(ok) - 60] = False
        o["beta"] = float(np.clip(np.polyfit(rs.to_numpy()[ok], rn.to_numpy()[ok], 1)[0], -3, 4)) if ok.sum() >= 30 else 1.0
        pre = bars[bars.index < int(row.m_e)]
        prev2 = h.close.iloc[-2]
        o["ssr12"] = float((h.low.iloc[-1] <= 0.90 * prev2) or (pre.low.min() <= 0.90 * f["pc"]))
        one_r = 0.25 * a14
        for sfx, (ea, eb) in (("", (151, 155)), ("_5", (155, 159))):
            eb_ = bars[(bars.index >= ea) & (bars.index <= eb)]
            m_e, p_e = int(eb_.index[0]), float(eb_.open.iloc[0])
            o[f"m_e{sfx}"], o[f"p_e{sfx}"] = float(m_e), p_e
            s_e = float(spy_t.open[m_e])
            for key, k_end in ((("90", m_e + 89), ("cl", 384)) if sfx == "" else (("cl", 384),)):
                xb = bars[(bars.index >= m_e) & (bars.index <= k_end)]
                if not len(xb) or xb.index[-1] < k_end - 4:
                    continue
                p_h = float(xb.close.iloc[-1])
                s_h = float(spy_t.close[spy_t.index <= xb.index[-1]].iloc[-1])
                o[f"raw{key}{sfx}"] = np.log(p_h / p_e) * p_e / a14
                o[f"adj{key}{sfx}"] = (np.log(p_h / p_e) - o["beta"] * np.log(s_h / s_e)) * p_e / a14
                if key != "cl" or sfx:
                    continue
                for tag, sd in (("tl", 1), ("ts", -1)):
                    stop = p_e - sd * one_r
                    exit_px, why = p_h, "timestop"
                    for mm, bar in xb.iterrows():
                        if (sd > 0 and bar.low <= stop) or (sd < 0 and bar.high >= stop):
                            exit_px = min(bar.open, stop) if sd > 0 else max(bar.open, stop)
                            why = "stop"
                            break
                    gross = sd * (exit_px - p_e)
                    fees = sum(MC.fees(-1, p_e, 1.0, [(1.0, p_e, why)], day, model).values())
                    lr8 = p_e * float(model["entry_bps"]) / 1e4 + fees + (
                        max(0.02, 4e-4 * exit_px) if why == "stop" else max(0.01, p_e / 1e4))
                    strict = 2 * (0.01 + p_e / 1e4) + 1.4 * p_e / 1e4
                    o[f"{tag}_stopped"] = float(why == "stop")
                    o[f"{tag}_gross_R"] = gross / one_r
                    o[f"{tag}_R_lr8"] = (gross - lr8) / one_r
                    o[f"{tag}_R_strict"] = (gross - strict - (max(0.02, 4e-4 * exit_px) if why == "stop" else 0.0)) / one_r
                    o[f"{tag}_R_quote"] = o[f"{tag}_R_lr8"] - 2 * float(row.hs_x_bp) * p_e / 1e4 / one_r
                o["cost_lr8_R"] = MC.lot_costs(1, p_e, 1.0, [(1.0, p_e, "timestop")], None, day, model)["total"] / one_r
                o["cost_strict_R"] = (2 * (0.01 + p_e / 1e4) + 1.4 * p_e / 1e4) / one_r
        worst, bad = 0.0, []
        for k, v in o.items():
            bv = float(row[k])
            dlt = 0.0 if (np.isnan(v) and np.isnan(bv)) else abs(v - bv) / max(1.0, abs(bv))
            if not dlt <= 1e-9:
                bad.append(k)
            worst = max(worst, dlt if np.isfinite(dlt) else 9e9)
        out_rows.append({"kind": "row", "session": target, "symbol": sym, "fields": len(o), "max_rel_diff": worst,
                         "fields_off": bad, "on_afternoon_list": bool(row.y), "on_morning_list": bool(row.am_y),
                         "stopped_long": bool(row.tl_stopped), "stopped_short": bool(row.ts_stopped), "lev": bool(row.lev)})
    return out_rows


def check_indep(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    rng = np.random.default_rng(12)
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    res = []
    for target in ("2025-10-22", "2026-11-12"):       # DEV-score on 2-year history bars; HOLDOUT on Live session bars
        res += indep_target(out, assets, good, target, u, rng)
        log(f"indep {target}: {[r for r in res if r['session'] == target]}")
    rows = [r for r in res if r["kind"] == "row"]
    lists = [r for r in res if r["kind"] == "list"]
    ldiff = int(sum(v for r in lists for k, v in r.items() if k.endswith("symmetric_difference")))
    RES["indep"] = {"rows": rows, "lists": lists, "rows_checked": len(rows),
                    "fields_per_row": sorted({r["fields"] for r in rows}),
                    "max_rel_diff": max(r["max_rel_diff"] for r in rows),
                    "list_symmetric_differences_total": ldiff,
                    "pass": bool(max(r["max_rel_diff"] for r in rows) < 1e-9 and ldiff == 0)}


# ----------------------------------------------------------------------------------------------------------
def check_dead(out: str, u: pd.DataFrame, st: pd.DataFrame, W: dict) -> None:
    good = st[st.good].session.tolist()
    scored = st[st.scored].session.tolist()
    first60, last60 = scored[:60], scored[-60:]
    names = set(u.symbol[u.session.isin(first60)])
    late_pack = set().union(*[set(W["daily"][s].symbol) for s in last60])
    last_seen = {}
    for s in good:
        for x in W["daily"][s].symbol:
            last_seen[x] = s
    gone = sorted(names - late_pack)
    allp = [len(W["daily"][s]) for s in good]
    RES["dead_tickers"] = {
        "E12_names_first_60_scored_sessions": len(names),
        "of_them_absent_from_every_pack_of_last_60_scored_sessions": len(gone),
        "share_gone": round(len(gone) / len(names), 4), "gone_names_last_seen": {x: last_seen[x] for x in gone},
        "E12_symbols_ever": int(u.symbol.nunique()),
        "E12_symbols_absent_from_the_last_20_good_packs (in_last20_packs = False)": int(u.symbol[~u.in_last20_packs].nunique()),
        "pack_symbols_first_good_session": allp[0], "pack_symbols_last_good_session": allp[-1],
        "pack_symbols_min_max": [min(allp), max(allp)],
        "note": "names never pulled into the packs are invisible; the 2-year history tier is survivor-biased (KNOWLEDGE)"}


def check_overlap(out: str, u: pd.DataFrame) -> None:
    """Names, sides and decision clock of the stored catalogue only; rows after 2026-12-23 are skipped unread."""
    rows = []
    with open(os.path.join(B.ROOT, "research", "bdi", "moves", "moves.csv"), newline="") as f:
        rd = csv.reader(f)
        hd = next(rd)
        ix = {k: hd.index(k) for k in ("date", "side", "symbol", "decision", "set")}
        for ln in rd:
            if ln[ix["date"]] > "2026-12-23":
                continue
            rows.append({k: ln[i] for k, i in ix.items()})
    mv = pd.DataFrame(rows)
    key = u.set_index(["session", "symbol"])
    ses = set(u.session.unique())
    r = {}
    for name, g in list(mv.groupby("set")) + [("all + lite-1m", mv[mv["set"].isin(["all", "lite-1m"])])]:
        g = g[g.date.isin(ses)]
        late = g[g.decision >= "12:00"]
        n = hit = in_e = top50 = 0
        per = []
        for dd, x in late.groupby("date"):
            h = 0
            for row in x.itertuples():
                n += 1
                if (dd, row.symbol) not in key.index:
                    continue
                k = key.loc[(dd, row.symbol)]
                in_e += 1
                s = "u" if row.side == "long" else "d"
                rk = int(k[f"aft_rank_{s}"])
                h += 1 <= rk <= 25
                top50 += 1 <= rk <= 50
            hit += h
            per.append(h / len(x))
        r[name] = {"common_sessions": int(g.date.nunique()), "sessions_with_a_row_decided_at_or_after_1200": len(per),
                   "date_range": [g.date.min(), g.date.max()] if len(g) else [],
                   "stored_rows": int(len(g)), "stored_rows_decided_at_or_after_1200": n,
                   "of_them_name_in_E12": in_e, "of_them_in_AFT_top25_of_that_side": hit,
                   "of_them_in_AFT_top50_of_that_side": top50,
                   "share_in_AFT_top25": round(hit / n, 4) if n else None,
                   "share_in_AFT_top25_among_names_in_E12": round(hit / in_e, 4) if in_e else None,
                   "per_session_median": round(float(np.median(per)), 3) if per else None}
    r["registered_headline_set"] = "all (whole-universe set, as KH-04's overlap check); the other sets are shown beside it"
    r["bar_55pct"] = bool((r.get("all", {}).get("share_in_AFT_top25") or 0) >= 0.55)
    RES["overlap_stored_catalogue"] = r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="counts,structure,dead,overlap,seam,indep")
    a = ap.parse_args()
    out = a.out
    path = os.path.join(out, "check_build.json")
    if os.path.exists(path):
        RES.update(json.load(open(path)))
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    u = pd.read_parquet(os.path.join(out, "universe12.parquet"))
    feats = json.load(open(os.path.join(out, "build_counts.json")))["feature_cols"]
    only = a.only.split(",")
    good = st[st.good].session.tolist()
    W = B4.load_world(out, good) if set(only) & {"dead", "seam"} else None
    N = B.load_noon(out, good) if "seam" in only else None
    for name, fn in (("counts", lambda: check_counts(out, u, st)), ("structure", lambda: check_structure(out, u, st)),
                     ("dead", lambda: check_dead(out, u, st, W)), ("overlap", lambda: check_overlap(out, u)),
                     ("seam", lambda: check_seam(out, u, st, W, N, feats)),
                     ("indep", lambda: check_indep(out, u, st))):
        if name in only:
            fn()
            log(f"check {name} done")
            if os.path.exists(path):                       # checks may run in parallel processes: merge on write
                RES.update({k: v for k, v in json.load(open(path)).items() if k not in RES})
            json.dump(RES, open(path, "w"), indent=1, default=str)
    RES["configurations_scored_so_far"] = 0
    json.dump(RES, open(path, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
