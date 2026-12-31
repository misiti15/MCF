# Educational only — not financial advice
"""Educational only — not financial advice

KH-08 build checks -> build/check_build.json.  Research only.

Writes COUNTS, coverage, numerical differences and (DEV + purge sessions only) the target distribution summary.
Never a feature-vs-target statistic.  Never a HOLDOUT target value or summary.

  rows        sessions per split / block / tier; excluded sessions; missing weekdays (holidays)
  hidden      HOLDOUT target and lag cells are blank in build/sessions.csv
  coverage    non-missing count of every 09:50 fact by split; VIXY presence (>= 95% rule)
  recount     independent recount of N1..N4 and of the lags from the name-level table (plain pandas)
  thresholds  median DEV-fit count at X and at X +- 0.01
  lookahead   4 re-downloaded packs with every bar from 09:50 on REMOVED: the 09:30-09:49 facts and every
              session-level fact rebuilt from them must be unchanged
  indep       T1 / T2 name-level moves of 2 DEV sessions recomputed with plain loop code from the raw pack
  overlap     rebuilt top-25 names vs the stored Live Move Hunt catalogue (names only)
  crosscheck  SPY 09:30-09:49 return and 09:50 breadth vs the KH-06 session table
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_kh08 as B  # noqa: E402
import load_kh08 as LD  # noqa: E402

K3, K4, RUN, ROOT = B.K3, B.K4, B.RUN, B.ROOT
OUT = os.path.join(RUN, "scratch")
RES: dict = {}
LOOK_DAYS = ("2025-07-07", "2026-02-10", "2026-08-12", "2026-11-10")   # after a half-day; DEV; HOLDOUT 2y; HOLDOUT live
INDEP_DAYS = ("2025-07-07", "2026-02-10")                             # DEV only: target values are compared
F20 = ["n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def desc(v):
    v = np.asarray(v, float)
    return {"n": int(len(v)), "mean": round(float(v.mean()), 4), "sd": round(float(v.std(ddof=1)), 4),
            "min": round(float(v.min()), 4), "median": round(float(np.median(v)), 4), "max": round(float(v.max()), 4)}


def maxdiff(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    bad = np.isnan(a) != np.isnan(b)
    d = np.nanmax(np.abs(a - b)) if (~np.isnan(a) & ~np.isnan(b)).any() else 0.0
    return {"max_abs_diff": float(d), "nan_mismatch": int(bad.sum())}


def main() -> None:
    assets = K3.list_assets(OUT)
    pack_days = [str(x) for x in K3.pack_days(assets)]
    st = pd.read_csv(os.path.join(OUT, "sessions.csv"), keep_default_na=False)
    st["good"] = st.good.astype(str) == "True"
    good = st[st.good].session.tolist()
    V = LD.load()                                   # the analysts' view (HOLDOUT targets blank)
    F = pd.read_parquet(os.path.join(OUT, "day_table_full.parquet"))   # full, scratch only
    cols = json.load(open(os.path.join(RUN, "build", "columns.json")))
    thr = json.load(open(os.path.join(RUN, "build", "thresholds.json")))
    u = pd.read_parquet(os.path.join(OUT, "universe_kh08.parquet"))
    assert u.session.min() > "2025-02-28" and V.session.min() > "2025-02-28"

    # ---------------- rows ----------------
    wk = pd.bdate_range(pack_days[0], pack_days[-1]).strftime("%Y-%m-%d")
    RES["rows"] = {
        "table_rows": int(len(V)), "by_split": V.split.value_counts().to_dict(),
        "by_block8": V.block8.value_counts().to_dict(),
        "holdout_by_tier": V[V.split == "HOLDOUT"].tier.value_counts().to_dict(),
        "dev_by_tier": V[V.split == "DEV"].tier.value_counts().to_dict(),
        "first_session": V.session.min(), "last_session": V.session.max(),
        "duplicate_sessions": int(V.session.duplicated().sum()),
        "sorted_by_date": bool((V.session.values[1:] > V.session.values[:-1]).all()),
        "pack_sessions": len(pack_days), "good_sessions_incl_warmup": len(good),
        "warmup_good_sessions_not_in_table": int(len(good) - len(V)),
        "excluded_sessions": st[~st.good][["session", "block", "excluded"]].to_dict("records"),
        "weekdays_without_a_pack": [d for d in wk if d not in pack_days],
        "shock_sessions": V.session[V.shock == 1].tolist(),
        "locked_block_rows": int(((V.session >= B.LOCK[0]) & (V.session <= B.LOCK[1])).sum()),
        "sessions_from_2026_12_28": int((V.session >= "2026-12-24").sum()),
        "expected": {"DEV-fit": 100, "DEV-innerpurge": 5, "DEV-score": 175, "PURGE": 5, "HOLDOUT": 141,
                     "holdout 2y": 88, "holdout live": 53},
    }
    b8 = RES["rows"]["by_block8"]
    assert (b8["DEV-fit"], b8["DEV-innerpurge"], b8["DEV-score"], b8["PURGE"], b8["HOLDOUT"]) == (100, 5, 175, 5, 141)
    assert RES["rows"]["holdout_by_tier"] == {"2y": 88, "live": 53}

    # ---------------- hidden ----------------
    hid = cols["hidden_for_holdout_rows"]
    hm = V.split == "HOLDOUT"
    H = pd.read_csv(os.path.join(RUN, "build", "holdout_targets.csv"))
    RES["hidden"] = {"hidden_columns": len(hid),
                     "non_blank_hidden_cells_in_holdout_rows_of_sessions_csv": int(V.loc[hm, hid].notna().sum().sum()),
                     "blank_hidden_cells_in_dev_purge_rows": int(V.loc[~hm, hid].isna().sum().sum()),
                     "holdout_targets_rows": int(len(H)), "holdout_targets_blank_cells": int(H.isna().sum().sum()),
                     "loader_holdout_true_equals_full_table": bool(np.allclose(
                         LD.load(holdout=True)[hid].to_numpy(float), F[hid].to_numpy(float), rtol=1e-5, atol=1e-6,
                         equal_nan=True))}
    assert RES["hidden"]["non_blank_hidden_cells_in_holdout_rows_of_sessions_csv"] == 0

    # ---------------- coverage ----------------
    feats = cols["features_0950"]
    cov = {}
    for f in feats:
        cov[f] = {sp: int(V.loc[V.split == sp, f].notna().sum()) for sp in ("DEV", "PURGE", "HOLDOUT")}
        cov[f]["missing_sessions"] = V.session[V[f].isna()].tolist()[:10]
    lagcov = {c: int(F[c].notna().sum()) for c in cols["persistence_lags"]}
    vix_ok = (V.vixy_n20 >= 15) & V.vixy_absret20.notna() & V.vixy_absgap.notna()
    idxb = {s: [] for s in B.IDX}
    for s in V.session:
        m = json.load(open(os.path.join(OUT, "meta", f"{s}.json")))
        for k in B.IDX:
            idxb[k].append(m["idx_bars"][k])
    RES["coverage"] = {"n_sessions": {sp: int((V.split == sp).sum()) for sp in ("DEV", "PURGE", "HOLDOUT")},
                       "non_missing_by_feature": cov, "lag_non_missing_all_426_rows": lagcov,
                       "vixy": {"sessions_with_usable_first20": int(vix_ok.sum()), "of": int(len(V)),
                                "share": round(float(vix_ok.mean()), 4), "rule": ">= 95% of good sessions",
                                "kept": bool(vix_ok.mean() >= 0.95),
                                "by_split": {sp: int(vix_ok[V.split == sp].sum()) for sp in ("DEV", "PURGE", "HOLDOUT")},
                                "min_first20_bars": int(V.vixy_n20.min())},
                       "index_rth_bars_min_median": {k: [int(min(v)), float(np.median(v))] for k, v in idxb.items()},
                       "n_elig": {sp: desc(V.n_elig[V.split == sp]) for sp in ("DEV", "PURGE", "HOLDOUT")},
                       "n_elig_common": {sp: desc(V.n_elig_common[V.split == sp]) for sp in ("DEV", "PURGE", "HOLDOUT")},
                       "share_unclassified_of_elig": {sp: round(float(V.n_unclassified[V.split == sp].sum() /
                                                                      V.n_elig[V.split == sp].sum()), 4)
                                                      for sp in ("DEV", "PURGE", "HOLDOUT")},
                       "share_hist_gap_of_elig": round(float(V.n_hist_gap.sum() / V.n_elig.sum()), 4),
                       "cost_px_fallback_rows": int(u.cost_px_is_c950.sum()),
                       "calendar_flag_counts": {c: {sp: int(V.loc[V.split == sp, c].sum())
                                                    for sp in ("DEV", "PURGE", "HOLDOUT")}
                                                for c in ("dow_tue", "dow_wed", "dow_thu", "dow_fri", "month_end",
                                                          "month_first", "opex_fri", "first_fri", "fomc",
                                                          "after_gap_day", "earn_season", "after_excluded",
                                                          "gap_2sess", "shock")},
                       "after_gap_day_sessions": V.session[V.after_gap_day == 1].tolist(),
                       "fomc_sessions": V.session[V.fomc == 1].tolist()}

    # ---------------- recount (independent, plain pandas) ----------------
    X1, X2, X3 = thr["X1"]["X"], thr["X2"]["X"], thr["X3_pct"]["X"]
    w = u.copy()
    w["best_atr"] = w[["mv_u_atr", "mv_d_atr"]].max(axis=1)
    w["best_pct"] = w[["pmv_u", "pmv_d"]].max(axis=1) * 100
    w["best_adj"] = w[["adj_u", "adj_d"]].max(axis=1).where(w.kind.eq("STOCK") & w.class_known)
    rc = pd.DataFrame({"N1": w[w.best_atr >= X1].groupby("session").size(),
                       "N2": w[w.best_adj >= X2].groupby("session").size(),
                       "N3": w[w.best_pct >= X3].groupby("session").size(),
                       "N4": w[w.best_atr * 4 - w.cost_lr8_R >= 2].groupby("session").size(),
                       "n_elig": w.groupby("session").size()}).fillna(0).astype(int).sort_index()
    Fi = F.set_index("session")
    rec = {k: int((rc.loc[Fi.index, k] != Fi[k]).sum()) for k in ("N1", "N2", "N3", "N4", "n_elig")}
    y = np.log1p(rc["N1"]).reindex(good)             # good sessions, NaN in warm-up 1
    lag = pd.DataFrame({"l1": y.shift(1), "m5": y.shift(1).rolling(5, min_periods=1).mean(),
                        "m20": y.shift(1).rolling(20, min_periods=5).mean(),
                        "med60": y.shift(1).rolling(60, min_periods=20).median()})
    lag["m20"] = lag.m20.fillna(lag.m5)
    lag["med60"] = lag.med60.fillna(y.shift(1).expanding(min_periods=1).median())
    rec["y1_lags"] = {c: maxdiff(lag.loc[Fi.index, c], Fi[f"y1_{c}"]) for c in lag.columns}
    rec["lag_uses_previous_good_session_only"] = bool(np.allclose(Fi.y1_l1.to_numpy()[1:], Fi.y1.to_numpy()[:-1]))
    rec["sessions_with_zero_count"] = {k: int((Fi.loc[Fi.split != "HOLDOUT", k] == 0).sum()) for k in ("N1", "N2", "N3", "N4")}
    rec["universe_rows"] = int(len(u))
    rec["universe_rows_KH04_reference"] = 472227
    RES["recount"] = rec

    # ---------------- thresholds ----------------
    fit = V.session[V.block8 == "DEV-fit"].tolist()
    wf = w[w.session.isin(fit)]
    tchk = {}
    for name, col, X in (("X1", "best_atr", X1), ("X2", "best_adj", X2), ("X3_pct", "best_pct", X3)):
        tchk[name] = {"X": X, "median_fit_count": {f"{X + d:.2f}": float(
            (wf[col] >= X + d - 1e-12).groupby(wf.session).sum().reindex(fit).fillna(0).median())
            for d in (-0.01, 0.0, 0.01)}}
    for name, m, X in (("X_or", np.ones(len(wf), bool), thr["X_or"]["X"]),
                       ("X_or_common", (wf.kind.eq("STOCK") & wf.class_known).to_numpy(), thr["X_or_common"]["X"])):
        tchk[name] = {"X": X, "median_fit_count": {f"{X + d:.2f}": float(
            ((wf.or20 >= X + d - 1e-12) & m).groupby(wf.session).sum().reindex(fit).fillna(0).median())
            for d in (-0.01, 0.0, 0.01)}}
    tchk["fit_sessions_used"] = [fit[0], fit[-1], len(fit)]
    RES["thresholds"] = tchk

    # ---------------- look-ahead: remove every bar from 09:50 on ----------------
    look, indep = {}, {}
    hc = pd.read_parquet(os.path.join(OUT, "halfday_close.parquet"))
    ixd = pd.read_parquet(os.path.join(OUT, "index_daily.parquet"))
    Vi = V.set_index("session")
    rng = np.random.default_rng(808)
    for day in LOOK_DAYS:
        assert day in good and day > "2025-02-28"
        d = dt.date.fromisoformat(day)
        p = K3.download(assets, d, os.path.join(OUT, "raw", f"chk-{day}.parquet"))
        syms, arr, _ = K3.load_minute_grid(p, d)
        raw = pd.read_parquet(p) if day in INDEP_DAYS else None
        os.remove(p)
        cut = {k: a.copy() for k, a in arr.items()}
        for k in cut:
            cut[k][:, 20:] = np.nan                                  # nothing from the 09:50 bar on survives
        dcut, catcut, _, _ = K4.reduce_arrays(syms, cut)
        sto = pd.read_parquet(os.path.join(OUT, "daily", f"{day}.parquet"))
        assert (sto.symbol.to_numpy() == dcut.symbol.to_numpy()).all()
        r = {"symbols": int(len(syms)),
             "first20_cells_changed": int(sum(maxdiff(sto[c], dcut[c])["nan_mismatch"] +
                                              int(np.nansum(np.abs(sto[c].to_numpy(float) - dcut[c].to_numpy(float)) > 0))
                                              for c in F20)),
             "moves_left_after_cut": int(catcut.mv_u.notna().sum())}
        # rebuild every session-level 09:50 fact of this day from the CUT pack + prior-session columns only
        e = u[u.session == day][["symbol", "prev_close", "atr14", "vol20_mean20", "kind", "class_known"]]
        e = e.merge(dcut[["symbol"] + F20], on="symbol", how="left")
        e = e.merge(hc[hc.session == day][["symbol", "close"]].rename(columns={"close": "hd"}), on="symbol", how="left")
        pc = e.hd.fillna(e.prev_close)
        e["or20"] = (e.hi20 - e.lo20) / e.atr14
        e["rvol20"] = np.where(e.vol20_mean20 > 0, e.vol20 / e.vol20_mean20, np.nan)
        e["fo"] = (e.c950 - e.o930) / e.atr14
        e["gap"] = (e.o930 / pc - 1) * 100
        ec = e[e.kind.eq("STOCK") & e.class_known]
        mine = {"a20": np.log1p((e.or20 >= thr["X_or"]["X"]).sum()), "or20_med": e.or20.median(),
                "rvol20_med": e.rvol20.median(), "rvol20_sh2": (e.rvol20.dropna() >= 2).mean(),
                "fo20_sd": e.fo.std(ddof=1),
                "a20_c": np.log1p((ec.or20 >= thr["X_or_common"]["X"]).sum()), "or20_med_c": ec.or20.median(),
                "rvol20_med_c": ec.rvol20.median(), "rvol20_sh2_c": (ec.rvol20.dropna() >= 2).mean(),
                "fo20_sd_c": ec.fo.std(ddof=1),
                "gap_n3": np.log1p((e.gap.abs() >= 3).sum()), "gap_sd": e.gap.std(ddof=1),
                "br_oneside": abs((e.c950 > e.o930).mean() - 0.5), "ln_nelig": np.log(len(e)),
                "ln_nelig_c": np.log(len(ec))}
        for s in B.IDX:
            a = ixd[(ixd.session == day) & (ixd.symbol == s)].iloc[0]
            c = dcut[dcut.symbol == s].iloc[0]
            h = hc[(hc.session == day) & (hc.symbol == s)]
            pcl = float(h.close.iloc[0]) if len(h) else a.prev_close
            k = s.lower()
            if s != "QQQ":
                mine[f"{k}_absgap"] = abs(c.o930 / pcl - 1) * 100
            mine[f"{k}_absret20"] = abs(c.c950 / c.o930 - 1) * 100
            if s != "VIXY":
                mine[f"{k}_or20"] = (c.hi20 - c.lo20) / a.atr14
            if s == "SPY":
                mine["spy_atr_pct"] = a.atr14 / a.prev_close * 100
                mine["spy_tr_prev"] = a.tr_prev / a.prev_close * 100
                mine["spy_tr5"] = a.tr5_prev / a.prev_close * 100
                mine["spy_ret_prev"] = (a.prev_close / a.close_prev2 - 1) * 100
        dif = {k: abs(float(v) - float(Vi.loc[day, k])) / max(1e-9, abs(float(Vi.loc[day, k]))) for k, v in mine.items()}
        r["session_facts_rebuilt_from_cut_pack"] = len(mine)
        r["max_relative_diff_vs_sessions_csv"] = float(max(dif.values()))
        r["facts_differing_by_more_than_1e-5"] = [k for k, v in dif.items() if v > 1e-5]
        look[day] = r

        # ---------------- independent name-level recompute (DEV sessions only) ----------------
        if raw is None:
            continue
        et = raw.ts.dt.tz_convert("America/New_York")
        raw["mm"] = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
        raw = raw[(raw.mm >= 0) & (raw.mm < 390)].drop_duplicates(["symbol", "ts"], keep="last")
        spy = raw[raw.symbol == "SPY"].set_index("mm").close.sort_index()

        def spy_at(m):                         # SPY's last close of a bar starting <= m
            s = spy[spy.index <= m]
            return float(s.iloc[-1]) if len(s) else np.nan
        ud = u[(u.session == day) & u.common]
        pick = ud.iloc[np.sort(rng.choice(len(ud), 10, replace=False))]
        worst = {"mv_u_atr": 0.0, "mv_d_atr": 0.0, "adj_u": 0.0, "adj_d": 0.0, "pmv_u": 0.0, "pmv_d": 0.0}
        for _, rw in pick.iterrows():
            x = raw[raw.symbol == rw.symbol].sort_values("mm")
            bu = bd = au = ad = pu = pd_ = -np.inf
            for m0 in range(20, 331, 5):
                pre = x[x.mm < m0]
                win = x[(x.mm >= m0) & (x.mm <= min(m0 + 89, 384))]
                if not len(pre) or len(win) < 5:
                    continue
                c = float(pre.close.iloc[-1])
                bu, bd = max(bu, win.high.max() - c), max(bd, c - win.low.min())
                pu, pd_ = max(pu, (win.high.max() - c) / c), max(pd_, (c - win.low.min()) / c)
                s0 = spy_at(m0 - 1)
                for _, bw in win.iterrows():
                    a = (np.log(bw.close / c) - rw.beta * np.log(spy_at(bw.mm) / s0)) * c / rw.atr14
                    au, ad = max(au, a), max(ad, -a)
            for k, v in (("mv_u_atr", bu / rw.atr14), ("mv_d_atr", bd / rw.atr14), ("adj_u", au), ("adj_d", ad),
                         ("pmv_u", pu), ("pmv_d", pd_)):
                worst[k] = max(worst[k], abs(v - rw[k]))
        indep[day] = {"names": 10, "max_abs_diff": {k: float(v) for k, v in worst.items()}}
    RES["lookahead_cut_from_0950"] = look
    RES["independent_name_level_recompute"] = indep

    # ---------------- overlap with the stored Live catalogue (names only, sessions to 12-23) ----------------
    mv = pd.read_csv(os.path.join(ROOT, "research", "bdi", "moves", "moves.csv"),
                     usecols=["date", "side", "symbol", "decision", "set"])
    mv = mv[(mv["set"] == "all") & (mv.date <= "2026-12-23") & (mv.date > "2025-02-28")]
    per, per50 = [], []
    for dd, g in mv.groupby("date"):
        b = u[u.session == dd]
        if not len(b):
            continue
        a_s = a_r = f50 = n50 = 0
        for side, col, c50 in (("long", "frank_u", "rank_u"), ("short", "frank_d", "rank_d")):
            gs = g[g.side == side]
            t = set(b.symbol[b[col].between(1, 25)])
            a_s, a_r = a_s + len(t & set(gs.symbol)), a_r + len(t)
            g2 = set(gs.symbol[gs.decision >= "09:50"])
            f50, n50 = f50 + len(g2 & set(b.symbol[b[c50].between(1, 25)])), n50 + len(g2)
        per.append(a_s / a_r)
        per50.append(f50 / max(n50, 1))
    RES["overlap_moves_csv_names"] = {
        "stored_sessions_all_set_to_12_23": int(mv.date.nunique()), "shared_sessions": len(per),
        "share_of_rebuilt_0935_top25_names_in_stored_set_median": round(float(np.median(per)), 3),
        "share_min": round(float(np.min(per)), 3),
        "share_of_stored_names_decided_from_0950_in_rebuilt_0950_top25_median": round(float(np.median(per50)), 3),
        "note": "names only; the stored catalogue is a fixed 25 per side and is never a count source"}

    # ---------------- cross-check vs the KH-06 session table ----------------
    k6 = pd.read_csv(os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-31-KH-down-moves-up-days", "build",
                                  "sessions.csv"), usecols=["session", "good", "spy_ret_950", "br950_share"])
    k6 = k6[k6.session > "2025-02-28"].set_index("session").reindex(V.session)
    RES["crosscheck_KH06"] = {"spy_ret_950_pct": maxdiff(k6.spy_ret_950 * 100, V.spy_ret20_signed),
                              "br950_share": maxdiff(k6.br950_share, V.br950_share),
                              "sessions_compared": int(len(k6))}

    # ---------------- survivorship ----------------
    first = set(u.symbol[(u.session >= "2025-04-07") & (u.session <= "2025-05-30")])
    last2y = set(pd.read_parquet(os.path.join(OUT, "daily", "2026-10-05.parquet"), columns=["symbol"]).symbol)
    lastlv = set(pd.read_parquet(os.path.join(OUT, "daily", "2026-12-23.parquet"), columns=["symbol"]).symbol)
    RES["survivorship"] = {"names_eligible_2025_04_07_to_05_30": len(first),
                           "of_which_absent_from_2026_10_05_pack": len(first - last2y),
                           "of_which_absent_from_2026_12_23_pack": len(first - lastlv),
                           "pack_symbols_median_by_tier": {t: float(V.n_symbols[V.tier == t].median()) for t in ("2y", "live")},
                           "n_elig_median_by_tier": {t: float(V.n_elig[V.tier == t].median()) for t in ("2y", "live")}}

    # ---------------- target distribution: DEV and purge sessions ONLY ----------------
    dist = {}
    for blk in ("DEV-fit", "DEV-innerpurge", "DEV-score", "PURGE"):
        g = V[V.block8 == blk]
        dist[blk] = {c: desc(g[c]) for c in ("N1", "N2", "N3", "N4", "share1", "share2", "share3", "share4",
                                             "y1", "y2", "y3", "y4", "N1_up", "N1_dn", "N1_x15", "N1_x2",
                                             "mv25_up_atr", "mv25_dn_atr")}
    g = V[(V.block8 == "DEV-fit") & (V.shock == 0)]
    dist["DEV-fit without the shock week"] = {c: desc(g[c]) for c in ("N1", "N2", "N3", "N4")}
    dist["HOLDOUT"] = "not summarised (PREREG section 10.1: no HOLDOUT target summary before the freeze)"
    RES["target_distribution_dev_only"] = dist

    # ---------------- files ----------------
    sz = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(OUT) for f in fs)
    RES["files"] = {"scratch_bytes": int(sz), "scratch_under_2GB": bool(sz < 2e9),
                    "raw_packs_left": len([f for f in os.listdir(os.path.join(OUT, "raw"))]) if os.path.isdir(os.path.join(OUT, "raw")) else 0,
                    "sha256": {f: sha(os.path.join(RUN, "build", f)) for f in ("sessions.csv", "holdout_targets.csv",
                                                                             "thresholds.json", "columns.json")},
                    "alpaca_requests": 0, "marcoflow_requests": 0, "live_journal_reads": 0,
                    "pack_downloads": {"pass1": len(pack_days), "pass2_resid": int(u.session.nunique()),
                                       "checks": len(LOOK_DAYS)}}
    json.dump(RES, open(os.path.join(RUN, "build", "check_build.json"), "w"), indent=1, default=str)
    print(json.dumps({k: RES[k] for k in ("rows", "hidden", "recount", "thresholds", "lookahead_cut_from_0950",
                                         "independent_name_level_recompute", "overlap_moves_csv_names",
                                         "crosscheck_KH06", "survivorship", "files")}, indent=1, default=str))


if __name__ == "__main__":
    main()
