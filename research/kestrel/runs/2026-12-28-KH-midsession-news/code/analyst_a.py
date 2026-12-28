"""KH-02 analyst A (primary test): news events vs matched no-news controls, DEVELOPMENT block only.

Educational only - not financial advice.

Reads ONLY /home/user/kh02-scratch/*_dev.parquet (events, controls, catalogue, pool). Never opens a holdout or
combined file. Bar study on "2-year history bars" (DEV 2026-05-13..09-30); not Live trades.
Costed numbers: engine "KH-02 bar-return event study with costs" (builder columns t1_*, cost_*), nothing re-simulated.

    python3 analyst_a.py --scratch /home/user/kh02-scratch --out <run folder>/analyst_a

Order of work (PREREG section 10): the minimum detectable effect is computed from control-vs-control placebo
pairs and written BEFORE any event mean is computed.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/MCF-research")
from mcf.analytics.robust import day_t  # noqa: E402

HS = ["5", "15", "30", "60", "close"]
HARD = {"EARN", "MNA", "OFFER", "FDA", "LEGAL", "DEAL"}
CLASSES = ["EARN", "MNA", "OFFER", "FDA", "LEGAL", "ANALYST", "DEAL", "OTHER"]
T_BAR = math.sqrt(2 * math.log(24))
CONFIGS: list[dict] = []          # every configuration scored, in order


def guard(path: str) -> str:
    b = os.path.basename(path)
    assert b.endswith("_dev.parquet"), f"refusing to open non-dev file {b}"
    return path


def stats(df: pd.DataFrame, col: str) -> dict:
    """Per-session mean -> mean over sessions + day-clustered t (the PREREG statistic), plus the per-event
    average, the average without the best / top 2 sessions (by session total, mcf.analytics.robust convention)
    and the best session's share of the total."""
    if len(df) == 0:
        return {"n": 0, "sessions": 0}
    g = df.groupby("session")[col].agg(["sum", "count", "mean"])
    n, T = int(g["count"].sum()), int(len(g))
    tot = float(g["sum"].sum())
    srt = g.sort_values("sum", ascending=False)

    def wo(k):
        r = srt.iloc[k:]
        return float(r["sum"].sum() / r["count"].sum()) if len(r) and r["count"].sum() else None

    sm = g["mean"].sort_values(ascending=False)
    return {
        "n": n, "sessions": T,
        "day_mean": float(g["mean"].mean()),                 # mean of per-session means
        "day_t": float(day_t(g["mean"].tolist())),
        "avg": tot / n,                                      # per-event average
        "wo_best": wo(1), "wo_top2": wo(2),
        "day_mean_wo_top2": float(sm.iloc[2:].mean()) if T > 2 else None,
        "best_share": float(srt["sum"].iloc[0] / tot) if tot > 0 else None,
        "best_day": str(srt.index[0]),
        "sd_day": float(g["mean"].std(ddof=1)) if T > 1 else None,
    }


