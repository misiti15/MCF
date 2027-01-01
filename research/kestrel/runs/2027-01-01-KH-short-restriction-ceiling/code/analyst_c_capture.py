# Educational only — not financial advice
"""KH-16 analyst C — lane C: restriction- and borrow-aware capture of the frozen research short lists (DEV only).

Reads ONLY /home/user/kh16-scratch/panel/names_dev.parquet and sessions.csv. Never a holdout_outcomes_* file.
Source label of every number: bar study on 2-year history bars (DEV, 280 sessions 2025-04-07..2026-05-21,
survivor-biased). Engine label of every R: "bar study" = KH-04 bar-return event study with costs (builder columns
ts_*; no simulator here). Costs: LR8 (mcf.costs, builder-asserted), LR8-strict, at the quote (11:21 half-spread:
understates 09:51). The frozen rankers RDN950 / RDN1030 / KH04F were fitted on these 280 sessions: IN-SAMPLE here.

The 14 PREREG rows of lane C: C1, C2a-d, C3, C4, C-T1, C-T2, C-T3, C5, C6a, C6b, C7. The dated borrow flag does
not exist on DEV: C1 is scored restriction-only (K3's form); the borrow stage uses a stand-in (`--borrow`):
  etb           the undated class-file flag (every earlier run's flag)            -> the DEV pass registered in PREREG 9
  bw_borrow_ok  the 2026-10-07 snapshot applied backward (NOT a dated flag)        -> extra rows, counted as post hoc
`score_lane_c(nm, ses, borrow_col)` holds every definition; the holdout script calls the same function with
borrow_col="borrow_ok" (the dated flag) on the Live tier and borrow_col=None for the restriction-only K3 row.

Usage: python analyst_c_capture.py --panel /home/user/kh16-scratch/panel --out <run>/analyst_c
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
import pandas as pd

HEAD = "Educational only — not financial advice"
K_TOP = 50                 # frozen ranker list size
R_LEFT = 0.25              # 1R = 0.25 x atr14 of fall left after the entry open
NULL_C1, BAR_C1 = 5.0, 10.0
DEV_BAR = math.sqrt(2 * math.log(82))   # 2.97
COLS = ["session", "symbol", "tier", "in_uliq", "ref_ok", "atr14", "common", "etb", "cls3", "state", "carry",
        "open_under", "retrig", "rfrom", "t10", "m_e", "p_e", "r_e", "m_e_1030", "r_e1030", "in_e1030",
        "rdn950_rk", "rdn1030_rk", "kh04f_rk", "dn950_rank", "dn1030_rank", "dn950_left_atr", "dn1030_left_atr",
        "shortable950", "ssr950", "ts_valid", "ts_stopped", "ts_gross_R", "ts_R_lr8", "ts_R_strict", "ts_R_quote",
        "cost_lr8_bp", "cost_lr8_R", "cost_strict_R", "cost_quote_R", "hs_x_bp",
        "c_me", "c6_thr", "c6_hi1", "c6_mfill15", "c6_lo_after_fill15", "lo_after_me90",
        "bw_borrow_ok", "bw_known", "borrow_ok", "borrow_known"]
CONFIGS: list[dict] = []


def count(row: str, kind: str, note: str = "") -> None:
    CONFIGS.append({"n": len(CONFIGS) + 1, "row": row, "kind": kind, "note": note})


def day_t(x, null: float = 0.0) -> float:       # mcf/analytics/robust.py day_t, taken against `null`
    x = np.asarray(x, float) - null
    x = x[~np.isnan(x)]
    n = len(x)
    if n <= 2:
        return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def nw_t(x, null: float = 0.0, L: int = 5) -> float:   # carry t: Newey-West, 5 session lags
    x = np.asarray(x, float) - null
    x = x[~np.isnan(x)]
    n = len(x)
    if n <= L + 2:
        return 0.0
    e = x - x.mean()
    v = (e @ e) / n
    for l in range(1, L + 1):
        v += 2 * (1 - l / (L + 1)) * (e[l:] @ e[:-l]) / n
    return float(x.mean() / math.sqrt(v / n)) if v > 0 else 0.0


def sess_stats(s: pd.Series, row: str, null: float = 0.0, pooled=np.nan, n_items=None, **extra) -> dict:
    """One value per session (date order). best_day_share = largest session's share of the summed values over null."""
    s = s.dropna().sort_index()
    if not len(s):
        return {"row": row, **extra, "n": 0, "sessions": 0}
    v = s.values.astype(float)
    m = np.sort(v)[::-1]
    T = len(v)
    sd = float(v.std(ddof=1)) if T > 1 else np.nan
    se = sd / math.sqrt(T) if T > 1 else np.nan
    ex = v - null
    tot = float(ex.sum())
    return {"row": row, **extra, "n": int(n_items if n_items is not None else T), "sessions": T,
            "mean": float(v.mean()), "pooled": pooled, "null": null,
            "wo_best": float(m[1:].mean()) if T > 1 else np.nan,
            "wo_top2": float(m[2:].mean()) if T > 2 else np.nan,
            "best_day_share": float(ex.max() / tot) if tot > 0 else np.nan,
            "day_t": day_t(v, null), "carry_t": nw_t(v, null),
            "ci_lo": float(v.mean() - 1.96 * se), "ci_hi": float(v.mean() + 1.96 * se),
            "sd": sd, "mde": 2.49 * sd / math.sqrt(T) if T > 1 else np.nan, "median": float(np.median(v))}


