# Educational only — not financial advice
"""KH-06 analyst C — lane C (CAPTURE): trade forms C1-C4 and capture rows K1-K4, plus an own rebuild of A1.

Split is an argument:
  dev      reads ONLY universe06_dev.parquet; rankers fitted on DEV-fit (100 sessions), scored on DEV-score (175).
           Also refits the four rankers on all 280 DEV sessions and writes them as the frozen artefact
           (<out>/frozen_c.json) that the holdout pass uses. No holdout file is opened.
  holdout  reads universe06_holdout.parquet + build/daytype_holdout.csv; applies the FROZEN coefficients
           (--coefs, default <frozen-dir>/frozen_c.json). Needs --confirm-holdout. To be run ONCE, after the freeze.
  --selftest (with split dev): runs the holdout code path (frozen 280-session coefficients) on DEV-score rows to
           prove the path executes. In-sample, never a result; write it outside the run folder.

Engine label of every R: "KH-04 bar-return event study with costs" (builder columns ts_* / tl_*; no simulator
here). Bar study on 2-year history bars (DEV; first 88 HOLDOUT sessions) and Live session bars (last 53 HOLDOUT
sessions). Not Live trades, not the MCF backtest engine. Costs: LR8 (mcf.costs), LR8-strict, at the quote
(LR8 + 2 x the 11:21 half-spread table: understates 09:51 / 10:31), shadow fills B (quote + max($0.02, 7.2 bp)
at the entry + 3 bp of the fill more on a stop: KH-05 costs skeptic's formula).

Usage: python analyst_c_trade_capture.py dev --data /home/user/kh06-scratch --run <run folder> --out <run>/analyst_c
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

HEAD = "Educational only — not financial advice"
LOCK_LO, LOCK_HI = "2024-11-01", "2025-02-28"
DEV_BAR = math.sqrt(2 * math.log(139))         # 3.14
HO_BAR = 2.54
K_LIST, K_TOP, N_CTRL = 50, 10, 5
CONFIGS: list[dict] = []


def count(cell: str, kind: str, note: str = "") -> None:
    CONFIGS.append({"n": len(CONFIGS) + 1, "cell": cell, "kind": kind, "note": note})


def day_t(x) -> float:                          # same formula as mcf/analytics/robust.py day_t
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, L: int = 5) -> float:               # carry t: Newey-West, 5 session lags
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n <= L + 2:
        return 0.0
    e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def stats(df: pd.DataFrame, col: str, label: str, **extra) -> dict:
    """One value per trade. avg = per trade; day_mean = mean of per-session means (PREREG's statistic)."""
    d = df[["session", col]].dropna()
    if not len(d):
        return {"row": label, **extra, "n": 0}
    g = d.groupby("session")[col].agg(["sum", "count", "mean"]).sort_index()
    n, tot = int(g["count"].sum()), float(g["sum"].sum())
    o = g.sort_values("sum", ascending=False)
    wo1 = (tot - o["sum"].iloc[0]) / (n - o["count"].iloc[0]) if len(o) > 1 else np.nan
    wo2 = (tot - o["sum"].iloc[:2].sum()) / (n - o["count"].iloc[:2].sum()) if len(o) > 2 else np.nan
    m = np.sort(g["mean"].values)[::-1]
    return {"row": label, **extra, "n": n, "sessions": len(g), "avg": tot / n, "day_mean": float(m.mean()),
            "avg_wo_best": wo1, "avg_wo_top2": wo2,
            "dm_wo_best": float(m[1:].mean()) if len(m) > 1 else np.nan,
            "dm_wo_top2": float(m[2:].mean()) if len(m) > 2 else np.nan,
            "best_day_share": float(o["sum"].iloc[0] / tot) if tot > 0 else np.nan,
            "day_t": day_t(g["mean"].values), "carry_t": nw_t(g["mean"].values),
            "sum_per_session": tot / len(g)}


def sess_stats(s: pd.Series, label: str, **extra) -> dict:
    """One value per session, in date order for the carry t."""
    s = s.dropna().sort_index()
    if not len(s):
        return {"row": label, **extra, "n": 0}
    m = np.sort(s.values)[::-1]
    tot = float(s.sum())
    n_items = extra.pop("n_items", len(s))
    return {"row": label, **extra, "n": n_items, "sessions": len(s), "avg": float(s.mean()),
            "day_mean": float(s.mean()),
            "avg_wo_best": float(m[1:].mean()) if len(m) > 1 else np.nan,
            "avg_wo_top2": float(m[2:].mean()) if len(m) > 2 else np.nan,
            "dm_wo_best": float(m[1:].mean()) if len(m) > 1 else np.nan,
            "dm_wo_top2": float(m[2:].mean()) if len(m) > 2 else np.nan,
            "best_day_share": float(m[0] / tot) if tot > 0 else np.nan, "day_t": day_t(s.values),
            "carry_t": nw_t(s.values)}


def save(rows: list[dict], path: str) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    with open(path, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.5f")
    return t


def fit_lr(X, y):                               # KH-04's fit_lr: plain L2, C = 1.0, no re-weighting, no search
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)
    m.fit(X, y)
    return m


def add_rank(df: pd.DataFrame, score, name: str) -> None:
    """0-based rank within the session, highest score first, ties A-Z."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)},
                     index=df.index)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True], kind="mergesort")
    df[name] = t.groupby("session").cumcount().reindex(df.index)


def view(u: pd.DataFrame, anchor: str) -> pd.DataFrame:
    """One frame per anchor with the same column names (09:50 leg: all E950 rows; 10:30 leg: in_e1030 rows)."""
    sfx = "" if anchor == "950" else "_1030"
    d = u if anchor == "950" else u[u.in_e1030.fillna(False).astype(bool)]
    v = pd.DataFrame({"session": d.session.values, "symbol": d.symbol.values.astype(str), "gidx": d.gidx.values,
                      "tier": d.tier.values}, index=d.index)
    for c in ("common", "etb", "lev_inv", "class_known", "hist_gap"):
        v[c] = d[c].fillna(False).astype(bool).values
    v["y"] = d["y_dn" + anchor].fillna(False).astype(bool).values
    v["yup"] = d["y_up" + anchor].fillna(False).astype(bool).values
    v["ssr"] = d["ssr" + anchor].fillna(False).astype(bool).values
    v["shortable"] = d["shortable" + anchor].fillna(False).astype(bool).values
    assert (v.shortable == (v.common & v.etb & ~v.ssr)).all()
    v["p_e"] = d["p_e" + sfx].astype(float).values
    v["has_entry"] = (v.p_e > 0).values
    v["valid90"] = d["valid90" + sfx].fillna(False).astype(bool).values
    v["tsv"] = d["ts_valid" + sfx].fillna(False).astype(bool).values
    v["tlv"] = d["tl_valid" + sfx].fillna(False).astype(bool).values
    v["one_r"] = d.one_r.astype(float).values
    v["atr14"] = d.atr14.astype(float).values
    v["adv20"] = d.adv20.astype(float).values
    v["atr_pct"] = d.atr_pct.astype(float).values
    v["hs_x_bp"] = d.hs_x_bp.astype(float).values
    for k in ("lr8", "strict", "quote"):
        v[f"cost_{k}_bp"] = d[f"cost_{k}_bp{sfx}"].astype(float).values
        v[f"cost_{k}_R"] = d[f"cost_{k}_R{sfx}"].astype(float).values
    for side in ("ts", "tl"):
        for k in ("gross_R", "R_lr8", "R_strict", "R_quote"):
            v[f"{side}_{k}"] = d[f"{side}_{k}{sfx}"].astype(float).values
        v[f"{side}_stopped"] = d[f"{side}_stopped{sfx}"].fillna(False).astype(bool).values
        fill = np.nan_to_num(d[f"{side}_fill{sfx}"].astype(float).values)
        # shadow fills B (KH-05 costs skeptic): quote + max($0.02, 2.0 x 3.6 bp) at the entry + 3 bp of the fill on a stop
        extra = (np.maximum(0.02, 7.2e-4 * v.p_e.values) + np.where(v[f"{side}_stopped"].values, 3e-4 * fill, 0.0)) / v.one_r.values
        v[f"{side}_R_shB"] = v[f"{side}_R_quote"].values - extra
    v["q5"] = d["or20_q5" + sfx].astype(int).values
    v["t3"] = d["atr_t3" + sfx].astype(int).values
    v["mo"] = d["mo_s" + sfx].astype(float).values
    v["left_R"] = 4.0 * d[f"dn{anchor}_left_atr"].astype(float).values
    v["nE"] = d["n_E" + anchor].astype(float).values
    v["mv_d_atr"] = d[f"a{anchor}_mv_d_atr"].astype(float).values
    return v


def match_random_short(v: pd.DataFrame, ev_mask: np.ndarray, top_mask: np.ndarray) -> pd.DataFrame:
    """PREREG lane C matched random short: same session, shortable names with a valid trade OUTSIDE the list's top 50,
    same or20 quintile and atr_pct tercile; the 5 nearest by |mo_s difference| (ties A-Z); fewer than 5 -> all;
    none -> no control. Returns pairs (i = event position, j = control position, ctrl_rank)."""
    n = len(v)
    pool_ok = v.shortable.to_numpy() & v.tsv.to_numpy() & ~top_mask
    mo = v.mo.to_numpy(float)
    sym = v.symbol.to_numpy().astype(str)
    cell = v.gidx.to_numpy().astype(np.int64) * 100 + v.q5.to_numpy() * 10 + v.t3.to_numpy()
    rows = []
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[ev_mask[ix]]
        pool = ix[pool_ok[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]
        D = np.abs(mo[ev][:, None] - mo[pool][None, :])
        order = np.argsort(D, axis=1, kind="stable")[:, :N_CTRL]
        a, b = np.nonzero(np.isfinite(np.take_along_axis(D, order, axis=1)))
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pool[order[a, b]]}))
    if not rows:
        return pd.DataFrame({"i": [], "ctrl_rank": [], "j": []}, dtype=int)
    return pd.concat(rows, ignore_index=True)


COSTS = (("gross_R", "before costs"), ("R_lr8", "LR8"), ("R_strict", "LR8-strict"), ("R_quote", "at the quote (11:21 table)"),
         ("R_shB", "shadow fills B"))


def trade_form(v: pd.DataFrame, cell: str, rk: str, sess: pd.DataFrame, state_col: str, bar: float,
               top_n_shortable: int | None = None) -> tuple[list[dict], dict, pd.DataFrame, dict]:
    """v is positionally indexed (reset_index). Returns rows, counts, per-session frame, MDE dict."""
    top = (v[rk] < K_LIST).to_numpy()
    ev_ok = top & v.shortable.to_numpy() & v.tsv.to_numpy()
    if top_n_shortable:                                       # C4: the N highest-scored shortable events
        cand = v[v.shortable & v.tsv].sort_values(["session", rk])
        keep = cand.groupby("session").head(top_n_shortable).index
        ev_ok = np.zeros(len(v), bool)
        ev_ok[keep] = True
    tp = v[top]
    cnt = {"cell": cell, "sessions": int(v.session.nunique()), "top_rows": int(top.sum()),
           "top_no_entry": int((~tp.has_entry).sum()), "top_no_exit": int((tp.has_entry & ~tp.valid90).sum()),
           "top_common": int(tp.common.sum()), "top_etb": int(tp.etb.sum()), "top_ssr": int(tp.ssr.sum()),
           "top_lev_inv": int(tp.lev_inv.sum()), "top_class_unknown": int((~tp.class_known).sum()),
           "top_shortable": int(tp.shortable.sum()), "events": int(ev_ok.sum())}
    cnt["top_dropped_share"] = (cnt["top_no_entry"] + cnt["top_no_exit"]) / max(1, cnt["top_rows"])
    pairs = match_random_short(v, ev_ok, top)
    has = np.zeros(len(v), bool)
    has[pairs.i.unique()] = True
    cnt["events_no_control"] = int((ev_ok & ~has).sum())
    cnt["no_control_share"] = cnt["events_no_control"] / max(1, cnt["events"])
    cnt["ctrl_per_event"] = float(len(pairs) / max(1, has.sum()))
    cnt["sessions_with_events"] = int(v.session[ev_ok].nunique())
    cnt["events_per_session_min"] = int(v[ev_ok].groupby("session").size().reindex(v.session.unique()).fillna(0).min())
    pairs["session"] = v.session.to_numpy()[pairs.i.to_numpy()]
    for k, _ in COSTS:
        pairs["c_" + k] = v["ts_" + k].to_numpy(float)[pairs.j.to_numpy()]
    pairs["c_stopped"] = v.ts_stopped.to_numpy(float)[pairs.j.to_numpy()]
    cm = pairs.groupby("i")[[c for c in pairs.columns if c.startswith("c_")]].mean()

    # MDE (control against control) — computed and printed before any event mean
    first = pairs[pairs.ctrl_rank == 1].set_index("i")["c_R_strict"]
    rest = pairs[pairs.ctrl_rank > 1].groupby("i")["c_R_strict"].mean()
    dd = (first - rest).dropna()
    pm = dd.groupby(v.session.to_numpy()[dd.index.to_numpy()]).mean()
    st = sess.reindex(pm.index)[state_col]
    T, Tup = len(pm), int((st == "up").sum())
    sd, sdu = float(pm.std(ddof=1)), float(pm[st == "up"].std(ddof=1)) if Tup > 2 else np.nan
    mde = {"cell": cell, "sessions": T, "placebo_sd_day_mean_R": sd, "MDE_R_all": 2.49 * sd / math.sqrt(T),
           "placebo_mean_R": float(pm.mean()), "placebo_day_t": day_t(pm.values),
           "up_state_sessions": Tup, "placebo_sd_up_state": sdu,
           "MDE_R_up_state": 2.49 * sdu / math.sqrt(Tup) if Tup > 2 else np.nan}
    print(f"[{cell}] INFRA counts: {cnt}")
    print(f"[{cell}] MDE (before any event mean): {mde}")

    ev = v[ev_ok].copy()
    ev = ev.join(cm.add_prefix("ctl_"))
    for k, _ in COSTS:
        ev["x_" + k] = ev["ts_" + k] - ev["ctl_c_" + k]
    ev["state"] = sess.reindex(ev.session.values)[state_col].values
    ev["expost"] = sess.reindex(ev.session.values)["expost_type"].values
    rows = []

    def block(d: pd.DataFrame, tag: str, costs=COSTS, excess=True) -> None:
        for k, cl in costs:
            r = stats(d, "ts_" + k, f"{cell} short{tag}", cost=cl)
            if r["n"]:
                r["stop_rate"] = float(d.ts_stopped.mean())
                r["win_share"] = float((d["ts_" + k] > 0).mean())
                r["mean_cost_R"] = float((d.ts_gross_R - d["ts_" + k]).mean())
                r["meets_bar"] = bool(r["day_mean"] > 0 and r["day_t"] >= bar and r["carry_t"] >= bar)
            rows.append(r)
        if excess:
            for k, cl in (("gross_R", "before costs"), ("R_strict", "LR8-strict"), ("R_quote", "at the quote (11:21 table)")):
                dx = d[d["x_" + k].notna()]
                r = stats(dx, "x_" + k, f"{cell} EXCESS over matched random short{tag}", cost=cl)
                if r["n"]:
                    r["meets_bar"] = bool(r["day_mean"] > 0 and r["day_t"] >= bar and r["carry_t"] >= bar)
                rows.append(r)
                if k == "R_strict":
                    r2 = stats(dx, "ctl_c_" + k, f"{cell} matched random short (controls' own R){tag}", cost=cl)
                    if r2["n"]:
                        r2["stop_rate"] = float(dx.ctl_c_stopped.mean())
                    rows.append(r2)

    block(ev, "")
    slim = (("R_strict", "LR8-strict"), ("R_quote", "at the quote (11:21 table)"))
    for s in ("up", "flat", "down"):
        d = ev[ev.state == s]
        if len(d):
            block(d, f" | decision-time state {state_col} = {s}", costs=slim)
    for s in ("up", "flat", "down"):
        d = ev[ev.expost == s]
        if len(d):
            block(d, f" | EX-POST {s} day (description only, known at 16:00)", costs=slim)
    if ev.tier.nunique() > 1:
        for s, nm in (("2y", "2-year history bars"), ("live", "Live session bars")):
            block(ev[ev.tier == s], f" | tier {nm}", costs=slim)
    # shown beside, never traded: the list's names that are not shortable events
    if not top_n_shortable:
        ns = v[top & v.tsv.to_numpy() & ~v.shortable.to_numpy()].copy()
        for k, cl in slim:
            r = stats(ns, "ts_" + k, f"{cell} BESIDE (not traded): top-50 names that are NOT shortable", cost=cl)
            if r["n"]:
                r["stop_rate"] = float(ns.ts_stopped.mean())
            rows.append(r)
    per = pd.DataFrame({f"{cell}_events": ev.groupby("session").size(),
                        f"{cell}_R_strict": ev.groupby("session").ts_R_strict.mean(),
                        f"{cell}_R_quote": ev.groupby("session").ts_R_quote.mean(),
                        f"{cell}_x_strict": ev[ev.x_R_strict.notna()].groupby("session").x_R_strict.mean()})
    return rows, cnt, per, {"mde": mde, "ev": ev}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("split", choices=("dev", "holdout"))
    ap.add_argument("--data", default="/home/user/kh06-scratch")
    ap.add_argument("--run", required=True, help="run folder (build/sessions.csv, build/build_counts.json)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--coefs", default=None, help="frozen coefficients (holdout / selftest); default <run>/analyst_c/frozen_c.json")
    ap.add_argument("--confirm-holdout", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    pd.set_option("display.width", 280, "display.max_columns", 40, "display.float_format", "{:.4f}".format,
                  "display.max_colwidth", 90)
    FC = json.load(open(os.path.join(a.run, "build", "build_counts.json")))["feature_cols"]
    RANKERS = {"RDN950": ("950", FC["RDN950"]), "RSF950": ("950", FC["RSF950"]),
               "RDN1030": ("1030", FC["RDN1030"]), "RSF1030": ("1030", FC["RSF1030"])}
    assert len(FC["RDN950"]) == 21 and len(FC["RSF950"]) == 9 and len(FC["RDN1030"]) == 26 and len(FC["RSF1030"]) == 12
    need_feat = sorted({c for _, cols in RANKERS.values() for c in cols})
    base_cols = ["session", "symbol", "gidx", "split", "dev_part", "tier", "common", "etb", "lev_inv", "class_known",
                 "hist_gap", "in_e1030", "one_r", "atr14", "adv20", "atr_pct", "hs_x_bp", "or20_q5", "atr_t3",
                 "or20_q5_1030", "atr_t3_1030", "mo_s", "mo_s_1030", "n_E950", "n_E1030", "y_dn950", "y_up950",
                 "y_dn1030", "y_up1030", "ssr950", "ssr1030", "shortable950", "shortable1030", "p_e", "p_e_1030",
                 "valid90", "valid90_1030", "dn950_left_atr", "dn1030_left_atr", "a950_mv_d_atr", "a1030_mv_d_atr"]
    for sfx in ("", "_1030"):
        base_cols += [f"cost_{k}_{x}{sfx}" for k in ("lr8", "strict", "quote") for x in ("bp", "R")]
        base_cols += [f"{s}_{k}{sfx}" for s in ("ts", "tl") for k in ("valid", "stopped", "gross_R", "R_lr8", "R_strict", "R_quote", "fill")]
    cols = sorted(set(base_cols + need_feat))

    sess = pd.read_csv(os.path.join(a.run, "build", "sessions.csv")).set_index("session")
    if a.split == "dev":
        u = pd.read_parquet(os.path.join(a.data, "universe06_dev.parquet"), columns=cols)   # the DEV copy only
        assert u.session.max() <= "2026-05-21" and u.session.min() >= "2025-04-07" and (u.split == "dev").all()
    else:
        assert a.confirm_holdout and not a.selftest, "the holdout is scored ONCE, after the freeze: pass --confirm-holdout"
        u = pd.read_parquet(os.path.join(a.data, "universe06_holdout.parquet"), columns=cols)
        assert u.session.min() >= "2026-06-01" and u.session.max() <= "2026-12-23" and (u.split == "holdout").all()
        dt = pd.read_csv(os.path.join(a.run, "build", "daytype_holdout.csv")).set_index("session")
        sess.loc[dt.index, "expost_type"] = dt.expost_type
    assert not ((u.session >= LOCK_LO) & (u.session <= LOCK_HI)).any() and u.session.min() >= "2025-03-01"   # locked block
    for c in need_feat:
        u[c] = u[c].astype(float)

    frozen_mode = a.split == "holdout" or a.selftest
    coef_path = a.coefs or os.path.join(a.run, "analyst_c", "frozen_c.json")
    if a.split == "dev":
        fit = u[u.dev_part == "fit"]
        sc = u[u.dev_part == "score"].copy()
        assert fit.session.nunique() == 100 and sc.session.nunique() == 175
        assert fit.session.max() < "2025-09-02" and sc.session.min() >= "2025-09-09"
    else:
        sc = u.copy()
        assert sc.session.nunique() == 141
    bar = HO_BAR if a.split == "holdout" else DEV_BAR
    label = {"dev": "DEV-score (2-year history bars)", "holdout": "HOLDOUT (2-year history bars + Live session bars)"}[a.split]
    print(HEAD)
    print(f"split = {a.split}{' SELFTEST (in-sample, not a result)' if a.selftest else ''}; rows scored {len(sc)}; "
          f"sessions {sc.session.nunique()}; source: {label}; t bar {bar:.2f}")

    # ------------------------------------------------------------------ rankers
    def fit_all(frame: pd.DataFrame) -> dict:
        out = {}
        for name, (anchor, fc) in RANKERS.items():
            d = frame if anchor == "950" else frame[frame.in_e1030.fillna(False).astype(bool)]
            m = fit_lr(d[fc].to_numpy(float), d["y_dn" + anchor].fillna(False).to_numpy(int))
            out[name] = {"anchor": anchor, "target": "y_dn" + anchor, "features": fc, "intercept": float(m.intercept_[0]),
                         "coef": [float(x) for x in m.coef_[0]], "fit_rows": int(len(d)), "fit_sessions": int(d.session.nunique())}
        return out

    if a.split == "dev" and not a.selftest:
        coefs = fit_all(fit)
        json.dump({"note": HEAD + ". Analyst C's own fit on DEV-fit (100 sessions); scores DEV-score.", **coefs},
                  open(os.path.join(a.out, "ranker_coefs_devfit.json"), "w"), indent=1)
        fz = {"note": HEAD + ". FROZEN for the holdout pass: analyst C's rankers refitted on all 280 DEV sessions "
                             "(logistic, L2, C = 1.0, no search). No holdout row was read to produce this file.",
              "constants": {"K_LIST": K_LIST, "K_TOP_C4": K_TOP, "N_CTRL": N_CTRL, "one_R": "0.25 x atr14",
                            "exit": "90 minutes", "match": "session x or20 quintile x atr_pct tercile, 5 nearest by mo_s, pool = shortable names with a valid trade outside the list's top 50",
                            "shadow_fills_B": "R_quote - (max($0.02, 7.2e-4 x entry) + 3e-4 x fill if stopped) / one_r",
                            "holdout_bar": HO_BAR, "dev_bar": DEV_BAR},
              "rankers": fit_all(u)}
        fz["sha256_rankers"] = hashlib.sha256(json.dumps(fz["rankers"], sort_keys=True).encode()).hexdigest()
        json.dump(fz, open(os.path.join(a.out, "frozen_c.json"), "w"), indent=1)
        print("frozen_c.json written; sha256 of rankers:", fz["sha256_rankers"])
    if frozen_mode:
        fz = json.load(open(coef_path))
        assert hashlib.sha256(json.dumps(fz["rankers"], sort_keys=True).encode()).hexdigest() == fz["sha256_rankers"]
        coefs = fz["rankers"]
        for name, (anchor, fc) in RANKERS.items():
            assert coefs[name]["features"] == fc

    V = {}
    for anchor in ("950", "1030"):
        v = view(sc, anchor)
        d = sc.loc[v.index]
        for name, (an, fc) in RANKERS.items():
            if an != anchor:
                continue
            s = d[fc].to_numpy(float) @ np.asarray(coefs[name]["coef"]) + coefs[name]["intercept"]
            add_rank(v, s, "rk_" + name)
        V[anchor] = v.reset_index(drop=True)
    all_sessions = sorted(sc.session.unique())
    for v in V.values():
        assert (v.groupby("session").y.sum() == 25).all() and v.session.nunique() == len(all_sessions)

    # ------------------------------------------------------------------ trade forms C1-C4 (counts + MDE first)
    forms = (("C1", "950", "rk_RDN950", "S950", None, "P0-TRADE: shortable events in the top 50 of RDN950, 09:51 open"),
             ("C2", "1030", "rk_RDN1030", "S1030", None, "the same at 10:31 with RDN1030"),
             ("C3", "950", "rk_RSF950", "S950", None, "side-free list: top 50 of RSF950, 09:51"),
             ("C4", "950", "rk_RDN950", "S950", K_TOP, "the 10 highest-scored shortable events of RDN950, 09:51"))
    rows, cnts, mdes, pers, EV = [], [], [], [], {}
    for cell, anchor, rk, stc, topn, note in forms:
        r, c, p, x = trade_form(V[anchor], cell, rk, sess, stc, bar, topn)
        rows += r; cnts.append(c); mdes.append(x["mde"]); pers.append(p); EV[cell] = x["ev"]
        count(cell, "registered", note)
    c1 = cnts[0]
    floor = 2000 if a.split == "dev" else 1500
    infra = {"C1_events": c1["events"], "floor": floor, "events_ok": bool(c1["events"] >= floor),
             "top50_dropped_share": c1["top_dropped_share"], "dropped_ok": bool(c1["top_dropped_share"] <= 0.10),
             "no_control_share": c1["no_control_share"], "control_ok": bool(c1["no_control_share"] <= 0.20)}
    infra["INFRA"] = not (infra["events_ok"] and infra["dropped_ok"] and infra["control_ok"])
    print("LANE C INFRA:", infra)
    json.dump({"note": HEAD, "split": a.split, "source": label, "infra": infra, "counts": cnts, "mde": mdes},
              open(os.path.join(a.out, f"mde_and_counts_{a.split}.json"), "w"), indent=1)
    TF = save(rows, os.path.join(a.out, f"C1_C4_trade_forms_{a.split}.csv"))
    show = ["row", "cost", "n", "sessions", "avg", "day_mean", "avg_wo_best", "avg_wo_top2", "dm_wo_best", "dm_wo_top2",
            "best_day_share", "day_t", "carry_t", "stop_rate", "win_share", "mean_cost_R"]
    print(TF[show].to_string())

    # drift check: the long side of C1's events (registered: printed once on DEV)
    ev1 = EV["C1"]
    lg = []
    if a.split == "dev":
        for k, cl in (("gross_R", "before costs"), ("R_strict", "LR8-strict")):
            r = stats(ev1[ev1.tlv], "tl_" + k, "C1 drift check: LONG side of the same events", cost=cl)
            r["stop_rate"] = float(ev1[ev1.tlv].tl_stopped.mean())
            lg.append(r)
        ev1["sum_ls"] = ev1.ts_gross_R + ev1.tl_gross_R
        lg.append(stats(ev1[ev1.tlv], "sum_ls", "C1 drift check: short + long gross R of the same event (stop drag)", cost="before costs"))
        LG = save(lg, os.path.join(a.out, f"C1_long_side_{a.split}.csv"))
        print(LG[[c for c in show if c in LG.columns]].to_string())

    # ------------------------------------------------------------------ own rebuild of A1 + K1 flagged in advance
    k1, rb = [], []
    REC = {}
    for anchor, names in (("950", ("RDN950", "RSF950")), ("1030", ("RDN1030", "RSF1030"))):
        v = V[anchor]
        g = v.groupby("session")
        nE = g.size()
        for K in (50, 100):
            rnd_hits = 25.0 * K / nE
            for nm in names:
                hits = v[v["rk_" + nm] < K].groupby("session").y.sum().reindex(nE.index).fillna(0).astype(float)
                REC[(nm, K)] = 4.0 * hits
                k1.append(sess_stats(hits, f"K1 D25_{anchor} names in the top {K} of {nm}, a session", K=K,
                                     recall_pct=float(4.0 * hits.mean()), random_hits=float(rnd_hits.mean()),
                                     lift_x=float(hits.mean() / rnd_hits.mean()), n_items=int(hits.sum())))
            k1.append(sess_stats(rnd_hits, f"K1 D25_{anchor} names in a random {K} (analytic 25 x K / names)", K=K,
                                 recall_pct=float(4.0 * rnd_hits.mean())))
            d = (REC[(names[0], K)] - REC[(names[1], K)]) / 4.0
            r = sess_stats(d, f"K1 {names[0]} − {names[1]}: extra D25_{anchor} names in the top {K}, a session", K=K)
            r["meets_bar"] = bool(r["avg"] > 0 and r["day_t"] >= bar and r["carry_t"] >= bar)
            k1.append(r)
    for cell, nm0, nm1, stc in (("A1", "RDN950", "RSF950", "S950"), ("A2", "RDN1030", "RSF1030", "S1030")):
        d = REC[(nm0, 50)] - REC[(nm1, 50)]
        r = sess_stats(d, f"{cell} own rebuild: recall@50 {nm0} − {nm1} (points)", level_side=float(REC[(nm0, 50)].mean()),
                       level_sidefree=float(REC[(nm1, 50)].mean()), floor="+2.0")
        r["meets_bar"] = bool(r["avg"] > 0 and r["day_t"] >= bar and r["carry_t"] >= bar)
        rb.append(r)
        if cell == "A1":
            st = sess.reindex(d.index)[stc]
            for s in ("up", "flat", "down"):
                rb.append(sess_stats(d[st == s], f"  A1 rebuild on decision-time state S950 = {s} (A3 is the up row)"))
    count("A1 / A2 own rebuild", "rebuild", "gated cells of lane A re-implemented; not new configurations")
    count("K1 flagged in advance", "registered", "top 50 / 100, RDN vs RSF vs random, both anchors")
    RB = save(rb, os.path.join(a.out, f"rebuild_A1_{a.split}.csv"))
    K1 = save(k1, os.path.join(a.out, f"K1_flagged_{a.split}.csv"))
    print(RB.to_string())
    print(K1.to_string())

    # ------------------------------------------------------------------ K2 flagged and tradable (funnel) / K3 precision
    k2, k3 = [], []
    for anchor, nm in (("950", "RDN950"), ("1030", "RDN1030")):
        v = V[anchor]
        idx = pd.Index(all_sessions)
        top = v["rk_" + nm] < K_LIST
        room = v.has_entry & (v.left_R >= 1.0)
        steps = (("all D25 names", v.y),
                 ("1 on the list (top 50)", v.y & top),
                 ("2 and a common stock", v.y & top & v.common),
                 ("3 and easy to borrow, not restricted at the entry", v.y & top & v.shortable),
                 ("4 and a valid trade (entry + 90-minute exit)", v.y & top & v.shortable & v.tsv),
                 ("5 and still >= 1R of fall after the entry open", v.y & top & v.shortable & v.tsv & room),
                 ("no list: D25 that is a common stock", v.y & v.common),
                 ("no list: D25 that is shortable", v.y & v.shortable),
                 ("no list: D25 shortable with >= 1R of fall left", v.y & v.shortable & room),
                 ("on the list, any class, >= 1R of fall left", v.y & top & room),
                 ("on the list but restricted at the entry (ssr)", v.y & top & v.ssr),
                 ("on the list, common, not easy to borrow", v.y & top & v.common & ~v.etb),
                 ("on the list, leveraged / inverse fund", v.y & top & v.lev_inv),
                 ("on the list, class unknown", v.y & top & ~v.class_known))
        for lab, m in steps:
            s = v[m].groupby("session").size().reindex(idx).fillna(0).astype(float)
            k2.append(sess_stats(s, f"K2 {anchor} {nm}: {lab}, names a session", n_items=int(s.sum()),
                                 share_of_25_pct=float(4.0 * s.mean())))
        fl = v[v.y & top & v.shortable & v.tsv]
        un = v[v.y & ~top & v.shortable & v.tsv]
        for lab, d in (("flagged shortable D25 names", fl), ("unflagged shortable D25 names", un)):
            if len(d):
                r = sess_stats(d.groupby("session").left_R.median(), f"K2 {anchor}: {lab}: entry open to the list move's low (per-session median, R; hindsight)",
                               n_items=len(d))
                r.update({"median_left_R": float(d.left_R.median()), "share_left_ge_1R": float((d.left_R >= 1).mean()),
                          "share_left_le_0": float((d.left_R <= 0).mean()), "median_list_move_ATR": float(d.mv_d_atr.median())})
                k2.append(r)
        # K3 precision
        g = v.groupby("session")
        base = 100.0 * 25.0 / g.size()
        hits = v[top].groupby("session").y.sum().reindex(idx).fillna(0)
        prec = 100.0 * hits / K_LIST
        k3.append(sess_stats(prec, f"K3 {anchor}: precision of the top 50 of {nm} (% in D25)", base_rate=float(base.mean()),
                             lift_x=float(prec.mean() / base.mean()), n_items=int(hits.sum())))
        e = v[top & v.shortable & v.tsv]
        pe = 100.0 * e.groupby("session").y.mean().reindex(idx)
        sb = v[v.shortable & v.tsv]
        bs = 100.0 * sb.groupby("session").y.mean().reindex(idx)
        k3.append(sess_stats(pe, f"K3 {anchor}: precision among the list's shortable events (% in D25)", base_rate=float(bs.mean()),
                             lift_x=float(pe.mean() / bs.mean()), n_items=int(e.y.sum()), note="base = D25 share of ALL shortable names with a valid trade"))
        k3.append(sess_stats(pe - bs, f"K3 {anchor}: shortable-event precision − shortable base rate (points)"))
        ns = v[top & ~v.shortable]
        pn = 100.0 * ns.groupby("session").y.mean().reindex(idx)
        k3.append(sess_stats(pn, f"K3 {anchor}: precision among the list's NOT shortable names (% in D25)", n_items=int(ns.y.sum())))
        pu = 100.0 * v[top].groupby("session").yup.sum().reindex(idx).fillna(0) / K_LIST
        k3.append(sess_stats(pu, f"K3 {anchor}: share of the top 50 on the UP list U25 (%), beside", n_items=int(v[top].yup.sum())))
        eu = 100.0 * e.groupby("session").yup.mean().reindex(idx)
        k3.append(sess_stats(eu, f"K3 {anchor}: share of the list's shortable events on the UP list U25 (%)", n_items=int(e.yup.sum())))
    count("K2 flagged and tradable", "registered", "funnel, both anchors")
    count("K3 precision", "registered", "top 50 and its shortable events vs base rate")
    K2 = save(k2, os.path.join(a.out, f"K2_funnel_{a.split}.csv"))
    K3 = save(k3, os.path.join(a.out, f"K3_precision_{a.split}.csv"))
    print(K2.to_string())
    print(K3.to_string())

    # ------------------------------------------------------------------ K4 tradability of the list vs all eligible names
    k4 = []
    for anchor, nm in (("950", "RDN950"), ("1030", "RDN1030")):
        v = V[anchor]
        vv = v[v.has_entry]
        top = vv["rk_" + nm] < K_LIST
        for col, lab, scale in (("cost_lr8_bp", "LR8 cost (bp, round trip)", 1), ("cost_strict_bp", "LR8-strict cost (bp)", 1),
                                ("cost_quote_bp", "at-the-quote cost (bp; 11:21 table)", 1), ("cost_lr8_R", "LR8 cost (R)", 1),
                                ("cost_strict_R", "LR8-strict cost (R)", 1), ("cost_quote_R", "at-the-quote cost (R)", 1),
                                ("hs_x_bp", "half-spread (bp; 11:21 table)", 1), ("ssr", "restricted at the entry (%)", 100),
                                ("etb", "easy to borrow (%)", 100), ("lev_inv", "leveraged / inverse fund (%)", 100),
                                ("common", "common stock (%)", 100), ("class_known", "class known (%)", 100),
                                ("shortable", "shortable = common + etb + not restricted (%)", 100),
                                ("hist_gap", "pack-gap history (%)", 100), ("p_e", "entry price ($)", 1),
                                ("adv20", "ADV20 ($M, minute-built)", 1e-6), ("atr_pct", "ATR14 / prior close (%)", 100)):
            x = vv[col].astype(float) * scale
            mt, ma = x[top].groupby(vv.session[top]).mean(), x.groupby(vv.session).mean()
            r = sess_stats(mt - ma, f"K4 {anchor} {lab}: top 50 of {nm} − all eligible (per-session means)")
            r.update({"top50_mean": float(x[top].mean()), "all_mean": float(x.mean()), "top50_median": float(x[top].median()),
                      "all_median": float(x.median())})
            k4.append(r)
    count("K4 tradability of the list", "registered", "top 50 vs all eligible, both anchors")
    K4 = save(k4, os.path.join(a.out, f"K4_tradability_{a.split}.csv"))
    print(K4[["row", "top50_mean", "all_mean", "top50_median", "all_median", "avg", "day_t"]].to_string())

    # ------------------------------------------------------------------ POST-HOC (labelled, counted, cannot be a finalist)
    ph = []
    for flag, lab in ((True, "events that DID make D25 (hindsight)"), (False, "events that did NOT make D25 (hindsight)")):
        d = ev1[ev1.y == flag]
        for k, cl in (("gross_R", "before costs"), ("R_strict", "LR8-strict")):
            r = stats(d, "ts_" + k, f"POST-HOC PH1 C1 short, {lab}", cost=cl)
            if r["n"]:
                r["stop_rate"] = float(d.ts_stopped.mean())
                r["win_share"] = float((d["ts_" + k] > 0).mean())
            ph.append(r)
    count("PH1 C1 R split by whether the event made D25", "post-hoc", "hindsight decomposition of the capture; cannot pass")
    PH = save(ph, os.path.join(a.out, f"posthoc_{a.split}.csv"))
    print(PH[[c for c in show if c in PH.columns]].to_string())

    # ------------------------------------------------------------------ per-session file + configs + verdict inputs
    per = pd.concat(pers, axis=1).reindex(all_sessions)
    per["A1_diff"] = REC[("RDN950", 50)] - REC[("RSF950", 50)]
    per["rec50_RDN950"], per["rec50_RSF950"] = REC[("RDN950", 50)], REC[("RSF950", 50)]
    per["S950"], per["S1030"] = sess.reindex(per.index).S950, sess.reindex(per.index).S1030
    with open(os.path.join(a.out, f"per_session_{a.split}.csv"), "w") as f:
        f.write("# " + HEAD + "\n")
        per.to_csv(f, float_format="%.5f")

    def pick(cell_row: str, cost: str) -> dict:
        t = TF[(TF.row == cell_row) & (TF.cost == cost)]
        return {k: (None if pd.isna(x) else float(x)) for k, x in t.iloc[0][["n", "sessions", "avg", "day_mean", "dm_wo_best", "dm_wo_top2", "avg_wo_best",
                                                   "avg_wo_top2", "best_day_share", "day_t", "carry_t"]].items()}
    c1s, c1q = pick("C1 short", "LR8-strict"), pick("C1 short", "at the quote (11:21 table)")
    c1x = pick("C1 EXCESS over matched random short", "LR8-strict")
    verdict = {"split": a.split, "C1_strict": c1s, "C1_quote": c1q, "C1_excess_strict": c1x}
    if a.split == "holdout":
        bsh = c1s["best_day_share"]
        T1 = c1s["day_mean"] >= 0.05 and c1s["day_t"] >= HO_BAR and c1s["carry_t"] >= HO_BAR
        T2 = c1q["day_mean"] > 0
        T3 = (c1s["dm_wo_best"] or -1) > 0 and (c1s["dm_wo_top2"] or -1) > 0 and bsh is not None and bsh < 0.5
        T4 = (c1x["day_mean"] >= 0.05 and c1x["day_t"] >= HO_BAR and c1x["carry_t"] >= HO_BAR
              and (c1x["dm_wo_best"] or -1) > 0 and (c1x["dm_wo_top2"] or -1) > 0)
        verdict.update({"T1_holdout_part": bool(T1), "T2": bool(T2), "T3": bool(T3), "T4_holdout_part": bool(T4),
                        "note": "T1 and T4 also need the DEV-score sign (> 0): read analyst_c/configs_dev.json verdict_inputs; "
                                "PASS = T1-T4; PROMISING = T4 holds and T1 or T2 fails; FAIL = T4 fails; INFRA overrides"})
    else:
        verdict.update({"T1_dev_part_R_strict_gt_0": bool(c1s["day_mean"] > 0), "T4_dev_part_excess_gt_0": bool(c1x["day_mean"] > 0)})
    json.dump({"note": HEAD, "split": a.split, "selftest": a.selftest, "source": label, "bar": bar, "infra": infra,
               "verdict_inputs": verdict, "configs": CONFIGS,
               "registered": sum(c["kind"] == "registered" for c in CONFIGS),
               "rebuilds": sum(c["kind"] == "rebuild" for c in CONFIGS),
               "post_hoc": sum(c["kind"] == "post-hoc" for c in CONFIGS)},
              open(os.path.join(a.out, f"configs_{a.split}.json"), "w"), indent=1)
    print(json.dumps(verdict, indent=1))
    print(json.dumps(CONFIGS, indent=0))


if __name__ == "__main__":
    main()
