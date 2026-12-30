# Educational only — not financial advice
"""KH-04 costs skeptic, step 2: (a) compare my raw-pack rebuild (step 1) with the builder's trade-form columns,
(b) re-cost with LR8 written from mcf/costs.py (checked against mcf.costs.lot_costs on a sample) and LR8-strict,
(c) rebuild the T-CONT table, (d) post-hoc looks (labelled, counted): T-REV, the same trade form on no-history names,
composition of the repeat list (price, borrow, short-sale restriction), 1R size, stop realism, the skipped minute.
Source: 2-year history bars (DEV; 88 HOLDOUT sessions) + Live session bars (53 HOLDOUT sessions). A bar study, not
Live trades. Engine: "KH-04 bar-return event study with costs".  Writes skeptic_costs/02_*.csv and 02_out.txt."""
from __future__ import annotations

import glob
import io
import json
import sys

import numpy as np
import pandas as pd

from skeptic_costs_common import OUT, S, SK, day_stats, fmt, lr8_dollars, lr8_vec, strict_vec

BUF = io.StringIO()
NLOOK = [0]


def P(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    BUF.write(s + "\n")


COLS = ["session", "symbol", "split", "tier", "REP5", "CNT5", "lag_last", "last_side", "atr14", "one_r", "prev_close",
        "m_e", "p_e", "px90", "valid90", "lo_pre_e", "low_prev", "close_prev2", "ssr_prev", "ssr_today", "ssr", "etb",
        "kind", "class_known", "lev_inv", "cost_lr8_bp", "cost_strict_bp", "cost_lr8_R", "cost_strict_R", "cost_tier",
        "tl_valid", "tl_stopped", "tl_gross_R", "tl_R_lr8", "tl_R_strict", "tl_stop_min", "tl_fill", "ts_valid",
        "ts_stopped", "ts_gross_R", "ts_R_lr8", "ts_R_strict", "ts_stop_min", "ts_fill", "e90", "adj90", "raw90",
        "adv20", "hist_gap", "c950", "beta", "atr_pct", "or20", "rr5", "gap_signed", "fo20_signed", "y", "y_up", "y_dn"]


def load() -> pd.DataFrame:
    u = pd.concat([pd.read_parquet(f"{S}/universe_{b}.parquet", columns=COLS) for b in ("dev", "holdout")],
                  ignore_index=True)
    k = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{SK}/reb/*.parquet"))], ignore_index=True)
    d = u.merge(k, on=["session", "symbol"], how="left", validate="1:1")
    for t in ("l", "s"):
        d[f"k_{t}_stopped"] = d[f"k_{t}_stopped"].fillna(False).astype(bool)
    d["k_valid90"] = d["k_valid90"].fillna(False).astype(bool)
    return d


def recost(d: pd.DataFrame) -> None:
    """Own gross / LR8 / LR8-strict R for the long (l) and short (s) trade of every row."""
    r1 = 0.25 * d.atr14.to_numpy()
    pe = d.k_p_e.to_numpy()
    for t, sd in (("l", 1), ("s", -1)):
        st = d[f"k_{t}_stopped"].to_numpy()
        ex = np.where(st, d[f"k_{t}_fill"].to_numpy(), d.k_px90.to_numpy())
        gross = d[f"k_{t}_gross"].to_numpy()
        ok = d.k_valid90.to_numpy() & np.isfinite(gross)
        lr8 = np.full(len(d), np.nan)
        for s, ix in d.groupby("session", sort=False).indices.items():
            lr8[ix] = lr8_vec(np.full(len(ix), sd), pe[ix], ex[ix], st[ix], s)
        strict = strict_vec(pe, ex, st)
        d[f"my_{t}_ok"] = ok
        d[f"my_{t}_gross_R"] = np.where(ok, gross / r1, np.nan)
        d[f"my_{t}_lr8_ps"] = np.where(ok, lr8, np.nan)
        d[f"my_{t}_strict_ps"] = np.where(ok, strict, np.nan)
        d[f"my_{t}_R_lr8"] = np.where(ok, (gross - lr8) / r1, np.nan)
        d[f"my_{t}_R_strict"] = np.where(ok, (gross - strict) / r1, np.nan)
        d[f"my_{t}_exit"] = np.where(ok, ex, np.nan)


def compare(d: pd.DataFrame) -> dict:
    P("\n== A. my raw-pack rebuild against the builder's columns (all eligible name-sessions, DEV + HOLDOUT) ==")
    res = {}
    v = d.m_e >= 0
    res["rows"] = int(len(d))
    res["entry_minute_diff"] = int((d.m_e[v] != d.k_m_e[v]).sum())
    res["entry_price_maxabs"] = float((d.p_e[v] - d.k_p_e[v]).abs().max())
    res["no_entry_builder / mine"] = [int((~v).sum()), int(d.k_m_e.isna().sum())]
    res["valid90_diff"] = int((d.valid90.fillna(False) != d.k_valid90).sum())
    res["note_valid90"] = "builder valid90 also needs SPY bars; mine is the name only"
    res["px90_maxabs"] = float((d.px90 - d.k_px90)[d.valid90 & d.k_valid90].abs().max())
    res["lo_pre_e_maxabs"] = float((d.lo_pre_e - d.k_lo_pre).abs().max())
    for t, b in (("l", "tl"), ("s", "ts")):
        m = d[f"{b}_valid"].fillna(False) & d[f"my_{t}_ok"]
        res[f"{b}_valid builder / mine / both"] = [int(d[f"{b}_valid"].fillna(False).sum()), int(d[f"my_{t}_ok"].sum()), int(m.sum())]
        res[f"{b}_stopped_diff"] = int((d[f"{b}_stopped"][m] != d[f"k_{t}_stopped"][m]).sum())
        res[f"{b}_gross_R_maxabs"] = float((d[f"{b}_gross_R"] - d[f"my_{t}_gross_R"])[m].abs().max())
        res[f"{b}_R_lr8_maxabs (mine uses the exit price for the exit slip and SEC)"] = float((d[f"{b}_R_lr8"] - d[f"my_{t}_R_lr8"])[m].abs().max())
        res[f"{b}_R_lr8_meandiff (mine - builder)"] = float((d[f"my_{t}_R_lr8"] - d[f"{b}_R_lr8"])[m].mean())
        res[f"{b}_R_strict_maxabs"] = float((d[f"{b}_R_strict"] - d[f"my_{t}_R_strict"])[m].abs().max())
    # LR8 against mcf.costs.lot_costs on a seeded sample of 3,000 trades
    rng = np.random.default_rng(1)
    ok = np.flatnonzero(d.my_l_ok.to_numpy())
    mx = 0.0
    for i in rng.choice(ok, 3000, replace=False):
        r = d.iloc[i]
        for t, sd in (("l", 1), ("s", -1)):
            ref = lr8_dollars(sd, r.k_p_e, r[f"my_{t}_exit"], bool(r[f"k_{t}_stopped"]), r.session)
            mx = max(mx, abs(ref - r[f"my_{t}_lr8_ps"]))
    res["lr8_vec vs mcf.costs.lot_costs, max abs $/share (6,000 trades)"] = mx
    for k, x in res.items():
        P(f"  {k}: {x}")
    return res


def side_frames(d: pd.DataFrame, rep: pd.Series, side_col: str = "last_side", rev: bool = False) -> dict:
    """T-CONT rows: long = my long trade where side=+1, short = my short trade where side=-1 (T-REV: swapped)."""
    up, dn = (d[side_col] == 1), (d[side_col] == -1)
    L = d[rep & (dn if rev else up) & d.my_l_ok]
    Sh = d[rep & (up if rev else dn) & d.my_s_ok]
    return {"long": (L, "l"), "short, all names": (Sh, "s"), "short, easy to borrow + not restricted": (Sh[Sh.etb & ~Sh.ssr], "s"),
            "short, NOT (easy to borrow + not restricted)": (Sh[~(Sh.etb & ~Sh.ssr)], "s")}


def table(d: pd.DataFrame, rep: pd.Series, label: str, rows: list, rev: bool = False, side_col: str = "last_side") -> None:
    for blk in ("dev", "holdout"):
        for name, (x, t) in side_frames(d[d.split == blk], rep[d.split == blk], side_col, rev).items():
            for basis in ("gross_R", "R_lr8", "R_strict"):
                st = day_stats(x, f"my_{t}_{basis}")
                rows.append({"table": label, "block": blk, "side": name, "basis": basis, **st,
                             "stop_rate": float(x[f"k_{t}_stopped"].mean()) if len(x) else np.nan,
                             "cost_lr8_R": float((x[f"my_{t}_lr8_ps"] / (0.25 * x.atr14)).mean()) if len(x) else np.nan,
                             "cost_strict_R": float((x[f"my_{t}_strict_ps"] / (0.25 * x.atr14)).mean()) if len(x) else np.nan})
                P(f"  {label:26s} {blk:7s} {name:44s} {basis:9s} {fmt(st)}")
            NLOOK[0] += 1


def main():
    d = load()
    recost(d)
    d.to_parquet(f"{SK}/merged.parquet")
    cmp_res = compare(d)
    json.dump(cmp_res, open(f"{OUT}/02_compare_builder.json", "w"), indent=1, default=str)
    rows = []
    P("\n== B. T-CONT rebuilt (own bars, own costs). avg = mean of session means; R = 0.25 x ATR14 ==")
    table(d, d.REP5, "T-CONT (registered)", rows)
    reg = NLOOK[0]
    NLOOK[0] = 0
    P("\n== C. POST-HOC looks (not registered for the holdout; cannot pass anything) ==")
    table(d, d.REP5, "T-REV (post-hoc)", rows, rev=True)
    # the same trade form on names with NO catalogue history, side drawn as the sign of the early move (a neutral
    # side rule): long where fo20_signed > 0 is not a 'repeat' rule; simpler and cleaner: every no-history name long
    # and every no-history name short -> what a blind long / blind short earned on those mornings.
    d["one"] = 1
    d["neg"] = -1
    P("  -- blind long / blind short on names with NO catalogue history (CNT5 = 0): the market's drift in this trade form")
    for blk in ("dev", "holdout"):
        x = d[(d.split == blk) & (d.CNT5 == 0)]
        for t, nm in (("l", "blind long, no-history names"), ("s", "blind short, no-history names")):
            xx = x[x[f"my_{t}_ok"]]
            for basis in ("gross_R", "R_strict"):
                st = day_stats(xx, f"my_{t}_{basis}")
                rows.append({"table": "blind no-history (post-hoc)", "block": blk, "side": nm, "basis": basis, **st})
                P(f"  {'blind no-history':26s} {blk:7s} {nm:44s} {basis:9s} {fmt(st)}")
            NLOOK[0] += 1
    # paired per-session difference: repeat trade (T-CONT side) minus blind same-direction trade on no-history names
    P("  -- paired by session: T-CONT gross R minus the blind same-direction gross R of no-history names")
    for blk in ("dev", "holdout"):
        x = d[d.split == blk]
        for t, sd, nm in (("l", 1, "long"), ("s", -1, "short")):
            a = x[x.REP5 & (x.last_side == sd) & x[f"my_{t}_ok"]].groupby("session")[f"my_{t}_gross_R"].mean()
            b = x[(x.CNT5 == 0) & x[f"my_{t}_ok"]].groupby("session")[f"my_{t}_gross_R"].mean()
            df = (a - b).dropna().rename("v").reset_index()
            st = day_stats(df, "v")
            rows.append({"table": "T-CONT minus blind (post-hoc)", "block": blk, "side": nm, "basis": "gross_R", **st})
            P(f"  {'T-CONT minus blind':26s} {blk:7s} {nm:44s} gross_R   {fmt(st)}")
            NLOOK[0] += 1
    pd.DataFrame(rows).to_csv(f"{OUT}/02_tradeform.csv", index=False)

    # ------------------------------------------------------------------ composition / tradability shares
    P("\n== D. Who is on the repeat list: price, borrow, restriction (share of rows; feature-side, no outcome) ==")
    comp = []
    d["px_bucket"] = pd.cut(d.prev_close, [0, 10, 20, 50, 100, 250, 1e9], labels=["$5-10", "$10-20", "$20-50", "$50-100", "$100-250", "$250+"])
    groups = {"all eligible": d.split.notna(), "no history (CNT5=0)": d.CNT5 == 0, "repeat (REP5)": d.REP5,
              "repeat, prior side UP": d.REP5 & (d.last_side == 1), "repeat, prior side DOWN": d.REP5 & (d.last_side == -1),
              "lag 1": d.REP5 & (d.lag_last == 1), "lag 1, prior DOWN": d.REP5 & (d.lag_last == 1) & (d.last_side == -1),
              "CNT5 >= 3": d.CNT5 >= 3}
    for blk in ("dev", "holdout"):
        for g, m in groups.items():
            x = d[m & (d.split == blk)]
            r = {"block": blk, "group": g, "rows": len(x), "median_price": x.prev_close.median(),
                 "median_atr_pct": 100 * x.atr_pct.median(), "median_adv20_musd": x.adv20.median() / 1e6,
                 "median_1R_bp": (0.25 * x.atr14 / x.p_e).median() * 1e4,
                 "strict_cost_bp_mean": x.cost_strict_bp.mean(), "strict_cost_R_mean": x.cost_strict_R.mean(),
                 "lr8_cost_bp_mean": x.cost_lr8_bp.mean(), "lr8_cost_R_mean": x.cost_lr8_R.mean(),
                 "not_etb_pct": 100 * (~x.etb).mean(), "class_unknown_pct": 100 * (~x.class_known).mean(),
                 "not_etb_known_class_pct": 100 * (x.class_known & ~x.etb).mean(),
                 "ssr_prev_pct": 100 * x.ssr_prev.mean(), "ssr_today_pct": 100 * x.ssr_today.fillna(False).mean(),
                 "ssr_any_pct": 100 * x.ssr.mean(), "lev_inv_pct": 100 * x.lev_inv.mean(),
                 "untradable_short_pct": 100 * (~(x.etb & ~x.ssr)).mean()}
            for b, sh in (x.px_bucket.value_counts(normalize=True).sort_index() * 100).items():
                r[f"px {b} %"] = sh
            comp.append(r)
    comp = pd.DataFrame(comp)
    comp.to_csv(f"{OUT}/02_composition.csv", index=False)
    P(comp.round(2).T.to_string())

    # ------------------------------------------------------------------ SSR detail on the T-CONT short rows
    P("\n== E. Short side of T-CONT (prior side DOWN): borrow and restriction; gross R by status (POST-HOC split) ==")
    ssr_rows = []
    for blk in ("dev", "holdout"):
        x = d[(d.split == blk) & d.REP5 & (d.last_side == -1) & d.my_s_ok]
        for nm, m in (("all", x.etb | True), ("etb & free (registered tradable)", x.etb & ~x.ssr), ("restricted (ssr)", x.ssr),
                      ("restricted, carried from yesterday", x.ssr_prev), ("restricted, triggered today before entry", x.ssr_today.fillna(False)),
                      ("not etb, class known", ~x.etb & x.class_known), ("class unknown", ~x.class_known)):
            xx = x[m]
            st = day_stats(xx, "my_s_gross_R")
            st2 = day_stats(xx, "my_s_R_strict")
            ssr_rows.append({"block": blk, "rows": nm, "share_pct": 100 * len(xx) / len(x), **{f"gross_{k}": v for k, v in st.items()},
                             **{f"strict_{k}": v for k, v in st2.items()}})
            P(f"  {blk:7s} {nm:42s} share {100 * len(xx) / len(x):5.1f}%  gross: {fmt(st)}")
            NLOOK[0] += 1
        # lag-1 only
        x1 = x[x.lag_last == 1]
        P(f"  {blk:7s} lag-1 prior-DOWN shorts: {len(x1):,} rows; restricted {100 * x1.ssr.mean():.1f}%, not etb {100 * (~x1.etb).mean():.1f}%, "
          f"tradable {100 * (x1.etb & ~x1.ssr).mean():.1f}%")
    pd.DataFrame(ssr_rows).to_csv(f"{OUT}/02_short_side.csv", index=False)

    # ------------------------------------------------------------------ stops, the skipped minute, R size
    P("\n== F. Stop realism, the skipped 09:50 minute, 1R size (T-CONT rows; POST-HOC descriptive) ==")
    misc = []
    for blk in ("dev", "holdout"):
        for t, sd, nm in (("l", 1, "long"), ("s", -1, "short")):
            x = d[(d.split == blk) & d.REP5 & (d.last_side == sd) & d[f"my_{t}_ok"]].copy()
            r1 = 0.25 * x.atr14
            st = x[f"k_{t}_stopped"]
            worst = np.where(st, sd * (x[f"k_{t}_worst"] - x.k_p_e), x[f"k_{t}_gross"])     # stop filled at the bar's extreme
            x["worst_R_strict"] = (worst - x[f"my_{t}_strict_ps"]) / r1
            x["half_R_strict"] = ((worst + x[f"k_{t}_gross"]) / 2 - x[f"my_{t}_strict_ps"]) / r1
            x["paper46_R_lr8"] = x[f"my_{t}_R_lr8"] - np.where(st, 4.6e-4 * x[f"k_{t}_fill"], 0) / r1
            x["drift_bp"] = sd * (x.k_p_e / x.k_c950 - 1) * 1e4           # decision price -> entry print, in the trade's favour if < 0
            x["drift_R"] = sd * (x.k_p_e - x.k_c950) / r1
            x["eb_rng_bp"] = (x.k_eb_h - x.k_eb_l) / x.k_p_e * 1e4
            x["pos_usd"] = 125.0 / (r1 / x.k_p_e)                          # MCF position at 1R = 0.125% of $100,000
            x["eb_dv"] = x.k_eb_v * x.k_p_e
            r = {"block": blk, "side": nm, "n": len(x), "stop_rate": st.mean(),
                 "stopped_in_entry_bar_pct": 100 * (x[f"k_{t}_stop_min"] == x.k_m_e).mean(),
                 "stopped_first_5min_pct": 100 * ((x[f"k_{t}_stop_min"] >= 0) & (x[f"k_{t}_stop_min"] <= x.k_m_e + 4)).mean(),
                 "gap_through_pct_of_stops": 100 * x[f"k_{t}_gap"][st].mean(),
                 "mean_stop_fill_beyond_stop_bp": float((sd * ((x.k_p_e - sd * r1) - x[f"k_{t}_fill"]) / x.k_p_e * 1e4)[st].mean()),
                 "mean_bar_extreme_beyond_stop_bp": float((sd * ((x.k_p_e - sd * r1) - x[f"k_{t}_worst"]) / x.k_p_e * 1e4)[st].mean()),
                 "R_strict": day_stats(x, f"my_{t}_R_strict")["avg"],
                 "R_strict_stop_at_half_way_to_bar_extreme": day_stats(x, "half_R_strict")["avg"],
                 "R_strict_stop_at_bar_extreme (bound)": day_stats(x, "worst_R_strict")["avg"],
                 "R_lr8": day_stats(x, f"my_{t}_R_lr8")["avg"],
                 "R_lr8_plus_paper_stop_slip_4.6bp": day_stats(x, "paper46_R_lr8")["avg"],
                 "skipped_minute_drift_bp_mean (+ = moved with the trade before entry)": x.drift_bp.mean(),
                 "skipped_minute_drift_R_mean": day_stats(x, "drift_R")["avg"],
                 "skipped_minute_drift_day_t": day_stats(x, "drift_R")["day_t"],
                 "entry_bar_range_bp_median": x.eb_rng_bp.median(), "window_median_1min_range_bp": x.k_med_rng_bp.median(),
                 "oneR_bp_p10": (r1 / x.k_p_e * 1e4).quantile(.1), "oneR_bp_median": (r1 / x.k_p_e * 1e4).median(),
                 "oneR_bp_p90": (r1 / x.k_p_e * 1e4).quantile(.9),
                 "position_usd_median": x.pos_usd.median(),
                 "entry_bar_dollar_volume_median": x.eb_dv.median(),
                 "entry_bar_dv_below_position_pct": 100 * (x.eb_dv < x.pos_usd).mean(),
                 "entry_bar_dv_below_10x_position_pct": 100 * (x.eb_dv < 10 * x.pos_usd).mean(),
                 "bars_missing_in_window_pct_rows": 100 * (x.k_nbars90 < 90).mean(),
                 "bars_missing_10plus_pct_rows": 100 * (x.k_nbars90 <= 80).mean()}
            misc.append(r)
            NLOOK[0] += 3
    misc = pd.DataFrame(misc)
    misc.to_csv(f"{OUT}/02_stops_minute_size.csv", index=False)
    P(misc.round(3).T.to_string())

    # ------------------------------------------------------------------ price buckets of T-CONT (post-hoc)
    P("\n== G. T-CONT by price bucket and by the registered cost tier (POST-HOC) ==")
    pb = []
    for blk in ("dev", "holdout"):
        for t, sd, nm in (("l", 1, "long"), ("s", -1, "short etb+free")):
            x = d[(d.split == blk) & d.REP5 & (d.last_side == sd) & d[f"my_{t}_ok"]]
            if sd < 0:
                x = x[x.etb & ~x.ssr]
            for b, xx in x.groupby("px_bucket", observed=True):
                g, s2 = day_stats(xx, f"my_{t}_gross_R"), day_stats(xx, f"my_{t}_R_strict")
                pb.append({"block": blk, "side": nm, "bucket": str(b), "n": len(xx), "sessions": g["sessions"], "gross_R": g["avg"],
                           "gross_day_t": g["day_t"], "strict_R": s2["avg"], "strict_wo_best": s2["wo_best"], "strict_wo_top2": s2["wo_top2"],
                           "strict_day_t": s2["day_t"], "strict_bp": (xx[f"my_{t}_strict_ps"] / xx.k_p_e * 1e4).mean(),
                           "lr8_bp": (xx[f"my_{t}_lr8_ps"] / xx.k_p_e * 1e4).mean()})
                NLOOK[0] += 1
    pb = pd.DataFrame(pb)
    pb.to_csv(f"{OUT}/02_price_buckets.csv", index=False)
    P(pb.round(3).to_string())
    P(f"\nregistered rows rebuilt: {reg} side x block cells (x3 cost bases); post-hoc looks in this script: {NLOOK[0]}")
    open(f"{OUT}/02_out.txt", "w").write("Educational only — not financial advice\n" + BUF.getvalue())


if __name__ == "__main__":
    main()