def trade_stats(d: pd.DataFrame, col: str, row: str, **extra) -> dict:
    """One value per trade. avg = per trade; day_mean = mean of per-session means; w/o best = sessions by total R."""
    d = d[["session", col]].dropna()
    if not len(d):
        return {"row": row, **extra, "n": 0, "sessions": 0}
    g = d.groupby("session")[col].agg(["sum", "count", "mean"]).sort_index()
    n, tot, T = int(g["count"].sum()), float(g["sum"].sum()), len(g)
    o = g.sort_values("sum", ascending=False)
    wo1 = (tot - o["sum"].iloc[0]) / (n - o["count"].iloc[0]) if T > 1 else np.nan
    wo2 = (tot - o["sum"].iloc[:2].sum()) / (n - o["count"].iloc[:2].sum()) if T > 2 else np.nan
    dm = g["mean"].values
    se = dm.std(ddof=1) / math.sqrt(T) if T > 1 else np.nan
    return {"row": row, **extra, "n": n, "sessions": T, "avg_R": tot / n, "day_mean_R": float(dm.mean()),
            "avg_R_wo_best": wo1, "avg_R_wo_top2": wo2,
            "best_day_share": float(o["sum"].iloc[0] / tot) if tot > 0 else np.nan,
            "day_t": day_t(dm), "carry_t": nw_t(dm),
            "ci_lo": float(dm.mean() - 1.96 * se), "ci_hi": float(dm.mean() + 1.96 * se),
            "total_R": tot, "green_sessions": float((g["sum"] > 0).mean())}


def load(panel: str, fname: str = "names_dev.parquet") -> tuple[pd.DataFrame, pd.DataFrame]:
    assert "holdout" not in fname, "analyst C opens DEV files only"
    nm = pd.read_parquet(os.path.join(panel, fname), columns=COLS)
    nm = nm[nm.in_uliq].reset_index(drop=True)
    assert nm.session.min() >= "2025-03-01" and nm.session.max() <= "2026-05-21"
    ses = pd.read_csv(os.path.join(panel, "sessions.csv"), keep_default_na=False).set_index("session")
    return nm, ses


