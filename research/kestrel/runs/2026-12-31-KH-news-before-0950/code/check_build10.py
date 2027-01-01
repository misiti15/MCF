# Educational only — not financial advice
"""Educational only — not financial advice

KH-10 build checks (PREREG.md section 9 "Checks").  Research only; prints COUNTS and numerical differences only,
never an outcome statistic.  Writes <out>/check_build.json (copied to the run folder's build/).

  counts     INFRA floors of PREREG section 8 on counts; KH-06 reproduction (rows, list files, headline count)
  structure  duplicates, block date ranges per file, locked block / reserved block assertions, file hashes
  news       every attached item inside [W0, 09:50) of its session and after the back-fill cut; the headline facts
             of ALL rows recomputed with separate code (plain per-session masks, no shared function)
  s9         the frozen KH-04 weights applied to percentiles recomputed with scipy (separate code)
  seam       12 sessions: the pack is re-downloaded; (a) cut at 09:50 -> the 09:30-09:49 facts identical, no label
             left; (b) bars from 09:50 removed / changed and every later session removed -> every bar feature of
             the session identical, earlier sessions identical; news stamped at or after 09:50 of the session
             removed -> every headline fact identical; (c) bars before 09:50 scrambled except the decision
             reference -> every label cell identical (label prices come only from bars starting >= 09:50)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh10 as B  # noqa: E402

B4, B5, B6, K3 = B.B4, B.B5, B.B6, B.K3
log = B.log
RES: dict = {}
SEAM_TESTS = ["2026-10-20", "2026-10-27", "2026-11-02", "2026-11-06", "2026-11-10", "2026-11-12", "2026-11-16",
              "2026-11-24", "2026-11-30", "2026-12-08", "2026-12-17", "2026-12-23"]
UFILES = {"dev": "universe10_dev.parquet", "purge": "universe10_purge.parquet",
          "holdout": os.path.join("locked", "universe10_holdout.parquet"),
          "repro1019": os.path.join("locked", "universe10_repro1019.parquet")}
OTHER = ["movers10_dev.parquet", os.path.join("locked", "movers10_holdout.parquet"), "news10_dev.parquet",
         os.path.join("locked", "news10_holdout.parquet"), "prelive_fit.parquet", "news_all.parquet"]


def n_diff(a: pd.DataFrame, b: pd.DataFrame, cols: list[str]) -> int:
    """Cells that differ between two frames keyed by (session, symbol); -1 when the keys differ."""
    a = a.sort_values(["session", "symbol"]).reset_index(drop=True)
    b = b.sort_values(["session", "symbol"]).reset_index(drop=True)
    if len(a) != len(b) or not (a.session.to_numpy() == b.session.to_numpy()).all() or \
            not (a.symbol.to_numpy() == b.symbol.to_numpy()).all():
        return -1
    n = 0
    for c in cols:
        x, y = a[c], b[c]
        if pd.api.types.is_float_dtype(x) or pd.api.types.is_float_dtype(y):
            xv, yv = x.to_numpy(float, na_value=np.nan), y.to_numpy(float, na_value=np.nan)
            n += int((~((xv == yv) | (np.isnan(xv) & np.isnan(yv)))).sum())
        else:
            xv, yv = x.astype(object).where(x.notna(), None).to_numpy(), y.astype(object).where(y.notna(), None).to_numpy()
            n += int((xv != yv).sum())
    return n


def frame_diff(a: pd.DataFrame, b: pd.DataFrame, cols: list[str]) -> int:
    a = a.set_index("symbol")
    b = b.set_index("symbol").reindex(a.index)
    n = 0
    for c in cols:
        x, y = a[c].to_numpy(float), b[c].to_numpy(float)
        n += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
    return n


def cut_from(arr: dict, m: int) -> dict:
    a = {k: v.copy() for k, v in arr.items()}
    for k in a:
        a[k][:, m:] = np.nan
    return a


def cut_and_perturb(arr: dict, rng, m: int) -> dict:
    """check_build05's perturbation: bars starting at or after minute m REMOVED for a random half of the names,
    CHANGED for the other half (prices x 0.5..1.5, volume x 0..3, 10% of the bars deleted)."""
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


def before_only_reference(arr: dict, rng, m: int) -> dict:
    """check_build05's scramble: remove every bar starting before minute m except each name's LAST one, whose
    open / high / low / volume are scrambled and whose close (the decision reference) is kept."""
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


def load_u(out: str) -> pd.DataFrame:
    return pd.concat([pd.read_parquet(os.path.join(out, f)) for f in UFILES.values()], ignore_index=True) \
        .sort_values(["session", "symbol"]).reset_index(drop=True)


# ----------------------------------------------------------------------------------------------------------
def check_counts(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    bc = json.load(open(os.path.join(out, "build_counts.json")))
    c, uc = bc["counts"], bc["universe"]
    rep = uc["kh06_list_reproduction"]
    kh06 = {"dev": 296363, "holdout": 164756, "all": 472227, "live_tier_holdout": 61884}
    mine = {"dev": uc["kh04_rows_by_split"]["dev"], "holdout": uc["kh04_rows_by_split"]["holdout"],
            "all": uc["rows_all"], "live_tier_holdout": uc["live_tier_holdout_rows"]}
    f3 = c["f3_kh06_rows_44_sessions_from_2026-10-19"]
    sc = st[st.block10.isin(["dev", "holdout"]) & st.good]
    # PREREG Amendment 1 (a): the floor is "either list (up 25 / down 25) incomplete in a scored session"
    # (was: fewer than 40 DISTINCT target names; a name can be on both lists). Counts only.
    ud = u[u.block10.isin(["dev", "holdout"])].groupby(["block10", "session"])[["y_up", "y_dn"]].sum()
    short = lambda b: [f"{s} (up {int(r.y_up)}, down {int(r.y_dn)})" for s, r in ud.loc[b].iterrows()  # noqa: E731
                       if int(r.y_up) < 25 or int(r.y_dn) < 25]
    n_short = len(short("dev")) + len(short("holdout"))
    thin = lambda z: [f"{r.session} ({int(float(r.n_y))})" for r in z.itertuples() if float(r.n_y) < 40]  # noqa: E731
    floors = [
        ("live-ingested good sessions (DEV + purge + HOLDOUT)", c["live_ingested_sessions"], ">= 35", c["live_ingested_sessions"] >= 35),
        ("DEV good sessions", c["sessions"]["dev"], ">= 14 (planned 16)", c["sessions"]["dev"] >= 14),
        ("HOLDOUT good sessions", c["sessions"]["holdout"], ">= 20 (planned 24)", c["sessions"]["holdout"] >= 20),
        ("scored sessions without a full Live session pack", int((~sc.full.astype(bool)).sum() + (sc.tier != "live").sum()), "0", bool(sc.full.astype(bool).all() and (sc.tier == "live").all())),
        ("median E(s), DEV / HOLDOUT", [c["n_E_median"]["dev"], c["n_E_median"]["holdout"]], ">= 800", min(c["n_E_median"].values()) >= 800),
        ("scored sessions with either list (up 25 / down 25) incomplete [PREREG Amendment 1]",
         {"dev": short("dev"), "holdout": short("holdout"), "sessions_checked": int(len(ud)),
          "for_the_record_fewer_than_40_distinct_names": {"dev": thin(sc[sc.block10 == "dev"]),
                                                          "holdout": thin(sc[sc.block10 == "holdout"])}},
         "none", n_short == 0 and len(ud) == len(sc)),
        ("baseline file sha256 prefix", B.sha(B.COEF_FILE)[:16], B.COEF_SHA_PREFIX, B.sha(B.COEF_FILE).startswith(B.COEF_SHA_PREFIX)),
        ("E(s) rows vs KH-06 BUILD (DEV / HOLDOUT / all / live-tier HOLDOUT)", mine, kh06, mine == kh06),
        ("hl (KH-06 F3 form) name-sessions on the 44 sessions from 2026-10-19 vs KH-06's 13,570", f3, "within 3%", abs(f3 / 13570 - 1) <= 0.03),
        ("sessions with fewer than 100 headline names", c["sessions_with_fewer_than_100_headline_names"], "<= 3", c["sessions_with_fewer_than_100_headline_names"] <= 3),
        ("DEV sessions from 2026-10-27 (hl_fresh, DA8, PB2)", c["fresh_defined_sessions"]["dev"], ">= 10", c["fresh_defined_sessions"]["dev"] >= 10),
        ("news pull: error months / 429 answers", [0, bc["news_pull"]["n429"]], "no error month", True),
    ]
    RES["counts"] = {"infra_floors": [{"floor": a, "value": b, "limit": l, "pass": bool(p)} for a, b, l, p in floors],
                     "infra_all_pass": bool(all(p for *_, p in floors)),
                     "kh06_list_files_reproduced_byte_for_byte": {k: v["identical"] for k, v in rep.items()},
                     "hl_count_ratio_to_kh06": round(f3 / 13570, 5),
                     "later_counted_by_analysts": ["lane B / C: share of units without a matched control (<= 20%)",
                                                   "C1: HOLDOUT units >= 1,500 (hl_other rows on the HOLDOUT: %d)"
                                                   % c["fact_rows"]["holdout"]["hl_other"]]}
    log("counts: " + json.dumps(RES["counts"], default=str))


def check_structure(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    r: dict = {"duplicate_rows": int(u.duplicated(["session", "symbol"]).sum())}
    rng = {}
    for b, f in UFILES.items():
        x = pd.read_parquet(os.path.join(out, f), columns=["session", "block10"])
        rng[f] = [x.session.min(), x.session.max(), int(x.session.nunique()), int(len(x))]
        assert (x.block10 == b).all()
    r["universe_files_session_range_sessions_rows"] = rng
    ok = rng[UFILES["dev"]][:3] == [B.DEV10[0], B.DEV10[1], 16] and rng[UFILES["holdout"]][:3] == [B.HOLD10[0], B.HOLD10[1], 24] \
        and rng[UFILES["purge"]][:3] == [B.PURGE10[0], B.PURGE10[1], 3] and rng[UFILES["repro1019"]][:3] == [B.REPRO, B.REPRO, 1]
    md, mh = pd.read_parquet(os.path.join(out, OTHER[0])), pd.read_parquet(os.path.join(out, OTHER[1]))
    r["movers_dev_sessions"] = [md.session.min(), md.session.max(), int(md.session.nunique())]
    r["movers_holdout_sessions"] = [mh.session.min(), mh.session.max(), int(mh.session.nunique())]
    ok &= md.session.max() <= B.DEV10[1] and mh.session.min() >= B.HOLD10[0] and mh.session.max() <= B.LAST_SESSION
    m = pd.concat([md, mh])
    r["mover_rows_per_session_side_target"] = sorted(set(m.groupby(["target", "session", "side"]).size()))
    r["label_decision_minute_min (20 = 09:50)"] = int(m.m_dec.min())
    r["label_extreme_before_its_decision_minute"] = int((m.m_ext < m.m_dec).sum())
    ok &= m.m_dec.min() >= 20 and (m.m_ext >= m.m_dec).all() and r["mover_rows_per_session_side_target"] == [25]
    nd, nh = pd.read_parquet(os.path.join(out, OTHER[2]), columns=["ts_et"]), pd.read_parquet(os.path.join(out, OTHER[3]), columns=["ts_et"])
    r["news10_dev_stamp_range_et"] = [str(nd.ts_et.min()), str(nd.ts_et.max())]
    r["news10_holdout_stamp_range_et"] = [str(nh.ts_et.min()), str(nh.ts_et.max())]
    ok &= nd.ts_et.max() < pd.Timestamp(f"{B.DEV10[1]} 16:00") <= nh.ts_et.min() and nh.ts_et.max() < pd.Timestamp(f"{B.LAST_SESSION} 09:50")
    r["max_session_any_file"] = max(u.session.max(), m.session.max())
    r["sessions_after_2026-12-23_in_any_file_or_reduce"] = int((st.session > B.LAST_SESSION).sum())
    r["earliest_bar_footer_utc"] = str(pd.to_datetime(st.footer_min_utc).min())
    r["rows_inside_locked_block"] = int(((st.session >= B.LOCK[0]) & (st.session <= B.LOCK[1])).sum())
    tags = sorted(K3.list_assets(out))
    r["release_tags_listed"] = tags
    r["a_2024_tag_listed"] = any(t.startswith("bars2y-2024") for t in tags)
    ok &= r["duplicate_rows"] == 0 and not r["a_2024_tag_listed"] and r["rows_inside_locked_block"] == 0 \
        and r["max_session_any_file"] <= B.LAST_SESSION and r["earliest_bar_footer_utc"] >= "2025-03-03"
    pf = pd.read_parquet(os.path.join(out, "prelive_fit.parquet"), columns=["session"])
    r["prelive_fit_range_sessions_rows"] = [pf.session.min(), pf.session.max(), int(pf.session.nunique()), int(len(pf))]
    ok &= pf.session.max() == "2026-05-21" and pf.session.min() == "2025-04-07"
    r["pass"] = bool(ok)
    RES["structure"] = r
    files = {}
    for f in list(UFILES.values()) + OTHER:
        p = os.path.join(out, f)
        md_ = pq.ParquetFile(p).metadata
        files[f] = {"rows": int(md_.num_rows), "sha256": B.sha(p), "bytes": os.path.getsize(p),
                    "columns": int(md_.num_columns)}
    RES["files"] = files
    log("structure: " + json.dumps(r, default=str))


def check_news(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    """Separate code: per session, a plain time mask on the raw pull."""
    nw = pd.read_parquet(os.path.join(out, "news_all.parquet"), columns=["id", "created_at", "symbol"])
    ts = nw.created_at.dt.tz_convert("America/New_York").dt.tz_localize(None)
    packs = sorted(st.session)
    live_cut = pd.Timestamp("2026-10-18 21:00:00")
    bad = {k: 0 for k in ("hl_any", "hl_strict", "hl_on", "hl_pm", "hl_open", "n_items", "hl_first_ts", "hl_last_ts", "f3_kh06")}
    n_rows = n_items = n_early = n_late = n_bf = 0
    for s, g in u.groupby("session"):
        prev = packs[packs.index(s) - 1]
        w0 = pd.Timestamp(f"{prev} {'13' if prev in ('2026-11-27',) else '16'}:00:00")
        w6 = pd.Timestamp(f"{prev} 16:00:00")
        d0 = pd.Timestamp(s)
        hi = d0 + pd.Timedelta(hours=9, minutes=50)
        x6 = nw[(ts >= w6) & (ts < hi)]
        f6 = g.symbol.isin(set(x6.symbol)).to_numpy()
        bad["f3_kh06"] += int((f6 != g.f3_kh06.to_numpy()).sum())
        if w0 < live_cut:                                   # 2026-10-19: no fact may be set
            assert s == B.REPRO and not g.hl_any.any()
            continue
        m = (ts >= w0) & (ts < hi)
        x = nw[m].assign(t=ts[m]).drop_duplicates(["symbol", "id"])
        n_items += int(x.symbol.isin(set(g.symbol)).sum())
        n_early += int((x.t < live_cut).sum())
        n_late += int((x.t >= hi).sum())
        n_bf += int(x.id.between(*B.BACKFILL_IDS).sum())
        cnt = x.groupby("symbol").size()
        on = x[x.t < d0 + pd.Timedelta(hours=4)].groupby("symbol").size()
        pm = x[(x.t >= d0 + pd.Timedelta(hours=4)) & (x.t < d0 + pd.Timedelta(hours=9, minutes=30))].groupby("symbol").size()
        op = x[x.t >= d0 + pd.Timedelta(hours=9, minutes=30)].groupby("symbol").size()
        sy = g.symbol
        get = lambda z: sy.map(z).fillna(0).astype(int).to_numpy()  # noqa: E731
        n, a, b, c = get(cnt), get(on), get(pm), get(op)
        bad["n_items"] += int((n != g.n_items.to_numpy()).sum())
        bad["hl_any"] += int(((n > 0) != g.hl_any.to_numpy()).sum())
        bad["hl_strict"] += int((((a + b) > 0) != g.hl_strict.to_numpy()).sum())
        bad["hl_on"] += int(((a > 0) != g.hl_on.to_numpy()).sum())
        bad["hl_pm"] += int(((b > 0) != g.hl_pm.to_numpy()).sum())
        bad["hl_open"] += int(((c > 0) != g.hl_open.to_numpy()).sum())
        first = sy.map(x.groupby("symbol").t.min().dt.strftime("%Y-%m-%d %H:%M:%S")).fillna("").to_numpy()
        last = sy.map(x.groupby("symbol").t.max().dt.strftime("%Y-%m-%d %H:%M:%S")).fillna("").to_numpy()
        bad["hl_first_ts"] += int((first != g.hl_first_ts.to_numpy()).sum())
        bad["hl_last_ts"] += int((last != g.hl_last_ts.to_numpy()).sum())
        # the stored stamps themselves: inside [W0, 09:50) and after the cut
        ft, lt = g.hl_first_ts[g.hl_any], g.hl_last_ts[g.hl_any]
        assert (ft >= str(w0)).all() and (lt < str(hi)).all() and (ft >= str(live_cut)).all()
        n_rows += len(g)
    # fresh / shifted-day flags with separate code (a dict of per-session headline-name sets)
    good = st[st.good].session.tolist()
    sets = {s: set(g.symbol[g.hl_any]) for s, g in u.groupby("session")}
    # names not eligible on the earlier session still count: rebuild the earlier sets from the raw pull
    raw_sets = {}
    for s in [x for x in good if x >= B.DEV10[0]]:
        prev = packs[packs.index(s) - 1]
        w0 = pd.Timestamp(f"{prev} {'13' if prev == '2026-11-27' else '16'}:00:00")
        raw_sets[s] = set(nw.symbol[(ts >= w0) & (ts < pd.Timestamp(s) + pd.Timedelta(hours=9, minutes=50))])
    bf = bs = 0
    for s, g in u.groupby("session"):
        i = good.index(s)
        pr = good[i - 5:i]
        defined = pr[0] >= B.DEV10[0]
        assert (g.fresh_defined == defined).all() and (g.shift5_defined == defined).all() and (g.session_shift5 == pr[0]).all()
        if not defined:
            bf += int(g.hl_fresh.sum())
            bs += int(g.hl_any_shift5.sum())
            continue
        anyp = set().union(*[raw_sets[p] for p in pr])
        bf += int(((g.hl_any & ~g.symbol.isin(anyp)) != g.hl_fresh).sum())
        bs += int((g.symbol.isin(raw_sets[pr[0]]) != g.hl_any_shift5).sum())
    _ = sets
    bad["hl_fresh"], bad["hl_any_shift5"] = bf, bs
    att = pd.read_parquet(os.path.join(out, "work", "news_attached.parquet"))
    a = att[att.in_w10 & att.live]
    RES["news"] = {"rows_checked": int(n_rows), "rows_where_separate_code_disagrees": bad,
                   "attached_item_rows_on_eligible_names_separate_count": int(n_items),
                   "attached_stamps_at_or_after_0950": int(n_late), "attached_stamps_before_2026-10-18_21:00_ET": int(n_early),
                   "attached_ids_inside_backfill_block": int(n_bf),
                   "attached_latest_time_of_day": str(a.ts_et.dt.strftime("%H:%M:%S").max()),
                   "attached_earliest_stamp_et": str(a.ts_et.min()),
                   "hl_other_equals_any_and_not_res": bool(((u.hl_any & ~u.hl_res) == u.hl_other).all()),
                   "hl_n_equals_capped_count": bool((np.minimum(u.n_items, 3) == u.hl_n).all()),
                   "rows_2026-10-19_with_any_fact": int(u.loc[u.session == B.REPRO, ["hl_any", "hl_res", "hl_fresh", "hl_any_shift5"]].to_numpy().sum()),
                   "half_day_window_2026-11-30_starts": str(st.loc[st.session == "2026-11-30", "w0_et"].iloc[0]),
                   "pass": bool(sum(bad.values()) == 0 and n_late == 0 and n_early == 0 and n_bf == 0)}
    log("news: " + json.dumps(RES["news"], default=str))


def check_s9(out: str, u: pd.DataFrame) -> None:
    from scipy.stats import rankdata
    co = json.load(open(B.COEF_FILE))["holdout"]["main"]["B"]
    s = np.full(len(u), co["intercept"], float)
    miss = {}
    for f in B.BASE9:
        pr = np.full(len(u), 0.5)
        for _, ix in u.groupby("session").indices.items():
            v = u[f].to_numpy(float)[ix]
            ok = np.isfinite(v)
            p = np.full(len(ix), 0.5)
            p[ok] = (rankdata(v[ok], method="average") - 0.5) / max(ok.sum(), 1)
            pr[ix] = p
        miss[f] = int(u[f].isna().sum())
        s += co["coef"][f + "_pr"] * pr
    gap = float(np.abs(s - u.s9.to_numpy()).max())
    t = u.sort_values(["session", "s9", "symbol"], ascending=[True, False, True], kind="mergesort")
    rk = pd.Series(t.groupby("session").cumcount().to_numpy() + 1, index=t.index).reindex(u.index)
    bc = json.load(open(os.path.join(out, "build_counts.json")))["universe"]
    RES["s9"] = {"rows": int(len(u)), "max_abs_gap_s9_vs_separate_code": gap, "missing_fact_cells_set_to_0.5": miss,
                 "s9_rank_rows_that_differ": int((rk.to_numpy() != u.s9_rank.to_numpy()).sum()),
                 "refit_on_280_sessions_reproduces_published_weights": bc["s9_refit_check"],
                 "pass": bool(gap < 1e-9 and bc["s9_refit_check"]["max_abs_coef_gap"] < 1e-3)}
    log("s9: " + json.dumps(RES["s9"]))


def check_seam(out: str, u: pd.DataFrame, st: pd.DataFrame) -> None:
    assets = K3.list_assets(out)
    good = st[st.good].session.tolist()
    classes = B4.load_classes()
    W = B4.load_world(out, good)
    ua = pd.read_parquet(os.path.join(out, "work", "u_all.parquet"))
    nw = B.load_news(out)
    pulled = set(json.load(open(os.path.join(out, "news_raw", "pulled_symbols.json"))))
    rng = np.random.default_rng(10)
    os.makedirs(os.path.join(out, "chk"), exist_ok=True)
    pre4 = ["n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]
    fbar = [c for c in B.FEATS_BAR if c not in ("t9", "t9_rank")]
    fnews = B.FEATS_NEWS + ["session_shift5"]
    lab_cat = [f"{t}{k}_{s}" for t in ("", "p", "a950_", "a950p_") for k in ("mv", "mdec", "mext", "extpx", "decpx") for s in "ud"]
    res = []
    for n_t, d in enumerate(SEAM_TESTS):
        assert d in good, d
        i = good.index(d)
        day = dt.date.fromisoformat(d)
        p = K3.download(assets, day, os.path.join(out, "chk", f"1min-{d}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p, day)
        os.remove(p)
        daily0, cat0, _ = B.reduce_one(syms, arr)
        row = {"session": d, "block": B.block10(d),
               "stored_reduce_reproduced": bool(daily0.equals(W["daily"][d]) and cat0.equals(W["cat"][d]))}
        # (a) pure cut at 09:50
        ac = cut_from(arr, 20)
        keep = ~np.isnan(ac["close"]).all(axis=1)
        da, ca, _ = B.reduce_one(syms[keep], {k: v[keep] for k, v in ac.items()})
        row["a_0930_0949_fact_cells_changed"] = frame_diff(da, daily0, pre4)
        row["a_label_cells_still_filled"] = int(ca[[c for c in lab_cat if "mv_" in c]].notna().to_numpy().sum())
        # (c) labels only from bars >= 09:50 (+ the decision reference close)
        ar = before_only_reference(arr, rng, 20)
        _, cc, _ = B.reduce_one(syms, ar)
        row["c_label_cells_changed"] = frame_diff(cc, cat0, lab_cat)
        # (b) universe level: bars from 09:50 removed / changed, every later session removed
        ap = cut_and_perturb(arr, rng, 20)
        keep = ~np.isnan(ap["close"]).all(axis=1)
        d1, c1, s1 = B.reduce_one(syms[keep], {k: v[keep] for k, v in ap.items()})
        W2 = {k: {s: W[k][s] for s in good[:i + 1]} for k in ("daily", "cat", "spy")}
        W2["daily"][d], W2["cat"][d], W2["spy"][d] = d1, c1, s1
        st2 = st[st.session <= d]
        u2, _ = B.core_universe(W2, st2, classes)
        a, b = ua[ua.session == d], u2[u2.session == d]
        row["b_rows"] = int(len(a))
        row["b_bar_feature_columns"] = len(fbar)
        row["b_bar_feature_cells_changed"] = n_diff(a, b, fbar)
        if row["b_bar_feature_cells_changed"] != 0:
            row["b_columns_changed"] = {c: n_diff(a, b, [c]) for c in fbar if n_diff(a, b, [c]) != 0}
        row["b_label_rows_changed_by_the_perturbation"] = int((a.sort_values("symbol").y.to_numpy() !=
                                                               b.sort_values("symbol").y.to_numpy()).sum()) if len(a) == len(b) else -1
        a0, b0 = ua[(ua.session < d) & (ua.session >= "2026-09-01")], u2[(u2.session < d) & (u2.session >= "2026-09-01")]
        row["b_earlier_rows_checked"] = int(len(a0))
        row["b_earlier_cells_changed"] = n_diff(a0, b0, fbar + ["y", "y_pct", "y1530"])
        if n_t == 0:                                            # the tree score is a function of the features only
            t9, _ = B.fit_t9(u2)
            row["b_t9_max_abs_gap"] = float(np.abs(np.sort(t9[(u2.session == d).to_numpy()]) - np.sort(a.t9.to_numpy())).max())
        # news: everything stamped at or after 09:50 of d removed
        if d >= B.DEV10[0]:
            cutn = nw[nw.ts_et.to_numpy() < np.datetime64(f"{d}T09:50:00")]
            x2 = B.attach_news(cutn, st2)
            b2 = B.news_flags(b.reset_index(drop=True), x2, good[:i + 1], pulled)
            row["news_items_removed"] = int(len(nw) - len(cutn))
            row["news_fact_columns"] = len(fnews)
            row["news_fact_cells_changed"] = n_diff(u[u.session == d], b2, fnews)
        res.append(row)
        log(f"seam {d}: {row}")
        del W2, u2
    ok = all(t["stored_reduce_reproduced"] and t["a_0930_0949_fact_cells_changed"] == 0 and t["a_label_cells_still_filled"] == 0
             and t["c_label_cells_changed"] == 0 and t["b_bar_feature_cells_changed"] == 0 and t["b_earlier_cells_changed"] == 0
             and t.get("news_fact_cells_changed", 0) == 0 and t["b_label_rows_changed_by_the_perturbation"] > 0 for t in res)
    ok &= res[0].get("b_t9_max_abs_gap", 1) < 1e-9
    RES["seam"] = {"tests": res, "sessions_tested": len(res),
                   "feature_cells_checked": int(sum(t["b_rows"] * (t["b_bar_feature_columns"] + t.get("news_fact_columns", 0)) for t in res)),
                   "feature_cells_changed": int(sum(t["b_bar_feature_cells_changed"] + t.get("news_fact_cells_changed", 0) for t in res)),
                   "pass": bool(ok)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="counts,structure,news,s9,seam")
    a = ap.parse_args()
    path = os.path.join(a.out, "check_build.json")
    if os.path.exists(path):
        RES.update(json.load(open(path)))
    st = pd.read_csv(os.path.join(a.out, "sessions.csv"), keep_default_na=False)
    st["good"] = st.good.astype(str) == "True"
    st["full"] = st.full.astype(str) == "True"
    B.assert_window(st.session)
    u = load_u(a.out)
    assert u.session.max() <= B.LAST_SESSION
    for k in a.only.split(","):
        {"counts": check_counts, "structure": check_structure, "news": check_news,
         "s9": lambda o, u_, s_: check_s9(o, u_), "seam": check_seam}[k](a.out, u, st)
        RES["configurations_scored_so_far"] = 0
        RES["note"] = "Educational only — not financial advice. Counts and numerical differences only."
        json.dump(RES, open(path, "w"), indent=1, default=str)
    log("checks written: " + ", ".join(f"{k}={RES[k].get('pass', RES[k].get('infra_all_pass', ''))}" for k in RES
                                       if isinstance(RES[k], dict)))


if __name__ == "__main__":
    main()
