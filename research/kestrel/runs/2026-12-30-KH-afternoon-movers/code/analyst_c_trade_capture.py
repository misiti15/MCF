# Educational only — not financial advice
"""KH-05 analyst C — trade form (C1, C2) and capture (K1-K5), plus own rebuilds of A1 and B1. DEV ONLY.

Reads ONLY /home/user/kh05-scratch/universe12_dev.parquet. Rankers are fitted on DEV-fit (100 sessions) and every
row is scored on DEV-score (175 sessions), as PREREG section 3 registers.

Engine label of every R number: "KH-04 bar-return event study with costs", 12:01 entry, on 2-year history bars.
Not the MCF backtest engine, not Live trades. The trade columns (tl_*, ts_*) are the builder's; no simulator here.

Usage: python analyst_c_trade_capture.py --data /home/user/kh05-scratch --out <run>/analyst_c
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

HEAD = "Educational only — not financial advice"
F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]
F12 = ["rng_am", "rrng_am", "rng_60", "rng_30", "rvol_am", "rvol_60", "vshare_60", "mv_open", "mv_950", "mv_pc",
       "dist_ext", "vwap_dist"]
BCLK = ["atr_pct", "rr5", "ladv"]
DEV_BAR = math.sqrt(2 * math.log(49))          # 2.79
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


def nw_t(x, L: int = 5) -> float:               # carry t: Newey-West, 5 session lags (KH-04 skeptic's code)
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
    """One value per trade / event. avg = per trade; day_mean = mean of per-session means (PREREG's statistic)."""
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
            "avg_wo_best": wo1, "avg_wo_top2": wo2, "dm_wo_best": float(m[1:].mean()), "dm_wo_top2": float(m[2:].mean()),
            "best_day_share": float(o["sum"].iloc[0] / tot) if tot > 0 else np.nan,
            "day_t": day_t(g["mean"].values), "carry_t": nw_t(g["mean"].values),
            "sum_per_session": tot / len(g)}


def sess_stats(s: pd.Series, label: str, **extra) -> dict:
    """One value per session (recall, a share difference), in date order for the carry t."""
    s = s.dropna().sort_index()
    m = np.sort(s.values)[::-1]
    tot = float(s.sum())
    n_items = extra.pop("n_items", len(s))
    return {"row": label, **extra, "n": n_items,
            "sessions": len(s), "avg": float(s.mean()), "day_mean": float(s.mean()),
            "avg_wo_best": float(m[1:].mean()), "avg_wo_top2": float(m[2:].mean()),
            "dm_wo_best": float(m[1:].mean()), "dm_wo_top2": float(m[2:].mean()),
            "best_day_share": float(m[0] / tot) if tot > 0 else np.nan, "day_t": day_t(s.values),
            "carry_t": nw_t(s.values)}


