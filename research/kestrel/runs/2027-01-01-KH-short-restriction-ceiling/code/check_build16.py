# Educational only — not financial advice
"""Educational only — not financial advice

KH-16 build checks (PREREG.md section 9 "Builder", section 8 INFRA counts).  Prints COUNTS, coverage and
numerical differences only: never a restricted share of a list, a size share, a forward return or an R.

  counts     INFRA floors that can be read from counts (sessions, reference coverage, carry agreement, list rows,
             pair availability, borrow coverage, stored-catalogue overlap)
  structure  split boundaries of every file, duplicates, clocks (no entry before 09:51, list decisions at or after
             their anchor), names_keys has no intraday column, LR8 through mcf.costs, file hashes
  seam       >= 10 sessions re-downloaded (1min + 1day pack): (a) reference close, carry, trip minutes rebuilt
             with separate pandas code; (b) restriction state at minute m rebuilt from bars starting BEFORE m plus
             the open of bar m only, for m = 09:50, each name's entry minute and each list row's decision minute;
             (c) the daily facts do not change when the session's own daily row is removed; (d) crossing events'
             forward prices and list S_after recomputed.

Usage: check_build16.py --out <scratch> [--only counts,structure,seam]   (seamsum = re-total stored seam rows)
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
import build_kh16 as B  # noqa: E402

K3, B4 = B.K3, B.B4
RES: dict = {}
SEAM_DAYS = ("2025-04-07", "2025-05-19", "2025-05-20", "2025-07-07", "2025-10-22", "2026-03-18", "2026-06-01",
             "2026-08-05", "2026-10-06", "2026-11-12", "2026-11-30", "2026-12-16")
KEYS_FORBIDDEN = ("t10", "tdn_", "tup_", "rfrom", "today_", "m_e", "p_e", "ts_", "tl_", "rank", "_rk", "a950",
                  "a1030", "fmv", "open_under", "state", "r950", "r_e", "c950", "lo20", "dclose", "day_low")


def sha(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rd(pan: str, stem: str, cols=None) -> pd.DataFrame:
    """Both blocks of a panel table.  THE CHECK SCRIPT ONLY: counts and numerical differences, no statistic."""
    return pd.concat([pd.read_parquet(os.path.join(pan, f"{stem}_dev.parquet"), columns=cols),
                      pd.read_parquet(os.path.join(pan, f"holdout_outcomes_{stem}.parquet"), columns=cols)],
                     ignore_index=True)


def check_counts(out: str) -> None:
    pan = os.path.join(out, "panel")
    c = json.load(open(os.path.join(pan, "build_counts.json")))
    ss = pd.read_csv(os.path.join(pan, "sessions.csv"), keep_default_na=False)
    g = ss[ss.good.astype(str) == "True"]
    n_dev, n_ho = int((g.block == "dev").sum()), int((g.block == "holdout").sum())
    n_live = int(((g.block == "holdout") & (g.tier == "live")).sum())
    ca = c["carry_agreement"]
    pm = c["pairs"]
    ov = c["stored_catalogue_overlap"].get("all", {})
    b = c["borrow"]
    li = rd(pan, "lists", ["list", "session", "tier", "split", "borrow_known"])
    d950_live = li[(li.list == "D950") & (li.tier == "live")]
    mh = pm.get("main_holdout", {})
    r = {
        "dev_sessions": [n_dev, ">= 270", n_dev >= 270], "holdout_sessions": [n_ho, ">= 130", n_ho >= 130],
        "live_tier_sessions": [n_live, ">= 50", n_live >= 50],
        "earliest_stamp": [c["sessions"]["min_footer_utc"], ">= 2025-03-01", c["sessions"]["min_footer_utc"] >= "2025-03-01"],
        "uliq_reference_close_coverage": [c["ref_close_coverage_uliq"], ">= 0.97", c["ref_close_coverage_uliq"] >= 0.97],
        "carry_daily_vs_prev_minute_pack": [ca["share"], ">= 0.98", ca["share"] >= 0.98],
        "scored_sessions_without_25_D950_rows": [c["sessions"]["scored_sessions_without_25_D950_rows"], "0",
                                                 c["sessions"]["scored_sessions_without_25_D950_rows"] == 0],
        "dated_flag_found_for_D950_rows_live": [round(float(d950_live.borrow_known.mean()), 4), ">= 0.90",
                                                bool(d950_live.borrow_known.mean() >= 0.90)],
        "a15_usable_borrow_file_sessions": [c["a15"]["finra_sessions_good"], ">= 10 (else proxy unvalidated)",
                                            c["a15"]["finra_sessions_good"] >= 10],
        "a3_live_sessions_with_3_carried": [c["a3_live_sessions_with_3_carried_uliq_names"], ">= 35",
                                            c["a3_live_sessions_with_3_carried_uliq_names"] >= 35],
        "b1_holdout_trip_events_with_control": [mh.get("x_events", 0) - mh.get("x_without_control", 0), ">= 300",
                                                mh.get("x_events", 0) - mh.get("x_without_control", 0) >= 300],
        "b1_holdout_sessions_with_event": [mh.get("sessions_with_x", 0), ">= 60", mh.get("sessions_with_x", 0) >= 60],
        "b1_holdout_events_without_control_share": [round(mh.get("x_without_control", 0) / max(mh.get("x_events", 1), 1), 4),
                                                    "<= 0.30", mh.get("x_without_control", 0) <= 0.30 * max(mh.get("x_events", 1), 1)],
        "b2_holdout_sessions_2_in_each_group": [c["b2_sessions_with_2_in_each_group"].get("holdout", 0), ">= 60",
                                                c["b2_sessions_with_2_in_each_group"].get("holdout", 0) >= 60],
        "stored_catalogue_overlap_set_all": [ov.get("share_in_D950"), ">= 0.55 (else 'rebuilt down list' wording)",
                                             bool((ov.get("share_in_D950") or 0) >= 0.55)],
        "kh06_e950_rows_dev_holdout": [[c["rows"]["uliq"].get("dev_2y"), c["rows"]["uliq"].get("holdout_2y", 0) + c["rows"]["uliq"].get("holdout_live", 0)],
                                       "296363 / 164756 (KH-06 BUILD)",
                                       c["rows"]["uliq"].get("dev_2y") == 296363 and
                                       c["rows"]["uliq"].get("holdout_2y", 0) + c["rows"]["uliq"].get("holdout_live", 0) == 164756],
        "d950_rows_dev_holdout": [[c["list_rows"].get("D950_dev"), c["list_rows"].get("D950_holdout")], "7000 / 3525 (KH-06 BUILD)",
                                  c["list_rows"].get("D950_dev") == 7000 and c["list_rows"].get("D950_holdout") == 3525],
        "uliq_rows_without_trade_window": [c["uliq_rows_with_entry_and_exit_but_no_trade_window"], "0",
                                           c["uliq_rows_with_entry_and_exit_but_no_trade_window"] == 0],
        "lr8_vs_mcf_costs": [c["lr8_vs_mcf_costs_max_gap_per_share"], "< 1e-12", c["lr8_vs_mcf_costs_max_gap_per_share"] < 1e-12],
    }
    r["infra_hard_fail"] = [k for k in ("dev_sessions", "holdout_sessions", "live_tier_sessions", "earliest_stamp",
                                        "uliq_reference_close_coverage", "carry_daily_vs_prev_minute_pack",
                                        "scored_sessions_without_25_D950_rows") if not r[k][2]]
    RES["counts"] = r
    for k, v in r.items():
        print("counts", k, v)


def check_structure(out: str) -> None:
    pan = os.path.join(out, "panel")
    r, files = {}, {}
    for stem in ("names", "lists", "events", "pairs", "lowrec", "paths"):
        pd_, ph = os.path.join(pan, f"{stem}_dev.parquet"), os.path.join(pan, f"holdout_outcomes_{stem}.parquet")
        a = pd.read_parquet(pd_, columns=["session"]).session
        b = pd.read_parquet(ph, columns=["session"]).session
        r[f"{stem}_dev_range"], r[f"{stem}_holdout_range"] = [a.min(), a.max()], [b.min(), b.max()]
        for p in (pd_, ph):
            files[os.path.basename(p)] = {"rows": int(pq.ParquetFile(p).metadata.num_rows), "bytes": os.path.getsize(p),
                                          "sha256": sha(p)}
    for f in ("names_keys.parquet", "holdout_outcomes_plive.parquet", "holdout_outcomes_a15_shortvol.parquet",
              "borrow_snapshots.parquet", "borrowfile_flags.parquet", "sessions.csv", "build_counts.json"):
        p = os.path.join(pan, f)
        files[f] = {"bytes": os.path.getsize(p), "sha256": sha(p)}
        if f.endswith(".parquet"):
            files[f]["rows"] = int(pq.ParquetFile(p).metadata.num_rows)
    r["split_boundaries_ok"] = bool(all(r[f"{s}_dev_range"][0] >= "2025-04-07" and r[f"{s}_dev_range"][1] <= "2026-05-21"
                                        and r[f"{s}_holdout_range"][0] >= "2026-06-01" and r[f"{s}_holdout_range"][1] <= "2026-12-23"
                                        for s in ("names", "lists", "events", "pairs", "lowrec", "paths")))
    k = pd.read_parquet(os.path.join(pan, "names_keys.parquet"))
    r["names_keys_columns_with_an_intraday_name"] = [c for c in k.columns if c.startswith(KEYS_FORBIDDEN)]
    r["names_keys_duplicates"] = int(k.duplicated(["session", "symbol"]).sum())
    r["names_keys_session_range"] = [k.session.min(), k.session.max()]
    nm = rd(pan, "names", ["session", "symbol", "split", "in_uliq", "m_e", "p_e", "m_e_1030", "ts_valid", "ts_stopped",
                           "ts_stop_min", "ts_gross_R", "ts_R_lr8", "one_r", "t10", "m_first", "rfrom", "ref_ok",
                           "carry", "open_under", "r_e", "px90", "mx90"])
    r["names_duplicates"] = int(nm.duplicated(["session", "symbol"]).sum())
    r["names_rows_not_in_keys"] = int(len(nm.merge(k[["session", "symbol"]], how="left", indicator=True).query("_merge != 'both'")))
    ul = nm[nm.in_uliq]
    r["entries_before_0951"] = int(((ul.m_e >= 0) & (ul.m_e < 21)).sum())
    r["entries_after_0955"] = int((ul.m_e > 25).sum())
    r["entries_1030_before_1031"] = int(((ul.m_e_1030 >= 0) & (ul.m_e_1030 < 61)).sum())
    r["stops_outside_entry_to_entry_plus_89"] = int((ul.ts_stopped.fillna(False).astype(bool) & ((ul.ts_stop_min < ul.m_e) | (ul.ts_stop_min > ul.m_e + 89))).sum())
    r["exits_outside_entry_plus_85_to_89"] = int(((ul.mx90 >= 0) & ((ul.mx90 < ul.m_e + 85) | (ul.mx90 > ul.m_e + 89))).sum())
    r["rfrom_set_without_reference"] = int(((nm.rfrom >= 0) & ~nm.ref_ok).sum())
    r["state_flags_inconsistent"] = int((nm.carry & nm.open_under).sum() + ((nm.rfrom == 0) & ~(nm.carry | nm.open_under) & ~((nm.t10 == 0))).sum())
    li = rd(pan, "lists", ["list", "session", "symbol", "rank", "t0", "t1", "window_end", "S", "S_after", "blocked", "split"])
    r["list_rows_not_25_per_session"] = {k_: int((g.groupby("session").size() != 25).sum()) for k_, g in li.groupby("list")}
    r["list_rank_duplicates"] = int(li.duplicated(["list", "session", "rank"]).sum())
    anchor = {"D950": 20, "D950pct": 20, "W950pct": 20, "U950": 20, "CAT": 5, "D1030": 60}
    r["list_decisions_before_anchor"] = {k_: int((li[li.list == k_].t0 < a).sum()) for k_, a in anchor.items()}
    r["list_decisions_after_last_point"] = {k_: int((li[li.list == k_].t0 > (330 if k_ == "CAT" else 360)).sum()) for k_ in anchor}
    m = li.list.isin(list(anchor))
    r["list_extreme_before_decision_or_after_window"] = int(((li.t1 < li.t0) | (li.t1 > li.window_end))[m].sum())
    r["list_extreme_after_1554"] = int((li.t1 > 384)[m].sum())
    r["list_S_not_positive"] = int((~(li.S > 0)).sum())
    dn = ~li.list.eq("U950")
    r["list_S_after_outside_0_S"] = int(((li.S_after < -1e-12) | (li.S_after > li.S + 1e-9))[dn].sum())
    ev = rd(pan, "events", ["session", "symbol", "side", "line", "m", "mc5", "mc30", "mc60", "mccl", "m_next_any", "in_uwide"])
    r["events_duplicates"] = int(ev.duplicated(["session", "symbol", "side", "line"]).sum())
    r["events_forward_bar_before_event"] = int(((ev.mc5 >= 0) & (ev.mc5 < ev.m)).sum() + ((ev.mc30 >= 0) & (ev.mc30 < ev.m)).sum()
                                               + ((ev.m_next_any >= 0) & (ev.m_next_any <= ev.m)).sum())
    r["events_forward_bar_beyond_horizon"] = int((ev.mc5 > ev.m + 5).sum() + (ev.mc30 > ev.m + 30).sum() + (ev.mc60 > ev.m + 60).sum() + (ev.mccl > 384).sum())
    pr = rd(pan, "pairs", None)
    p2 = pr[pr.ctl_rank > 0]
    r["pairs_control_is_the_event_name"] = int((p2.x_symbol == p2.ctl_symbol).sum())
    r["pairs_control_outside_30_minutes"] = int(((p2.ctl_m - p2.x_m).abs() > 30).sum())
    r["pairs_control_outside_0950_1500"] = int(((p2.ctl_m < 20) | (p2.ctl_m > 330) | (p2.x_m < 20) | (p2.x_m > 330)).sum())
    r["pairs_outside_caliper"] = int((((p2.ctl_fall_atr - p2.x_fall_atr).abs() > 0.25 * p2.x_fall_atr + 1e-12)).sum())
    r["pairs_more_than_3_controls"] = int((p2.groupby(["kind", "session", "x_symbol"]).size() > 3).sum())
    e10 = ev[(ev.side == "dn") & (ev.line == "1000")][["session", "symbol", "m"]].rename(columns={"symbol": "ctl_symbol", "m": "ctl_t10"})
    q = p2[p2.kind.isin(["main", "wide", "placebo"])].merge(e10, on=["session", "ctl_symbol"], how="left")
    r["pairs_control_trips_on_its_crossing_bar"] = int((q.ctl_t10 == q.ctl_m).sum())
    # ---- LR8 through mcf.costs on 600 unstopped shorts ----
    from mcf import costs as MC
    model = K3._cost_model()
    x = nm[nm.in_uliq & nm.ts_valid.fillna(False).astype(bool) & ~nm.ts_stopped.fillna(False).astype(bool)].sample(600, random_state=16)
    wg = 0.0
    for row in x.itertuples():
        tot = MC.lot_costs(1, row.p_e, 1.0, [(1.0, row.p_e, "timestop")], None, dt.date.fromisoformat(row.session), model)["total"]
        wg = max(wg, abs((row.ts_gross_R - tot / row.one_r) - row.ts_R_lr8))
    r["unstopped_short_R_lr8_vs_mcf_costs_max_gap_R_600_rows"] = wg
    zero = ["names_keys_duplicates", "names_duplicates", "names_rows_not_in_keys", "entries_before_0951", "entries_after_0955",
            "entries_1030_before_1031", "stops_outside_entry_to_entry_plus_89", "exits_outside_entry_plus_85_to_89",
            "rfrom_set_without_reference", "state_flags_inconsistent", "list_rank_duplicates",
            "list_extreme_before_decision_or_after_window", "list_extreme_after_1554", "list_S_not_positive",
            "list_S_after_outside_0_S", "events_duplicates", "events_forward_bar_before_event",
            "events_forward_bar_beyond_horizon", "pairs_control_is_the_event_name", "pairs_control_outside_30_minutes",
            "pairs_control_outside_0950_1500", "pairs_outside_caliper", "pairs_more_than_3_controls",
            "pairs_control_trips_on_its_crossing_bar"]
    r["pass"] = bool(all(r[k_] == 0 for k_ in zero) and r["split_boundaries_ok"] and not r["names_keys_columns_with_an_intraday_name"]
                     and all(v == 0 for d_ in ("list_rows_not_25_per_session", "list_decisions_before_anchor",
                                               "list_decisions_after_last_point") for v in r[d_].values()) and wg < 1e-9)
    r["nonzero"] = {k_: r[k_] for k_ in zero if r[k_] != 0}
    RES["structure"] = r
    RES["files"] = files
    for k_, v in r.items():
        print("structure", k_, v)


def slow_session(day: str, out: str, assets: dict) -> dict:
    """Separate code path: the raw long frames, pandas group-bys, no dense grid, no build function."""
    d = dt.date.fromisoformat(day)
    tmp = os.path.join(out, "chk")
    os.makedirs(tmp, exist_ok=True)
    p1 = K3.download(assets, d, os.path.join(tmp, f"1min-{day}.parquet"))
    dtag, dname = B.daily_pack_name(d)
    p2 = B.download_asset(assets, dtag, dname, os.path.join(tmp, f"chk-{day}-{dname}"))
    lo, _ = K3.footer_range(p2)
    assert lo >= B.FOOTER_MIN_TS
    dy = pq.read_table(p2, filters=[("ts", ">=", B.FOOTER_MIN_TS)]).to_pandas()
    dy["date"] = dy.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    dy = dy[dy.date <= day]
    dy["symbol"] = dy.symbol.astype(str)
    dates = sorted(dy.date[dy.symbol == "SPY"].unique())
    prior = [x for x in dates if x < day]
    a = dy[dy.date == prior[-1]].set_index("symbol")
    b = dy[dy.date == prior[-2]].set_index("symbol") if len(prior) > 1 else None
    ref = pd.DataFrame({"pc": a.close, "pd_low": a.low})
    ref["pc2"] = b.close if b is not None else np.nan
    m = pd.read_parquet(p1)
    os.remove(p1), os.remove(p2)
    et = m.ts.dt.tz_convert("America/New_York")
    m["m"] = et.dt.hour * 60 + et.dt.minute - 570
    m = m[(m.m >= 0) & (m.m < 390) & (m.low > 0)].drop_duplicates(["symbol", "ts"], keep="last")
    m["symbol"] = m.symbol.astype(str)
    m = m.sort_values(["symbol", "m"]).join(ref, on="symbol")
    res = {"session": day}
    r16 = pd.read_parquet(os.path.join(out, "r16", f"{day}.parquet")).set_index("symbol")
    # (a) reference close, carry, trip minutes, opens
    g = m.groupby("symbol", sort=False)
    first = g.first()
    slow = pd.DataFrame({"pc": first.pc, "o_first": first.open, "m_first": first.m})
    slow["carry"] = (first.pd_low <= 0.90 * first.pc2) & first.pd_low.notna() & first.pc2.notna()
    for code, mult in (("1000", 0.90), ("0700", 0.93), ("0950", 0.905), ("b995", 0.90 * 0.995), ("1200", 0.88)):
        hit = m[m.low <= mult * m.pc]
        h1 = hit.groupby("symbol", sort=False).first()
        slow[f"t_{code}"] = h1.m.reindex(slow.index).fillna(-1).astype(int)
        slow[f"o_{code}"] = h1.open.reindex(slow.index)
    hu = m[m.high >= 1.10 * m.pc].groupby("symbol", sort=False).first()
    slow["tu"] = hu.m.reindex(slow.index).fillna(-1).astype(int)
    j = slow.join(r16, rsuffix="_b", how="outer")
    res["names"] = int(len(j))
    res["names_only_one_side"] = int(j.m_first.isna().sum() + j.m_first_b.isna().sum())
    eq = lambda x, y: int((~((x == y) | (x.isna() & y.isna()))).sum())  # noqa: E731
    res["pc_diff"] = eq(j.pc, j.pc_b)
    res["carry_diff"] = int((j.carry.fillna(False).astype(bool) != (j.carry_b.fillna(False).astype(bool) & j.carry_known.fillna(False).astype(bool))).sum())
    res["o_first_diff"] = eq(j.o_first, j.o_first_b)
    for code in ("1000", "0700", "0950", "b995", "1200"):
        res[f"trip_minute_diff_{code}"] = int((j[f"t_{code}"] != j[f"tdn_{code}"]).sum())
        res[f"trip_open_diff_{code}"] = eq(j[f"o_{code}"], j[f"odn_{code}"])
    res["up_minute_diff"] = int((j.tu != j.tup_1000).sum())
    res["trips_main_line"] = int((j.t_1000 >= 0).sum())
    # (b) restriction state at minute mm from bars starting BEFORE mm and the open of bar mm only
    split = "dev" if day <= "2026-05-21" else "holdout"
    pan = os.path.join(out, "panel")
    fn = "names_dev.parquet" if split == "dev" else "holdout_outcomes_names.parquet"
    nm = pd.read_parquet(os.path.join(pan, fn), columns=["session", "symbol", "rfrom", "m_e", "ref_ok", "carry", "m_first",
                                                         "in_uliq", "r950", "r_e", "t10", "o_aft10", "lo_aft10"])
    nm = nm[nm.session == day]
    fl = "lists_dev.parquet" if split == "dev" else "holdout_outcomes_lists.parquet"
    li = pd.read_parquet(os.path.join(pan, fl), columns=["session", "symbol", "list", "t0", "t1", "blocked", "S", "S_after",
                                                         "dec_px", "ext_px", "atr14", "window_end", "ref_ok", "eo",
                                                         "trip_in_move", "carry", "open_under"])
    li = li[(li.session == day) & (li.t0 >= 0) & ~li.list.eq("U950")]
    L = (0.90 * ref.pc)

    def state_at(sym, mm):
        """restricted for a sale at the open of bar mm: carried, or a bar starting before mm with low <= L, or bar
        mm's own open <= L.  Uses nothing that starts after mm's open."""
        out_ = []
        bars = {s: g_ for s, g_ in m[m.symbol.isin(set(sym))].groupby("symbol", sort=False)}
        for s, k in zip(sym, mm):
            if s not in bars or not np.isfinite(L.get(s, np.nan)):
                out_.append(False)
                continue
            g_ = bars[s]
            pre = g_[g_.m < k]
            at = g_[g_.m == k]
            c_ = bool(slow.carry.get(s, False))
            out_.append(c_ or bool((pre.low <= L[s]).any()) or bool(len(at) and at.open.iloc[0] <= L[s]))
        return np.array(out_)
    ok = nm[nm.ref_ok & (nm.m_first <= 20)]
    res["state_0950_rows"] = int(len(ok))
    res["state_0950_diff"] = int((state_at(ok.symbol.tolist(), [20] * len(ok)) != ok.r950.to_numpy()).sum())
    ok = nm[nm.ref_ok & (nm.m_e >= 0)]
    res["state_entry_rows"] = int(len(ok))
    res["state_entry_diff"] = int((state_at(ok.symbol.tolist(), ok.m_e.tolist()) != ok.r_e.to_numpy()).sum())
    ok = li[li.ref_ok]
    res["state_list_rows"] = int(len(ok))
    res["state_list_diff"] = int((state_at(ok.symbol.tolist(), ok.t0.tolist()) != ok.blocked.to_numpy()).sum())
    # (d) S_after of the list rows, from the raw bars
    worst, nchk = 0.0, 0
    bars = {s: g_ for s, g_ in m[m.symbol.isin(set(ok.symbol))].groupby("symbol", sort=False)}
    for row in ok.itertuples():
        g_ = bars[row.symbol]
        lv = L[row.symbol]
        if row.blocked:
            exp = row.S
        else:
            tr = g_[g_.low <= lv]
            T = int(tr.m.iloc[0]) if len(tr) else -1
            if T >= row.t0 and T < row.t1:
                nx = g_[g_.m == T + 1]
                w = g_[(g_.m > T) & (g_.m <= row.window_end)]
                exp = max(0.0, min(row.dec_px, nx.open.iloc[0]) - w.low.min()) / row.atr14 if len(nx) else np.nan
            else:
                exp = 0.0
        if np.isfinite(exp) and np.isfinite(row.S_after):
            worst = max(worst, abs(exp - row.S_after))
            nchk += 1
        w0 = g_[(g_.m >= row.t0) & (g_.m <= row.window_end)]
        worst = max(worst, abs((row.dec_px - w0.low.min()) / row.atr14 - row.S))
    res["list_S_after_rows_checked"], res["list_S_and_S_after_max_abs_diff"] = nchk, float(worst)
    # (d) forward prices of the crossing events
    fe = "events_dev.parquet" if split == "dev" else "holdout_outcomes_events.parquet"
    ev = pd.read_parquet(os.path.join(pan, fe), columns=["session", "symbol", "side", "line", "m", "o_next", "c30", "c60", "ccl", "nb5"])
    ev = ev[(ev.session == day) & (ev.side == "dn") & ev.line.isin(["1000", "0700", "0900"])]
    bars = {s: g_.set_index("m") for s, g_ in m[m.symbol.isin(set(ev.symbol))].groupby("symbol", sort=False)}
    bad = 0
    for row in ev.itertuples():
        g_ = bars[row.symbol]
        o1 = g_.open.get(row.m + 1, np.nan)
        c30 = g_.close[g_.index <= row.m + 30].iloc[-1] if row.m + 30 <= 390 else np.nan   # horizon past the close: empty
        ccl = g_.close[g_.index <= 384].iloc[-1] if row.m < 384 else np.nan
        nb = int(((g_.index > row.m) & (g_.index <= row.m + 5)).sum())
        for x_, y_ in ((o1, row.o_next), (c30, row.c30), (ccl, row.ccl)):
            bad += int(not ((np.isnan(x_) and np.isnan(y_)) or x_ == y_))
        bad += int(nb != row.nb5)
    res["event_rows_checked"], res["event_forward_price_diff"] = int(len(ev)), bad
    # (c) daily facts without the session's own daily row
    dy2 = dy[dy.date < day]
    a2 = dy2[dy2.date == prior[-1]].set_index("symbol")
    res["pc_changes_without_own_daily_row"] = eq(a2.close.reindex(ref.index), ref.pc)
    print("seam", json.dumps(res), flush=True)
    return res


def check_seam(out: str, resum: bool = False) -> None:
    assets = {t: v for t, v in K3.list_assets(out).items() if not t.startswith("bars2y-2024")}
    rows = RES["seam"]["sessions"] if resum else [slow_session(d, out, assets) for d in SEAM_DAYS]
    keys = [k for k in rows[0] if ("_diff" in k and not k.startswith("list_S")) or k in ("names_only_one_side", "pc_changes_without_own_daily_row")]
    tot = {k: int(sum(r[k] for r in rows)) for k in keys}
    tot["sessions"] = len(rows)
    tot["rows_state_0950"] = int(sum(r["state_0950_rows"] for r in rows))
    tot["rows_state_entry"] = int(sum(r["state_entry_rows"] for r in rows))
    tot["rows_state_list"] = int(sum(r["state_list_rows"] for r in rows))
    tot["names_compared"] = int(sum(r["names"] for r in rows))
    tot["main_line_trips_compared"] = int(sum(r["trips_main_line"] for r in rows))
    tot["list_S_after_rows_checked"] = int(sum(r["list_S_after_rows_checked"] for r in rows))
    tot["event_rows_checked"] = int(sum(r["event_rows_checked"] for r in rows))
    tot["list_S_and_S_after_max_abs_diff"] = float(max(r["list_S_and_S_after_max_abs_diff"] for r in rows))
    tot["pass"] = bool(all(tot[k] == 0 for k in keys) and tot["list_S_and_S_after_max_abs_diff"] < 1e-9)
    RES["seam"] = {"total": tot, "sessions": rows}
    print("seam total", tot)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="counts,structure,seam")
    a = ap.parse_args()
    path = os.path.join(a.out, "panel", "check_build.json")
    global RES
    if os.path.exists(path):
        RES = json.load(open(path))
    for name, fn in (("counts", check_counts), ("structure", check_structure), ("seam", check_seam)):
        if name in a.only.split(","):
            fn(a.out)
    if "seamsum" in a.only.split(","):                       # re-total the stored per-session seam rows (no download)
        check_seam(a.out, resum=True)
    json.dump(RES, open(path, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
