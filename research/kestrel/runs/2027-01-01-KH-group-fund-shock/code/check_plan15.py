# Educational only — not financial advice
"""Educational only — not financial advice

KH-15 build checks, stages `plan` and `files` (called from check_build15.py).  COUNTS only.
"""
from __future__ import annotations

import csv
import glob
import json
import os

import numpy as np
import pandas as pd

import build_kh15 as B
import stage2_kh15 as S

B4, B5, K3, log = B.B4, B.B5, B.K3, B.log


def fdiff(a: pd.DataFrame, b: pd.DataFrame) -> int:
    """Cells that differ between two frames with the same index / columns (NaN = NaN)."""
    b = b.reindex(index=a.index, columns=a.columns)
    n = 0
    for c in a.columns:
        x, y = a[c].to_numpy(), b[c].to_numpy()
        if x.dtype.kind == "f" or y.dtype.kind == "f":
            x, y = x.astype(float), y.astype(float)
            n += int((~((x == y) | (np.isnan(x) & np.isnan(y)))).sum())
        else:
            n += int((x.astype(str) != y.astype(str)).sum())
    return n


def check_plan(out: str, save) -> None:
    rng = np.random.default_rng(15)
    st = pd.read_csv(os.path.join(out, "plan", "sessions.csv"))
    good = st[st.good].session.tolist()
    gi = {s: i for i, s in enumerate(good)}
    E = pd.read_parquet(os.path.join(out, "plan", "E.parquet"))
    sh = pd.read_parquet(os.path.join(out, "plan", "shocks.parquet"))
    ct = pd.read_parquet(os.path.join(out, "plan", "ctrl.parquet"))
    fs = pd.read_parquet(os.path.join(out, "plan", "fundstate.parquet"))
    mem = pd.read_parquet(os.path.join(out, "plan", "members15.parquet"))
    asg = pd.read_parquet(os.path.join(out, "plan", "assign15.parquet"))
    sym15 = S.load_sym15(out, good)
    sigma, presence = S.sigma_tables(sym15, len(good))
    scored = [s for s in good if B.part_of(s) in ("devscore", "holdout")]
    R = {}
    # ---- (a) later sessions scrambled: sigma, presence, shocks, control minutes of session i unchanged ----
    pick = sorted(rng.choice(scored, size=12, replace=False))
    a = {"sessions": pick, "sigma_cells": 0, "sigma_cells_changed": 0, "shock_rows": 0, "shock_rows_changed": 0,
         "ctl_rows": 0, "ctl_rows_changed": 0}
    fc = {}
    for s in pick:
        i = gi[s]
        x = sym15.copy()
        late = (x.gidx >= i).to_numpy()
        x.loc[late, "sd1"] = x.sd1[late] * rng.uniform(0.2, 5.0, late.sum())
        x.loc[late, "nb365"] = rng.integers(0, 366, late.sum())
        sg2, pr2 = S.sigma_tables(x, len(good))
        for t1, t2 in ((sigma, sg2), (presence, pr2)):
            u, v = t1.iloc[i].to_numpy(float), t2.iloc[i].to_numpy(float)
            a["sigma_cells"] += len(u)
            a["sigma_cells_changed"] += int((~((u == v) | (np.isnan(u) & np.isnan(v)))).sum())
        s2, _, c2 = S.build_shocks(out, good, [s], sg2, pr2, fc)
        m1 = sh[sh.session == s].drop(columns="part").reset_index(drop=True)
        c1 = ct[ct.session == s].drop(columns="part").reset_index(drop=True)
        a["shock_rows"] += len(m1)
        a["shock_rows_changed"] += int(len(m1) != len(s2) or fdiff(m1, s2.reset_index(drop=True)) > 0)
        a["ctl_rows"] += len(c1)
        a["ctl_rows_changed"] += int(len(c1) != len(c2) or fdiff(c1, c2.reset_index(drop=True)) > 0)
    a["pass"] = a["sigma_cells_changed"] == 0 and a["shock_rows_changed"] == 0 and a["ctl_rows_changed"] == 0
    R["later_sessions_scrambled"] = a
    log("check plan (a): " + json.dumps({k: v for k, v in a.items() if k != "sessions"}))
    # ---- (b) member map: closes of month M and later scrambled -> the map of M unchanged ----
    daily = pd.concat([pd.read_parquet(os.path.join(out, "daily", f"{s}.parquet"), columns=["symbol", "close"])
                       .assign(gidx=i) for i, s in enumerate(good)], ignore_index=True)
    close = daily.pivot(index="gidx", columns="symbol", values="close").reindex(range(len(good)))
    cls = B4.load_classes()
    stocks = sorted(cls.symbol[cls.kind == "STOCK"].astype(str))
    months = sorted(mem.month.unique())
    b = {"months": [], "rows": 0, "rows_changed": 0}
    for M in [months[0], months[5], months[9], months[-1]]:
        k = min(i for i, s in enumerate(good) if s >= M + "-01")
        c2 = close.copy()
        c2.iloc[k:] = c2.iloc[k:] * rng.uniform(0.5, 2.0, c2.iloc[k:].shape)
        m2, a2 = S.build_maps(c2, good, stocks, [M])
        m1 = asg[asg.month == M].reset_index(drop=True)
        b["months"].append(M)
        b["rows"] += len(m1)
        b["rows_changed"] += int(len(m1) != len(a2) or fdiff(m1, a2.reset_index(drop=True)) > 0)
    b["pass"] = b["rows_changed"] == 0
    R["map_later_closes_scrambled"] = b
    # ---- (c) one month's map by separate code (pandas .corr, build_peermap.py's loop) ----
    M = "2026-03"
    e = max(i for i, s in enumerate(good) if s < M + "-01")
    px = close.iloc[e - 119:e + 1]
    ret = px.pct_change(fill_method=None).iloc[1:]
    res = ret.sub(ret["SPY"], axis=0)
    rows = []
    for s in stocks:
        if s not in res or res[s].notna().sum() < 60:
            continue
        best, bc = None, -9.0
        for f in B.FUNDS33:
            if f not in res or res[f].notna().sum() < 60:
                continue
            c = res[s].corr(res[f], min_periods=60)
            if np.isfinite(c) and c > bc:
                best, bc = f, c
        if best is not None:
            rows.append((s, best, bc))
    ind = pd.DataFrame(rows, columns=["symbol", "best_fund", "resid_corr"]).set_index("symbol")
    mine = asg[asg.month == M].set_index("symbol")
    j = ind.join(mine[["best_fund", "resid_corr", "group"]], rsuffix="_b", how="outer")
    grp = j.best_fund.map(B.FAMILY).fillna("")
    grp = grp.where((j.resid_corr >= 0.40) & ~j.index.isin(B.BTC18), "")
    top = pd.DataFrame({"g": grp, "c": j.resid_corr, "s": j.index}).query("g != ''").sort_values(
        ["g", "c", "s"], ascending=[True, False, True])
    top = top[top.groupby("g").cumcount() < 50]
    m_me = set(zip(mem[(mem.month == M) & (mem.group != "BTC")].group, mem[(mem.month == M) & (mem.group != "BTC")].symbol))
    R["map_recomputed_2026_03"] = {
        "stocks_independent": int(len(ind)), "stocks_builder": int(len(mine)),
        "best_fund_differs": int((j.best_fund != j.best_fund_b).sum()),
        "corr_off_by_more_than_1e-9": int((~((j.resid_corr - j.resid_corr_b).abs() <= 1e-9)).sum()),
        "members_independent": int(len(top)), "members_builder": len(m_me),
        "members_not_in_both": len(m_me ^ set(zip(top.g, top.s)))}
    R["map_recomputed_2026_03"]["pass"] = bool(
        R["map_recomputed_2026_03"]["best_fund_differs"] == 0 and R["map_recomputed_2026_03"]["members_not_in_both"] == 0
        and R["map_recomputed_2026_03"]["corr_off_by_more_than_1e-9"] == 0)
    # ---- (d) shocks by separate code (plain loops on the stored fund grids) ----
    d = {"fund_sessions": 0, "shocks_builder": 0, "shocks_independent": 0, "lists_differ": 0, "joint_flags_differ": 0}
    fo = fs[fs.part.isin(["devscore", "holdout"])]
    for r in fo.sample(40, random_state=15).itertuples():
        i = gi[r.session]
        sds, nbs = [], []
        for pj in good[i - 20:i]:
            F = S.load_fund(out, pj)
            c = pd.Series(F[r.fund][0][19:385]) if r.fund in F else pd.Series(dtype=float)
            lr = np.log(c).diff().iloc[1:].dropna()
            sds.append(lr.std() if len(lr) >= 30 else np.nan)
            nbs.append(int(c.iloc[1:].notna().sum()) if len(c) else 0)
        sg = float(np.median(sds)) if np.all(np.isfinite(sds)) else np.nan
        ok = np.isfinite(sg) and np.median(nbs) >= 350
        F = S.load_fund(out, r.session)
        c, v = F[r.fund]
        cs, _ = F["SPY"]
        i_sp = []
        for pj in good[i - 20:i]:
            x = pd.Series(S.load_fund(out, pj)["SPY"][0][19:385])
            i_sp.append(np.log(x).diff().iloc[1:].dropna().std())
        sgs = float(np.median(i_sp))
        lst, nxt = [], 20
        if ok:
            for t in range(20, 295):
                if t < nxt:
                    continue
                if not (np.isfinite(c[t]) and np.isfinite(c[t - 1]) and np.isfinite(c[t - 2])):
                    continue
                if not (v[t] > 0 and v[t - 1] > 0 and v[t - 2] > 0):
                    continue
                z = np.log(c[t] / c[t - 1]) / sg
                if abs(z) >= 3.0 and c[t] != c[t - 1]:
                    zs = [abs(np.log(cs[k] / cs[k - 1]) / sgs) for k in (t, t - 1)]
                    lst.append((t, bool(np.nanmax(zs) >= 2.0)))
                    nxt = t + 31
        mine_ = sh[(sh.session == r.session) & (sh.fund == r.fund) & sh.registered]
        d["fund_sessions"] += 1
        d["shocks_builder"] += len(mine_)
        d["shocks_independent"] += len(lst)
        d["lists_differ"] += int([x[0] for x in lst] != mine_.t.tolist())
        if [x[0] for x in lst] == mine_.t.tolist():
            d["joint_flags_differ"] += int(sum(a_ != b_ for a_, b_ in zip([x[1] for x in lst], mine_.joint.tolist())))
    d["pass"] = d["lists_differ"] == 0 and d["joint_flags_differ"] == 0
    R["shocks_recomputed"] = d
    # ---- (e) SPY K = 3 shocks with KH-03's own finder on KH-03's DEV window ----
    n_ev, ses = 0, set()
    win = [s for s in good if "2025-03-31" <= s <= "2026-05-21"]
    for s in win:
        sg = float(sigma.at[gi[s], "SPY"])
        ev = K3.find_shocks(S.load_fund(out, s)["SPY"][0], sg, 1, 3.0)
        n_ev += len(ev)
        ses |= {s} if ev else set()
    R["spy_k3_vs_kh03"] = {"window": ["2025-03-31", "2026-05-21"], "good_sessions": len(win), "events_here": n_ev,
                           "sessions_with_an_event_here": len(ses), "kh03_build_md": "826 events on 232 sessions (285 scored)",
                           "pass": bool(n_ev == 826 and len(ses) == 232)}
    # ---- (f) E(s) rows against KH-05's build ----
    k5 = json.load(open(os.path.join(B.K5DIR, "build", "build_counts.json")))["counts"]
    mine_split = {k: int(v) for k, v in E.split.value_counts().items()}
    R["E_rows_vs_kh05"] = {"here": int(len(E)), "kh05_kh04_eligible_rows": k5["kh04_eligible_rows"],
                           "by_split_here": mine_split, "by_split_kh05": k5["kh04_rows_by_split"],
                           "pass": bool(abs(len(E) - k5["kh04_eligible_rows"]) <= 0.005 * k5["kh04_eligible_rows"])}
    # ---- (g) E(s) of a session unchanged when every later session is removed ----
    g = {"cut_sessions": [], "rows": 0, "cells": 0, "cells_changed": 0, "rows_lost_or_added": 0}
    cols = [c for c in S.E_KEEP if c not in ("px_bucket", "adv_t", "hs_x_bp", "symbol")]
    for s in ("2025-11-12", "2026-08-19"):
        k = gi[s]
        st2 = st[st.session <= s].copy()
        W = B4.load_world(out, good[:k + 1])
        u2, _ = B4.build_universe(W, st2, cls)
        for s_chk in good[k - 2:k + 1]:
            x1 = E[E.session == s_chk].set_index("symbol")[cols]
            x2 = u2[u2.session == s_chk].set_index("symbol")[cols]
            g["rows"] += len(x1)
            g["rows_lost_or_added"] += len(set(x1.index) ^ set(x2.index))
            g["cells"] += x1.size
            g["cells_changed"] += fdiff(x1, x2)
        g["cut_sessions"].append(s)
        del W, u2
    g["pass"] = g["cells_changed"] == 0 and g["rows_lost_or_added"] == 0
    g["note"] = ("hs_x_bp / adv_t (half-spread table cell) use block-wide dollar-volume thirds, as in KH-05: a cost "
                 "input, not compared here")
    R["E_later_sessions_removed"] = g
    R["pass"] = bool(all(v["pass"] for v in R.values() if isinstance(v, dict)))
    save("plan", R)
    log("check plan: " + json.dumps({k: (v["pass"] if isinstance(v, dict) else v) for k, v in R.items()}))