def prep(nm: pd.DataFrame, borrow_col: str | None) -> pd.DataFrame:
    """Every lane-C flag. borrow_col None = restriction only (borrow ignored)."""
    u = nm.copy()
    b = lambda c: u[c].fillna(False).astype(bool).to_numpy()  # noqa: E731
    u["top50"] = (u.rdn950_rk >= 0) & (u.rdn950_rk < K_TOP)
    u["top50_1030"] = b("in_e1030") & (u.rdn1030_rk >= 0) & (u.rdn1030_rk < K_TOP)
    u["top50_k4"] = (u.kh04f_rk >= 0) & (u.kh04f_rk < K_TOP)
    u["d950"] = u.dn950_rank.between(1, 25)
    u["d1030"] = u.dn1030_rank.between(1, 25)
    u["has_e"] = u.m_e >= 0
    u["has_e1030"] = u.m_e_1030 >= 0
    u["left1R"] = u.dn950_left_atr >= R_LEFT            # NaN (no entry bar) -> False
    u["left1R_1030"] = u.dn1030_left_atr >= R_LEFT
    u["bor"] = np.ones(len(u), bool) if borrow_col is None else b(borrow_col)
    u["free_e"] = b("ref_ok") & ~b("r_e")                # not restricted at the 09:51..09:55 entry bar's open
    u["free_e1030"] = b("ref_ok") & ~b("r_e1030")
    u["take_e"] = u.free_e & u.bor                       # TAKEABLE at the entry minute
    u["take_e1030"] = u.free_e1030 & u.bor
    u["com"] = b("common")
    return u


def per_sess(mask: np.ndarray, sess: np.ndarray, all_sessions) -> pd.Series:
    return pd.Series(mask.astype(float)).groupby(sess).sum().reindex(all_sessions, fill_value=0.0)


