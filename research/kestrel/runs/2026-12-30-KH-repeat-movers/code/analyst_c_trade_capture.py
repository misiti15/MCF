# Educational only — not financial advice
"""KH-04 analyst C — trade forms, capture, liquidity-floor robustness. DEV ONLY (reads *_dev.parquet only).

Engine label of every R number: "KH-04 bar-return event study with costs" on 2-year history bars.
Not the MCF backtest engine, not Live trades.

Usage: python analyst_c_trade_capture.py --data /home/user/kh04-scratch --out <run>/analyst_c
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

HEAD = "Educational only — not financial advice"
CONFIGS: list[dict] = []          # every configuration scored, in order


def count(cell: str, kind: str, note: str = "") -> None:
    CONFIGS.append({"n": len(CONFIGS) + 1, "cell": cell, "kind": kind, "note": note})


def day_t(x) -> float:
    x = np.asarray(x, float)
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def stats(df: pd.DataFrame, col: str, label: str, **extra) -> dict:
    """Per-trade average with the day-clustered columns. Best day = the session with the largest total."""
    d = df[["session", col]].dropna()
    g = d.groupby("session")[col].agg(["sum", "count", "mean"])
    n, tot = int(g["count"].sum()), float(g["sum"].sum())
    o = g.sort_values("sum", ascending=False)
    wo1 = (tot - o["sum"].iloc[0]) / (n - o["count"].iloc[0]) if len(o) > 1 else np.nan
    wo2 = (tot - o["sum"].iloc[:2].sum()) / (n - o["count"].iloc[:2].sum()) if len(o) > 2 else np.nan
    share = o["sum"].iloc[0] / tot if tot > 0 else np.nan
    return {"row": label, **extra, "n": n, "sessions": len(g), "avg": tot / n if n else np.nan,
            "day_mean": float(g["mean"].mean()), "avg_wo_best": wo1, "avg_wo_top2": wo2,
            "best_day_share": share, "day_t": day_t(g["mean"].values)}


def sess_stats(s: pd.Series, label: str, **extra) -> dict:
    """For a per-session value (recall, rate difference): same columns, one value a session."""
    s = s.dropna()
    o = s.sort_values(ascending=False)
    tot = float(s.sum())
    return {"row": label, **extra, "n": len(s), "sessions": len(s), "avg": float(s.mean()),
            "day_mean": float(s.mean()),
            "avg_wo_best": float(o.iloc[1:].mean()), "avg_wo_top2": float(o.iloc[2:].mean()),
            "best_day_share": float(o.iloc[0] / tot) if tot > 0 else np.nan, "day_t": day_t(s.values)}


def save_df(t: pd.DataFrame, path: str) -> None:
    with open(path, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, float_format="%.6f")


def save(rows: list[dict], path: str) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    with open(path, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.5f")
    return t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    up = os.path.join(a.data, "universe_dev.parquet")       # DEV copies only
    cp = os.path.join(a.data, "controls_dev.parquet")
    u = pd.read_parquet(up)
    assert u.session.max() <= "2026-05-21" and u.session.min() >= "2025-04-07" and (u.split == "dev").all()
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.float_format", "{:.4f}".format)

    # ------------------------------------------------------------------ events and trade forms
    ev = u[u.REP5 & u.valid90 & u.tl_valid & u.e90.notna()].copy()
    up_side = ev.last_side == 1
    for form, long_mask in (("cont", up_side), ("rev", ~up_side)):
        ev[f"{form}_long"] = long_mask
        for k in ("gross_R", "R_lr8", "R_strict", "stopped"):
            ev[f"{form}_{k}"] = np.where(long_mask, ev[f"tl_{k}"], ev[f"ts_{k}"])
    ev["short_ok"] = ev.etb & ~ev.ssr
    print("B1 events", len(ev), "sessions", ev.session.nunique())

    # controls: same-direction trade in the matched names (post-hoc benchmark + MDE placebo)
    c = pd.read_parquet(cp)
    c = c[c.key == "90"][["session", "symbol", "ctrl_rank", "ctrl_symbol"]]
    c = c.merge(ev[["session", "symbol", "last_side"]], on=["session", "symbol"])
    cu = u[["session", "symbol", "tl_gross_R", "ts_gross_R", "tl_R_strict", "ts_R_strict", "tl_R_lr8", "ts_R_lr8",
            "tl_valid", "y_up", "y_dn", "y"]].rename(columns={"symbol": "ctrl_symbol"})
    c = c.merge(cu, on=["session", "ctrl_symbol"], how="left")
    assert c.tl_valid.fillna(False).all()
    for form, sgn in (("cont", 1), ("rev", -1)):
        lng = (c.last_side * sgn) == 1
        for k in ("gross_R", "R_strict", "R_lr8"):
            c[f"{form}_{k}"] = np.where(lng, c[f"tl_{k}"], c[f"ts_{k}"])
    c["mv_same"] = np.where(c.last_side == 1, c.y_up, c.y_dn).astype(float)     # control has a move on the event's side
    c["mv_opp"] = np.where(c.last_side == 1, c.y_dn, c.y_up).astype(float)
    c["mv_any"] = c.y.astype(float)
    c["mv_cnt"] = c.y_up.astype(float) + c.y_dn.astype(float)

    # MDE first (control-vs-control placebo in gross R, continuation direction), before any event mean
    first = c[c.ctrl_rank == 1].set_index(["session", "symbol"]).cont_gross_R
    rest = c[c.ctrl_rank > 1].groupby(["session", "symbol"]).cont_gross_R.mean()
    plc = (first - rest).dropna().reset_index()
    sd = plc.groupby("session").cont_gross_R.mean().std(ddof=1)
    T = ev.session.nunique()
    mde = 2.49 * sd / math.sqrt(T)
    med_strict, med_lr8 = ev.cost_strict_R.median(), ev.cost_lr8_R.median()
    mde_row = {"note": HEAD, "placebo_sd_day_mean_R": float(sd), "sessions": T, "MDE_R": float(mde), "median_cost_strict_R": float(med_strict),
               "median_cost_lr8_R": float(med_lr8), "median_cost_strict_bp": float(ev.cost_strict_bp.median()),
               "median_cost_lr8_bp": float(ev.cost_lr8_bp.median()), "underpowered": bool(mde > med_strict)}
    print("MDE (trade-form R, control-vs-control placebo):", mde_row)
    json.dump(mde_row, open(os.path.join(a.out, "mde_trade.json"), "w"), indent=1)

    ctl = c.groupby(["session", "symbol"])[[f"{f}_{k}" for f in ("cont", "rev") for k in ("gross_R", "R_strict", "R_lr8")]
                                            + ["mv_same", "mv_opp", "mv_any", "mv_cnt"]].mean()
    ctl.columns = ["ctl_" + x for x in ctl.columns]
    ev = ev.merge(ctl.reset_index(), on=["session", "symbol"], how="left")
    for form in ("cont", "rev"):
        for k in ("gross_R", "R_strict"):
            ev[f"{form}_x_{k}"] = ev[f"{form}_{k}"] - ev[f"ctl_{form}_{k}"]

    def form_rows(df: pd.DataFrame, tag: str) -> list[dict]:
        rows = []
        for form in ("cont", "rev"):
            L = df[df[f"{form}_long"]]
            S = df[~df[f"{form}_long"]]
            Sok = S[S.short_ok]
            for side, d in (("long", L), ("short etb & not ssr", Sok), ("short all names", S),
                            ("long + short(etb & not ssr)", pd.concat([L, Sok]))):
                if not len(d):
                    continue
                ex = {"stop_rate": d[f"{form}_stopped"].mean(), "cost_lr8_R": d.cost_lr8_R.mean(),
                      "cost_strict_R": d.cost_strict_R.mean(), "cost_strict_bp_med": d.cost_strict_bp.median(),
                      "win_rate_strict": (d[f"{form}_R_strict"] > 0).mean()}
                for k, lab in (("gross_R", "before costs"), ("R_lr8", "after LR8"), ("R_strict", "after LR8-strict")):
                    rows.append(stats(d, f"{form}_{k}", f"T-{form.upper()} {side} | {lab}", cut=tag, **ex))
        return rows

    # T-CONT and T-REV on B1 (registered: 2 trade configurations)
    count("T-CONT on B1", "trade form", "long / short apart; gross, LR8, LR8-strict")
    count("T-REV on B1", "trade form", "long / short apart; gross, LR8, LR8-strict")
    tf = save(form_rows(ev, "all B1 events"), os.path.join(a.out, "trade_forms.csv"))
    print(tf[["row", "n", "sessions", "avg", "day_mean", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t",
              "stop_rate", "cost_strict_R"]].to_string())

    # registered robustness of the primary: without the 5 shock sessions (PREREG section 3)
    count("T-CONT / T-REV without 2025-04-07..04-11", "trade form cut (DB10 reading)", "registered: every primary also without shock")
    tfs = save(form_rows(ev[~ev.shock], "without shock sessions"), os.path.join(a.out, "trade_forms_noshock.csv"))
    print(tfs[tfs.row.str.contains("strict")][["row", "n", "avg", "avg_wo_best", "day_t"]].to_string())

    # DB13: by LR8-strict cost tier (<= 10 bp / > 10 bp): excess before costs vs round-trip cost
    count("DB13 by LR8-strict cost tier", "descriptive", "e90 in ATR and R, trade forms, cost beside")
    rows = []
    for tier, d in ev.groupby("cost_tier"):
        d = d.assign(e90_R=d.e90 * 4.0)
        ex = {"cost_strict_R": d.cost_strict_R.mean(), "cost_lr8_R": d.cost_lr8_R.mean(),
              "cost_strict_bp_med": d.cost_strict_bp.median(), "cost_lr8_bp_med": d.cost_lr8_bp.median()}
        rows.append(stats(d, "e90", f"tier {tier} | e90 excess, ATR (no stop, before costs)", **ex))
        rows.append(stats(d, "e90_R", f"tier {tier} | e90 excess, in R (x4; no stop, before costs)", **ex))
        for form in ("cont", "rev"):
            for k in ("gross_R", "R_lr8", "R_strict"):
                rows.append(stats(d, f"{form}_{k}", f"tier {tier} | T-{form.upper()} all sides {k}", **ex))
    t13 = save(rows, os.path.join(a.out, "db13_cost_tier.csv"))
    print(t13[["row", "n", "avg", "avg_wo_best", "avg_wo_top2", "day_t", "cost_strict_R", "cost_strict_bp_med"]].to_string())

    # DB14: long vs short with ssr and etb cuts (signed excess e90 by trade side of the continuation form)
    count("DB14 long vs short, ssr / etb cuts", "descriptive", "e90 by side and borrow / restriction flags")
    rows = []
    S = ev[~ev.cont_long]
    for lab, d in (("prior up (T-CONT long / T-REV short)", ev[ev.cont_long]),
                   ("prior up, etb & not ssr (T-REV short tradable)", ev[ev.cont_long & ev.short_ok]),
                   ("prior up, not etb", ev[ev.cont_long & ~ev.etb]),
                   ("prior up, ssr", ev[ev.cont_long & ev.ssr]),
                   ("prior down (T-CONT short / T-REV long)", S),
                   ("prior down, etb & not ssr (T-CONT short tradable)", S[S.short_ok]),
                   ("prior down, not etb", S[~S.etb]), ("prior down, ssr", S[S.ssr])):
        rows.append(stats(d, "e90", lab + " | e90 ATR"))
        rows.append(stats(d, "cont_R_strict", lab + " | T-CONT R strict"))
        rows.append(stats(d, "rev_R_strict", lab + " | T-REV R strict"))
    t14 = save(rows, os.path.join(a.out, "db14_side_borrow.csv"))
    print(t14[["row", "n", "sessions", "avg", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t"]].to_string())

    # before-cost size vs round-trip cost; its e90_excess_R column is the pooled mean of B1's outcome, so it is counted
    count("B1 pooled mean of e90 (by-product of the size-vs-cost table)", "gated cell seen by analyst C", "pooled, not the registered per-session statistic")
    rows = []
    for form in ("cont", "rev"):
        g = ev[f"{form}_gross_R"]
        rows.append({"form": "T-" + form.upper(), "n": len(ev), "gross_R_avg": g.mean(), "gross_bp_avg":
                     (g * ev.one_r / ev.p_e * 1e4).mean(), "cost_lr8_R_avg": (g - ev[f"{form}_R_lr8"]).mean(),
                     "cost_strict_R_avg": (g - ev[f"{form}_R_strict"]).mean(),
                     "cost_strict_R_median_quote": ev.cost_strict_R.median(), "cost_strict_bp_median": ev.cost_strict_bp.median(),
                     "cost_lr8_bp_median": ev.cost_lr8_bp.median(), "one_R_bp_median": (ev.one_r / ev.p_e * 1e4).median(),
                     "abs_gross_R_avg": g.abs().mean(), "stop_rate": ev[f"{form}_stopped"].mean(),
                     "e90_excess_R": (ev.e90 * 4).mean() * (1 if form == "cont" else -1)})
    sz = save(rows, os.path.join(a.out, "size_vs_cost.csv"))
    print(sz.T.to_string())

    # POST-HOC 1: the same trade in the matched controls (is any R specific to repeats?)
    count("POST-HOC trade form vs matched controls' same-direction trade", "exploratory, post-hoc", "cannot be a finalist")
    rows = []
    for form in ("cont", "rev"):
        for side, d in (("long", ev[ev[f"{form}_long"]]), ("short etb & not ssr", ev[~ev[f"{form}_long"] & ev.short_ok]),
                        ("all sides", ev)):
            rows.append(stats(d, f"ctl_{form}_gross_R", f"controls T-{form.upper()} {side} | before costs"))
            rows.append(stats(d, f"ctl_{form}_R_strict", f"controls T-{form.upper()} {side} | after LR8-strict"))
            rows.append(stats(d, f"{form}_x_gross_R", f"event minus controls T-{form.upper()} {side} | before costs"))
    tx = save(rows, os.path.join(a.out, "posthoc_trade_vs_controls.csv"))
    print(tx[["row", "n", "sessions", "avg", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t"]].to_string())

    # POST-HOC 2: without hist_gap rows (builder's recommendation)
    count("POST-HOC T-CONT / T-REV without hist_gap rows", "exploratory, post-hoc", "builder caveat 1")
    th = save(form_rows(ev[~ev.hist_gap.astype(bool)], "without hist_gap"), os.path.join(a.out, "posthoc_trade_forms_nohistgap.csv"))
    print(th[th.row.str.contains("strict")][["row", "n", "avg", "avg_wo_best", "day_t"]].to_string())

    # ------------------------------------------------------------------ capture C1
    count("C1 capture recall", "capture", "share of the 50 moves on REP5 names; direction-matched; matched-control chance")
    u["moves"] = u.y_up.astype(int) + u.y_dn.astype(int)
    u["mv_same"] = np.where(u.last_side == 1, u.y_up, np.where(u.last_side == -1, u.y_dn, False)).astype(int)
    u["mv_opp"] = np.where(u.last_side == 1, u.y_dn, np.where(u.last_side == -1, u.y_up, False)).astype(int)
    evk = ev.set_index(["session", "symbol"])
    per = []
    for s, d in u.groupby("session"):
        tot = d.moves.sum()
        r = d[d.REP5]
        e = ev[ev.session == s]
        per.append({"session": s, "moves": tot, "n_E": len(d), "n_rep": len(r), "n_lag1": int((r.lag_last == 1).sum()),
                    "cap_rep": r.moves.sum() / tot, "cap_lag1": r[r.lag_last == 1].moves.sum() / tot,
                    "cap_cont_dir": r.mv_same.sum() / tot, "cap_rev_dir": r.mv_opp.sum() / tot,
                    "chance_random": len(r) / len(d),
                    "chance_ctl": e.ctl_mv_cnt.sum() / tot, "chance_ctl_same": e.ctl_mv_same.sum() / tot,
                    "chance_ctl_opp": e.ctl_mv_opp.sum() / tot,
                    "prec_rep": r.y.mean(), "base_rate": d.y.mean(), "movers": int(d.y.sum()),
                    "movers_on_rep": int(r.y.sum())})
    per = pd.DataFrame(per).set_index("session")
    save_df(per, os.path.join(a.out, "c1_per_session.csv"))
    rows = []
    for col in ("cap_rep", "cap_lag1", "cap_cont_dir", "cap_rev_dir", "chance_random", "chance_ctl", "chance_ctl_same",
                "chance_ctl_opp"):
        rows.append(sess_stats(per[col] * 100, col + " (% of the 50 moves)"))
    for lab, x in (("cap_rep minus matched-control chance", per.cap_rep - per.chance_ctl),
                   ("cap_rep minus random-list chance", per.cap_rep - per.chance_random),
                   ("cont-direction minus rev-direction", per.cap_cont_dir - per.cap_rev_dir),
                   ("cont-direction minus control same-side", per.cap_cont_dir - per.chance_ctl_same),
                   ("rev-direction minus control opposite-side", per.cap_rev_dir - per.chance_ctl_opp)):
        rows.append(sess_stats(x * 100, lab + " (points)"))
    rows.append(sess_stats(per.n_rep.astype(float), "REP5 list size (names)"))
    rows.append(sess_stats(per.n_lag1.astype(float), "lag-1 list size (names)"))
    rows.append(sess_stats(per.movers_on_rep.astype(float), "movers on the REP5 list (names a session)"))
    rows.append(sess_stats(per.prec_rep * 100, "precision of the REP5 list (% movers)"))
    rows.append(sess_stats(per.base_rate * 100, "base rate (% of E(s) that are movers)"))
    c1 = save(rows, os.path.join(a.out, "c1_capture.csv"))
    print(c1[["row", "sessions", "avg", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t"]].to_string())

    # POST-HOC 3: R after costs split by what the name did today (hindsight; shows where the R sits, not tradable)
    count("POST-HOC trade R split by today's outcome (hindsight)", "exploratory, post-hoc", "not known at 09:50")
    ev["today"] = np.select([ev.y_up & ev.y_dn, (ev.last_side == 1) & ev.y_up | (ev.last_side == -1) & ev.y_dn,
                             (ev.last_side == 1) & ev.y_dn | (ev.last_side == -1) & ev.y_up],
                            ["mover both sides", "mover, same side as last move", "mover, opposite side"], "not a mover")
    rows = []
    for lab, d in ev.groupby("today"):
        for form in ("cont", "rev"):
            rows.append(stats(d, f"{form}_R_strict", f"{lab} | T-{form.upper()} all sides after LR8-strict",
                              share_of_events=len(d) / len(ev)))
    th3 = save(rows, os.path.join(a.out, "posthoc_trade_by_outcome.csv"))
    print(th3[["row", "n", "sessions", "avg", "avg_wo_best", "day_t", "share_of_events"]].to_string())

    # ------------------------------------------------------------------ rankers: A1 (needed for C2 and DA6), C2, DA6
    from sklearn.linear_model import LogisticRegression
    F9 = ["atr_pct", "ladv", "prng", "rr5", "pdv", "gap", "or20", "rvol20", "fo20"]

    def rank_pair(df: pd.DataFrame, ycol: str, base: list[str], rep: list[str], tag: str) -> tuple[pd.DataFrame, dict]:
        fit, sc = df[df.dev_part == "fit"], df[df.dev_part == "score"].copy()
        coefs = {}
        for name, cols in (("B", base), ("BR", base + rep)):
            m = LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000)  # L2 is the default penalty
            m.fit(fit[cols].values.astype(float), fit[ycol].values.astype(int))
            sc["p_" + name] = m.predict_proba(sc[cols].values.astype(float))[:, 1]
            coefs[name] = dict(zip(cols + ["intercept"], list(m.coef_[0]) + [float(m.intercept_[0])]))
        out = []
        for s, d in sc.groupby("session"):
            nm = d[ycol].sum()
            r = {"session": s, "movers": int(nm), "n": len(d), "base_rate": nm / len(d)}
            for name in ("B", "BR"):
                o = d.sort_values(["p_" + name, "symbol"], ascending=[False, True])
                for K in (50, 100):
                    h = o[ycol].iloc[:K].sum()
                    r[f"rec{K}_{name}"] = h / nm
                    r[f"prec{K}_{name}"] = h / K
            out.append(r)
        return pd.DataFrame(out).set_index("session"), coefs

    u["cnt5_5"] = u.CNT5 / 5.0
    for k in range(1, 6):
        u[f"mem_{k}"] = u[f"mem_{k}"].astype(float)
    count("A1 (re-fit, needed for C2 and DA6)", "gated cell re-computed by analyst C", "B+R vs B, recall@50, CAT75")
    r75, coef75 = rank_pair(u, "y", [f + "_pr" for f in F9], [f"mem_{k}" for k in range(1, 6)] + ["cnt5_5"], "CAT75")
    rows = [sess_stats((r75.rec50_BR - r75.rec50_B) * 100, "A1 CAT75: recall@50 B+R minus B (points)"),
            sess_stats(r75.rec50_B * 100, "  recall@50 B (%)"), sess_stats(r75.rec50_BR * 100, "  recall@50 B+R (%)")]
    count("C2 capture precision", "capture", "top-50 of B+R vs B vs base rate")
    rows += [sess_stats(r75.prec50_BR * 100, "C2 CAT75: precision@50 B+R (% movers)"),
             sess_stats(r75.prec50_B * 100, "C2 CAT75: precision@50 B (% movers)"),
             sess_stats(r75.base_rate * 100, "C2 CAT75: base rate (% movers in E(s))"),
             sess_stats((r75.prec50_BR - r75.prec50_B) * 100, "C2 CAT75: precision@50 B+R minus B (points)"),
             sess_stats((r75.prec50_BR - r75.base_rate) * 100, "C2 CAT75: precision@50 B+R minus base rate (points)"),
             sess_stats((r75.prec50_BR - r75.prec50_B) * 50, "C2 CAT75: extra movers a session in the top 50")]

    # A5 on CAT75 (own computation, reference for DA6)
    count("A5 (re-computed, reference for DA6)", "gated cell re-computed by analyst C", "raw repeat rate, all DEV")

    def a5(df: pd.DataFrame, ycol: str, rep: str) -> pd.DataFrame:
        g = df.groupby("session")
        return pd.DataFrame({"p_rep": df[df[rep].astype(bool)].groupby("session")[ycol].mean(), "p_all": g[ycol].mean(),
                             "n_rep": df[df[rep].astype(bool)].groupby("session").size(), "n_all": g.size()})
    x = a5(u, "y", "REP5")
    rows += [sess_stats((x.p_rep - x.p_all) * 100, "A5 CAT75: P(y|REP5) minus P(y|E) (points)",
                        ratio=float(x.p_rep.mean() / x.p_all.mean())),
             sess_stats(x.p_rep * 100, "  P(y|REP5) (%)"), sess_stats(x.p_all * 100, "  P(y|E) (%)")]

    # DA6: A1 and A5 on CAT95 (universe adv20 >= $95M minute-built; percentiles re-ranked inside that universe)
    count("DA6 A1 on CAT95", "descriptive", "elig95 universe, target y95, flags mem95_k / CNT5_95")
    count("DA6 A5 on CAT95", "descriptive", "P(y95|REP5_95) minus P(y95|elig95)")
    u95 = u[u.elig95.astype(bool)].copy()
    for f in F9:
        u95[f + "_pr95"] = u95.groupby("session")[f].rank(method="average").sub(0.5) / u95.groupby("session")[f].transform("size")
    u95["cnt95_5"] = u95.CNT5_95 / 5.0
    for k in range(1, 6):
        u95[f"mem95_{k}"] = u95[f"mem95_{k}"].astype(float)
    r95, coef95 = rank_pair(u95, "y95", [f + "_pr95" for f in F9], [f"mem95_{k}" for k in range(1, 6)] + ["cnt95_5"], "CAT95")
    x95 = a5(u95, "y95", "REP5_95")
    rows += [sess_stats((r95.rec50_BR - r95.rec50_B) * 100, "DA6 CAT95: recall@50 B+R minus B (points)"),
             sess_stats(r95.rec50_B * 100, "  CAT95 recall@50 B (%)"), sess_stats(r95.rec50_BR * 100, "  CAT95 recall@50 B+R (%)"),
             sess_stats((r95.prec50_BR - r95.prec50_B) * 50, "  CAT95: extra movers a session in the top 50"),
             sess_stats((x95.p_rep - x95.p_all) * 100, "DA6 CAT95: P(y95|REP5_95) minus P(y95|elig95) (points)",
                        ratio=float(x95.p_rep.mean() / x95.p_all.mean())),
             sess_stats(x95.p_rep * 100, "  CAT95 P(y|REP5) (%)"), sess_stats(x95.p_all * 100, "  CAT95 P(y|E) (%)"),
             sess_stats(x95.n_rep.astype(float), "  CAT95 REP5 list size"), sess_stats(x95.n_all.astype(float), "  CAT95 universe size")]

    # POST-HOC 4: the CAT75 A1 / A5 inside vs outside the $95M floor (same model, same target) and without hist_gap
    count("POST-HOC A5 CAT75 split by adv20 floor ($75-95M vs >= $95M)", "exploratory, post-hoc", "liquidity-floor sensitivity")
    for lab, d in (("adv20 >= $95M", u[u.elig95.astype(bool)]), ("adv20 $75M-$95M", u[~u.elig95.astype(bool)])):
        z = a5(d, "y", "REP5").dropna()
        rows.append(sess_stats((z.p_rep - z.p_all) * 100, f"post-hoc A5 CAT75 inside {lab} (points)",
                               ratio=float(z.p_rep.mean() / z.p_all.mean())))
        rows.append(sess_stats(z.p_all * 100, f"  P(y) inside {lab} (%)"))
    count("POST-HOC A1 / A5 CAT75 without hist_gap rows", "exploratory, post-hoc", "builder caveat 1")
    ug = u[~u.hist_gap.astype(bool)]
    rg, _ = rank_pair(ug, "y", [f + "_pr" for f in F9], [f"mem_{k}" for k in range(1, 6)] + ["cnt5_5"], "nohg")
    zg = a5(ug, "y", "REP5")
    rows += [sess_stats((rg.rec50_BR - rg.rec50_B) * 100, "post-hoc A1 CAT75 without hist_gap (points)"),
             sess_stats((zg.p_rep - zg.p_all) * 100, "post-hoc A5 CAT75 without hist_gap (points)",
                        ratio=float(zg.p_rep.mean() / zg.p_all.mean()))]
    who = save(rows, os.path.join(a.out, "who_floor_capture.csv"))
    print(who[["row", "sessions", "avg", "avg_wo_best", "avg_wo_top2", "best_day_share", "day_t", "ratio"]].to_string())
    save_df(r75, os.path.join(a.out, "c2_per_session_cat75.csv"))
    save_df(r95, os.path.join(a.out, "da6_per_session_cat95.csv"))
    json.dump({"note": HEAD, "CAT75": coef75, "CAT95": coef95}, open(os.path.join(a.out, "ranker_coefs_dev_fit.json"), "w"), indent=1)

    json.dump({"note": HEAD, "configs_scored": len(CONFIGS), "list": CONFIGS}, open(os.path.join(a.out, "configs.json"), "w"), indent=1)
    print("configs scored:", len(CONFIGS))
    for x in CONFIGS:
        print(x)


if __name__ == "__main__":
    main()
