# Educational only — not financial advice
"""Educational only — not financial advice

KH-06 build checks -> <out>/check_build.json (copied to the run folder's build/).

Prints / writes COUNTS, shares of missing data and numerical differences only - never an outcome statistic (no
mean of a move, no membership rate by feature or flag, no recall, no R).

  counts     sessions by block, list sizes, INFRA floors of PREREG section 8, decision-time states, tier seam
  structure  duplicates, split dates, locked block, clock (0 entries before 09:51 / 10:31, labels from bars at or
             after the anchor), LR8 = mcf.costs, percentile ranks recomputed with separate code, sha256
  seam       re-downloaded packs, at BOTH decision times (09:50 and 10:30):
             (a) every bar starting at or after the decision REMOVED -> reduce-level facts identical
             (b) removed for half of the names and CHANGED for the other half, every later session cut, the whole
                 universe rebuilt -> no feature column may change (while targets do change)
             (c) every bar starting before the anchor removed except the decision reference -> no label changes
  indep      sample rows and whole lists recomputed from re-downloaded packs with separate plain pandas / loop code
  dead       names eligible early and gone from the late packs (survivorship)
  overlap    stored Live Move Hunt catalogue down rows decided at or after 09:50 vs the rebuilt D25_950 (names only)
  catalyst   calendar / news rows attached to a name-session are all stamped before that decision (separate code)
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
import build_kh06 as B  # noqa: E402
import importlib.util  # noqa: E402


def _load(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C5 = _load("check_build_kh05", os.path.join(B.RUNS, "2026-12-30-KH-afternoon-movers", "code", "check_build05.py"))
C4 = C5.C4                                   # KH-04's checks: sha, n_diff, read_pack_plain
B5, B4, K3 = B.B5, B.B4, B.K3
RES: dict = {}
log = B.log
sha, n_diff = C4.sha, C4.n_diff
TARGETS = ["y_dn950", "y_up950", "y_dn1030", "y_up1030", "y_dn950_pct", "y_daydn", "dn950_rank", "up950_rank",
           "dn1030_rank", "up1030_rank"]
STEMS = ("universe06", "dnlist950", "dnlist1030", "uplist950", "uplist1030")


# ----------------------------------------------------------------------------------------------------------
def check_counts(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    bc = json.load(open(os.path.join(out, "build_counts.json")))["counts"]
    sc = u[u.split.isin(["dev", "holdout"])]
    per = sc.groupby(["split", "dev_part", "tier", "session"], sort=False).agg(
        n_E=("symbol", "size"), n_E2=("in_e1030", "sum"), dn950=("y_dn950", "sum"), up950=("y_up950", "sum"),
        dn1030=("y_dn1030", "sum"), up1030=("y_up1030", "sum"), dnp=("y_dn950_pct", "sum"),
        daydn=("y_daydn", "sum"), mapped=("sec_mapped", "sum")).reset_index()
    blocks = st[st.good].groupby("block").size().to_dict()
    dp = st[st.good & (st.block == "dev")].groupby("dev_part").size().to_dict()
    tiers = st[st.good & (st.block == "holdout")].groupby("tier").size().to_dict()
    k4 = bc["kh04_rows_by_split"]
    lost = bc["lost_to_1030_coverage_by_split"]
    lost_share = {sp: round(lost.get(sp, 0) / k4[sp], 5) for sp in ("dev", "holdout")}
    scs = st[st.scored]
    part = np.where(scs.block == "dev", "dev_" + scs.dev_part, "holdout")
    states = {}
    for p in ("dev_fit", "dev_score", "holdout"):
        x = scs[part == p]
        states[p] = {"sessions": int(len(x)), "S950": x.S950.value_counts().to_dict(),
                     "S1030": x.S1030.value_counts().to_dict(),
                     "BR950_true": int((x.BR950.astype(str) == "True").sum()),
                     "ORH1030_true": int((x.ORH1030.astype(str) == "True").sum())}
    for t in ("2y", "live"):
        x = scs[(scs.block == "holdout") & (scs.tier == t)]
        states[f"holdout_{t}"] = {"sessions": int(len(x)), "S950": x.S950.value_counts().to_dict(),
                                  "S1030": x.S1030.value_counts().to_dict()}
    full = lambda a, b: int(((per[a] == 25) & (per[b] == 25)).sum())  # noqa: E731
    sco = sc[(sc.split == "holdout") | (sc.dev_part == "score")]
    lane_c = {}
    for a, sfx in (("950", ""), ("1030", "_1030")):
        for name, x in (("dev_score", sco[sco.split == "dev"]), ("holdout", sco[sco.split == "holdout"])):
            if a == "1030":
                x = x[x.in_e1030]
            sh = x[f"shortable{a}"]
            lane_c[f"{a}_{name}"] = {
                "eligible_rows": int(len(x)), "sessions": int(x.session.nunique()),
                "no_entry_bar": int((x[f"m_e{sfx}"] < 0).sum()),
                "entry_but_no_90min_exit": int(((x[f"m_e{sfx}"] >= 0) & ~x[f"valid90{sfx}"]).sum()),
                "short_trade_valid": int(x[f"ts_valid{sfx}"].sum()),
                "share_dropped_for_entry_or_exit": round(float(1 - x[f"ts_valid{sfx}"].mean()), 5),
                "shortable_rows (common, etb, not restricted at entry)": int(sh.sum()),
                "shortable_rows_with_a_valid_trade": int((sh & x[f"ts_valid{sfx}"]).sum()),
                "shortable_names_per_session_median": float(x[sh].groupby("session").size().median()),
                "max_possible_C1_events (50 a session)": int(50 * x.session.nunique()),
                "not_common": int((~x.common).sum()), "common_not_etb": int((x.common & ~x.etb).sum()),
                "common_etb_restricted_at_entry": int((x.common & x.etb & x[f"ssr{a}"]).sum())}
    cov = json.load(open(os.path.join(out, "sector_coverage.json")))
    worst_fund = max(max(cov["fund_sessions_without_a_0949_leg"].values()),
                     max(cov["fund_sessions_without_a_1029_leg"].values())) / cov["sessions_with_rows"]
    up_dev = states["dev_score"]["S950"].get("up", 0)
    up_ho = states["holdout"]["S950"].get("up", 0)
    r = {"pack_sessions": int(len(st)), "good_sessions": int(st.good.sum()),
         "excluded": st[~st.good][["session", "block", "excluded"]].to_dict("records"),
         "good_by_block": blocks, "dev_parts": dp, "holdout_by_tier": tiers,
         "rows_by_split": u.split.value_counts().to_dict(),
         "rows_dev_by_part": sc[sc.split == "dev"].dev_part.value_counts().to_dict(),
         "rows_holdout_by_tier": sc[sc.split == "holdout"].tier.value_counts().to_dict(),
         "symbols": int(u.symbol.nunique()),
         "E950_rows_by_split": k4, "kh04_BUILD_reference": {"dev": 296363, "holdout": 164756, "all": 472227},
         "E950_rows_match_kh04_BUILD": bool(k4.get("dev") == 296363 and k4.get("holdout") == 164756
                                            and bc["e950_rows"] == 472227),
         "lost_to_1030_coverage_rows": lost, "lost_to_1030_coverage_share": lost_share,
         "lost_fewer_than_45_bars": bc["lost_fewer_than_45_bars"],
         "median_n_E950": per.groupby("split").n_E.median().to_dict(),
         "min_n_E950": per.groupby("split").n_E.min().to_dict(),
         "median_n_E1030": per.groupby("split").n_E2.median().to_dict(),
         "scored_sessions": int(len(per)),
         "sessions_with_25_plus_25": {"09:50 anchor (y_dn950, y_up950)": full("dn950", "up950"),
                                      "10:30 anchor (y_dn1030, y_up1030)": full("dn1030", "up1030"),
                                      "% label (y_dn950_pct)": int((per.dnp == 25).sum()),
                                      "DAYDN": int((per.daydn == 25).sum())},
         "decision_time_states (session counts)": states,
         "feature_missing_cells": {f: int(sc[f"{f}_miss"].sum()) for f in B.BASE9 + B.S12},
         "feature_missing_cells_1030": {f: int(sc[f"{f}_miss1030"].sum()) for f in B.BASE9 + B.T3 + B.S12 + B.X1030},
         "pd_vr_missing_rows (fewer than 15 rows before the prior session)": int(sc.pd_vr.isna().sum()),
         "sector_mapped_share_of_E950_rows": cov["sector_mapped_share_of_E950_rows"],
         "sector_mapped_share_of_common_rows": cov["sector_mapped_share_of_common_rows"],
         "sector_mapped_names_per_session_min": int(per.mapped.min()),
         "fund_missing_share_worst": round(float(worst_fund), 5),
         "prev_bar_not_lag1_rows": int((~sc.prev_is_lag1).sum()),
         "hist_gap_rows": sc.groupby("split").hist_gap.sum().to_dict(),
         "hist_gap_share": {k: round(float(v), 5) for k, v in sc.groupby("split").hist_gap.mean().items()},
         "beta_default_1_rows": int((sc.beta_n < 30).sum()),
         "class_unknown_rows": int((~sc.class_known).sum()),
         "common_rows": sc.groupby("split").common.sum().to_dict(),
         "lev_inv_rows": sc.groupby("split").lev_inv.sum().to_dict(),
         "etb_rows": sc.groupby("split").etb.sum().to_dict(),
         "ssr_f_rows (restricted at 09:50)": sc.groupby("split").ssr_f.sum().to_dict(),
         "ssr_f_1030_rows": sc.groupby("split").ssr_f_1030.sum().to_dict(),
         "ssr950_rows (restricted at the 09:51 entry)": sc.groupby("split").ssr950.sum().to_dict(),
         "ssr1030_rows": sc.groupby("split").ssr1030.sum().to_dict(),
         "fact_rows_950 (F4-F15, counts of name-sessions with the fact)":
             {f"F{i}": int(sc[f"F{i}_950"].sum()) for i in range(4, 16)},
         "fact_rows_1030": {f"F{i}": int(sc.loc[sc.in_e1030, f"F{i}_1030"].sum()) for i in range(4, 16)},
         "in_last20_packs_false_rows": {k: int(v) for k, v in (~sc.in_last20_packs).groupby(sc.split).sum().items()},
         "half_spread_missing_rows": int(sc.hs_x_bp.isna().sum()),
         "entry_minute_counts_0951": {K3.hhmm(int(k)) if k >= 0 else "none": int(v)
                                      for k, v in sc.m_e.value_counts().sort_index().items()},
         "entry_minute_counts_1031": {K3.hhmm(int(k)) if k >= 0 else "none": int(v)
                                      for k, v in sc.m_e_1030.value_counts().sort_index().items()},
         "lane_C_counts": lane_c}
    cat_path = os.path.join(out, "catalyst_counts.json")
    cc = json.load(open(cat_path)) if os.path.exists(cat_path) else {}
    r["catalyst_counts"] = cc
    b950 = cc.get("950", {})
    news = cc.get("news", {})
    r["infra"] = {
        "dev_fit>=90": dp.get("fit", 0) >= 90, "dev_score>=150": dp.get("score", 0) >= 150,
        "holdout>=120": blocks.get("holdout", 0) >= 120,
        "median_E950>=800": bool(min(r["median_n_E950"].values()) >= 800),
        "every_scored_session_has_25+25_at_both_anchors": bool(
            r["sessions_with_25_plus_25"]["09:50 anchor (y_dn950, y_up950)"] == len(per)
            and r["sessions_with_25_plus_25"]["10:30 anchor (y_dn1030, y_up1030)"] == len(per)),
        "lost_to_1030_coverage<=10%": bool(max(lost_share.values()) <= 0.10),
        "A3_W6_up_state_sessions (dev_score>=35, holdout>=30)": bool(up_dev >= 35 and up_ho >= 30),
        "A3_up_state_sessions": {"dev_score": up_dev, "holdout": up_ho},
        "sector_mapped_share>=60%": bool(min(cov["sector_mapped_share_of_E950_rows"].values()) >= 0.60),
        "no_fund_missing_from_more_than_5%_of_sessions": bool(worst_fund <= 0.05),
        "B1_sessions_with_ge3_marked>=60": bool(b950.get("sessions_with_ge3_bad_marks", 0) >= 60),
        "B1_marked_name_sessions>=600": bool(b950.get("earn_bad_rows", 0) >= 600),
        "B1_values": {"sessions_with_ge3_bad_marks": b950.get("sessions_with_ge3_bad_marks"),
                      "earn_bad_rows": b950.get("earn_bad_rows"),
                      "bad_rows_in_sessions_with_ge3": b950.get("bad_rows_in_sessions_with_ge3")},
        "F1_F2_sessions_inside_calendar_range>=100": bool(cc.get("sessions_inside_calendar_range", 0) >= 100),
        "F3_live_ingested_sessions>=35": bool(news.get("live_ingested_sessions", 0) >= 35),
        "lane_C_shortable_events_reachable (dev_score>=2000, holdout>=1500)": bool(
            lane_c["950_dev_score"]["shortable_rows_with_a_valid_trade"] >= 2000
            and lane_c["950_holdout"]["shortable_rows_with_a_valid_trade"] >= 1500),
        "lane_C_note": "the top 50 of RDN950 does not exist at build: analyst C counts C1's shortable events, the "
                       "dropped share and the unmatched share on the list; here: all eligible rows",
        "earliest_footer_ts>=2025-03-01": bool(pd.to_datetime(st.footer_min_utc).min()
                                               >= pd.Timestamp("2025-03-01", tz="UTC")),
        "earliest_footer_ts": str(pd.to_datetime(st.footer_min_utc).min())}
    hard = ["dev_fit>=90", "dev_score>=150", "holdout>=120", "median_E950>=800",
            "every_scored_session_has_25+25_at_both_anchors", "earliest_footer_ts>=2025-03-01"]
    r["infra"]["hard_floors_pass"] = bool(all(r["infra"][k] for k in hard))
    # ---- tier seam ----
    g = st[st.good].reset_index(drop=True)
    i0 = int(g.index[g.session == "2026-10-06"][0])
    a, b = g.session[i0 - 10:i0].tolist(), g.session[i0:i0 + 10].tolist()
    seam = {}
    for name, ss in (("last_10_sessions_2y", a), ("first_10_sessions_live", b)):
        x = u[u.session.isin(ss)]
        p = x.groupby("session")
        with np.errstate(all="ignore"):
            big = (np.abs(np.log(x.o930 / x.prev_close)) >= np.log(1.10)).groupby(x.session).sum()
        seam[name] = {"pack_symbols_min_max": [int(g.n_symbols[g.session.isin(ss)].min()),
                                               int(g.n_symbols[g.session.isin(ss)].max())],
                      "n_E950_min_max": [int(p.size().min()), int(p.size().max())],
                      "n_E1030_min_max": [int(p.in_e1030.sum().min()), int(p.in_e1030.sum().max())],
                      "sector_mapped_share_min_max": [round(float(p.sec_mapped.mean().min()), 4),
                                                      round(float(p.sec_mapped.mean().max()), 4)],
                      "hist_gap_rows_min_max": [int(p.hist_gap.sum().min()), int(p.hist_gap.sum().max())],
                      "rows_opening_10pct_from_prev_close_min_max": [int(big.min()), int(big.max())]}
    seam["break_list_2026-10-06"] = [x for x in bc["break_list"] if x["session"] == "2026-10-06"]
    fl = B.fund_legs(B4.daily_features(WORLD["W"], WORLD["good"]), WORLD["R"], WORLD["good"])
    f6 = fl[fl.session == "2026-10-06"]
    with np.errstate(all="ignore"):
        seam["fund_open_over_prev_close_2026-10-06 (17 funds + SPY)"] = {
            row.symbol: round(float(row.o930 / row.prev_close), 4) for row in f6.itertuples()}
    r["tier_seam"] = seam
    RES["counts"] = r


# ----------------------------------------------------------------------------------------------------------
def check_structure(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    r = {}
    r["duplicate_rows"] = int(u.duplicated(["session", "symbol"]).sum())
    r["rows_in_excluded_or_warmup1_sessions"] = int((~u.session.isin(st[st.good & (st.block != "warmup1")].session)).sum())
    r["rows_before_2025_03_03 (the locked block ends 2025-02-28)"] = int((u.session < "2025-03-03").sum())
    r["rows_inside_locked_block_2024-11-01..2025-02-28"] = int(((u.session >= B.LOCK[0]) & (u.session <= B.LOCK[1])).sum())
    r["release_tags_listed"] = sorted(K3.list_assets(out).keys())
    r["any_2024_tag_listed"] = bool(any("2024" in t for t in r["release_tags_listed"]))
    r["max_session"] = u.session.max()
    for stem in STEMS:
        d = pd.read_parquet(os.path.join(out, f"{stem}_dev.parquet"), columns=["session"])
        h = pd.read_parquet(os.path.join(out, f"{stem}_holdout.parquet"), columns=["session"])
        r[f"{stem}_dev_range"] = [d.session.min(), d.session.max()]
        r[f"{stem}_holdout_range"] = [h.session.min(), h.session.max()]
    cat_p = os.path.join(out, "catalyst06_holdout.parquet")
    if os.path.exists(cat_p):
        c = pd.read_parquet(cat_p, columns=["session", "split"])
        r["catalyst06_holdout_range"] = [c.session.min(), c.session.max()]
        r["catalyst06_non_holdout_rows"] = int((c.split != "holdout").sum())
    sd = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    r["sessions_csv_expost_filled_outside_dev"] = int(((sd.block != "dev") & (sd.expost_type != "")).sum())
    r["sessions_csv_expost_filled_dev_good"] = int(((sd.block == "dev") & (sd.expost_type != "")).sum())
    r["universe_has_no_expost_column"] = bool(not any("expost" in c for c in u.columns))
    for a, sfx, lo in (("0951", "", 21), ("1031", "_1030", 61)):
        e = u[u[f"m_e{sfx}"] >= 0]
        r[f"entry_{a}_minute_min_max"] = [K3.hhmm(int(e[f"m_e{sfx}"].min())), K3.hhmm(int(e[f"m_e{sfx}"].max()))]
        r[f"entry_{a}_before_the_registered_minute"] = int((e[f"m_e{sfx}"] < lo).sum())
        v = u[u[f"valid90{sfx}"]]
        r[f"exit_{a}_before_entry_or_after_entry_plus_89"] = int(((v[f"mx90{sfx}"] < v[f"m_e{sfx}"])
                                                                 | (v[f"mx90{sfx}"] > v[f"m_e{sfx}"] + 89)).sum())
        r[f"stop_{a}_outside_entry..entry_plus_89"] = int(sum(
            ((u[f"{t}_stop_min{sfx}"] < u[f"m_e{sfx}"]) | (u[f"{t}_stop_min{sfx}"] > u[f"m_e{sfx}"] + 89)).sum()
            for t in ("tl", "ts")))
        r[f"spy_entry_{a}_not_open_rows"] = int(((u[f"m_e{sfx}"] >= 0) & ~u[f"spy_e_is_open{sfx}"]).sum())
    r["m_c1029_after_1029_in_E1030"] = int((u.m_c1029[u.in_e1030] > 59).sum())
    r["c1029_older_than_1025_in_E1030"] = int((u.m_c1029[u.in_e1030] < 55).sum())
    for a, m0 in (("950", 20), ("1030", 60)):
        for side in ("dn", "up"):
            x = pd.read_parquet(os.path.join(out, f"{side}list{a}.parquet"))
            k = f"{side}list{a}"
            r[f"{k}_ranks"] = [int(x["rank"].min()), int(x["rank"].max())]
            r[f"{k}_decisions_before_anchor"] = int((x.m_dec < m0).sum())
            r[f"{k}_extremes_before_anchor"] = int((x.m_ext < m0).sum())
            r[f"{k}_decisions_after_1530"] = int((x.m_dec > 360).sum())
            r[f"{k}_extremes_after_1554"] = int((x.m_ext > 384).sum())
            r[f"{k}_extreme_before_decision_or_beyond_90min"] = int(((x.m_ext < x.m_dec) | (x.m_ext > x.m_dec + 89)).sum())
            r[f"{k}_decision_range"] = [K3.hhmm(int(x.m_dec.min())), K3.hhmm(int(x.m_dec.max()))]
            r[f"{k}_rows_not_25_per_session"] = int((x.groupby("session").size() != 25).sum())
    r["y_dn1030_outside_E1030"] = int((u.y_dn1030 & ~u.in_e1030).sum() + (u.y_up1030 & ~u.in_e1030).sum())
    # ---- percentile ranks recomputed with separate code (scipy) on 12 sessions ----
    from scipy.stats import rankdata
    rng = np.random.default_rng(3)
    worst = 0.0
    ses = rng.choice(u.session.unique(), 12, replace=False)
    src = {f: f for f in B.BASE9 + B.T3 + B.X1030 + tuple(x for x in B.S12 if x not in B.S12_TV)}
    src.update({f: f"{f}_1030" for f in B.S12_TV})
    for s in ses:
        x = u[u.session == s]
        for f in B.BASE9 + B.S12:
            v = x[f].to_numpy(float)
            ok = np.isfinite(v)
            pr = np.full(len(v), 0.5)
            pr[ok] = (rankdata(v[ok]) - 0.5) / ok.sum()
            worst = max(worst, float(np.abs(pr - x[f"{f}_pr"].to_numpy()).max()))
        x2 = x[x.in_e1030]
        for f, c in src.items():
            v = x2[c].to_numpy(float)
            ok = np.isfinite(v)
            pr = np.full(len(v), 0.5)
            pr[ok] = (rankdata(v[ok]) - 0.5) / ok.sum()
            worst = max(worst, float(np.abs(pr - x2[f"{f}_pr1030"].to_numpy()).max()))
        worst = max(worst, float(x.loc[~x.in_e1030, [f"{f}_pr1030" for f in src]].notna().to_numpy().sum()))
        q = np.minimum(np.floor(x.ladv_pr.to_numpy() * 3), 2)
        worst = max(worst, float(np.abs(q - x.ladv_t3.to_numpy()).max()))
    r["percentile_rank_max_gap_12_sessions"] = worst
    # ---- quote formula, LR8 formula against mcf.costs.lot_costs ----
    q = 0.0
    for sfx in ("", "_1030"):
        t = u[u[f"ts_valid{sfx}"]]
        q = max(q, float((t[f"ts_R_lr8{sfx}"] - 2 * t.hs_x_bp * t[f"p_e{sfx}"] / 1e4 / t.one_r
                          - t[f"ts_R_quote{sfx}"]).abs().max()))
    r["quote_formula_max_gap_R"] = q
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
    wg = ws = 0.0
    for sfx in ("", "_1030"):
        x = u[u[f"ts_valid{sfx}"]].sample(2000, random_state=1)
        pe = x[f"p_e{sfx}"]
        strict = 2 * (0.01 + 1e-4 * pe) + 1.4e-4 * pe
        ws = max(ws, float((strict / x.one_r - x[f"cost_strict_R{sfx}"]).abs().max()))
        x = u[u[f"ts_valid{sfx}"] & ~u[f"ts_stopped{sfx}"] & u.split.isin(["dev", "holdout"])].sample(300, random_state=2)
        for row in x.itertuples():
            pe = getattr(row, f"p_e{sfx}")
            tot = MC.lot_costs(1, pe, 1.0, [(1.0, pe, "timestop")], None, dt.date.fromisoformat(row.session), model)["total"]
            wg = max(wg, abs((getattr(row, f"ts_gross_R{sfx}") - tot / row.one_r) - getattr(row, f"ts_R_lr8{sfx}")))
    r["strict_formula_max_gap_R"] = ws
    r["unstopped_short_R_lr8_vs_mcf_costs_max_gap_R_600_rows"] = wg
    zero = ["duplicate_rows", "rows_in_excluded_or_warmup1_sessions", "rows_before_2025_03_03 (the locked block ends 2025-02-28)",
            "rows_inside_locked_block_2024-11-01..2025-02-28", "sessions_csv_expost_filled_outside_dev",
            "m_c1029_after_1029_in_E1030", "c1029_older_than_1025_in_E1030", "y_dn1030_outside_E1030"] + \
           [k for k in r if k.endswith(("_before_the_registered_minute", "_before_entry_or_after_entry_plus_89",
                                        "_outside_entry..entry_plus_89", "_decisions_before_anchor",
                                        "_extremes_before_anchor", "_decisions_after_1530", "_extremes_after_1554",
                                        "_extreme_before_decision_or_beyond_90min", "_rows_not_25_per_session"))]
    r["pass"] = bool(all(r[k] == 0 for k in zero) and not r["any_2024_tag_listed"] and r["max_session"] <= "2026-12-23"
                     and r["universe_has_no_expost_column"]
                     and all(r[f"{s}_dev_range"][1] <= "2026-05-21" and r[f"{s}_holdout_range"][0] >= "2026-06-01"
                             for s in STEMS)
                     and worst < 1e-12 and q < 1e-9 and worst_c < 1e-12 and wg < 1e-9 and ws < 1e-12)
    RES["structure"] = r
    files = {}
    for stem in STEMS:
        for sfx in ("", "_dev", "_holdout"):
            p = os.path.join(out, f"{stem}{sfx}.parquet")
            files[f"{stem}{sfx}.parquet"] = {"rows": int(len(pd.read_parquet(p, columns=["session"]))), "sha256": sha(p),
                                             "bytes": os.path.getsize(p)}
    files["universe06.parquet"]["columns"] = int(u.shape[1])
    for f in ("catalyst06_holdout.parquet", "sessions.csv", "daytype_holdout.csv", "daystate_counts.json",
              "sector_coverage.json", "build_counts.json", "catalyst_counts.json", "news_all.parquet"):
        p = os.path.join(out, f)
        if os.path.exists(p):
            files[f] = {"sha256": sha(p), "bytes": os.path.getsize(p)}
            if f.endswith(".parquet"):
                files[f]["rows"] = int(len(pd.read_parquet(p, columns=["symbol"])))
    for f in ("build_kh06.py", "check_build06.py"):
        files[f"code/{f}"] = {"sha256": sha(os.path.join(HERE, f))}
    files["reused code/build_kh05.py"] = {"sha256": sha(B5.__file__)}
    files["reused code/build_kh04.py"] = {"sha256": sha(B4.__file__)}
    files["reused code/build_kh03.py"] = {"sha256": sha(K3.__file__)}
    files["reused code/build_news.py"] = {"sha256": sha(os.path.join(B.RUNS, "2026-12-28-KH-midsession-news", "code",
                                                                     "build_news.py"))}
    for name, p in (("sector_map.csv", B.SECTOR_MAP), ("peermap.csv", B.PEER_MAP), ("earnings_calendar.csv", B.EARN_CAL)):
        files[f"input {name}"] = {"sha256": sha(p)}
    RES["files"] = files


# ----------------------------------------------------------------------------------------------------------
def check_seam(out: str, u: pd.DataFrame, st: pd.DataFrame, W: dict, R: dict, feats: dict, shard: str) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    classes = B4.load_classes()
    rng = np.random.default_rng(6)
    tests = ["2025-04-07", "2025-06-12", "2025-09-09", "2025-12-10", "2026-02-11", "2026-05-21", "2026-06-01",
             "2026-09-17", "2026-10-06", "2026-11-10", "2026-12-23"]
    i_sh, n_sh = map(int, shard.split("/"))
    tests = [d for k, d in enumerate(tests) if k % n_sh == i_sh]
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    pre4 = ["n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]
    f950, f1030 = feats["at950"], feats["at950"] + feats["at1030_extra"]
    lab950 = [f"{t}{k}_{s}" for t in ("a950_", "a950p_") for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]
    lab1030 = [f"a1030_{k}_{s}" for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"] + \
              ["b_m_e", "b_p_e", "b_px90", "b_mx90", "b_pxcl", "b_mxcl"]
    ent950 = ["m_e", "p_e", "px90", "mx90"]
    res = []
    for d in tests:
        assert d in good, d
        i = good.index(d)
        day = dt.date.fromisoformat(d)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{d}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p, day)
        os.remove(p)
        daily0, cat0, _, _ = B4.reduce_arrays(syms, arr)
        r0 = B.reduce06(syms, arr)
        same_reduce = bool(daily0[list(W["daily"][d].columns)].equals(W["daily"][d]) and r0.equals(R[d])
                           and cat0.equals(W["cat"][d]))
        k4c = pd.DataFrame(B5.cat_raw(arr, 20, 330, B.M_CAP, False, ""))
        same_k4 = bool(k4c.equals(cat0[list(k4c.columns)]))
        row = {"session": d, "block": B4.block_of(d), "tier": K3.tier_tag(day)[0],
               "stored_reduce_reproduced": same_reduce, "cat_raw_equals_kh04_catalogue_raw": same_k4}
        a = u[u.session == d].reset_index(drop=True)
        a0 = u[u.session < d].reset_index(drop=True)
        for tag, m, pre_cols, feat_cols, lab in (("0950", B.M950, B.R06_PRE950, f950, lab950),
                                                 ("1030", B.M1030, B.R06_PRE950 + B.R06_PRE1030, f1030, lab1030)):
            # (a) pure cut at the decision minute, reduce level
            ac = C5.cut_from(arr, m)
            keep = ~np.isnan(ac["close"]).all(axis=1)
            sc_, ac_ = C5.sub(syms, ac, keep)
            row[f"a_{tag}_r06_fact_cells_changed"] = C5.frame_diff(B.reduce06(sc_, ac_), r0, pre_cols)
            row[f"a_{tag}_0950_fact_cells_changed"] = C5.frame_diff(B4.reduce_arrays(sc_, ac_)[0], daily0, pre4)
            rc = B.reduce06(sc_, ac_)
            row[f"a_{tag}_label_cells_still_filled"] = int(rc[[c for c in lab if "_mv_" in c or c == "b_p_e"]]
                                                           .notna().to_numpy().sum())
            # (c) labels only from bars >= the anchor (the decision reference's close kept, the rest scrambled)
            ar = C5.before_only_reference(arr, rng, m)
            row[f"c_{tag}_label_cells_changed"] = C5.frame_diff(B.reduce06(syms, ar), r0, lab)
            if tag == "0950":
                row["c_0950_entry_exit_cells_changed"] = C5.frame_diff(B4.reduce_arrays(syms, ar)[0], daily0, ent950)
            # (b) universe level: half removed, half changed, every later session cut
            ap = C5.cut_and_perturb(arr, rng, m)
            keep = ~np.isnan(ap["close"]).all(axis=1)
            sp_, ap_ = C5.sub(syms, ap, keep)
            daily1, cat1, _, spy1 = B4.reduce_arrays(sp_, ap_)
            r1 = B.reduce06(sp_, ap_)
            W2 = {k: {s: W[k][s] for s in good[:i + 1]} for k in ("daily", "cat", "spy")}
            R2 = {s: R[s] for s in good[:i + 1]}
            W2["daily"][d], W2["cat"][d], W2["spy"][d], R2[d] = daily1, cat1, spy1, r1
            u2, _, _, _ = B.build_universe06(W2, R2, st[st.session <= d], classes)
            b = u2[u2.session == d].reset_index(drop=True)
            b0 = u2[u2.session < d].reset_index(drop=True)
            row[f"b_{tag}_rows"] = int(len(a))
            row[f"b_{tag}_feature_columns"] = len(feat_cols)
            row[f"b_{tag}_feature_cells_changed"] = n_diff(a, b, feat_cols)
            row[f"b_{tag}_move_cells_changed_by_the_perturbation"] = C5.frame_diff(
                r1, r0, [f"a{tag.lstrip('0')}_mv_u", f"a{tag.lstrip('0')}_mv_d"])
            tcol = "y_dn950" if tag == "0950" else "y_dn1030"
            row[f"b_{tag}_target_rows_changed_by_the_perturbation"] = \
                int((a[tcol].to_numpy() != b[tcol].to_numpy()).sum()) if len(a) == len(b) else -1
            row[f"b_{tag}_earlier_rows"] = int(len(a0))
            row[f"b_{tag}_earlier_cells_changed_after_cut"] = n_diff(a0, b0, f1030 + TARGETS)
        res.append(row)
        log(f"seam {d}: {row}")
        json.dump(res, open(os.path.join(out, "chk", f"seam_partial_{i_sh}.json"), "w"), indent=1)
    json.dump(res, open(os.path.join(out, "chk", f"seam_done_{i_sh}_{n_sh}.json"), "w"), indent=1)
    parts = [os.path.join(out, "chk", f"seam_done_{k}_{n_sh}.json") for k in range(n_sh)]
    if not all(os.path.exists(p) for p in parts):
        return
    res = sorted([t for p in parts for t in json.load(open(p))], key=lambda t: t["session"])
    ok = True
    cells = changed = 0
    for t in res:
        ok &= t["stored_reduce_reproduced"] and t["cat_raw_equals_kh04_catalogue_raw"]
        ok &= t["c_0950_entry_exit_cells_changed"] == 0
        for tag in ("0950", "1030"):
            ok &= t[f"a_{tag}_r06_fact_cells_changed"] == 0 and t[f"a_{tag}_0950_fact_cells_changed"] == 0
            ok &= t[f"a_{tag}_label_cells_still_filled"] == 0 and t[f"c_{tag}_label_cells_changed"] == 0
            ok &= t[f"b_{tag}_feature_cells_changed"] == 0 and t[f"b_{tag}_earlier_cells_changed_after_cut"] == 0
            ok &= t[f"b_{tag}_move_cells_changed_by_the_perturbation"] > 0
            cells += t[f"b_{tag}_rows"] * t[f"b_{tag}_feature_columns"]
            changed += max(t[f"b_{tag}_feature_cells_changed"], 0) if t[f"b_{tag}_feature_cells_changed"] >= 0 else 10 ** 9
    RES["seam"] = {"tests": res, "sessions_tested": len(res), "feature_columns_at_0950": len(f950),
                   "feature_columns_at_1030": len(f1030), "feature_cells_checked": int(cells),
                   "feature_cells_changed": int(changed), "pass": bool(ok)}


# ----------------------------------------------------------------------------------------------------------
# Independent recomputation: plain pandas / loops; nothing from build_kh06 / kh05 / kh04 but paths and constants
# ----------------------------------------------------------------------------------------------------------
def plain_bars(m: pd.DataFrame, sym: str) -> pd.DataFrame:
    return m[m.symbol == sym].set_index("m").sort_index()


def plain_intraday(b: pd.DataFrame, cut: int) -> dict:
    x = b[b.index < cut]
    if not len(x):
        return {}
    tp = (x.high + x.low + x.close) / 3.0
    return {"o": float(b[b.index < 20].open.iloc[0]) if (b.index < 20).any() else np.nan,
            "c": float(x.close.iloc[-1]), "lo": float(x.low.min()), "hi": float(x.high.max()),
            "vol": float(x.volume.sum()), "vwap": float((tp * x.volume).sum() / x.volume.sum()) if x.volume.sum() > 0 else np.nan}


def plain_trade(b: pd.DataFrame, e0: int, one_r: float, day: dt.date, hs_bp: float) -> dict:
    """Short and long from the open of the first bar starting e0..e0+4; 1R stop on 1-minute highs / lows from the
    entry bar, stop first, gap through -> the bar open; exit = close of the last bar starting <= entry + 89 (which
    must start within the last 5 minutes of that window)."""
    w = b[(b.index >= e0) & (b.index <= e0 + 4)]
    if not len(w):
        return {"m_e": -1}
    m_e, p_e = int(w.index[0]), float(w.open.iloc[0])
    x = b[(b.index >= m_e) & (b.index <= m_e + 89)]
    last = int(x.index[-1])
    out = {"m_e": m_e, "p_e": p_e, "valid": bool(last >= m_e + 85)}
    if not out["valid"]:
        return out
    px = float(x.close.iloc[-1])
    out["px90"], out["mx90"] = px, last
    base, mkt = K3.lr8_parts(np.array([p_e]), day)
    base, mkt = float(base[0]), float(mkt[0])
    strict = 2 * (0.01 + 1e-4 * p_e) + 1.4e-4 * p_e
    for tag, sd in (("tl", 1.0), ("ts", -1.0)):
        stop = p_e - sd * one_r
        gross, stopped, cost_exit, extra = sd * (px - p_e), False, mkt, 0.0
        for mm, bar in x.iterrows():
            if (sd > 0 and bar.low <= stop) or (sd < 0 and bar.high >= stop):
                fill = min(bar.open, stop) if sd > 0 else max(bar.open, stop)
                gross, stopped = sd * (fill - p_e), True
                cost_exit = extra = max(0.02, 4e-4 * fill)
                break
        out[f"{tag}_stopped"] = stopped
        out[f"{tag}_gross_R"] = gross / one_r
        out[f"{tag}_R_lr8"] = (gross - base - cost_exit) / one_r
        out[f"{tag}_R_strict"] = (gross - strict - extra) / one_r
        out[f"{tag}_R_quote"] = out[f"{tag}_R_lr8"] - 2 * hs_bp * p_e / 1e4 / one_r
    return out


def check_indep(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    smap = pd.read_csv(B.SECTOR_MAP).set_index("symbol").sector.to_dict()
    rng = np.random.default_rng(11)
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    rows, lists, worst = [], [], 0.0
    for d in ("2025-10-22", "2026-11-12"):
        i = good.index(d)
        day = dt.date.fromisoformat(d)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{d}.parquet"))
        m = C4.read_pack_plain(p)
        os.remove(p)
        x = u[u.session == d].set_index("symbol")
        # ---- prior daily rows with plain pandas from the stored daily bars (the reduce is checked in `seam`) ----
        hist = pd.concat([pd.read_parquet(os.path.join(out, "daily", f"{s}.parquet"),
                                          columns=["symbol", "open", "high", "low", "close", "volume"]).assign(g=k)
                          for k, s in enumerate(good[:i])], ignore_index=True)
        v60 = pd.concat([pd.read_parquet(os.path.join(out, "r06", f"{s}.parquet"), columns=["symbol", "vol60"]).assign(g=k)
                         for k, s in enumerate(good[:i])], ignore_index=True)
        pick = []
        for cond in (x.y_dn950, x.y_dn1030 & ~x.y_dn950, x.y_up950, x.lev_inv, ~x.sec_mapped & x.common,
                     x.ts_stopped & x.sec_mapped, ~x.ts_stopped & x.ts_valid & x.sec_mapped, x.ssr_f,
                     x.F6_950, ~x.in_e1030, x.ts_stopped_1030 & ~x.ts_stopped):
            c = sorted(set(x.index[cond.to_numpy()]) - set(pick))
            if c:
                pick.append(str(rng.choice(c)))
        spy_b = plain_bars(m, "SPY")
        spy_h = hist[hist.symbol == "SPY"].sort_values("g")
        spy_pc = float(spy_h.close.iloc[-1])
        for sym in pick:
            r = x.loc[sym]
            h = hist[hist.symbol == sym].sort_values("g")
            pc = float(h.close.iloc[-1])
            prev = h.close.shift()
            tr = np.fmax(h.high - h.low, np.fmax((h.high - prev).abs(), (h.low - prev).abs()))
            atr = float(tr.iloc[-14:].mean())
            b = plain_bars(m, sym)
            exp = {"prev_close": pc, "atr14": atr, "close_prev2": float(h.close.iloc[-2]),
                   "vol_prev": float(h.volume.iloc[-1])}
            vm = h.volume.iloc[-21:-1]
            exp["volm20_prev"] = float(vm.mean()) if len(vm) >= 15 else np.nan
            exp["pd_ret"] = (pc - exp["close_prev2"]) / atr
            exp["pd_vr"] = exp["vol_prev"] / exp["volm20_prev"]
            exp["pd_drop"] = min(exp["pd_ret"], 0.0) * exp["pd_vr"]
            exp["ru5"] = (pc - float(h.close.iloc[-6])) / atr
            hv = v60[v60.symbol == sym].sort_values("g").vol60.iloc[-20:]
            norm60 = float(hv.mean()) if len(hv) == 20 else np.nan
            sec = smap.get(sym, "unmapped")
            beta = float(r.beta)                                   # KH-04's beta (checked in KH-04's build), taken as given
            for sfx, cut in (("", 20), ("_1030", 60)):
                it = plain_intraday(b, cut)
                si = plain_intraday(spy_b, cut)
                ret, sret = np.log(it["c"] / pc), np.log(si["c"] / spy_pc)
                if sec != "unmapped":
                    fh = hist[hist.symbol == sec].sort_values("g")
                    fret = np.log(plain_intraday(plain_bars(m, sec), cut)["c"] / float(fh.close.iloc[-1]))
                else:
                    fret = np.nan
                exp[f"mo_s{sfx}"] = (it["c"] - it["o"]) / atr
                exp[f"rs_spy{sfx}"] = (ret - beta * sret) * pc / atr
                exp[f"rs_sec{sfx}"] = (ret - fret) * pc / atr
                exp[f"sec_mv{sfx}"] = (fret - sret) * 100
                exp[f"tide{sfx}"] = beta * sret * pc / atr
                exp[f"vw_s{sfx}"] = (it["c"] - it["vwap"]) / atr
                exp[f"lo_d{sfx}"] = (it["c"] - it["lo"]) / atr
                exp[f"ssr_f{sfx}"] = float(bool(h.low.iloc[-1] <= 0.9 * h.close.iloc[-2]) or it["lo"] <= 0.9 * pc)
                if cut == 20:
                    exp["gap_s"] = (it["o"] - pc) / atr
                    c950, lo20 = it["c"], it["lo"]
                else:
                    exp["rng_1030"] = (it["hi"] - it["lo"]) / atr
                    b40 = b[(b.index >= 20) & (b.index < 60)]
                    exp["rng_40"] = (b40.high.max() - b40.low.min()) / atr if len(b40) else np.nan
                    exp["rvol_1030"] = it["vol"] / norm60
                    exp["mv950_s"] = (it["c"] - c950) / atr
                    exp["orl_s"] = (it["c"] - lo20) / atr
                    exp["F11_1030"] = float(it["c"] < lo20)
            exp["F4_950"], exp["F5_950"] = float(exp["gap_s"] <= -1), float(exp["gap_s"] >= 1)
            exp["F6_950"] = float(exp["pd_ret"] <= -1 and exp["pd_vr"] >= 1.5)
            exp["F7_950"] = float(exp["ru5"] >= 3)
            exp["F9_950"] = float(exp["rs_sec"] <= -0.5) if np.isfinite(exp["rs_sec"]) else 0.0
            exp["F10_950"], exp["F11_950"] = float(exp["vw_s"] < 0), float(exp["lo_d"] <= 0.10)
            exp["F10_1030"] = float(exp["vw_s_1030"] < 0)
            # ---- labels with a plain loop ----
            for a, m0 in (("950", 20), ("1030", 60)):
                mv = C5.plain_moves(m, [sym], m0, 360, 384).iloc[0]
                exp[f"a{a}_mv_d_atr"], exp[f"a{a}_mv_u_atr"] = mv.dn / atr, mv.up / atr
                if a == "950":
                    exp["a950p_mv_d"], exp["a950p_mv_u"] = mv.pdn, mv.pup
            exp["daydn_atr"] = (float(b[b.index < 20].open.iloc[0]) - float(b.low.min())) / atr
            # ---- both trade forms ----
            for sfx, e0 in (("", 21), ("_1030", 61)):
                t = plain_trade(b, e0, 0.25 * atr, day, float(r.hs_x_bp))
                exp[f"m_e{sfx}"] = t["m_e"]
                if t["m_e"] >= 0:
                    exp[f"p_e{sfx}"] = t["p_e"]
                    exp[f"ts_valid{sfx}"] = float(t["valid"])
                if t.get("valid"):
                    for k in ("px90", "mx90", "tl_stopped", "ts_stopped", "tl_gross_R", "ts_gross_R", "tl_R_lr8",
                              "ts_R_lr8", "tl_R_strict", "ts_R_strict", "tl_R_quote", "ts_R_quote"):
                        exp[f"{k}{sfx}"] = float(t[k])
            gaps = {}
            for k, v in exp.items():
                got = float(r[k])
                if np.isnan(v) and np.isnan(got):
                    continue
                gaps[k] = abs(v - got) / max(1.0, abs(v)) if np.isfinite(v) and np.isfinite(got) else np.inf
            w = max(gaps.values())
            worst = max(worst, w)
            rows.append({"session": d, "symbol": sym, "fields": len(exp), "max_rel_gap": float(w),
                         "worst_field": max(gaps, key=gaps.get)})
        # ---- whole lists for the session, names and order, from the plain moves ----
        for a, m0, pool in (("950", 20, x), ("1030", 60, x[x.in_e1030])):
            mv = C5.plain_moves(m, list(pool.index), m0, 360, 384)
            for side, col in (("dn", "dn"), ("up", "up")):
                mine = C5.top25(mv[col] / pool.atr14)
                theirs = set(pool.index[pool[f"y_{side}{a}"].to_numpy()])
                lists.append({"session": d, "list": f"{side}{a}", "names_differ": len(mine ^ theirs)})
            if a == "950":
                mine = C5.top25(mv["pdn"])
                lists.append({"session": d, "list": "dn950_pct",
                              "names_differ": len(mine ^ set(pool.index[pool.y_dn950_pct.to_numpy()]))})
        log(f"indep {d}: rows {len(rows)} worst {worst:.2e}")
    RES["independent"] = {"rows": rows, "lists": lists, "rows_checked": len(rows), "max_rel_gap": float(worst),
                          "list_names_differ_total": int(sum(x["names_differ"] for x in lists)),
                          "note": "beta and the eligible set are taken from the builder (KH-04's code, checked in "
                                  "KH-04 / KH-05); prior daily rows are re-derived from the stored daily bars with "
                                  "plain pandas; intraday facts, labels, entries, exits and both trade forms from "
                                  "the re-downloaded pack with plain loops",
                          "pass": bool(worst < 1e-9 and sum(x["names_differ"] for x in lists) == 0)}


# ----------------------------------------------------------------------------------------------------------
def check_dead(out: str, u: pd.DataFrame, st: pd.DataFrame, W: dict) -> None:
    good = st[st.good].session.tolist()
    sc = st[st.scored].session.tolist()
    early = set(u.symbol[u.session.isin(sc[:60])])
    late_pack = set().union(*[set(W["daily"][s].symbol) for s in sc[-60:]])
    gone = sorted(early - late_pack)
    RES["dead_tickers"] = {"eligible_in_first_60_scored_sessions": len(early),
                           "of_them_absent_from_every_pack_of_the_last_60": len(gone),
                           "share": round(len(gone) / max(len(early), 1), 4), "names": gone[:60],
                           "E950_symbols_absent_from_the_last_20_good_packs": int(u.symbol[~u.in_last20_packs].nunique()),
                           "note": "names never pulled into the packs are invisible; the 2-year history tier is "
                                   "survivor-biased, which likely UNDERSTATES down-moves (delisted collapsers missing)"}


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
    mv = mv[mv.side != "long"]
    key = u.set_index(["session", "symbol"])[["dn950_rank", "dn1030_rank", "in_e1030"]]
    ses = set(u.session.unique())
    r = {"stored_down_side_labels_seen": sorted(mv.side.unique())}
    for name, g in list(mv.groupby("set")) + [("all + lite-1m", mv[mv["set"].isin(["all", "lite-1m"])])]:
        g = g[g.date.isin(ses)]
        rr = {"common_sessions": int(g.date.nunique()), "date_range": [g.date.min(), g.date.max()] if len(g) else [],
              "stored_down_rows": int(len(g))}
        for a, t0, col in (("950", "09:50", "dn950_rank"), ("1030", "10:30", "dn1030_rank")):
            late = g[g.decision >= t0]
            n = hit = in_e = 0
            for row in late.itertuples():
                n += 1
                if (row.date, row.symbol) not in key.index:
                    continue
                k = key.loc[(row.date, row.symbol)]
                in_e += 1
                hit += 1 <= int(k[col]) <= 25
            rr[f"decided_at_or_after_{t0}"] = n
            rr[f"of_them_name_in_E950 ({a})"] = in_e
            rr[f"of_them_in_D25_{a}"] = hit
            rr[f"share_in_D25_{a}"] = round(hit / n, 4) if n else None
        r[name] = rr
    r["registered_headline_set"] = "all (whole-universe set, as KH-04 / KH-05); the other sets are shown beside it"
    r["bar_55pct"] = bool((r.get("all", {}).get("share_in_D25_950") or 0) >= 0.55)
    RES["overlap_stored_catalogue"] = r


def check_catalyst(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    """Separate code: for every HOLDOUT name-session re-derive F1 / F3 with a per-session pandas filter on the raw
    calendar / news stamps; verify the bad / good marks and F2 on all rows."""
    p = os.path.join(out, "catalyst06_holdout.parquet")
    if not os.path.exists(p):
        RES["catalyst"] = {"status": "not built"}
        return
    c = pd.read_parquet(p)
    h = u[u.split == "holdout"][["session", "symbol", "prev_close", "c950", "c1029", "atr14", "sector", "sec_mapped",
                                 "in_e1030"]]
    c = c.merge(h, on=["session", "symbol"], suffixes=("", "_u"), validate="one_to_one")
    r = {"rows": int(len(c)), "rows_equal_holdout_universe": bool(len(c) == len(h))}
    e = pd.read_csv(B.EARN_CAL, usecols=["symbol", "event_ts_et"])
    e["ts"] = pd.to_datetime(e.event_ts_et)
    r["calendar_rows"] = int(len(e))
    r["calendar_range"] = [e.event_ts_et.min(), e.event_ts_et.max()]
    r["calendar_rows_inside_locked_block"] = int(((e.event_ts_et.str[:10] >= B.LOCK[0]) & (e.event_ts_et.str[:10] <= B.LOCK[1])).sum())
    allses = sorted(st.session.astype(str))
    prev = {s: allses[k - 1] for k, s in enumerate(allses) if k > 0}
    nw = None
    if os.path.exists(os.path.join(out, "news_all.parquet")):
        nw = pd.read_parquet(os.path.join(out, "news_all.parquet"), columns=["id", "created_at", "symbol"])
        nw["ts"] = nw.created_at.dt.tz_convert("America/New_York").dt.tz_localize(None)
        r["news_rows_before_2026-04-29_utc"] = int((nw.created_at < pd.Timestamp("2026-04-29", tz="UTC")).sum())
    bad = {"F1_950": 0, "F1_1030": 0, "F3_950": 0, "F3_1030": 0, "f3_n_950": 0}
    late = 0
    for s, g in c.groupby("session"):
        lo = pd.Timestamp(prev[s] + " 16:00")
        for a, t in (("950", "09:50"), ("1030", "10:30")):
            hi = pd.Timestamp(f"{s} {t}")
            ev = set(e.symbol[(e.ts >= lo) & (e.ts < hi)]) if s >= B.EARN_FROM else set()
            bad[f"F1_{a}"] += int((g.symbol.isin(ev).to_numpy() != g[f"F1_{a}"].to_numpy()).sum())
            late += int((g[f"f1_ts_{a}"][g[f"f1_ts_{a}"] != ""] >= f"{s} {t}").sum())
            if nw is not None:
                x = nw[(nw.ts >= lo) & (nw.ts < hi)]
                cnt = x.groupby("symbol").id.nunique()
                n = g.symbol.map(cnt).fillna(0).astype(int).to_numpy()
                bad[f"F3_{a}"] += int(((n > 0) != g[f"F3_{a}"].to_numpy()).sum())
                if a == "950":
                    bad["f3_n_950"] += int((n != g.f3_n_950.to_numpy()).sum())
                late += int((g[f"f3_ts_{a}"][g[f"f3_ts_{a}"] != ""] >= f"{s} {t}").sum())
    r["rows_where_separate_code_disagrees"] = bad
    r["attached_stamps_at_or_after_the_decision"] = late
    mk = 0
    for a, px in (("950", c.c950), ("1030", c.c1029)):
        ine = np.ones(len(c), bool) if a == "950" else c.in_e1030_u.to_numpy()
        mk += int(((c[f"F1_{a}"] & (px < c.prev_close) & ine) != c[f"earn_bad_{a}"]).sum())
        mk += int(((c[f"F1_{a}"] & (px > c.prev_close) & ine) != c[f"earn_good_{a}"]).sum())
        hurt = c[f"F1_{a}"] & ine & ((c.prev_close - px) / c.atr14 >= 1.0)
        n = hurt.groupby([c.session, c.sector_u]).transform("sum")
        mk += int(((~c[f"F1_{a}"] & ine & c.sec_mapped_u & (n >= 1)) != c[f"F2_{a}"]).sum())
    r["mark_or_F2_rows_where_separate_code_disagrees"] = mk
    r["peer_map_note"] = "F2pm_* (peer-fund grouping) is for ONE descriptive row only; the peer map's fit covers " \
                         "2025-03..08, before every holdout session"
    r["pass"] = bool(r["rows_equal_holdout_universe"] and sum(bad.values()) == 0 and late == 0 and mk == 0
                     and r["calendar_rows_inside_locked_block"] == 0)
    RES["catalyst"] = r


WORLD: dict = {}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="counts,structure,dead,overlap,catalyst,seam,indep")
    ap.add_argument("--shard", default="0/1")
    a = ap.parse_args()
    out = a.out
    path = os.path.join(out, "check_build.json")
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False)
    for c in ("good", "scored", "full"):
        st[c] = st[c].astype(str) == "True"
    u = pd.read_parquet(os.path.join(out, "universe06.parquet"))
    feats = json.load(open(os.path.join(out, "build_counts.json")))["feature_cols"]
    only = a.only.split(",")
    good = st[st.good].session.tolist()
    if set(only) & {"dead", "seam", "counts"}:
        WORLD.update(W=B4.load_world(out, good), R=B.load_r06(out, good), good=good)
    W, R = WORLD.get("W"), WORLD.get("R")
    for name, fn in (("counts", lambda: check_counts(out, u, st)), ("structure", lambda: check_structure(out, u, st)),
                     ("dead", lambda: check_dead(out, u, st, W)), ("overlap", lambda: check_overlap(out, u)),
                     ("catalyst", lambda: check_catalyst(out, u, st)),
                     ("seam", lambda: check_seam(out, u, st, W, R, feats, a.shard)),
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