def check_files(out: str, save) -> None:
    rng = np.random.default_rng(16)
    st = pd.read_csv(os.path.join(out, "plan", "sessions.csv"))
    part = {s: B.part_of(s) for s in st.session[st.good]}
    cls = B4.load_classes().set_index("symbol").kind
    R = {"files": {}}
    bad = 0
    nonstock = set(cls.index[cls != "STOCK"])
    for blk, sub, want in (("dev", "", "devscore"), ("holdout", "locked", "holdout")):
        rd = lambda stem, **kw: pd.read_parquet(os.path.join(out, sub, f"{stem}_{blk}.parquet"), **kw)  # noqa: E731
        sh, un, cm, dc = rd("shocks15"), rd("units15"), rd("ctrlmin15"), rd("daycat15")
        po = rd("pool15", columns=["session", "t", "symbol", "group", "pool_ok", "pool_ok_strict", "has_sigma", "bin",
                                   "m0", "y", "n_ranked", "n_y1", "grp_shock30"] + S.PR16)
        r = {}
        for name, df in (("shocks15", sh), ("units15", un), ("pool15", po), ("ctrlmin15", cm), ("daycat15", dc)):
            ps = set(df.session.map(part))
            r[f"{name}_parts"] = sorted(ps)
            r[f"{name}_max_session"] = df.session.max()
            bad += int(ps != {want}) + int(df.session.max() > "2026-12-23") + int(df.session.min() < "2025-03-01")
        r["shock_minute_range"] = [int(sh.t.min()), int(sh.t.max())]
        gaps = sh.sort_values(["session", "fund", "t"]).groupby(["session", "fund"]).t.diff().dropna()
        r["min_gap_between_shocks_of_a_fund"] = int(gaps.min())
        with np.errstate(invalid="ignore"):
            jt = (np.fmax(sh.spy_z_t.abs().fillna(0), sh.spy_z_tm1.abs().fillna(0)) >= 2.0)
        r["joint_flag_mismatch"] = int((jt != sh.joint).sum())
        r["abs_z_min"] = float(sh.z.abs().min())
        r["stale_guard_violations"] = int(((sh.vol_t <= 0) | (sh.vol_tm1 <= 0) | (sh.vol_tm2 <= 0)).sum())
        k = ["session", "t", "symbol"]
        r["unit_rows_not_in_pool"] = int(len(un) - len(un.merge(po[k], on=k, how="inner")))
        r["unit_or_pool_symbols_not_STOCK"] = int(un.symbol.isin(nonstock).sum() + po.symbol.isin(nonstock).sum()
                                                  + (~un.symbol.isin(cls.index)).sum() + (~po.symbol.isin(cls.index)).sum())
        r["units_without_sigma"] = int((~un.has_sigma).sum())
        nt = un.groupby(["event_id", "tag_kind"]).size()
        r["n_tagged_mismatch"] = int((un.groupby(["event_id", "tag_kind"]).n_tagged.first() != nt).sum())
        pm = po.groupby(["session", "t"]).agg(n_y1=("n_y1", "first"), n=("n_ranked", "first"))
        r["label_positives_per_minute_min_max"] = [int(pm.n_y1.min()), int(pm.n_y1.max())]
        r["minutes_with_positives_outside_25_50"] = int(((pm.n_y1 < 25) | (pm.n_y1 > 50)).sum())
        # tagged group members must never be in their own event's control pool
        x = un[un.tag_kind != "rot"].merge(po[k + ["pool_ok", "group"]], on=k, how="left", suffixes=("", "_pool"))
        r["tagged_members_flagged_pool_ok"] = int(x.pool_ok.sum())
        r["tagged_group_differs_from_pool_group"] = int((x.group != x.group_pool).sum())
        r["m0_missing_rows"] = int(po.m0.isna().sum())
        bad += int(r["shock_minute_range"][0] < 20 or r["shock_minute_range"][1] > 294)
        bad += int(r["min_gap_between_shocks_of_a_fund"] < 31) + r["joint_flag_mismatch"] + int(r["abs_z_min"] < 3.0)
        bad += r["stale_guard_violations"] + r["unit_rows_not_in_pool"] + r["unit_or_pool_symbols_not_STOCK"]
        bad += r["units_without_sigma"] + r["n_tagged_mismatch"] + r["minutes_with_positives_outside_25_50"]
        bad += r["tagged_members_flagged_pool_ok"] + r["tagged_group_differs_from_pool_group"]
        if blk == "dev":
            m0 = json.load(open(os.path.join(B.RUN, "frozen", "m0_devfit.json")))
            sc = S.m0_score(po[S.PR16].to_numpy(float), m0["coef"], m0["intercept"])
            r["m0_score_off"] = int((np.abs(sc - po.m0.to_numpy(float)) > 1e-12).sum())
            # matched controls by brute force for 400 sampled units
            pairs = pd.read_parquet(os.path.join(out, "ctrl15_dev.parquet"))
            pidx = pairs.groupby(["event_id", "tag_kind", "symbol"]).ctl_symbol.apply(list)
            sm = un.sample(400, random_state=16)
            off = 0
            pk = po[po.pool_ok].set_index(["session", "t"]).sort_index()
            for u in sm.itertuples():
                c = pk.loc[[(u.session, u.t)]] if (u.session, u.t) in pk.index else po.iloc[:0]
                c = c[(c.bin == u.bin) & (c.group != u.group) & (c.symbol != u.symbol)]
                c = c.assign(d=(c.m0 - u.m0).abs()).sort_values(["d", "symbol"]).head(5)
                got = pidx.get((u.event_id, u.tag_kind, u.symbol), [])
                off += int(list(c.symbol) != list(got)) + int(min(len(c), 5) != min(u.n_cand, 5))
            r["matched_controls_recomputed_units"] = 400
            r["matched_controls_off"] = off
            bad += r["m0_score_off"] + off
        else:
            r["m0_all_empty_before_the_freeze"] = bool(po.m0.isna().all() and un.m0.isna().all())
            bad += int(not r["m0_all_empty_before_the_freeze"])
        R["files"][blk] = r
    for f, want in (("m0fit_devfit.parquet", {"devfit"}), (os.path.join("locked", "m0fit_devscore.parquet"),
                                                          {"inner_purge", "devscore"})):
        x = pd.read_parquet(os.path.join(out, f), columns=["session", "t", "y"])
        ps = set(x.session.map(part))
        R["files"][f] = {"parts": sorted(ps), "sessions": int(x.session.nunique()),
                         "grid_minutes": sorted(int(v) for v in x.t.unique())}
        bad += int(ps != want)
    # ---- window assertions on everything read ----
    metas = [json.load(open(p)) for p in glob.glob(os.path.join(out, "meta", "20*.json"))]
    fmin = min(pd.Timestamp(m["footer_min_utc"]) for m in metas)
    R["window"] = {"packs_reduced": len(metas), "earliest_footer_min_utc": str(fmin),
                   "latest_session": max(m["session"] for m in metas),
                   "release_tags": sorted({m["release_tag"] for m in metas}),
                   "raw_packs_left_on_disk": len(glob.glob(os.path.join(out, "**", "1min-*.parquet"), recursive=True))}
    bad += int(fmin < pd.Timestamp("2025-03-01", tz="UTC")) + int(R["window"]["latest_session"] > "2026-12-23")
    bad += int(any(t.startswith("bars2y-2024") for t in R["window"]["release_tags"]))
    bad += R["window"]["raw_packs_left_on_disk"]
    # ---- day list against the stored catalogue: names and sides only, rows after 2026-12-23 skipped unread ----
    rows = []
    with open(os.path.join(B.ROOT, "research", "bdi", "moves", "moves.csv"), newline="") as f:
        rd_ = csv.reader(f)
        hd = next(rd_)
        ix = {k: hd.index(k) for k in ("date", "side", "symbol", "set")}
        for ln in rd_:
            if ln[ix["date"]] > "2026-12-23":
                continue
            rows.append({k: ln[i] for k, i in ix.items()})
    mv = pd.DataFrame(rows)
    dc = pd.concat([pd.read_parquet(os.path.join(out, "daycat15_dev.parquet"), columns=["session", "symbol", "side"]),
                    pd.read_parquet(os.path.join(out, "locked", "daycat15_holdout.parquet"),
                                    columns=["session", "symbol", "side"])])
    have = set(zip(dc.session, dc.symbol, dc.side))
    ses = set(dc.session)
    ov = {}
    for name, gmv in mv.groupby("set"):
        gmv = gmv[gmv.date.isin(ses)]
        hit = sum((d_, s_, "up" if sd == "long" else "down") in have for d_, s_, sd in zip(gmv.date, gmv.symbol, gmv.side))
        ov[name] = {"common_sessions": int(gmv.date.nunique()), "stored_rows": int(len(gmv)), "on_the_rebuilt_day_list": hit,
                    "share": round(hit / len(gmv), 4) if len(gmv) else None}
    ov["bar_55pct_on_set_all"] = bool((ov.get("all", {}).get("share") or 0) >= 0.55)
    R["day_list_vs_stored_catalogue"] = ov
    # ---- secrets scan: no credential value in any repo file of this run or in the scratch logs ----
    vals = [v for k, v in os.environ.items() if len(v) >= 12 and any(x in k.upper() for x in ("KEY", "SECRET", "TOKEN", "PASSWORD"))]
    hits = 0
    scan = glob.glob(os.path.join(B.RUN, "**", "*"), recursive=True) + glob.glob(os.path.join(out, "logs", "*"))
    for p in scan:
        if os.path.isfile(p) and os.path.getsize(p) < 5e6:
            txt = open(p, "rb").read()
            hits += sum(v.encode() in txt for v in vals)
    R["secrets_scan"] = {"credential_values_checked": len(vals), "files_scanned": len(scan), "hits": hits}
    bad += hits
    R["violations"] = int(bad)
    R["pass"] = bool(bad == 0)
    save("files", R)
    log("check files: " + json.dumps({"pass": R["pass"], "violations": bad, "overlap_all": ov.get("all")}))