def score_lane_c(nm: pd.DataFrame, ses: pd.DataFrame, borrow_col: str | None, tag: str,
                 kinds: dict | None = None) -> dict:
    """All 14 lane-C rows for one borrow definition. Returns {"rows": [...], "trade": [...], "counts": {...}}."""
    kinds = kinds or {}
    kd = lambda r: kinds.get(r, "prereg")  # noqa: E731
    u = prep(nm, borrow_col)
    S = sorted(u.session.unique())
    sess = u.session.to_numpy()
    rows, trade, cnt = [], [], {"borrow_col": borrow_col, "sessions": len(S)}

    # ---------------- C1 capture lost ----------------
    base = (u.top50 & u.d950).to_numpy()
    den = base & u.ref_ok.to_numpy() & u.left1R.to_numpy()
    cnt["top50_and_D950"] = int(base.sum())
    cnt["top50_and_D950_no_reference"] = int((base & ~u.ref_ok.to_numpy()).sum())
    cnt["top50_and_D950_no_entry_bar"] = int((base & ~u.has_e.to_numpy()).sum())
    cnt["C1_denominator_names"] = int(den.sum())
    lost = den & ~u.take_e.to_numpy()
    dn, ls = per_sess(den, sess, S), per_sess(lost, sess, S)
    cnt["C1_sessions_with_denominator"] = int((dn > 0).sum())
    c1 = (100 * ls / dn)[dn > 0]
    pooled = 100 * ls.sum() / dn.sum()
    r = sess_stats(c1, f"C1[{tag}]", null=NULL_C1, pooled=pooled, n_items=int(den.sum()), unit="points",
                   what="share of D950 & top-50 RDN950 names with >= 1R left that are NOT takeable at the entry")
    rows.append(r)
    count(f"C1[{tag}]", kd("C1"), "gated cell; DEV leg")
    # what the lost rows are (a breakdown of the counted row, by restriction state)
    st = u.state.to_numpy()
    cnt["C1_lost_by_state"] = {k: int((lost & (st == k)).sum()) for k in ("CARRY", "OPEN-UNDER", "INTRADAY", "NONE",
                                                                         "no_ref")}
    cnt["C1_lost_restricted"] = int((den & u.r_e.to_numpy()).sum())
    cnt["C1_lost_borrow_only"] = int((den & u.free_e.to_numpy() & ~u.bor.to_numpy()).sum())

    # ---------------- C2a-d funnel, C3, C4 ----------------
    def funnel(pref, top, dl, left, free, take, label):
        a = (top & dl).to_numpy() & u.ref_ok.to_numpy() & left.to_numpy()
        steps = (("a", a, ">= 1R left"), ("b", a & free.to_numpy(), "+ not restricted at the entry"),
                 ("c", a & take.to_numpy(), "+ borrow ok"),
                 ("d", a & take.to_numpy() & u.com.to_numpy(), "+ common"))
        out = []
        for k, m, w in steps:
            v = per_sess(m, sess, S)
            out.append(sess_stats(v, f"{pref}{k}[{tag}]", n_items=int(m.sum()), unit="names a session",
                                  what=f"{label}: {w}", pooled=float(v.mean())))
        return out

    f2 = funnel("C2", u.top50, u.d950, u.left1R, u.free_e, u.take_e, "D950 in top-50 RDN950")
    rows += f2
    for k in "abcd":
        count(f"C2{k}[{tag}]", kd("C2"), "funnel")
    f3 = funnel("C3", u.top50_1030, u.d1030, u.left1R_1030, u.free_e1030, u.take_e1030, "D1030 in top-50 RDN1030")
    for x in f3[:3]:
        x["row"] = x["row"].replace("C3", "C3-step-")
    f3[3]["row"] = f"C3[{tag}]"
    rows += f3
    count(f"C3[{tag}]", kd("C3"), "final count (steps a-c printed as parts of the row)")
    f4 = funnel("C4", u.top50_k4, u.d950, u.left1R, u.free_e, u.take_e, "D950 in top-50 KH04F")
    for x in f4[:3]:
        x["row"] = x["row"].replace("C4", "C4-step-")
    f4[3]["row"] = f"C4[{tag}]"
    rows += f4
    count(f"C4[{tag}]", kd("C4"), "final count (steps a-c printed as parts of the row)")
    # context with no outcome: D950 names on each list
    for nmx, top, dl in (("RDN950", u.top50, u.d950), ("RDN1030", u.top50_1030, u.d1030), ("KH04F", u.top50_k4, u.d950)):
        cnt[f"D25_in_top50_{nmx}_per_session"] = float(per_sess((top & dl).to_numpy(), sess, S).mean())

    # ---------------- trade forms C-T1..T3 ----------------
    t1 = u[u.top50 & u.shortable950.fillna(False).astype(bool) & u.ts_valid.fillna(False).astype(bool)].copy()
    cnt["CT_top50_events"] = int(u.top50.sum())
    cnt["CT_top50_no_valid_trade"] = int((u.top50 & ~u.ts_valid.fillna(False).astype(bool)).sum())
    t1["state950"] = ses.reindex(t1.session.values).S950.values
    t1["tk"] = (t1.com & t1.take_e).to_numpy()
    t2, t3 = t1[t1.tk], t1[~t1.tk]
    cnt["CT3_by_reason"] = {"restricted_at_entry": int(t3.r_e.sum()), "no_reference": int((~t3.ref_ok).sum()),
                            "borrow_not_ok": int((t3.free_e & ~t3.bor).sum())}
    cnt["CT3_by_state"] = {k: int(v) for k, v in t3.state.value_counts().items()}
    for name, d, what in (("C-T1", t1, "KH-06 C1 form: top-50 RDN950, common, undated etb, old flag"),
                          ("C-T2", t2, "the same events that are common AND takeable at the entry"),
                          ("C-T3", t3, "the rows dropped (paper only, never takeable)")):
        count(f"{name}[{tag}]", kd(name), "trade form; cost levels and S950 states are splits of the row")
        for st_ in ("all", "up", "flat", "down"):
            dd = d if st_ == "all" else d[d.state950 == st_]
            for col, cl in (("ts_R_lr8", "LR8"), ("ts_R_strict", "LR8-strict"), ("ts_R_quote", "at the quote"),
                            ("ts_gross_R", "gross (no costs; for scale only)")):
                if st_ != "all" and cl not in ("LR8", "LR8-strict"):
                    continue
                x = trade_stats(dd, col, f"{name}[{tag}]", what=what, S950=st_, cost=cl)
                if len(dd):
                    x["stop_rate"] = float(dd.ts_stopped.astype(float).mean())
                    x["cost_lr8_bp"] = float(dd.cost_lr8_bp.mean())
                    x["cost_lr8_R"] = float(dd.cost_lr8_R.mean())
                    x["cost_strict_R"] = float(dd.cost_strict_R.mean())
                    x["cost_quote_R"] = float(dd.cost_quote_R.mean())
                    x["trades_per_session"] = len(dd) / len(S)
                trade.append(x)
    # M4: C-T2 - C-T1 per session (sessions where both have a trade)
    for col, cl in (("ts_R_lr8", "LR8"), ("ts_R_strict", "LR8-strict")):
        a = t1.groupby("session")[col].mean()
        b2 = t2.groupby("session")[col].mean()
        dlt = (b2 - a).dropna()
        x = sess_stats(dlt, f"M4[{tag}]", n_items=len(t1) - len(t2), unit="R per trade", cost=cl,
                       pooled=float(t2[col].mean() - t1[col].mean()) if len(t2) else np.nan,
                       what="C-T2 minus C-T1 per session (part of the trade rows; no verdict)")
        rows.append(x)

    # ---------------- C5 trip after entry ----------------
    tr = ((t2.t10 >= t2.m_e) & (t2.t10 <= t2.m_e + 89)).to_numpy()
    g = pd.Series(tr.astype(float)).groupby(t2.session.to_numpy())
    rows.append(sess_stats(100 * g.mean(), f"C5[{tag}]", n_items=len(t2), unit="points",
                           pooled=100 * float(tr.mean()) if len(t2) else np.nan,
                           what="share of C-T2 events whose name trips in entry..entry+89 min (held through)"))
    cnt["C5_trips"] = int(tr.sum())
    count(f"C5[{tag}]", kd("C5"), "descriptive")

    # ---------------- C6a-b, C7 passive-short bound (restriction only; borrow not used) ----------------
    if borrow_col is None or kinds.get("C6") != "skip":
        q = u[u.top50 & u.ref_ok & u.has_e & u.r_e.astype(bool)].copy()
        cnt["C6_restricted_top50"] = len(q)
        cnt["C6_sessions"] = int(q.session.nunique())
        cnt["C6_by_state"] = {k: int(v) for k, v in q.state.value_counts().items()}
        cnt["C6_by_class"] = {k: int(v) for k, v in q.cls3.value_counts().items()}
        q["f1"] = (q.c6_hi1 >= q.c6_thr).fillna(False)
        q["f15"] = q.c6_mfill15 >= 0
        for k, c, w in (("a", "f1", "1 minute"), ("b", "f15", "15 minutes")):
            v = 100 * q.groupby("session")[c].mean()
            rows.append(sess_stats(v, f"C6{k}[{tag}]", n_items=len(q), unit="points", pooled=100 * float(q[c].mean()),
                                   what=f"restricted top-50 names: resting sell at the entry bar's close traded "
                                        f"THROUGH by max(2c, 0.03%) within {w}"))
            count(f"C6{k}[{tag}]", kd("C6"), "descriptive bound; rule 26 fence: never an entry rule")
        q["left_fill"] = np.where(q.f15, (q.c_me - q.c6_lo_after_fill15) / q.atr14, np.nan)
        q["left_nofill"] = np.where(~q.f15, (q.c_me - q.lo_after_me90) / q.atr14, np.nan)
        cnt["C7_filled"] = int(q.f15.sum())
        cnt["C7_filled_no_bar_after"] = int((q.f15 & q.left_fill.isna()).sum())
        cnt["C7_unfilled"] = int((~q.f15).sum())
        cnt["C7_unfilled_no_bar_after"] = int((~q.f15 & q.left_nofill.isna()).sum())
        a, b2 = q.groupby("session").left_fill.mean(), q.groupby("session").left_nofill.mean()
        dlt = (a - b2).dropna()
        x = sess_stats(dlt, f"C7[{tag}]", n_items=len(q), unit="atr14",
                       pooled=float(q.left_fill.mean() - q.left_nofill.mean()),
                       what="fall left after the fill minute (filled in 15 min) minus fall left after the entry "
                            "minute (unfilled), from the resting price; sessions with both groups")
        x["level_filled"], x["level_unfilled"] = float(q.left_fill.mean()), float(q.left_nofill.mean())
        x["level_filled_session_mean"], x["level_unfilled_session_mean"] = float(a.mean()), float(b2.mean())
        rows.append(x)
        count(f"C7[{tag}]", kd("C6"), "descriptive bound")
    return {"rows": rows, "trade": trade, "counts": cnt}