def log(kind: str, name: str, res: dict, **kw) -> dict:
    row = {"k": len(CONFIGS) + 1, "kind": kind, "name": name, **kw, **res}
    CONFIGS.append(row)
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scratch", default="/home/user/kh02-scratch")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    S = a.scratch

    ev = pd.read_parquet(guard(f"{S}/events_dev.parquet"))
    ct = pd.read_parquet(guard(f"{S}/controls_dev.parquet"))
    assert set(ev.split) == {"dev"} and set(ct.split) == {"dev"}
    assert ev.session.max() <= "2026-09-30" and ct.session.max() <= "2026-09-30"
    T_all = ev.session.nunique()

    ocols = [f"{p}_{h}" for h in HS for p in ("adj_atr", "raw_atr", "adj", "raw", "t1_R", "t1_gross_R", "t1_stopped")]

    def ctrl_mean(variant: str, delay: int) -> pd.DataFrame:
        c = ct[(ct.variant == variant) & (ct.delay == delay)]
        m = c.groupby("event_id")[ocols + ["absX", "atr_pct", "dv_med20", "p_dec", "turnover", "m_ent"]].mean()
        m.columns = ["c_" + x for x in m.columns]
        m["c_n"] = c.groupby("event_id").size()
        return m

    def with_ctrl(e: pd.DataFrame, variant: str = "P", delay: int = 0) -> pd.DataFrame:
        d = e[e.delay == delay].merge(ctrl_mean(variant, delay), left_on="event_id", right_index=True, how="inner")
        for h in HS:
            d[f"e_{h}"] = d[f"adj_atr_{h}"] - d[f"c_adj_atr_{h}"]
            d[f"net_atr_{h}"] = d[f"raw_atr_{h}"] - d["cost_strict_atr"]
            d[f"net_bp_{h}"] = d[f"raw_{h}"] * 1e4 - d["cost_strict_bp"]
            d[f"net_lr8_bp_{h}"] = d[f"raw_{h}"] * 1e4 - d["cost_lr8_bp"]
            d[f"raw_bp_{h}"] = d[f"raw_{h}"] * 1e4
            d[f"adj_bp_{h}"] = d[f"adj_{h}"] * 1e4
            d[f"e_bp_{h}"] = (d[f"adj_{h}"] - d[f"c_adj_{h}"]) * 1e4
            d[f"c_net_R_{h}"] = d[f"c_t1_R_{h}"]
        return d

    base = with_ctrl(ev[~ev.is_earn])                    # non-earnings, >= 1 primary control, delay 0
    p0 = base[base.absX >= 0.10]
    out: dict = {"dev_sessions": T_all, "t_bar": T_BAR}

    # ------------------------------------------------------------------ 1. MDE (before any event mean)
    cP = ct[(ct.variant == "P") & (ct.delay == 0) & ct.event_id.isin(p0.event_id)]
    lead = cP[cP.ctrl_rank == 1].set_index("event_id")
    rest = cP[cP.ctrl_rank > 1].groupby("event_id")[[f"adj_atr_{h}" for h in HS]].mean()
    pl = lead.join(rest, rsuffix="_rest", how="inner")
    mde = {}
    med_atr_bp = float((1e4 / p0.px_atr).median())       # 1 ATR in bp of price, median P0 event
    cost_atr = float(p0.cost_strict_atr.mean())
    for h in HS:
        pl[f"pe_{h}"] = pl[f"adj_atr_{h}"] - pl[f"adj_atr_{h}_rest"]
        g = pl.groupby("session")[f"pe_{h}"].mean()
        sd = float(g.std(ddof=1))
        m = 2.49 * sd / math.sqrt(len(g))
        mde[h] = {"placebo_pairs": int(len(pl)), "sessions": int(len(g)), "sd_day_placebo": sd,
                  "mde_atr": m, "mde_bp": m * med_atr_bp, "mde_R": m / 0.25,
                  "placebo_mean": float(g.mean()), "placebo_day_t": float(day_t(g.tolist()))}
    out["mde"] = {"by_h": mde, "atr_in_bp_median": med_atr_bp,
                  "cost_strict_atr_mean": cost_atr, "cost_strict_atr_median": float(p0.cost_strict_atr.median()),
                  "cost_strict_bp_mean": float(p0.cost_strict_bp.mean()),
                  "cost_strict_bp_median": float(p0.cost_strict_bp.median()),
                  "cost_strict_R_mean": float(p0.cost_strict_R.mean()),
                  "cost_strict_R_median": float(p0.cost_strict_R.median()),
                  "cost_lr8_bp_mean": float(p0.cost_lr8_bp.mean()), "cost_lr8_R_mean": float(p0.cost_lr8_R.mean()),
                  "cost_lr8_atr_mean": float(p0.cost_lr8_atr.mean()),
                  "spread_proxy_bp_median": float(p0.spread_proxy_bp.median()),
                  "underpowered_60": bool(mde["60"]["mde_atr"] > 2 * cost_atr)}
    json.dump(out, open(f"{a.out}/mde_first.json", "w"), indent=1)
    print("MDE written first:", json.dumps(out["mde"]["by_h"]["60"]), "cost_atr", cost_atr)

    # ------------------------------------------------------------------ 2. the 24 primary cells
    def cls(d, cs):
        if cs == "ALL":
            return d
        if cs == "HARD":
            return d[d.hclass.isin(HARD)]
        return d[d.hclass == cs]

    def cell(d: pd.DataFrame, h: str, kind: str, name: str, **kw) -> dict:
        r = stats(d, f"e_{h}")
        if r["n"]:
            r["event_adj"] = stats(d, f"adj_atr_{h}")["day_mean"]
            r["ctrl_adj"] = stats(d, f"c_adj_atr_{h}")["day_mean"]
            r["e_bp"] = stats(d, f"e_bp_{h}")["day_mean"]
            r["raw_bp"] = stats(d, f"raw_bp_{h}")
            r["net_bp"] = stats(d, f"net_bp_{h}")          # event raw carry minus LR8-strict
            r["net_lr8_bp"] = stats(d, f"net_lr8_bp_{h}")["day_mean"]
            r["net_atr"] = stats(d, f"net_atr_{h}")["day_mean"]
            r["cost_strict_bp"] = float(d.cost_strict_bp.mean())
            r["cost_strict_R"] = float(d.cost_strict_R.mean())
            r["t1"] = stats(d, f"t1_R_{h}")
            r["t1_gross"] = stats(d, f"t1_gross_R_{h}")["day_mean"]
            r["t1_stop_rate"] = float(d[f"t1_stopped_{h}"].mean())
            r["t1_ctrl"] = stats(d, f"c_t1_R_{h}")["day_mean"]
            r["symbols"] = int(d.symbol.nunique())
        return log(kind, name, r, h=h, **kw)

    grid = []
    for cs in ("ALL", "HARD", "ANALYST"):
        for size in (0.10, 0.20):
            for h in ("15", "30", "60", "close"):
                d = cls(base[base.absX >= size], cs)
                r = cell(d, h, "primary", f"{cs}|>={size:.2f}|{h}", cls=cs, size=size)
                r["dev_pass"] = bool(r["n"] >= 150 and r["sessions"] >= 40 and r["day_t"] >= T_BAR
                                     and (r["wo_top2"] or 0) > 0 and r["best_share"] is not None
                                     and r["best_share"] < 0.5)
                grid.append(r)
    out["grid"] = grid

    # ------------------------------------------------------------------ 3. descriptive D1-D17
    desc = []
    for i, c in enumerate(CLASSES, 1):
        desc.append(cell(cls(p0, c), "60", "descriptive", f"D{i} class {c}"))
    desc.append(cell(p0, "5", "descriptive", "D9 h=5min"))
    desc.append(cell(p0[p0.side > 0], "60", "descriptive", "D10 long (up-move) events"))
    desc.append(cell(p0[p0.side < 0], "60", "descriptive", "D11 short (down-move) events"))
    desc.append(cell(p0[(p0.side < 0) & p0.etb], "60", "descriptive", "D12 short events, ETB names"))
    desc.append(cell(base[base.absX < 0.10], "60", "descriptive", "D13 headline only |X|<0.10"))
    d14 = with_ctrl(ev[~ev.is_earn], "D14", 0)
    desc.append(cell(d14[d14.absX >= 0.10], "60", "descriptive", "D14 volume-matched control"))
    d15 = with_ctrl(ev[ev.is_earn])
    desc.append(cell(d15[d15.absX >= 0.10], "60", "descriptive", "D15 earnings symbol-sessions"))
    d16 = with_ctrl(ev[~ev.is_earn], "P", 5)
    d16 = d16[d16.absX >= 0.10]
    desc.append(cell(d16, "60", "descriptive", "D16 decision delayed 5 min"))
    desc.append(cell(p0[p0.fresh_share >= 0.5], "60", "descriptive", "D17a fresh >= 50% in last 10 min"))
    desc.append(cell(p0[p0.fresh_share < 0.5], "60", "descriptive", "D17b fresh < 50%"))
    CONFIGS[-1]["counts_as"] = "same configuration as D17a (one split)"
    out["desc"] = desc

    # T1 (1 configuration): P0 events, 60-minute time exit, with controls as reference
    t1 = {"events_net": stats(p0, "t1_R_60"), "events_gross": stats(p0, "t1_gross_R_60"),
          "controls_net": stats(p0, "c_t1_R_60"), "controls_gross": stats(p0, "c_t1_gross_R_60"),
          "stop_rate_events": float(p0.t1_stopped_60.mean()),
          "stop_rate_controls": float(p0.c_t1_stopped_60.mean()),
          "cost_strict_R_mean": float(p0.cost_strict_R.mean()),
          "cost_strict_bp_mean": float(p0.cost_strict_bp.mean())}
    p0 = p0.assign(t1_diff=p0.t1_R_60 - p0.c_t1_R_60)
    t1["event_minus_control_net"] = stats(p0, "t1_diff")
    log("trade form", "T1 on P0", t1["events_net"])
    out["t1"] = t1

    # ------------------------------------------------------------------ 4. capture C1 / C2
    cat = pd.read_parquet(guard(f"{S}/catalogue_dev.parquet"))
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
        diff = (top["mean"] - allr)
        return {"flagged_per_session": float(top["sum"].mean()), "names_per_session": float(d[d.top25].groupby("session").size().mean()),
                "recall": float(top["mean"].mean()), "base_rate_all_ranked": float(allr.mean()),
                "lift": float(top["mean"].mean() / allr.mean()) if allr.mean() > 0 else None,
                "diff_day_t": float(day_t(diff.tolist())), "sessions": int(len(top)),
                "sessions_with_any_flag": int((top["sum"] > 0).sum())}
    cap = {"C1": {
        "any_event_all_names": c1(j, "flag"), "dir_matched_all_names": c1(j, "flag_dir"),
        "had_first_headline_any_time": c1(j, "has_ev"),
        "any_event_lab_names": c1(j[j.in_u_static], "flag"), "dir_matched_lab_names": c1(j[j.in_u_static], "flag_dir")}}
    log("capture", "C1 recall", {"n": int(j.top25.sum()), "sessions": int(j.session.nunique()),
                                 "day_mean": cap["C1"]["any_event_all_names"]["recall"]})

    thr = cat.groupby(["session", "side"]).thr25.first().unstack()
    pool = pd.read_parquet(guard(f"{S}/pool_dev.parquet"),
                           columns=["session", "symbol", "m_d", "in_cat", "n_tag_day", "feed_cov", "is_earn",
                                    "fwd90_up_atr", "fwd90_dn_atr", "absX"])

    def label(d):
        tl = d.session.map(thr["long"])
        ts = d.session.map(thr["short"])
        return ((d.fwd90_up_atr >= tl) | (d.fwd90_dn_atr >= ts)).astype(float)

    pool = pool[pool.in_cat & (pool.n_tag_day == 0) & pool.feed_cov & ~pool.is_earn].copy()
    pool["lab"] = label(pool)
    evc = ev[(ev.delay == 0) & ~ev.is_earn & ev.in_cat].copy()
    evc["lab"] = label(evc)
    basewin = pool.groupby(["session", "m_d"]).lab.mean().rename("base").reset_index()
    basewin_b = pool[pool.absX >= 0.10].groupby(["session", "m_d"]).lab.mean().rename("base_mv").reset_index()
    cP0 = ct[(ct.variant == "P") & (ct.delay == 0)].copy()
    cP0["lab"] = label(cP0)
    cl = cP0.groupby("event_id").lab.mean().rename("ctrl_lab")

    def c2(d, name):
        d = d.merge(basewin, on=["session", "m_d"], how="left").merge(basewin_b, on=["session", "m_d"], how="left")
        d = d.merge(cl, left_on="event_id", right_index=True, how="left")
        g = d.groupby("session").agg(prec=("lab", "mean"), base=("base", "mean"), base_mv=("base_mv", "mean"),
                                     ctrl=("ctrl_lab", "mean"), n=("lab", "size"))
        ratio = (g.prec / g.base).replace([np.inf, -np.inf], np.nan).dropna()
        r = {"n": int(len(d)), "sessions": int(len(g)), "precision": float(g.prec.mean()),
             "base_rate_no_news_same_minute": float(g.base.mean()),
             "base_rate_no_news_same_minute_moved_0.10": float(g.base_mv.mean()),
             "matched_controls": float(g.ctrl.mean()),
             "lift_ratio_of_means": float(g.prec.mean() / g.base.mean()),
             "lift_per_session_mean": float(ratio.mean()), "lift_minus_1_day_t": float(day_t((ratio - 1).tolist())),
             "diff_vs_base_day_t": float(day_t((g.prec - g.base).tolist())),
             "diff_vs_ctrl": float((g.prec - g.ctrl).mean()),
             "diff_vs_ctrl_day_t": float(day_t((g.prec - g.ctrl).dropna().tolist())),
             "t1_R_60": stats(d, "t1_R_60"), "t1_gross_R_60": stats(d, "t1_gross_R_60")["day_mean"]}
        flg = d[d.lab == 1]
        r["t1_R_60_on_label1_HINDSIGHT"] = stats(flg, "t1_R_60") if len(flg) else None
        return r
    cap["C2"] = {"headline_only_lt_0.10": c2(evc[evc.absX < 0.10], "ho"),
                 "moved_ge_0.10": c2(evc[evc.absX >= 0.10], "mv")}
    log("capture", "C2 precision", {"n": cap["C2"]["moved_ge_0.10"]["n"], "sessions": cap["C2"]["moved_ge_0.10"]["sessions"],
                                    "day_mean": cap["C2"]["moved_ge_0.10"]["precision"]})
    out["capture"] = cap
    n_prereg = len(CONFIGS) - 1                       # D17 a/b is one PREREG configuration
    assert n_prereg == 44, n_prereg

    # ------------------------------------------------------------------ 5. exploratory, not counted toward a pass
    expl = []
    expl.append(cell(p0[p0.absX < 0.20], "60", "exploratory", "X1 size bucket S1 0.10-0.20"))
    bat = {"10:00-10:30": (25, 85), "11:00": (85, 115), "11:30-13:30": (115, 265), "14:00-14:30": (265, 330)}
    for nm, (lo, hi) in bat.items():
        expl.append(cell(p0[(p0.m_s >= lo) & (p0.m_s < hi)], "60", "exploratory", f"X2 batch {nm}"))
    s4 = with_ctrl(ev[~ev.is_earn], "S4", 0)
    expl.append(cell(s4[s4.absX >= 0.10], "60", "exploratory", "X3 controls = no item up to decision (skeptic 4)"))
    expl.append(cell(p0[p0.c_n >= 3], "60", "exploratory", "X4 P0 with >= 3 controls"))
    pm = p0.assign(**{f"e_{h}": p0[f"adj_atr_{h}"].clip(-3, 3) - p0[f"c_adj_atr_{h}"].clip(-3, 3) for h in HS})
    expl.append(cell(pm, "60", "exploratory", "X5 P0 outcomes clipped at +-3 ATR"))
    expl.append(cell(p0[p0.side > 0], "close", "exploratory", "X6 long events to CLOSE"))
    expl.append(cell(p0[p0.side < 0], "close", "exploratory", "X7 short events to CLOSE"))
    out["expl"] = expl

    # placebo, matching quality, concentration (skeptic 5 / 8) - no new configuration
    out["matching"] = {k: [float(p0[k].mean()), float(p0["c_" + k].mean())] for k in
                       ("absX", "atr_pct", "dv_med20", "p_dec", "turnover", "m_ent")}
    out["matching"]["median_turnover"] = [float(p0.turnover.median()), float(p0.c_turnover.median())]
    out["matching"]["mean_ctrl_per_event"] = float(p0.c_n.mean())
    sym = p0.groupby("symbol").e_60.sum().sort_values(ascending=False)
    out["concentration"] = {"total_e60": float(p0.e_60.sum()), "top5_symbols": sym.head(5).round(3).to_dict(),
                            "bottom5_symbols": sym.tail(5).round(3).to_dict(),
                            "sum_abs": float(sym.abs().sum())}
    dd = p0.groupby("session").e_60.agg(["mean", "sum", "count"])
    out["p0_days"] = {"best3": dd.sort_values("sum", ascending=False).head(3).round(4).reset_index().values.tolist(),
                      "worst3": dd.sort_values("sum").head(3).round(4).reset_index().values.tolist(),
                      "share_days_positive": float((dd["mean"] > 0).mean()),
                      "median_day_mean": float(dd["mean"].median())}
    half = sorted(p0.session.unique())
    cut = half[len(half) // 2]
    out["p0_halves"] = {"first": stats(p0[p0.session < cut], "e_60"), "second": stats(p0[p0.session >= cut], "e_60"),
                        "cut": cut}
    out["stamp"] = {"pre_stamp_share_median": float((p0.D / p0.X).median()),
                    "share_X_mostly_before_stamp": float(((p0.D / p0.X) >= 0.5).mean())}
    out["counts"] = {"p0_events": int(len(p0)), "p0_sessions": int(p0.session.nunique()),
                     "p0_symbols": int(p0.symbol.nunique()),
                     "non_earn_ge010_all": int(((ev.delay == 0) & ~ev.is_earn & (ev.absX >= 0.10)).sum()),
                     "unmatched_share": float(1 - len(p0) / ((ev.delay == 0) & ~ev.is_earn & (ev.absX >= 0.10)).sum()),
                     "configs_prereg": n_prereg, "configs_exploratory": len(CONFIGS) - 1 - n_prereg,
                     "configs_total": len(CONFIGS) - 1}
    out["configs"] = CONFIGS
    json.dump(out, open(f"{a.out}/results.json", "w"), indent=1, default=str)

    # ------------------------------------------------------------------ print
    f = lambda v, p=4: "n/a" if v is None else f"{v:+.{p}f}"   # noqa: E731

    def line(r):
        if not r["n"]:
            return f"| {r['name']} | 0 | 0 | | | | | | |"
        bs = "n/a" if r["best_share"] is None else f"{100 * r['best_share']:.0f}%"
        s = (f"| {r['name']} | {r['n']} | {r['sessions']} | {f(r['day_mean'])} | {f(r['avg'])} | {f(r['wo_best'])} | "
             f"{f(r['wo_top2'])} | {bs} | {r['day_t']:+.2f} |")
        if "event_adj" in r:
            s += (f" {f(r['event_adj'])} | {f(r['ctrl_adj'])} | {f(r['raw_bp']['day_mean'], 1)} | "
                  f"{f(r['net_bp']['day_mean'], 1)} | {f(r['t1']['day_mean'], 3)} | {r['t1']['day_t']:+.2f} |")
        return s
    for sec in ("grid", "desc", "expl"):
        print(f"\n== {sec}")
        for r in out[sec]:
            print(line(r), "PASS" if r.get("dev_pass") else "")
    print(json.dumps({k: out[k] for k in ("t1", "capture", "matching", "concentration", "p0_days", "p0_halves",
                                           "stamp", "counts", "mde")}, indent=1, default=str))


if __name__ == "__main__":
    main()
