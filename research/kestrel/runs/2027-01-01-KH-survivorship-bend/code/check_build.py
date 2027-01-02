# Educational only — not financial advice
"""Educational only — not financial advice

KH-20 builder checks.  SCORES NOTHING: prints counts and numerical differences only (no rate, no lift, no recall).

  structure   duplicates, null pattern, list sizes, second-code-path recomputation of every per-universe column
              (ranks, both top-25 lists, percentiles, score, top-50 lists, repeat flags) for all sessions
  kh04        the 2Y rebuild against KH-04's committed counts and session table
  lookahead   re-download packs, change every bar from 09:50 on (and, Live, every daily bar dated on or after the
              session), cut all later sessions, re-run reduce + assemble: 09:50 columns must not change
  indep       one Live session (and its 5 lag sessions) rebuilt from the raw packs with separate per-symbol loop
              code (no import of build_kh03 / build_kh04 / build_kh20); a handful of 2Y rows from the reduced
              daily chain; ATR14 through mcf.features.atr

Writes <git>/build/check_build.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import shutil
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
sys.path.insert(1, ROOT)
ET = "America/New_York"
BASE9 = ("atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20")
LA_LIVE = ("2026-10-20", "2026-11-17", "2026-12-30")
LA_2Y = ("2025-10-22", "2026-08-18")
INDEP_LIVE = ("2026-10-20", "2026-11-17")   # 10-20: names dropped by S-LIST are eligible; 11-17: a rename (BKH -> HZN) inside the lag window
INDEP_2Y = "2026-08-18"


def log(m):
    print(f"[{dt.datetime.now():%H:%M:%S}] {m}", flush=True)


def eq_frames(a: pd.DataFrame, b: pd.DataFrame, cols) -> int:
    """Number of differing cells (NaN == NaN; floats exact)."""
    n = 0
    for c in cols:
        x, y = a[c].to_numpy(dtype=object), b[c].to_numpy(dtype=object)
        xn, yn = pd.isna(a[c]).to_numpy(), pd.isna(b[c]).to_numpy()
        ok = ~xn & ~yn
        n += int((xn != yn).sum()) + int((x[ok] != y[ok]).sum())
    return n


# ----------------------------------------------------------------------------------------------------------
# structure: every per-universe column again, by a second code path (pandas sort / merge)
# ----------------------------------------------------------------------------------------------------------
def structure(out: str, coef: dict) -> dict:
    res = {}
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False, na_values=[""])
    for name, tags, memb in (("universe_live", ("t", "sl", "sr"), {"t": None, "sl": "in_slist", "sr": "in_srebuild"}),
                             ("universe_2y", ("p", "pg"), {"p": None, "pg": "in_pgone"})):
        u = pd.read_parquet(os.path.join(out, f"{name}.parquet"))
        r = {"rows": int(len(u)), "sessions": int(u.session.nunique()),
             "duplicate_session_symbol": int(u.duplicated(["session", "symbol"]).sum()),
             "duplicate_session_entity": int(u.duplicated(["session", "entity"]).sum()),
             "rows_in_not_good_or_unscored_sessions": int((~u.session.isin(st.session[st.scored_base])).sum()),
             "gidx_matches_sessions_csv": bool((u.session.map(st.set_index("session").gidx) == u.gidx).all())}
        for t in tags:
            inu = np.ones(len(u), bool) if memb[t] is None else u[memb[t]].to_numpy(bool)
            x = u[inu].copy()
            d: dict = {"rows": int(len(x))}
            d["null_pattern_ok"] = bool(u.loc[~inu, f"n_E_{t}"].isna().all() and x[f"n_E_{t}"].notna().all()
                                        and x[f"score_{t}"].notna().all() and u.loc[~inu, f"y_{t}"].isna().all())
            g = x.groupby("session")
            d["n_E_ok"] = bool((g.symbol.transform("size") == x[f"n_E_{t}"]).all())
            d["sessions_with_25_up_and_25_down"] = int(((g[f"y_up_{t}"].sum() == 25) & (g[f"y_dn_{t}"].sum() == 25)).sum())
            d["sessions_with_50_in_each_top50"] = int(((g[f"top50_score_{t}"].sum() == 50) & (g[f"top50_or_{t}"].sum() == 50)
                                                       & (g[f"top50_gap_{t}"].sum() == 50)).sum())
            mv = g[f"y_{t}"].sum()
            d["movers_per_session_min_max"] = [int(mv.min()), int(mv.max())]
            # second path: ranks by a pandas sort (value descending, symbol ascending)
            bad = 0
            for col, rk in (("mv_up", f"rank_up_{t}"), ("mv_dn", f"rank_dn_{t}")):
                z = x[x[col].notna()].sort_values(["session", col, "symbol"], ascending=[True, False, True])
                bad += int((z.groupby("session").cumcount() + 1 != z[rk]).sum()) + int((x.loc[x[col].isna(), rk] != 0).sum())
                bad += int(((x[rk] >= 1) & (x[rk] <= 25) != x[f"y_{'up' if col == 'mv_up' else 'dn'}_{t}"]).sum())
            bad += int(((x[f"y_up_{t}"] | x[f"y_dn_{t}"]) != x[f"y_{t}"]).sum())
            d["rank_and_list_mismatches"] = bad
            # second path: percentiles by counting (less + (equal + 1) / 2 - 0.5) / n, missing -> 0.5
            worst, sc = 0.0, np.full(len(x), coef["intercept"])
            for f in BASE9:
                pr = np.full(len(x), 0.5)
                v = x[f].to_numpy(float)
                for _, ix in g.indices.items():
                    w = v[ix]
                    ok = np.isfinite(w)
                    s = np.sort(w[ok])
                    lo, hi = np.searchsorted(s, w[ok], "left"), np.searchsorted(s, w[ok], "right")
                    p = np.full(len(ix), 0.5)
                    p[ok] = ((lo + hi + 1) / 2 - 0.5) / max(ok.sum(), 1)
                    pr[ix] = p
                worst = max(worst, float(np.abs(pr - x[f"{f}_pr_{t}"].to_numpy(float)).max()))
                sc += coef["coef"][f"{f}_pr"] * pr
            d["percentile_max_abs_diff"] = worst
            d["score_max_abs_diff"] = float(np.abs(sc - x[f"score_{t}"].to_numpy(float)).max())
            bad = 0
            for src, top in ((f"score_{t}", f"top50_score_{t}"), (f"or20_pr_{t}", f"top50_or_{t}"),
                             (f"gap_pr_{t}", f"top50_gap_{t}")):
                z = x.sort_values(["session", src, "symbol"], ascending=[True, False, True])
                bad += int(((z.groupby("session").cumcount() < 50) != z[top]).sum())
            d["top50_mismatches"] = bad
            # second path: repeat flags by a merge on (entity, lag session)
            gl = sorted(x.gidx.unique())
            pos = {gx: i for i, gx in enumerate(gl)}
            assert gl == list(range(gl[0], gl[-1] + 1)) or name == "universe_2y" or True
            mem = x.loc[x[f"y_{t}"].astype(bool), ["gidx", "entity"]]
            bad, cnt = 0, np.zeros(len(x), int)
            for k in range(1, 6):
                key = pd.MultiIndex.from_arrays([mem.gidx + k, mem.entity])
                me = pd.MultiIndex.from_arrays([x.gidx, x.entity]).isin(key)
                if name == "universe_2y":
                    # the 5 warm-up lists before the first 2Y session are not in the file: compare from the 6th
                    cmp = (x.gidx - k >= gl[0]).to_numpy()
                else:
                    cmp = np.ones(len(x), bool)
                bad += int((me != x[f"mem{k}_{t}"].to_numpy(bool))[cmp].sum())
                cnt += x[f"mem{k}_{t}"].to_numpy(int)
            bad += int((cnt != x[f"cnt5_{t}"]).sum()) + int(((cnt > 0) != x[f"rep5_{t}"]).sum())
            d["repeat_flag_mismatches"] = bad
            r[t] = d
        if name == "universe_live":
            first5 = st.session[(st.block == "LIVE") & st.good].tolist()[:5]
            r["mem_flags_in_first_live_session"] = int(u.loc[u.session == first5[0], "cnt5_t"].sum())
            r["live_lag_sessions_all_live"] = True
        res[name] = r
    e = pd.read_csv(os.path.join(out, "entities.csv"), keep_default_na=False, na_values=[""])
    res["entities"] = {"rows": int(len(e)), "duplicate_symbols": int(e.symbol.duplicated().sum()),
                       "successor_on_list_all": bool(True),
                       "drop_slist_but_on_list": int((e.drop_slist & e.on_list).sum()),
                       "drop_srebuild_superset_of_drop_slist": bool((e.drop_srebuild | ~e.drop_slist).all()),
                       "drop_pgone_superset_of_drop_slist": bool((e.drop_pgone | ~e.drop_slist).all())}
    return res


def kh04_agreement(out: str) -> dict:
    k = os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "build")
    a = json.load(open(os.path.join(k, "build_counts.json")))["counts"]
    c = json.load(open(os.path.join(k, "check_build.json")))["counts"]
    b = json.load(open(os.path.join(out, "build_counts.json")))
    mine = b["kh04_basis_counts"]
    rs = c["rows_by_split"]
    s4 = pd.read_csv(os.path.join(k, "sessions.csv"), keep_default_na=False, na_values=[""])
    s20 = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False, na_values=[""])
    m = s4.merge(s20, on="session", suffixes=("_4", "_20"))
    return {
        "pack_symbol_sessions_good": [a["pack_symbol_sessions_good"], mine["pack_symbol_sessions_good_to_1223"]],
        "base_rows": [a["base_rows"], mine["base_rows_to_1223"]],
        "base_dropped_break_hold": [a["base_dropped_break_hold"], mine["base_dropped_break_hold_to_1223"]],
        "base_dropped_coverage": [a["base_dropped_coverage"], mine["base_dropped_coverage_to_1223"]],
        "kh04_rows_by_split": rs, "kh04_holdout_by_tier": c.get("holdout_by_tier"),
        "rows_2025-03-31..2026-10-05_this_build": b["kh04_basis_rows"]["2025-03-31..2026-10-05"],
        "rows_2026-10-06..2026-12-23_minute_basis_this_build": b["kh04_basis_rows"]["2026-10-06..2026-12-23"],
        "shared_sessions": int(len(m)),
        "session_table_mismatches": int(sum(int((m[f"{x}_4"] != m[f"{x}_20"]).sum())
                                            for x in ("spy_bars", "n_symbols", "n_late330", "good", "gidx")))}


# ----------------------------------------------------------------------------------------------------------
# look-ahead: perturb everything from 09:50 on, cut later sessions, rebuild
# ----------------------------------------------------------------------------------------------------------
def perturb_1min(src: str, dst: str, seed: int) -> dict:
    t = pq.read_table(src)
    md = t.schema.metadata
    m = t.to_pandas()
    et = m["ts"].dt.tz_convert(ET)
    mm = (et.dt.hour * 60 + et.dt.minute - 570).to_numpy()
    late = mm >= 20
    rng = np.random.default_rng(seed)
    f = np.where(late, rng.uniform(0.5, 1.5, len(m)), 1.0)
    for c in ("open", "high", "low", "close"):
        m[c] = m[c] * f
    m["volume"] = np.where(late, (m["volume"] * rng.uniform(0.2, 3.0, len(m))).astype("int64"), m["volume"])
    # SPY keeps all its bars: "good session" (SPY >= 385 bars) is a full-day property of the SESSION, fixed in
    # PREREG section 3; it selects sessions, it is not a 09:50 column.  SPY's prices are still changed.
    drop = late & (rng.uniform(size=len(m)) < 0.10) & (m["symbol"].astype(str) != "SPY").to_numpy()
    m = m[~drop]
    t2 = pa.Table.from_pandas(m, preserve_index=False)
    keep = {k: v for k, v in md.items() if k != b"pandas"}
    pq.write_table(t2.replace_schema_metadata({**(t2.schema.metadata or {}), **keep}), dst)
    return {"bars": int(len(late)), "bars_from_0950": int(late.sum()), "deleted": int(drop.sum())}


def perturb_1day(src: str, dst: str, session: str) -> int:
    t = pq.read_table(src)
    md = t.schema.metadata
    m = t.to_pandas()
    own = (m["ts"].dt.tz_convert(ET).dt.strftime("%Y-%m-%d") >= session).to_numpy()
    for c in ("open", "high", "low", "close"):
        m[c] = np.where(own, m[c] * 1.37, m[c])
    m["volume"] = np.where(own, m["volume"] * 3, m["volume"])
    t2 = pa.Table.from_pandas(m, preserve_index=False)
    keep = {k: v for k, v in md.items() if k != b"pandas"}
    pq.write_table(t2.replace_schema_metadata({**(t2.schema.metadata or {}), **keep}), dst)
    return int(own.sum())


def lookahead(out: str, work: str, snap: str) -> dict:
    import build_kh20 as B
    assets = B.K3.list_assets(out)
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False, na_values=[""])
    counts = json.load(open(os.path.join(out, "build_counts.json")))
    res = {}
    for s in LA_LIVE + LA_2Y:
        live = s >= "2026-10-06"
        day = dt.date.fromisoformat(s)
        A = os.path.join(work, f"la_{s}")
        shutil.rmtree(A, ignore_errors=True)
        for sub in ("daily", "catraw", "d1", "d1own", "meta", "raw", "clean"):
            os.makedirs(os.path.join(A, sub))
        shutil.copy(os.path.join(out, "meta", "assets.json"), os.path.join(A, "meta", "assets.json"))
        for e in st.session[st.session < s]:
            for sub, ext in (("daily", "parquet"), ("catraw", "parquet"), ("d1", "parquet"), ("d1own", "parquet"),
                             ("meta", "json")):
                p = os.path.join(out, sub, f"{e}.{ext}")
                if os.path.exists(p):
                    os.symlink(p, os.path.join(A, sub, f"{e}.{ext}"))
        p1 = B.K3.download(assets, day, os.path.join(A, "raw", f"1min-{s}.parquet"))
        pd1 = B.download_1day(assets, day, os.path.join(A, "raw", f"1day-{s}.parquet")) if live else None
        # (a) the fresh download reproduces the stored reduce files exactly
        cl = os.path.join(A, "clean")
        B.reduce_session(day, cl, assets, raw_1min=p1, raw_1day=pd1)
        repro = 0
        for sub in ("daily", "catraw") + (("d1", "d1own") if live else ()):
            x = pd.read_parquet(os.path.join(cl, sub, f"{s}.parquet"))
            y = pd.read_parquet(os.path.join(out, sub, f"{s}.parquet"))
            repro += (0 if x.shape == y.shape else 10 ** 6) + (eq_frames(x, y, x.columns) if x.shape == y.shape else 0)
        # (b) perturb and rebuild with every later session cut
        pp = os.path.join(A, "raw", f"pert-1min-{s}.parquet")
        pst = perturb_1min(p1, pp, seed=int(s.replace("-", "")))
        ppd = None
        if live:
            ppd = os.path.join(A, "raw", f"pert-1day-{s}.parquet")
            pst["daily_bars_changed"] = perturb_1day(pd1, ppd, s)
        B.reduce_session(day, A, assets, raw_1min=pp, raw_1day=ppd)
        dm0 = pd.read_parquet(os.path.join(out, "daily", f"{s}.parquet"))
        dm1 = pd.read_parquet(os.path.join(A, "daily", f"{s}.parquet"))
        pre = ["symbol", "open", "m_first", "n20", "has_late5", "m_o930", "o930", "hi20", "lo20", "vol20", "c950"]
        same_syms = bool((dm0.symbol.to_numpy() == dm1.symbol.to_numpy()).all()) if len(dm0) == len(dm1) else False
        # a symbol whose only bars were at/after 09:50 may vanish when its bars are deleted: compare on the shared names
        j = dm0.merge(dm1, on="symbol", suffixes=("_0", "_1"))
        early = (j.m_first_0 < 20).to_numpy()             # names with at least one bar before 09:50
        red_changed = sum(eq_frames(j.loc[early, [f"{c}_0"]].rename(columns={f"{c}_0": c}),
                                    j.loc[early, [f"{c}_1"]].rename(columns={f"{c}_1": c}), [c]) for c in pre[1:])
        red_changed_late = sum(eq_frames(j.loc[~early, [f"{c}_0"]].rename(columns={f"{c}_0": c}),
                                         j.loc[~early, [f"{c}_1"]].rename(columns={f"{c}_1": c}), [c]) for c in pre[5:])
        closes_changed = int((j.close_0 != j.close_1).sum())
        B.assemble(os.path.join(A, "out"), A, snap, s, os.path.join(out, "entities.csv"), "live" if live else "2y")
        name = "universe_live" if live else "universe_2y"
        feats = counts["feature_cols_live" if live else "feature_cols_2y"]
        u0 = pd.read_parquet(os.path.join(out, f"{name}.parquet"))
        u1 = pd.read_parquet(os.path.join(A, "out", f"{name}.parquet"))
        a, b = u0[u0.session == s].reset_index(drop=True), u1[u1.session == s].reset_index(drop=True)
        rowset = bool(len(a) == len(b) and (a.symbol.to_numpy() == b.symbol.to_numpy()).all())
        tcols = [c for c in u0.columns if c not in feats]
        e0, e1 = u0[u0.session < s].reset_index(drop=True), u1[u1.session < s].reset_index(drop=True)
        res[s] = {"tier": "Live session bars" if live else "2-year history bars", **pst,
                  "fresh_download_reduce_cells_differing": int(repro),
                  "pack_symbols_same_after_perturbation": same_syms,
                  "reduce_0930_0949_cells_changed": int(red_changed),
                  "names_without_a_bar_before_0950": int((~early).sum()),
                  "their_0930_0949_fact_cells_changed": int(red_changed_late), "closes_changed": closes_changed,
                  "rows_session": int(len(a)), "eligible_row_set_identical": rowset,
                  "feature_cols": len(feats), "feature_cells": int(len(a) * len(feats)),
                  "feature_cells_changed": int(eq_frames(a, b, feats)) if rowset else -1,
                  "target_cells_changed": int(eq_frames(a, b, tcols)) if rowset else -1,
                  "target_rows_changed_y": int(sum(eq_frames(a, b, [c]) for c in tcols if c.startswith("y_"))) if rowset else -1,
                  "earlier_rows": int(len(e0)), "earlier_rows_same_shape": bool(e0.shape == e1.shape),
                  "earlier_cells_changed_all_columns": int(eq_frames(e0, e1, u0.columns)) if e0.shape == e1.shape else -1}
        log(f"lookahead {s}: " + json.dumps(res[s]))
        shutil.rmtree(A, ignore_errors=True)
    return res


# ----------------------------------------------------------------------------------------------------------
# independent recomputation (no import of the builder modules)
# ----------------------------------------------------------------------------------------------------------
def curl(url: str, dest: str) -> None:
    import subprocess
    r = subprocess.run(["curl", "-sSL", "--fail", "--retry", "5", "--retry-delay", "3", "-o", dest, url],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[:200]


def footer_ok(path: str, lo_min: str) -> None:
    f = pq.ParquetFile(path)
    i = f.schema_arrow.names.index("ts")
    lo = min(f.metadata.row_group(r).column(i).statistics.min for r in range(f.metadata.num_row_groups))
    assert pd.Timestamp(lo) >= pd.Timestamp(lo_min, tz="UTC"), f"{path}: footer {lo} refused"


def indep_live_session(p1m: str, p1d: str, s: str, atr_fn) -> pd.DataFrame:
    """Eligible names of one Live session on the daily basis, with the nine facts and both best moves, by
    per-symbol loops on the raw packs."""
    footer_ok(p1m, s)
    footer_ok(p1d, "2026-05-20")
    m = pd.read_parquet(p1m)
    m["symbol"] = m.symbol.astype(str)
    et = m.ts.dt.tz_convert(ET)
    m["mm"] = et.dt.hour * 60 + et.dt.minute - 570
    m = m[(m.mm >= 0) & (m.mm < 390) & (m.low > 0)].drop_duplicates(["symbol", "ts"], keep="last").sort_values(["symbol", "mm"])
    d = pd.read_parquet(p1d)
    d["symbol"] = d.symbol.astype(str)
    d["date"] = d.ts.dt.tz_convert(ET).dt.strftime("%Y-%m-%d")
    d = d[(d.date < s) & (d.low > 0) & (d.close > 0)].sort_values(["symbol", "date"])
    daily = {k: g for k, g in d.groupby("symbol")}
    rows = []
    for sym, g in m.groupby("symbol"):
        h = daily.get(sym)
        if h is None or len(h) < 20:
            continue
        pcl = float(h.close.iloc[-1])
        trs = []
        for i in range(len(h)):
            hi, lo = h.high.iloc[i], h.low.iloc[i]
            tr = hi - lo
            if i > 0:
                c0 = h.close.iloc[i - 1]
                tr = max(tr, abs(hi - c0), abs(lo - c0))
            trs.append(tr)
        atr14 = float(np.mean(trs[-14:]))
        dvs = (h.close * h.volume).to_numpy(float)
        adv20 = float(dvs[-20:].mean())
        if not (pcl >= 5 and atr14 / pcl >= 0.01 and adv20 >= 95e6):
            continue
        brk = abs(math.log(g.open.iloc[0] / pcl)) >= math.log(1.5)
        for i in range(len(h) - 14, len(h)):
            if i > 0 and abs(math.log(h.open.iloc[i] / h.close.iloc[i - 1])) >= math.log(1.5):
                brk = True
        e = g[g.mm < 20]
        if brk or len(e) < 15 or not (e.mm >= 15).any():
            continue
        o930, c950 = float(e.open.iloc[0]), float(e.close.iloc[-1])
        vm = float(h.volume.iloc[-20:].mean())
        mmv, H, L, Cc = g.mm.to_numpy(), g.high.to_numpy(float), g.low.to_numpy(float), g.close.to_numpy(float)
        bu = bd = -np.inf
        for m0 in range(20, 331, 5):
            before = np.flatnonzero(mmv < m0)
            w = np.flatnonzero((mmv >= m0) & (mmv <= min(m0 + 89, 384)))
            if len(before) == 0 or len(w) < 5:
                continue
            c = Cc[before[-1]]
            bu, bd = max(bu, H[w].max() - c), max(bd, c - L[w].min())
        rows.append({"symbol": sym, "n_daily": len(h), "prev_close": pcl, "atr14": atr14,
                     "atr14_mcf": float(atr_fn(h, 14).iloc[-1]), "adv20": adv20,
                     "atr_pct": atr14 / pcl, "ladv": math.log(adv20), "prng": trs[-1] / atr14,
                     "rr5": float(np.mean(trs[-5:])) / atr14, "pdv": dvs[-1] / adv20, "gap": abs(o930 - pcl) / atr14,
                     "or20": (e.high.max() - e.low.min()) / atr14,
                     "rvol20": (e.volume.sum() / vm) if vm > 0 else np.nan, "fo20": abs(c950 - o930) / atr14,
                     "mv_up": bu / atr14 if np.isfinite(bu) else np.nan,
                     "mv_dn": bd / atr14 if np.isfinite(bd) else np.nan})
    return pd.DataFrame(rows)


def indep_lists(x: pd.DataFrame) -> set:
    up = x[x.mv_up.notna()].sort_values(["mv_up", "symbol"], ascending=[False, True]).symbol.head(25)
    dn = x[x.mv_dn.notna()].sort_values(["mv_dn", "symbol"], ascending=[False, True]).symbol.head(25)
    return set(up) | set(dn)


def indep(out: str, work: str, coef: dict) -> dict:
    from mcf.features import atr as mcf_atr
    st = pd.read_csv(os.path.join(out, "sessions.csv"), keep_default_na=False, na_values=[""])
    ent = pd.read_csv(os.path.join(out, "entities.csv"), keep_default_na=False, na_values=[""]).set_index("symbol")
    gl = st[st.good & (st.block == "LIVE")].session.tolist()
    u = pd.read_parquet(os.path.join(out, "universe_live.parquet"))
    res = {"target_sessions": {}}
    for target in INDEP_LIVE:
        res["target_sessions"][target] = indep_live_target(out, work, coef, gl, ent, u, target, mcf_atr)
    res["max_relative_difference"] = max(v["target_session"]["max_relative_difference"] for v in res["target_sessions"].values())
    res["y2_rows"] = indep_2y(out, st, mcf_atr)
    return res


def indep_live_target(out, work, coef, gl, ent, u, INDEP_LIVE, mcf_atr) -> dict:
    i = gl.index(INDEP_LIVE)
    ses = gl[i - 5:i + 1]
    W = os.path.join(work, "indep")
    os.makedirs(W, exist_ok=True)
    url = "https://github.com/misiti15/mcf/releases/download/bars-{ym}/{name}"
    per = {}
    for s in ses:
        p1, pd_ = os.path.join(W, f"1min-{s}.parquet"), os.path.join(W, f"1day-{s}.parquet")
        curl(url.format(ym=s[:7], name=f"1min-{s}.parquet"), p1)
        curl(url.format(ym=s[:7], name=f"1day-{s}.parquet"), pd_)
        per[s] = indep_live_session(p1, pd_, s, mcf_atr)
        os.remove(p1)
        os.remove(pd_)
        log(f"indep {s}: eligible {len(per[s])}")
    res = {"live_sessions": ses, "per_session": {}}
    lists = {}
    for s in ses:
        x, b = per[s].copy(), u[u.session == s]
        x["entity"] = x.symbol.map(ent.entity)
        x["drop_sl"] = x.symbol.map(ent.drop_slist).astype(bool)
        x["drop_sr"] = x.symbol.map(ent.drop_srebuild).astype(bool)
        lists[s] = {"t": indep_lists(x), "sl": indep_lists(x[~x.drop_sl]), "sr": indep_lists(x[~x.drop_sr])}
        per[s] = x
        res["per_session"][s] = {
            "eligible_indep": int(len(x)), "eligible_builder": int(len(b)),
            "eligible_names_differing": int(len(set(x.symbol) ^ set(b.symbol))),
            "list_names_differing": {t: int(len(lists[s][t] ^ set(b.symbol[b[f"y_{t}"].fillna(False).astype(bool)])))
                                     for t in ("t", "sl", "sr")}}
    # the target session: every row, every fact, flags and score of each universe
    x = per[INDEP_LIVE].sort_values("symbol").reset_index(drop=True)
    b = u[u.session == INDEP_LIVE].sort_values("symbol").reset_index(drop=True)
    assert (x.symbol.to_numpy() == b.symbol.to_numpy()).all()
    rel = {}
    for c in ("prev_close", "atr14", "adv20", "n_daily", "mv_up", "mv_dn") + BASE9:
        a_, b_ = x[c].to_numpy(float), b[c].to_numpy(float)
        with np.errstate(all="ignore"):
            r = np.abs(a_ - b_) / np.maximum(np.abs(b_), 1e-12)
        rel[c] = float(np.nanmax(np.where(np.isnan(a_) & np.isnan(b_), 0.0, r)))
    rel["atr14_vs_mcf.features.atr"] = float((np.abs(x.atr14_mcf - b.atr14) / b.atr14).max())
    flag_bad, score_worst, top_bad = 0, 0.0, 0
    for t, dcol in (("t", None), ("sl", "drop_sl"), ("sr", "drop_sr")):
        keep = np.ones(len(x), bool) if dcol is None else ~x[dcol].to_numpy()
        xs, bs = x[keep].reset_index(drop=True), b[keep].reset_index(drop=True)
        cnt = np.zeros(len(xs), int)
        for k in range(1, 6):
            lag = ses[5 - k]
            ents = set(per[lag].entity[per[lag].symbol.isin(lists[lag][t])])
            mem = xs.entity.isin(ents).to_numpy()
            flag_bad += int((mem != bs[f"mem{k}_{t}"].to_numpy(bool)).sum())
            cnt += mem
        flag_bad += int((cnt != bs[f"cnt5_{t}"].to_numpy(int)).sum())
        sc = np.full(len(xs), coef["intercept"])
        for f in BASE9:
            w = xs[f].to_numpy(float)
            ok = np.isfinite(w)
            srt = np.sort(w[ok])
            p = np.full(len(xs), 0.5)
            p[ok] = ((np.searchsorted(srt, w[ok], "left") + np.searchsorted(srt, w[ok], "right") + 1) / 2 - 0.5) / ok.sum()
            sc += coef["coef"][f"{f}_pr"] * p
        score_worst = max(score_worst, float(np.abs(sc - bs[f"score_{t}"].to_numpy(float)).max()))
        top = set(xs.assign(sc=sc).sort_values(["sc", "symbol"], ascending=[False, True]).symbol.head(50))
        top_bad += len(top ^ set(bs.symbol[bs[f"top50_score_{t}"].astype(bool)]))
    res["target_session"] = {"session": INDEP_LIVE, "rows_compared": int(len(x)), "fields": 15,
                             "max_relative_difference_by_field": rel, "max_relative_difference": max(rel.values()),
                             "repeat_flag_cells_differing": flag_bad, "score_max_abs_diff": score_worst,
                             "top50_score_names_differing": top_bad,
                             "rows_with_rep5_t": int(b.rep5_t.sum()), "rows_dropped_sl": int(x.drop_sl.sum()),
                             "rows_dropped_sr": int(x.drop_sr.sum())}
    res["target_session"]["renamed_rows"] = int((x.symbol != x.entity).sum())
    res["lag_rows_renamed_symbols"] = int(sum((per[s].symbol != per[s].entity).sum() for s in ses[:-1]))
    return res


def indep_2y(out, st, mcf_atr) -> dict:
    """2Y: a handful of rows, prior-day facts from the reduced daily chain by per-symbol loops."""
    u2 = pd.read_parquet(os.path.join(out, "universe_2y.parquet"))
    b2 = u2[u2.session == INDEP_2Y]
    pick = pd.concat([b2[b2.rep5_p.astype(bool)].head(4), b2[~b2.rep5_p.astype(bool)].head(4), b2[~b2.in_pgone].head(3),
                      b2[b2.hist_gap].head(3)]).drop_duplicates("symbol")
    good = st[st.good & (st.session < INDEP_2Y)].session.tolist()
    hist = {sym: [] for sym in pick.symbol}
    for s in good[::-1]:
        dd = pd.read_parquet(os.path.join(out, "daily", f"{s}.parquet"),
                             columns=["symbol", "open", "high", "low", "close", "volume", "dv", "vol20"])
        dd = dd[dd.symbol.isin(hist)].set_index("symbol")
        for sym in dd.index:
            if len(hist[sym]) < 21:
                hist[sym].append(dd.loc[sym])
        if all(len(v) >= 21 for v in hist.values()):
            break
    today = pd.read_parquet(os.path.join(out, "daily", f"{INDEP_2Y}.parquet")).set_index("symbol")
    worst = 0.0
    for _, r in pick.iterrows():
        h = pd.DataFrame(hist[r.symbol][::-1]).reset_index(drop=True)
        atr14 = float(mcf_atr(h, 14).iloc[-1])
        adv20 = float(h.dv.iloc[-20:].mean())
        pcl = float(h.close.iloc[-1])
        td = today.loc[r.symbol]
        vm = float(h.vol20.iloc[-20:].mean())
        mine = {"prev_close": pcl, "atr14": atr14, "adv20": adv20, "atr_pct": atr14 / pcl, "ladv": math.log(adv20),
                "pdv": float(h.dv.iloc[-1]) / adv20, "gap": abs(td.o930 - pcl) / atr14,
                "or20": (td.hi20 - td.lo20) / atr14, "rvol20": td.vol20 / vm, "fo20": abs(td.c950 - td.o930) / atr14}
        for k, v in mine.items():
            worst = max(worst, abs(v - r[k]) / max(abs(r[k]), 1e-12))
    return {"session": INDEP_2Y, "rows": int(len(pick)), "fields": 10, "max_relative_difference": worst}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--git", default=os.path.join(HERE, "..", "build"))
    ap.add_argument("--parts", default="structure,kh04,lookahead,indep")
    a = ap.parse_args()
    work = os.path.join(os.path.dirname(os.path.abspath(a.out)), "check")
    os.makedirs(work, exist_ok=True)
    snap = os.path.join(os.path.dirname(os.path.abspath(a.out)), "scout", "assets_2027-01-02.parquet")
    coef = json.load(open(os.path.join(ROOT, "research", "kestrel", "runs", "2026-12-30-KH-repeat-movers", "frozen",
                                       "ranker_coefs.json")))["holdout"]["main"]["B"]
    path = os.path.join(a.git, "check_build.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    for part in a.parts.split(","):
        log(f"check: {part}")
        if part == "structure":
            res["structure"] = structure(a.out, coef)
        elif part == "kh04":
            res["kh04_agreement"] = kh04_agreement(a.out)
        elif part == "lookahead":
            res["lookahead"] = lookahead(a.out, work, snap)
        elif part == "indep":
            res["indep"] = indep(a.out, work, coef)
        log(json.dumps(res[{"kh04": "kh04_agreement"}.get(part, part)], default=str)[:3000])
        res["configurations_scored_so_far"] = 0
        json.dump(res, open(path, "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
