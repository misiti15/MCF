"""KH-02 HOLDOUT scorer: ONE run, the frozen configuration P0 only (FROZEN.md; PREREG.md sections 9-10).

Educational only - not financial advice.

Reads ONLY /home/user/kh02-scratch/{events,controls,catalogue,pool}_holdout.parquet (2026-10-06..12-24,
bar study on "Live session bars"; not Live trades) and the DEV reference analyst_a/results.json.
Costed numbers: engine "KH-02 bar-return event study with costs" (builder columns t1_*, cost_*); nothing
is re-simulated here. Statistics code is the same as code/analyst_a.py (stats / with_ctrl / capture).

Run-once: refuses to run when <out>/results.json already exists.

    python3 holdout.py --scratch /home/user/kh02-scratch --out <run folder>/holdout
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/MCF-research")
from mcf.analytics.robust import day_t  # noqa: E402

HS = ["5", "15", "30", "60", "close"]
CLASSES = ["EARN", "MNA", "OFFER", "FDA", "LEGAL", "ANALYST", "DEAL", "OTHER"]
K_TESTS = 1                                              # P0 only (no DEV finalist)
T_BAR = max(1.5, math.sqrt(2 * math.log(K_TESTS)))       # = 1.50
DEV_P0_EXCESS = -0.0003                                  # FROZEN.md section 5 (day mean, ATR units)


def guard(path: str) -> str:
    assert os.path.basename(path).endswith("_holdout.parquet"), path
    return path


def stats(df: pd.DataFrame, col: str) -> dict:
    """Same as analyst_a.stats: per-session mean -> mean over sessions + day-clustered t; per-event average,
    average without the best / top 2 sessions (by session total) and the best session's share of the total."""
    df = df[df[col].notna()]
    if len(df) == 0:
        return {"n": 0, "sessions": 0}
    g = df.groupby("session")[col].agg(["sum", "count", "mean"])
    n, T = int(g["count"].sum()), int(len(g))
    tot = float(g["sum"].sum())
    srt = g.sort_values("sum", ascending=False)

    def wo(k):
        r = srt.iloc[k:]
        return float(r["sum"].sum() / r["count"].sum()) if len(r) and r["count"].sum() else None

    return {"n": n, "sessions": T, "day_mean": float(g["mean"].mean()), "day_t": float(day_t(g["mean"].tolist())),
            "avg": tot / n, "wo_best": wo(1), "wo_top2": wo(2),
            "best_share": float(srt["sum"].iloc[0] / tot) if tot > 0 else None,
            "best_day": str(srt.index[0]), "sd_day": float(g["mean"].std(ddof=1)) if T > 1 else None,
            "share_days_positive": float((g["mean"] > 0).mean())}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default="/home/user/kh02-scratch")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res_path = f"{a.out}/results.json"
    assert not os.path.exists(res_path), "holdout already scored: one run only"
    os.makedirs(a.out, exist_ok=True)
    S = a.scratch
    here = os.path.dirname(os.path.abspath(__file__))
    dev = json.load(open(f"{here}/../analyst_a/results.json"))
    sha = hashlib.sha256(open(__file__, "rb").read()).hexdigest()

    ev = pd.read_parquet(guard(f"{S}/events_holdout.parquet"))
    ct = pd.read_parquet(guard(f"{S}/controls_holdout.parquet"))
    assert set(ev.split) == {"holdout"} and set(ct.split) == {"holdout"}
    assert ev.session.min() >= "2026-10-06" and ct.session.min() >= "2026-10-06"

    ocols = [f"{p}_{h}" for h in HS for p in ("adj_atr", "raw_atr", "adj", "raw", "t1_R", "t1_gross_R", "t1_stopped")]

    def ctrl_mean(variant: str, delay: int) -> pd.DataFrame:
        c = ct[(ct.variant == variant) & (ct.delay == delay)]
        m = c.groupby("event_id")[ocols + ["absX", "atr_pct", "dv_med20", "p_dec"]].mean()
        m.columns = ["c_" + x for x in m.columns]
        m["c_n"] = c.groupby("event_id").size()
        return m

    def with_ctrl(e: pd.DataFrame, variant: str = "P", delay: int = 0) -> pd.DataFrame:
        d = e[e.delay == delay].merge(ctrl_mean(variant, delay), left_on="event_id", right_index=True, how="inner")
        for h in HS:
            d[f"e_{h}"] = d[f"adj_atr_{h}"] - d[f"c_adj_atr_{h}"]
            d[f"net_bp_{h}"] = d[f"raw_{h}"] * 1e4 - d["cost_strict_bp"]
            d[f"net_lr8_bp_{h}"] = d[f"raw_{h}"] * 1e4 - d["cost_lr8_bp"]
            d[f"raw_bp_{h}"] = d[f"raw_{h}"] * 1e4
            d[f"e_bp_{h}"] = (d[f"adj_{h}"] - d[f"c_adj_{h}"]) * 1e4
            d[f"c_raw_bp_{h}"] = d[f"c_raw_{h}"] * 1e4
            d[f"t1_diff_{h}"] = d[f"t1_R_{h}"] - d[f"c_t1_R_{h}"]
        return d

    def cell(d: pd.DataFrame, h: str, name: str) -> dict:
        r = stats(d, f"e_{h}")
        r["name"], r["h"] = name, h
        if r["n"]:
            r["event_adj"] = stats(d, f"adj_atr_{h}")
            r["ctrl_adj"] = stats(d, f"c_adj_atr_{h}")
            r["e_bp"] = stats(d, f"e_bp_{h}")["day_mean"]
            r["raw_bp"] = stats(d, f"raw_bp_{h}")
            r["ctrl_raw_bp"] = stats(d, f"c_raw_bp_{h}")["day_mean"]
            r["net_bp"] = stats(d, f"net_bp_{h}")              # event raw carry minus LR8-strict
            r["net_lr8_bp"] = stats(d, f"net_lr8_bp_{h}")
            r["cost_strict_bp"] = float(d.cost_strict_bp.mean())
            r["cost_strict_R"] = float(d.cost_strict_R.mean())
            r["cost_lr8_bp"] = float(d.cost_lr8_bp.mean())
            r["cost_lr8_R"] = float(d.cost_lr8_R.mean())
            r["t1"] = stats(d, f"t1_R_{h}")
            r["t1_gross"] = stats(d, f"t1_gross_R_{h}")
            r["t1_ctrl"] = stats(d, f"c_t1_R_{h}")
            r["t1_ctrl_gross"] = stats(d, f"c_t1_gross_R_{h}")["day_mean"]
            r["t1_diff"] = stats(d, f"t1_diff_{h}")
            r["t1_stop_rate"] = float(d[f"t1_stopped_{h}"].mean())
            r["t1_ctrl_stop_rate"] = float(d[f"c_t1_stopped_{h}"].mean())
            r["symbols"] = int(d.symbol.nunique())
        return r

    out: dict = {"script_sha256": sha, "t_bar": T_BAR, "k_tests": K_TESTS,
                 "sessions_in_file": int(ev.session.nunique()),
                 "session_range": [str(ev.session.min()), str(ev.session.max())]}

    # ---------------------------------------------------------------- P0 (the one test)
    base = with_ctrl(ev[~ev.is_earn])
    p0 = base[base.absX >= 0.10]
    P0 = cell(p0, "60", "P0 ALL|>=0.10|60")
    n_all = int(((ev.delay == 0) & ~ev.is_earn & (ev.absX >= 0.10)).sum())
    out["counts"] = {"non_earn_ge010_all": n_all, "p0_events": int(len(p0)),
                     "unmatched_share": 1 - len(p0) / n_all, "mean_ctrl_per_event": float(p0.c_n.mean()),
                     "p0_symbols": int(p0.symbol.nunique())}
    out["P0"] = P0

    # ---------------------------------------------------------------- descriptive D1-D17 (no gate)
    desc = []
    for i, c in enumerate(CLASSES, 1):
        desc.append(cell(p0[p0.hclass == c], "60", f"D{i} class {c}"))
    desc.append(cell(p0, "5", "D9 h=5min"))
    desc.append(cell(p0[p0.side > 0], "60", "D10 long (up-move) events"))
    desc.append(cell(p0[p0.side < 0], "60", "D11 short (down-move) events"))
    desc.append(cell(p0[(p0.side < 0) & p0.etb], "60", "D12 short events, ETB names"))
    desc.append(cell(base[base.absX < 0.10], "60", "D13 headline only |X|<0.10"))
    d14 = with_ctrl(ev[~ev.is_earn], "D14", 0)
    desc.append(cell(d14[d14.absX >= 0.10], "60", "D14 volume-matched control"))
    d15 = with_ctrl(ev[ev.is_earn])
    desc.append(cell(d15[d15.absX >= 0.10], "60", "D15 earnings symbol-sessions"))
    d16 = with_ctrl(ev[~ev.is_earn], "P", 5)
    D16 = cell(d16[d16.absX >= 0.10], "60", "D16 decision delayed 5 min")
    desc.append(D16)
    desc.append(cell(p0[p0.fresh_share >= 0.5], "60", "D17a fresh >= 50% in last 10 min"))
    desc.append(cell(p0[p0.fresh_share < 0.5], "60", "D17b fresh < 50%"))
    out["desc"] = desc

    # ---------------------------------------------------------------- PREREG section 10 conditions
    pos = lambda v: v is not None and v > 0                     # noqa: E731
    c1_ = bool(P0["day_mean"] > 0 and P0["day_t"] >= T_BAR)
    c2_ = bool(pos(P0["wo_best"]) and pos(P0["wo_top2"]) and P0["best_share"] is not None and P0["best_share"] < 0.5)
    c3_ = bool(P0["net_bp"]["day_mean"] > 0 and pos(P0["net_bp"]["wo_best"])
               and P0["t1"]["avg"] > 0 and P0["t1"]["day_mean"] > 0 and pos(P0["t1"]["wo_best"]))
    same_sign = bool(np.sign(P0["day_mean"]) == np.sign(DEV_P0_EXCESS))
    c4_ = bool(same_sign and P0["n"] >= 100 and P0["sessions"] >= 30)
    c5_ = bool(D16["n"] and D16["day_mean"] > 0)
    infra = bool(P0["sessions"] < 30 or out["counts"]["unmatched_share"] > 0.30)
    if infra:
        verdict = "INFRA"
    elif c1_ and c2_ and c3_ and c4_ and c5_:
        verdict = "PASS"
    elif (c1_ and c2_ and c4_) or (P0["day_mean"] > 0 and P0["day_t"] >= 1.5):
        verdict = "PROMISING"
    else:
        verdict = "FAIL"
    out["conditions"] = {"1_excess_pos_t_ge_bar": c1_, "2_wo_best_top2_share": c2_, "3_after_cost_and_T1": c3_,
                         "4_same_sign_and_size": c4_, "4a_same_sign_as_dev": same_sign,
                         "4b_n_ge_100_sessions_ge_30": bool(P0["n"] >= 100 and P0["sessions"] >= 30),
                         "5_D16_still_positive": c5_, "infra": infra, "verdict": verdict}

    # stamp / concentration facts on P0 (no new configuration)
    sym = p0.groupby("symbol").e_60.sum().sort_values(ascending=False)
    out["concentration"] = {"total_e60": float(p0.e_60.sum()), "top5_symbols": sym.head(5).round(3).to_dict(),
                            "sum_abs": float(sym.abs().sum())}
    out["stamp"] = {"pre_stamp_share_median": float((p0.D / p0.X).median()),
                    "share_X_mostly_before_stamp": float(((p0.D / p0.X) >= 0.5).mean())}
    out["matching"] = {k: [float(p0[k].mean()), float(p0["c_" + k].mean())] for k in
                       ("absX", "atr_pct", "dv_med20", "p_dec")}
    out["batch_share"] = {"14:00": float(((p0.m_s >= 265) & (p0.m_s < 330)).mean()),
                          "11:00": float(((p0.m_s >= 85) & (p0.m_s < 115)).mean())}

    # ---------------------------------------------------------------- capture C1 / C2 (as analyst_a section 4)
    cat = pd.read_parquet(guard(f"{S}/catalogue_holdout.parquet"))
    cat["sgn"] = np.where(cat.side == "long", 1.0, -1.0)
    e0 = ev[(ev.delay == 0) & ~ev.is_earn][["session", "symbol", "m_d", "p_dec", "atr14", "side", "absX"]]
    e0 = e0.rename(columns={"side": "ev_side", "atr14": "ev_atr"})
    j = cat.merge(e0, on=["session", "symbol"], how="left")
    j["has_ev"] = j.m_d.notna()
    left = j.sgn * (j.ext_px - j.p_dec) / j.ev_atr
    j["flag"] = j.has_ev & (j.m_d < j.m_ext) & (left >= 0.5 * j.move_atr)
    j["flag_dir"] = j.flag & (j.absX >= 0.10) & (j.ev_side == j.sgn)

    def c1(d, col):
        top = d[d.top25].groupby("session")[col].agg(["sum", "mean"])
        allr = d.groupby("session")[col].mean()
        diff = top["mean"] - allr
        return {"flagged_per_session": float(top["sum"].mean()),
                "names_per_session": float(d[d.top25].groupby("session").size().mean()),
                "recall": float(top["mean"].mean()), "base_rate_all_ranked": float(allr.mean()),
                "lift": float(top["mean"].mean() / allr.mean()) if allr.mean() > 0 else None,
                "diff_day_t": float(day_t(diff.tolist())), "sessions": int(len(top)),
                "sessions_with_any_flag": int((top["sum"] > 0).sum())}
    cap = {"C1": {"any_event_all_names": c1(j, "flag"), "dir_matched_all_names": c1(j, "flag_dir"),
                  "had_first_headline_any_time": c1(j, "has_ev")},
           "catalogue_timing": {"median_m_dec": float(cat[cat.top25].m_dec.median()),
                                "share_decided_before_11:00": float((cat[cat.top25].m_dec < 90).mean())}}

    thr = cat.groupby(["session", "side"]).thr25.first().unstack()
    pool = pd.read_parquet(guard(f"{S}/pool_holdout.parquet"),
                           columns=["session", "symbol", "m_d", "in_cat", "n_tag_day", "feed_cov", "is_earn",
                                    "fwd90_up_atr", "fwd90_dn_atr", "absX"])

    def label(d):
        return ((d.fwd90_up_atr >= d.session.map(thr["long"])) | (d.fwd90_dn_atr >= d.session.map(thr["short"]))).astype(float)

    pool = pool[pool.in_cat & (pool.n_tag_day == 0) & pool.feed_cov & ~pool.is_earn].copy()
    pool["lab"] = label(pool)
    evc = ev[(ev.delay == 0) & ~ev.is_earn & ev.in_cat].copy()
    evc["lab"] = label(evc)
    basewin = pool.groupby(["session", "m_d"]).lab.mean().rename("base").reset_index()
    basewin_b = pool[pool.absX >= 0.10].groupby(["session", "m_d"]).lab.mean().rename("base_mv").reset_index()
    cP0 = ct[(ct.variant == "P") & (ct.delay == 0)].copy()
    cP0["lab"] = label(cP0)
    cl = cP0.groupby("event_id").lab.mean().rename("ctrl_lab")

    def c2(d):
        d = d.merge(basewin, on=["session", "m_d"], how="left").merge(basewin_b, on=["session", "m_d"], how="left")
        d = d.merge(cl, left_on="event_id", right_index=True, how="left")
        g = d.groupby("session").agg(prec=("lab", "mean"), base=("base", "mean"), base_mv=("base_mv", "mean"),
                                     ctrl=("ctrl_lab", "mean"), n=("lab", "size"))
        return {"n": int(len(d)), "sessions": int(len(g)), "label1_events": int(d.lab.sum()),
                "precision": float(g.prec.mean()),
                "base_rate_no_news_same_minute": float(g.base.mean()),
                "base_rate_no_news_same_minute_moved_0.10": float(g.base_mv.mean()),
                "matched_controls": float(g.ctrl.mean()),
                "lift_ratio_of_means": float(g.prec.mean() / g.base.mean()) if g.base.mean() > 0 else None,
                "diff_vs_base_day_t": float(day_t((g.prec - g.base).dropna().tolist())),
                "diff_vs_base_mv_day_t": float(day_t((g.prec - g.base_mv).dropna().tolist())),
                "diff_vs_ctrl": float((g.prec - g.ctrl).mean()),
                "diff_vs_ctrl_day_t": float(day_t((g.prec - g.ctrl).dropna().tolist())),
                "t1_R_60": stats(d, "t1_R_60"), "t1_gross_R_60": stats(d, "t1_gross_R_60"),
                "cost_strict_R": float(d.cost_strict_R.mean()), "cost_strict_bp": float(d.cost_strict_bp.mean())}
    cap["C2"] = {"headline_only_lt_0.10": c2(evc[evc.absX < 0.10]), "moved_ge_0.10": c2(evc[evc.absX >= 0.10])}
    out["capture"] = cap
    out["dev_ref"] = {"P0": next(g for g in dev["grid"] if g["name"] == "ALL|>=0.10|60"),
                      "desc": dev["desc"], "t1": dev["t1"], "capture": dev["capture"]}

    json.dump(out, open(res_path, "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in out.items() if k != "dev_ref"}, indent=1, default=str))


if __name__ == "__main__":
    main()