def save(rows: list[dict], path: str) -> pd.DataFrame:
    t = pd.DataFrame(rows)
    with open(path, "w") as f:
        f.write("# " + HEAD + "\n")
        t.to_csv(f, index=False, float_format="%.5f")
    return t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--panel", default="/home/user/kh16-scratch/panel")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    nm, ses = load(a.panel)
    good = ses[(ses.block == "dev") & (ses.scored.astype(str) == "True")].index
    nm = nm[nm.session.isin(good)].reset_index(drop=True)
    print(f"DEV sessions {nm.session.nunique()}  U-liq rows {len(nm)}  (2-year history bars; bar study)")
    out = {}
    # pass 1 (PREREG 9): restriction-only C1 / funnel / C6 / C7, borrow ignored
    out["ronly"] = score_lane_c(nm, ses, None, "restriction only",
                                kinds={"C-T1": "dup", "C-T2": "dup", "C-T3": "dup", "C5": "dup"})
    # pass 2 (PREREG 9): trade rows and the borrow stage with the undated class-file flag
    out["etb"] = score_lane_c(nm, ses, "etb", "undated etb",
                              kinds={"C1": "stand-in", "C6": "skip"})
    # pass 3 (extra, post hoc): the 2026-10-07 snapshot applied backward
    ph = {k: "post hoc" for k in ("C1", "C2", "C3", "C4", "C-T1", "C-T2", "C-T3", "C5")}
    ph["C6"] = "skip"
    out["bw"] = score_lane_c(nm, ses, "bw_borrow_ok", "2026-10-07 snapshot backward", kinds=ph)
    rows = sum((o["rows"] for o in out.values()), [])
    trade = sum((o["trade"] for o in out.values()), [])
    R = save(rows, os.path.join(a.out, "dev_rows.csv"))
    T = save(trade, os.path.join(a.out, "dev_trade_rows.csv"))
    save(CONFIGS, os.path.join(a.out, "dev_configs.csv"))
    json.dump({"head": HEAD, "source": "bar study, 2-year history bars, DEV 280 sessions; rankers in-sample",
               "dev_bar": DEV_BAR, "counts": {k: o["counts"] for k, o in out.items()}},
              open(os.path.join(a.out, "dev_counts.json"), "w"), indent=1)
    pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400,
                  "display.float_format", lambda v: f"{v:.3f}")
    c1 = R[R.row == "C1[restriction only]"].iloc[0]
    print(f"\nC1 restriction-only MDE (2.49 x sd / sqrt(T)) = {c1.mde:.2f} points  (sd {c1.sd:.2f}, T {c1.sessions})")
    print(R[["row", "n", "sessions", "mean", "pooled", "wo_best", "wo_top2", "best_day_share", "day_t", "carry_t",
             "ci_lo", "ci_hi", "mde", "median"]].to_string(index=False))
    print(T[["row", "S950", "cost", "n", "sessions", "avg_R", "day_mean_R", "avg_R_wo_best", "avg_R_wo_top2",
             "best_day_share", "day_t", "carry_t", "stop_rate", "cost_lr8_bp", "cost_lr8_R"]].to_string(index=False))
    print(json.dumps({k: o["counts"] for k, o in out.items()}, indent=1))
    print("configurations:", pd.DataFrame(CONFIGS).kind.value_counts().to_dict())


if __name__ == "__main__":
    main()