def save(rows: list[dict], path: str) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    with open(path, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.5f")
    return t


def fit_lr(X, y):                               # KH-04's fit_lr: plain L2, C = 1.0, no re-weighting
    m = LogisticRegression(C=1.0, max_iter=2000, tol=1e-8)
    m.fit(X, y)
    return m


def add_rank(df: pd.DataFrame, score, name: str) -> None:
    """0-based rank within the session, highest score first, ties A-Z."""
    t = pd.DataFrame({"session": df.session.values, "symbol": df.symbol.values, "s": np.asarray(score, float)},
                     index=df.index)
    t = t.sort_values(["session", "s", "symbol"], ascending=[True, False, True])
    df[name] = t.groupby("session").cumcount().reindex(df.index)


def match_controls(sc: pd.DataFrame) -> pd.DataFrame:
    """PREREG section 6 matched control (KH-04's matcher, re-keyed): pool = E12 names OUTSIDE the top 50 with a valid
    12:01 entry and CLOSE exit, same session x rng_am quintile x atr_pct tercile; the 5 nearest by |mv_950 difference|
    (ties A-Z); fewer than 5 -> all; none -> no control. Returns pairs (i = event row, j = control row)."""
    n = len(sc)
    valid = sc.validcl.to_numpy(bool) & (sc.p_e.to_numpy(float) > 0)
    top = sc.top50.to_numpy(bool)
    ok_ev = top & valid & (sc.side12.to_numpy() != 0)
    mv = sc.mv_950.to_numpy(float)
    sym = sc.symbol.to_numpy().astype(str)
    cell = sc.gidx.to_numpy() * 100 + sc.rng_am_q5.to_numpy() * 10 + sc.atr_t3.to_numpy()
    rows = []
    for _, ix in pd.Series(np.arange(n)).groupby(cell).indices.items():
        ev = ix[ok_ev[ix]]
        pool = ix[valid[ix] & ~top[ix]]
        if not len(ev) or not len(pool):
            continue
        pool = pool[np.argsort(sym[pool], kind="stable")]
        D = np.abs(mv[ev][:, None] - mv[pool][None, :])
        order = np.argsort(D, axis=1, kind="stable")[:, :5]
        a, b = np.nonzero(np.isfinite(np.take_along_axis(D, order, axis=1)))
        rows.append(pd.DataFrame({"i": ev[a], "ctrl_rank": b + 1, "j": pool[order[a, b]]}))
    return pd.concat(rows, ignore_index=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    u = pd.read_parquet(os.path.join(a.data, "universe12_dev.parquet"))          # the DEV copy only
    assert u.session.max() <= "2026-05-21" and u.session.min() >= "2025-04-07" and (u.split == "dev").all()
    pd.set_option("display.width", 260, "display.max_columns", 40, "display.float_format", "{:.4f}".format)
    for c in ("y", "y_up", "y_dn", "etb", "ssr12", "lev", "validcl", "tl_valid", "ts_valid", "am_y", "fresh", "carried"):
        u[c] = u[c].fillna(False).astype(bool)
    fit = u[u.dev_part == "fit"]
    sc = u[u.dev_part == "score"].copy().reset_index(drop=True)
    assert fit.session.nunique() == 100 and sc.session.nunique() == 175
    assert fit.session.max() < "2025-09-02" and sc.session.min() >= "2025-09-09"

    # ------------------------------------------------------------------ rankers (fit on DEV-fit, score DEV-score)
    coefs = {}
    for name, cols in (("R1200", F9 + F12), ("R950", F9), ("BCLK", BCLK)):
        pr = [c + "_pr" for c in cols]
        m = fit_lr(fit[pr].to_numpy(float), fit.y.to_numpy(int))
        add_rank(sc, m.decision_function(sc[pr].to_numpy(float)), "rk_" + name)
        coefs[name] = {"intercept": float(m.intercept_[0]), **{c: float(v) for c, v in zip(cols, m.coef_[0])}}
    add_rank(sc, sc.rng_am.to_numpy(float), "rk_BMOV")
    json.dump({"note": HEAD + ". Fitted on DEV-fit (100 sessions), analyst C's own fit.", **coefs},
              open(os.path.join(a.out, "ranker_coefs_devfit.json"), "w"), indent=1)
    sc["top50"] = sc.rk_R1200 < 50
    g = sc.groupby("session")
    movers = g.y.sum()
    nE = g.size()

    def recall(rk: str, k: int, ycol: str = "y") -> pd.Series:
        return 100.0 * sc[sc[rk] < k].groupby("session")[ycol].sum().reindex(movers.index).fillna(0) / g[ycol].sum()

    # ------------------------------------------------------------------ events, drops, controls, MDE (before any mean)
    top = sc[sc.top50]
    n_top = len(top)
    drops = {"top50_rows": n_top, "zero_side": int((top.side12 == 0).sum()),
             "no_entry": int((~(top.p_e > 0)).sum()), "no_close_exit": int(((top.p_e > 0) & ~top.validcl).sum())}
    pairs = match_controls(sc)
    ev_ok = sc.top50 & sc.validcl & (sc.p_e > 0) & (sc.side12 != 0)
    has_ctrl = np.zeros(len(sc), bool)
    has_ctrl[pairs.i.unique()] = True
    drops["events_before_control"] = int(ev_ok.sum())
    drops["no_control"] = int((ev_ok & ~has_ctrl).sum())
    drops["dropped_share_entry_exit_side"] = 1 - drops["events_before_control"] / n_top
    drops["no_control_share"] = drops["no_control"] / max(1, drops["events_before_control"])
    side_i = sc.side12.to_numpy(float)[pairs.i.to_numpy()]
    for col in ("adjcl", "rawcl"):
        pairs["c_" + col] = side_i * sc[col].to_numpy(float)[pairs.j.to_numpy()]
    for k in ("gross_R", "R_lr8", "R_strict", "R_quote"):
        tl, ts = sc["tl_" + k].to_numpy(float)[pairs.j.to_numpy()], sc["ts_" + k].to_numpy(float)[pairs.j.to_numpy()]
        pairs["cont_" + k] = np.where(side_i > 0, tl, ts)
        pairs["rev_" + k] = np.where(side_i > 0, ts, tl)
    pairs["session"] = sc.session.to_numpy()[pairs.i.to_numpy()]
    cm = pairs.groupby("i")[[c for c in pairs.columns if c.startswith(("c_", "cont_", "rev_"))]].mean()
    cm["ctrl_n"] = pairs.groupby("i").size()

    ev = sc[ev_ok & has_ctrl].copy()
    ev = ev.join(cm.add_prefix("ctl_"))
    assert ev.tl_valid.all() and ev.ts_valid.all() and ev.ctl_c_adjcl.notna().all()
    drops["events"] = len(ev)
    drops["sessions"] = int(ev.session.nunique())
    drops["infra_events_ge_6000"] = bool(len(ev) >= 6000)
    drops["infra_drop_le_10pct"] = bool(drops["dropped_share_entry_exit_side"] <= 0.10)
    drops["infra_nocontrol_le_20pct"] = bool(drops["no_control_share"] <= 0.20)
    drops["ctrl_n_mean"] = float(ev.ctl_ctrl_n.mean())
    drops["entry_minute_counts"] = {str(int(k)): int(v) for k, v in ev.m_e.value_counts().sort_index().items()}
    print("INFRA counts:", drops)

    def placebo(col: str) -> float:
        first = pairs[pairs.ctrl_rank == 1].set_index("i")[col]
        rest = pairs[pairs.ctrl_rank > 1].groupby("i")[col].mean()
        d = (first - rest).dropna()
        d = d[d.index.isin(ev.index)]
        return float(d.groupby(sc.session.reindex(d.index).values).mean().std(ddof=1))

    T = ev.session.nunique()
    sd_atr, sd_R = placebo("c_adjcl"), placebo("cont_gross_R")
    mde = {"note": HEAD, "sessions": T, "placebo_sd_day_mean_ATR": sd_atr, "MDE_ATR": 2.49 * sd_atr / math.sqrt(T),
           "MDE_ATR_in_R": 4 * 2.49 * sd_atr / math.sqrt(T), "placebo_sd_day_mean_tradeR": sd_R,
           "MDE_tradeR": 2.49 * sd_R / math.sqrt(T),
           "median_cost_lr8_R": float(ev.cost_lr8_R.median()), "median_cost_strict_R": float(ev.cost_strict_R.median()),
           "median_cost_quote_R": float(ev.cost_quote_R.median()),
           "median_cost_lr8_bp": float(ev.cost_lr8_bp.median()), "median_cost_strict_bp": float(ev.cost_strict_bp.median()),
           "median_cost_quote_bp": float(ev.cost_quote_bp.median())}
    mde["underpowered_for_tradable_lean"] = bool(mde["MDE_ATR"] > 0.05)
    print("MDE (printed before any event mean):", mde)
    json.dump({"drops": drops, "mde": mde}, open(os.path.join(a.out, "mde_and_counts.json"), "w"), indent=1)

    # ------------------------------------------------------------------ rebuilds of A1 and B1 (not new configurations)
    rb = []
    r12, r95 = recall("rk_R1200", 50), recall("rk_R950", 50)
    rb.append(sess_stats(r12 - r95, "A1 rebuild: recall@50 R1200 − R950 (points)", level_R1200=float(r12.mean()),
                         level_R950=float(r95.mean()), floor="+2.0", meets_dev=bool((r12 - r95).mean() > 0 and
                         day_t((r12 - r95).values) >= DEV_BAR and nw_t((r12 - r95).sort_index().values) >= DEV_BAR)))
    count("A1 rebuild", "rebuild", "gated cell re-implemented, not a new configuration")
    ev["own_adj"] = ev.side12 * ev.adjcl
    ev["own_raw"] = ev.side12 * ev.rawcl
    ev["e"] = ev.own_adj - ev.ctl_c_adjcl
    b1 = stats(ev, "e", "B1 rebuild: excess e, top 50 of R1200, 12:01 open to CLOSE (ATR)", floor="|e| >= 0.05")
    b1["meets_dev"] = bool(abs(b1["day_t"]) >= DEV_BAR and abs(b1["carry_t"]) >= DEV_BAR)
    rb.append(b1)
    rb.append(stats(ev, "own_adj", "  own hedged move on the morning side (ATR), no control"))
    rb.append(stats(ev, "ctl_c_adjcl", "  matched controls' hedged move on the event's side (ATR)"))
    rb.append(stats(ev, "own_raw", "  own raw move on the morning side (ATR)"))
    count("B1 rebuild", "rebuild", "gated cell re-implemented, not a new configuration")
    RB = save(rb, os.path.join(a.out, "rebuild_A1_B1.csv"))
    print(RB.to_string())
    b1_mean = b1["day_mean"]
    c1_dir = "cont" if b1_mean > 0 else "rev"
    print("B1 DEV mean of per-session means:", b1_mean, "-> C1 direction:", c1_dir)

    # ------------------------------------------------------------------ C1 / C2 trade forms
    ev["short_ok"] = ev.etb & ~ev.ssr12
    for form, sgn in (("cont", 1), ("rev", -1)):
        lng = (ev.side12 * sgn) == 1
        ev[f"{form}_long"] = lng
        for k in ("gross_R", "R_lr8", "R_strict", "R_quote", "stopped"):
            ev[f"{form}_{k}"] = np.where(lng, ev[f"tl_{k}"], ev[f"ts_{k}"]).astype(float)
        for k in ("gross_R", "R_strict", "R_quote"):
            ev[f"{form}_x_{k}"] = ev[f"{form}_{k}"] - ev[f"ctl_{form}_{k}"]
    COSTS = (("gross_R", "before costs"), ("R_lr8", "LR8"), ("R_strict", "LR8-strict"), ("R_quote", "at the quote"))

    def form_rows(df: pd.DataFrame, tag: str = "", forms=("cont", "rev"), costs=COSTS) -> list[dict]:
        rows = []
        for form in forms:
            L, S = df[df[f"{form}_long"]], df[~df[f"{form}_long"]]
            cell = ("C1" if form == c1_dir else "C2") + (" T-CONT" if form == "cont" else " T-REV")
            for nm, d in (("long", L), ("short ok", S[S.short_ok]), ("short, all names", S),
                          ("long + short ok", pd.concat([L, S[S.short_ok]])), ("long + short, all names", df)):
                for k, cl in costs:
                    if not len(d):
                        continue
                    r = stats(d, f"{form}_{k}", f"{cell} {nm}{tag}", cost=cl)
                    r["stop_rate"] = float(d[f"{form}_stopped"].mean())
                    r["win_share"] = float((d[f"{form}_{k}"] > 0).mean())
                    r["mean_cost_R"] = float((d[f"{form}_gross_R"] - d[f"{form}_{k}"]).mean())
                    r["meets_dev"] = bool(r["day_mean"] > 0 and r["day_t"] >= DEV_BAR and r["carry_t"] >= DEV_BAR)
                    rows.append(r)
        return rows

    TF = save(form_rows(ev), os.path.join(a.out, "C1_C2_trade_forms.csv"))
    count("C1 T-" + ("CONT" if c1_dir == "cont" else "REV"), "registered", "P0-TRADE direction = sign of B1's DEV mean")
    count("C2 T-" + ("REV" if c1_dir == "cont" else "CONT"), "registered", "the other direction, DEV only")
    print(TF[["row", "cost", "n", "sessions", "avg", "day_mean", "avg_wo_best", "avg_wo_top2", "best_day_share",
              "day_t", "carry_t", "stop_rate", "win_share", "mean_cost_R", "sum_per_session"]].to_string())

    # POST-HOC 1: the same trades in the matched controls (control comparison for C1 / C2), event minus control
    ph = []
    for form in ("cont", "rev"):
        d = pd.concat([ev[ev[f"{form}_long"]], ev[~ev[f"{form}_long"] & ev.short_ok]])
        for k, cl in (("gross_R", "before costs"), ("R_strict", "LR8-strict"), ("R_quote", "at the quote")):
            ph.append(stats(d, f"ctl_{form}_{k}", f"POST-HOC matched controls, T-{form.upper()} long + short ok", cost=cl))
            ph.append(stats(d, f"{form}_x_{k}", f"POST-HOC event − controls, T-{form.upper()} long + short ok", cost=cl))
    count("PH1 trade forms in matched controls (both directions)", "post-hoc", "control comparison; cannot pass")
    # POST-HOC 2: trade forms without leveraged / inverse funds
    ph += form_rows(ev[~ev.lev], " [POST-HOC no leveraged funds]", costs=(("R_strict", "LR8-strict"), ("R_quote", "at the quote")))
    count("PH2 trade forms without leveraged / inverse funds", "post-hoc", "named trap; cannot pass")
    PH = save(ph, os.path.join(a.out, "posthoc_trade_forms.csv"))
    print(PH[["row", "cost", "n", "sessions", "avg", "day_mean", "avg_wo_best", "avg_wo_top2", "day_t", "carry_t"]].to_string())

    # ------------------------------------------------------------------ K1 flagged in advance / K2 precision
    k1, k2 = [], []
    base = 100.0 * movers / nE
    for K in (50, 100, 200):
        rnd = 100.0 * K / nE
        rec = {nm: recall("rk_" + nm, K) for nm in ("R1200", "R950", "BMOV", "BCLK")}
        for nm in ("R1200", "R950", "BMOV", "BCLK"):
            hits = sc[sc["rk_" + nm] < K].groupby("session").y.sum().reindex(movers.index).fillna(0)
            k1.append(sess_stats(rec[nm], f"K1 recall@{K} {nm} (% of the afternoon list)", K=K, movers_flagged_a_session=float(hits.mean()),
                                 movers_a_session=float(movers.mean()), random_level=float(rnd.mean())))
            k2.append(sess_stats(100.0 * hits / K, f"K2 precision@{K} {nm} (%)", K=K, base_rate=float(base.mean()),
                                 lift_x=float((100.0 * hits / K).mean() / base.mean())))
        k1.append(sess_stats(rnd, f"K1 recall@{K} random (analytic K / names)", K=K))
        for nm in ("R950", "BMOV", "BCLK"):
            d = rec["R1200"] - rec[nm]
            r = sess_stats(d, f"K1 recall@{K} R1200 − {nm} (points)", K=K)
            r["meets_dev"] = bool(r["avg"] > 0 and r["day_t"] >= DEV_BAR and r["carry_t"] >= DEV_BAR)
            k1.append(r)
        d = rec["R1200"] - rnd
        r = sess_stats(d, f"K1 recall@{K} R1200 − random (points)", K=K)
        r["meets_dev"] = bool(r["avg"] > 0 and r["day_t"] >= DEV_BAR and r["carry_t"] >= DEV_BAR)
        k1.append(r)
    # fresh / carried split of what the top 50 holds (part of K1's "movers a session")
    t50 = sc[sc.top50].groupby("session")
    k1.append(sess_stats(t50.fresh.sum().reindex(movers.index).fillna(0), "K1 fresh movers in the top 50 of R1200, a session",
                         fresh_movers_a_session=float(g.fresh.sum().mean())))
    k1.append(sess_stats(t50.carried.sum().reindex(movers.index).fillna(0), "K1 carried movers in the top 50 of R1200, a session",
                         carried_movers_a_session=float(g.carried.sum().mean())))
    k1.append(sess_stats(100.0 * t50.am_y.sum().reindex(movers.index).fillna(0) / 50, "K1 share of the top 50 already on the morning list (%)"))
    count("K1 flagged in advance", "registered", "top 50 / 100 / 200; R1200 vs R950, BMOV, BCLK, random")
    count("K2 precision", "registered", "vs base rate")
    K1 = save(k1, os.path.join(a.out, "K1_flagged.csv"))
    K2 = save(k2, os.path.join(a.out, "K2_precision.csv"))
    print(K1.to_string())
    print(K2.to_string())

    # ------------------------------------------------------------------ K3 side of flagged movers
    mvr = sc[sc.y & (sc.side12 != 0)].copy()
    both = mvr.y_up & mvr.y_dn
    mvr["list_side"] = np.where(both, np.where(mvr.aft_mv_u_atr.fillna(-1) >= mvr.aft_mv_d_atr.fillna(-1), 1, -1),
                                np.where(mvr.y_up, 1, -1))
    mvr["same"] = 100.0 * (mvr.list_side == mvr.side12)
    fl, un = mvr[mvr.top50], mvr[~mvr.top50]
    k3 = [stats(fl, "same", "K3 flagged movers: afternoon list side = morning side (%)", both_sides=int((both & mvr.top50).sum())),
          stats(un, "same", "K3 unflagged movers: the same (%)", both_sides=int((both & ~mvr.top50).sum()))]
    d = fl.groupby("session").same.mean() - un.groupby("session").same.mean()
    k3.append(sess_stats(d, "K3 flagged − unflagged (points)"))
    d = fl.groupby("session").same.mean() - 50.0
    k3.append(sess_stats(d, "K3 flagged − 50% (points)"))
    for nm, dd in (("morning up", fl[fl.side12 == 1]), ("morning down", fl[fl.side12 == -1])):
        k3.append(stats(dd, "same", f"K3 flagged movers, {nm}: same side (%)"))
    for r in k3[2:4]:
        r["meets_dev"] = bool(abs(r["day_t"]) >= DEV_BAR and abs(r["carry_t"]) >= DEV_BAR)
    count("K3 side of flagged movers", "registered", "vs unflagged movers and 50%")
    K3 = save(k3, os.path.join(a.out, "K3_side.csv"))
    print(K3.to_string())

    # ------------------------------------------------------------------ K4 what is left to take (conditions on the outcome)
    k4 = []
    mv = sc[sc.y & (sc.p_e > 0)].copy()
    parts = []
    for s, sgn, ycol in (("u", 1, "y_up"), ("d", -1, "y_dn")):
        d = mv[mv[ycol]].copy()
        d["left_atr"] = sgn * (d[f"aft_extpx_{s}"] - d.p_e) / d.atr14
        d["list_atr"] = d[f"aft_mv_{s}_atr"]
        d["left_pct"] = 100.0 * sgn * (d[f"aft_extpx_{s}"] - d.p_e) / d.p_e
        d["dec_min"] = d[f"aft_mdec_{s}"]
        d["ext_min"] = d[f"aft_mext_{s}"]
        d["lside"] = sgn
        parts.append(d)
    lm = pd.concat(parts)
    lm["left_R"] = 4.0 * lm.left_atr
    lm["late"] = lm.dec_min >= 270                     # decision point 14:00 or later

    def k4_row(d: pd.DataFrame, label: str) -> dict:
        per = d.groupby("session").left_R.median()
        r = sess_stats(per, label, n_items=len(d))
        r.update({"median_left_ATR": float(d.left_atr.median()), "median_left_R": float(d.left_R.median()),
                  "median_list_move_ATR": float(d.list_atr.median()), "median_left_pct": float(d.left_pct.median()),
                  "p25_left_R": float(d.left_R.quantile(0.25)), "p75_left_R": float(d.left_R.quantile(0.75)),
                  "share_left_le_0": float((d.left_R <= 0).mean()),
                  "share_dec_1400_plus": float(d.late.mean()), "median_ext_minute": float(d.ext_min.median()),
                  "median_cost_lr8_R": float(d.cost_lr8_R.median()), "median_cost_strict_R": float(d.cost_strict_R.median()),
                  "median_cost_quote_R": float(d.cost_quote_R.median()), "mean_cost_quote_R": float(d.cost_quote_R.mean())})
        return r

    k4.append(k4_row(lm[lm.top50], "K4 flagged movers: 12:01 open to the best price of the list move (per-session median, R)"))
    k4.append(k4_row(lm[~lm.top50], "K4 unflagged movers: the same (comparison)"))
    k4.append(k4_row(lm[lm.top50 & (lm.lside == 1)], "K4 flagged, up moves"))
    k4.append(k4_row(lm[lm.top50 & (lm.lside == -1)], "K4 flagged, down moves"))
    k4.append(k4_row(lm[lm.top50 & lm.fresh], "K4 flagged, fresh names"))
    k4.append(k4_row(lm[lm.top50 & lm.carried], "K4 flagged, carried names"))
    count("K4 what is left to take", "registered", "hindsight size of the prize; not a trade result")
    K4 = save(k4, os.path.join(a.out, "K4_left_to_take.csv"))
    print(K4.to_string())

    # ------------------------------------------------------------------ K5 tradability of the top 50 vs all of E12
    k5 = []
    scv = sc[sc.p_e > 0]
    for col, lab, scale in (("cost_lr8_bp", "LR8 cost (bp, round trip)", 1), ("cost_strict_bp", "LR8-strict cost (bp)", 1),
                            ("cost_quote_bp", "at-the-quote cost (bp; 11:21 half-spread table extrapolated)", 1),
                            ("cost_lr8_R", "LR8 cost (R)", 1), ("cost_strict_R", "LR8-strict cost (R)", 1),
                            ("cost_quote_R", "at-the-quote cost (R)", 1), ("hs_x_bp", "half-spread (bp)", 1),
                            ("ssr12", "short-sale-restricted proxy ssr12 (%)", 100), ("etb", "easy to borrow (%)", 100),
                            ("lev", "leveraged / inverse fund (%)", 100), ("class_known", "class known (%)", 100),
                            ("hist_gap", "pack-gap history (%)", 100), ("am_y", "on the morning list (%)", 100),
                            ("p_e", "entry price ($)", 1), ("adv20", "ADV20 ($M, minute-built)", 1e-6),
                            ("atr_pct", "ATR14 / prior close (%)", 100)):
            x = scv[col].astype(float) * scale
            tp, al = x[scv.top50], x
            mt, ma = tp.groupby(scv.session[scv.top50]).mean(), al.groupby(scv.session).mean()
            r = sess_stats(mt - ma, f"K5 {lab}: top 50 − all E12 (per-session means)")
            r.update({"top50_mean": float(tp.mean()), "all_mean": float(al.mean()), "top50_median": float(tp.median()),
                      "all_median": float(al.median())})
            k5.append(r)
    count("K5 tradability of the top 50", "registered", "vs all of E12(s)")
    K5 = save(k5, os.path.join(a.out, "K5_tradability.csv"))
    print(K5[["row", "top50_mean", "all_mean", "top50_median", "all_median", "avg", "day_t"]].to_string())

    # ------------------------------------------------------------------ per-session file + config list
    per = pd.DataFrame({"n_E12": nE, "movers": movers, "rec50_R1200": r12, "rec50_R950": r95,
                        "rec50_BMOV": recall("rk_BMOV", 50), "rec50_BCLK": recall("rk_BCLK", 50),
                        "B1_e": ev.groupby("session").e.mean(), "events": ev.groupby("session").size(),
                        "cont_R_strict": ev.groupby("session").cont_R_strict.mean(),
                        "rev_R_strict": ev.groupby("session").rev_R_strict.mean(),
                        "cont_R_quote": ev.groupby("session").cont_R_quote.mean(),
                        "rev_R_quote": ev.groupby("session").rev_R_quote.mean()})
    with open(os.path.join(a.out, "per_session.csv"), "w") as f:
        f.write("# " + HEAD + "\n")
        per.to_csv(f, float_format="%.5f")
    json.dump({"note": HEAD, "dev_bar": DEV_BAR, "c1_direction": c1_dir, "b1_dev_mean": b1_mean,
               "configs": CONFIGS,
               "registered": sum(c["kind"] == "registered" for c in CONFIGS),
               "rebuilds": sum(c["kind"] == "rebuild" for c in CONFIGS),
               "post_hoc": sum(c["kind"] == "post-hoc" for c in CONFIGS)},
              open(os.path.join(a.out, "configs.json"), "w"), indent=1)
    print(json.dumps(CONFIGS, indent=0))


if __name__ == "__main__":
    main()
