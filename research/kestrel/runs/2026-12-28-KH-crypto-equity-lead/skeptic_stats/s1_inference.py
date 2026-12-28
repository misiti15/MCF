"""KH-03 stats skeptic, step 1: re-derive the frozen cells with own aggregation and stress the inference.
Educational only - not financial advice. Bar study (2-year history bars / Live session bars), not Live trades.
ROBUSTNESS CHECKS after the single holdout run - no new finalist, no new cell.

Usage: python s1_inference.py > out_s1.txt
"""
import json
import math

import numpy as np
import pandas as pd
from scipy import stats as st

from sk_lib import FROZEN, MINF, SETS, boot_p, cluster_ratio_t, day_t, events, fmt, load, reg, tp

OUT = {}
rows_all = load("rows", None)
shocks_all = load("shocks", None)
print("min session rows:", rows_all.session.min(), "| shocks:", shocks_all.session.min())

for split in ("dev", "holdout"):
    rows = rows_all[rows_all.split == split]
    shocks = shocks_all[shocks_all.split == split]
    for key, (d, sset, h) in FROZEN.items():
        names, minf = SETS[sset], MINF[sset]
        ev = events(rows, d, names, h, minf, extra=("raw_bp", "trig_bp", "spy_bp", "H60_bp"))
        tier = shocks.set_index("event_id").tier
        ev["tier"] = ev.event_id.map(tier)
        ev["month"] = ev.session.str[:7]
        ev["week"] = pd.to_datetime(ev.session).dt.strftime("%G-%V")
        r = reg(ev)
        print(f"\n===== {split.upper()} {key}: {d} {sset} h{h}")
        print(" registered row     ", fmt(r))
        dm = ev.groupby("session").v.mean()
        o = {"registered": r}
        # --- alternative inference
        m_ev, t_ev, G = cluster_ratio_t(ev)
        m_wk, t_wk, Gw = cluster_ratio_t(ev, by="week")
        wk_dm = dm.groupby(pd.to_datetime(dm.index).strftime("%G-%V")).mean()
        mo_dm = dm.groupby(dm.index.str[:7]).mean()
        ac1 = float(pd.Series(dm.values).autocorr(1))
        sgn = int((dm > 0).sum())
        bt = st.binomtest(sgn, len(dm), 0.5, alternative="greater").pvalue
        wil = st.wilcoxon(dm.values, alternative="greater").pvalue
        lo, hi = np.percentile(ev.v, [1, 99])
        evw = ev.assign(v=ev.v.clip(lo, hi))
        dmw = evw.groupby("session").v.mean()
        first = ev.sort_values(["session", "t"]).groupby("session").head(1)
        later = ev[~ev.event_id.isin(first.event_id)]
        one = dm[ev.groupby("session").size() == 1]
        multi = dm[ev.groupby("session").size() > 1]
        o["alt"] = {
            "day_t_registered": r["day_t"], "p_one_sided_t": tp(r["day_t"], r["sessions"] - 1),
            "per_event_cluster_session": [m_ev, t_ev], "per_event_cluster_week": [m_wk, t_wk, Gw],
            "week_means_t": [float(wk_dm.mean()), day_t(wk_dm.values), int(len(wk_dm))],
            "month_means_t": [float(mo_dm.mean()), day_t(mo_dm.values), int(len(mo_dm))],
            "lag1_autocorr_day_means": ac1, "boot_p_one_sided": boot_p(dm.values),
            "sessions_pos": [sgn, int(len(dm)), float(bt)], "wilcoxon_p": float(wil),
            "median_day_mean": float(dm.median()), "median_event": float(ev.v.median()),
            "winsor_1_99_day_avg_t": [float(dmw.mean()), day_t(dmw.values)],
            "first_event_of_session": reg(first), "later_events": reg(later),
            "sessions_with_1_event": [int(len(one)), float(one.mean()) if len(one) else None, day_t(one.values)],
            "sessions_with_2plus": [int(len(multi)), float(multi.mean()) if len(multi) else None, day_t(multi.values)],
        }
        a = o["alt"]
        print(f" one-sided p (t, df={r['sessions'] - 1}) {a['p_one_sided_t']:.4f} | Bonferroni x3 {min(1, 3 * a['p_one_sided_t']):.4f}"
              f" | bootstrap p {a['boot_p_one_sided']:.4f}")
        print(f" per-event mean, session-clustered: {m_ev:+.2f} t {t_ev:+.2f} | week-clustered t {t_wk:+.2f} ({Gw} weeks)")
        print(f" mean of weekly means {a['week_means_t'][0]:+.2f} t {a['week_means_t'][1]:+.2f} ({a['week_means_t'][2]} wk)"
              f" | of monthly means {a['month_means_t'][0]:+.2f} t {a['month_means_t'][1]:+.2f} ({a['month_means_t'][2]} mo)")
        print(f" lag-1 autocorr of day means {ac1:+.3f} | sessions > 0: {sgn}/{len(dm)} (binomial p {bt:.3f})"
              f" | Wilcoxon p {wil:.4f} | median day mean {dm.median():+.2f} | median event {ev.v.median():+.2f}")
        print(f" winsorised 1/99% events: avg {dmw.mean():+.2f} t {day_t(dmw.values):+.2f}")
        print(" first event of day ", fmt(reg(first)))
        print(" later events       ", fmt(reg(later)))
        print(f" sessions with 1 event: {len(one)} avg {one.mean():+.2f} t {day_t(one.values):+.2f} |"
              f" with 2+: {len(multi)} avg {multi.mean():+.2f} t {day_t(multi.values):+.2f}")
        # --- decomposition: H = raw - bT*trig - bS*spy (event means of the row values)
        ev["hedge_T"] = np.nan
        rr = rows[(rows.def_id == d) & (rows.delay == 2) & rows.symbol.isin(names) & rows[f"valid_{h}"].astype(bool)].copy()
        rr["bT_trig"] = -rr.bT * rr[f"trig_bp_{h}"]
        rr["bS_spy"] = -rr.bS * rr[f"spy_bp_{h}"]
        dec = rr.groupby("event_id")[["bT_trig", "bS_spy", f"raw_bp_{h}", f"H_bp_{h}", "bT", "bS"]].mean()
        ev = ev.merge(dec, left_on="event_id", right_index=True)
        o["decomp"] = {}
        for c, lab in ((f"raw_bp_{h}", "stocks' own carry"), ("bT_trig", "minus b_T x trigger (give-back credit)"),
                       ("bS_spy", "minus b_S x SPY")):
            s_ = reg(ev, c)
            o["decomp"][c] = s_
            print(f"   part: {lab:40s}", fmt(s_))
        print(f"   mean b_T {ev.bT.mean():.2f}, mean b_S {ev.bS.mean():.2f}")
        s60 = reg(ev, "H60_bp")
        o["H60"] = s60
        print(" 60-session beta H  ", fmt(s60))
        # --- by side, tier, month
        for lab, sub in (("up", ev[ev.side > 0]), ("down", ev[ev.side < 0])):
            print(f" {lab:5s}              ", fmt(reg(sub)))
        if split == "holdout":
            for tname, sub in ev.groupby("tier"):
                s_ = reg(sub)
                o[f"tier_{tname}"] = s_
                print(f" tier {tname:5s}         ", fmt(s_))
            a_, b_ = [ev[ev.tier == x].groupby("session").v.mean() for x in ("2y", "live")]
            wt = st.ttest_ind(a_, b_, equal_var=False)
            o["tier_diff_welch"] = [float(a_.mean() - b_.mean()), float(wt.statistic), float(wt.pvalue)]
            print(f" tier difference (2y - live) {a_.mean() - b_.mean():+.2f} bp, Welch t {wt.statistic:+.2f}, two-sided p {wt.pvalue:.3f}")
        mo = ev.groupby("month").agg(n=("v", "size"), sessions=("session", "nunique"), per_event=("v", "mean"), total=("v", "sum"))
        mo["day_avg"] = ev.groupby(["month", "session"]).v.mean().groupby("month").mean()
        o["by_month"] = mo.round(2).reset_index().to_dict("records")
        print(" by month (n, sessions, per-event, day avg, sum):")
        print("   " + " | ".join(f"{m} {int(x.n)}/{int(x.sessions)} {x.per_event:+.1f} {x.day_avg:+.1f} {x.total:+.0f}" for m, x in mo.iterrows()))
        pos = int((mo.per_event > 0).sum())
        print(f"   months per-event > 0: {pos}/{len(mo)}")
        # leave-one-month-out
        lomo = []
        for m in mo.index:
            sub = ev[ev.month != m]
            lomo.append((m, reg(sub)["avg"], reg(sub)["day_t"]))
        worst = min(lomo, key=lambda x: x[2])
        o["leave_one_month_out_min"] = worst
        print(f"   leave-one-month-out: lowest day t {worst[2]:+.2f} (avg {worst[1]:+.2f}) when {worst[0]} is dropped")
        # top days
        tot = ev.groupby("session").v.sum().sort_values(ascending=False)
        T = tot.sum()
        o["top_days"] = {"total": float(T), "top5_share": float(tot.head(5).sum() / T) if T > 0 else None,
                         "top5": [(k, round(float(v), 1)) for k, v in tot.head(5).items()],
                         "bottom3": [(k, round(float(v), 1)) for k, v in tot.tail(3).items()]}
        print(f" summed drift {T:+.0f} bp-events; top 5 days {o['top_days']['top5']} = "
              f"{'n/a' if T <= 0 else f'{100 * tot.head(5).sum() / T:.0f}%'}; worst 3 {o['top_days']['bottom3']}")
        for k in (3, 5):
            keep = tot.index[k:]
            sub = ev[ev.session.isin(keep)]
            print(f"   w/o top {k} days: per-event {sub.v.mean():+.2f}, avg {reg(sub)['avg']:+.2f}, day t {reg(sub)['day_t']:+.2f}")
        # --- name level: leave-one-name-out and share by name
        nm = rr.groupby("symbol")[f"H_bp_{h}"].agg(["sum", "count", "mean"])
        nm["share"] = nm["sum"] / nm["sum"].sum()
        lono = []
        for sym in names:
            e2 = events(rows, d, [x for x in names if x != sym], h, minf)
            s_ = reg(e2)
            lono.append((sym, s_["avg"], s_["day_t"], s_["n"]))
        lono.sort(key=lambda x: x[2])
        o["leave_one_name_out"] = lono
        o["name_share"] = nm.round(3).reset_index().to_dict("records")
        print(" name share of summed row drift: " + ", ".join(f"{k} {100 * v:.0f}%" for k, v in nm.share.sort_values(ascending=False).items()))
        print(f" leave-one-name-out day t: min {lono[0][2]:+.2f} (drop {lono[0][0]}, avg {lono[0][1]:+.2f}), max {lono[-1][2]:+.2f} (drop {lono[-1][0]})")
        OUT[f"{split}_{key}"] = o

json.dump(OUT, open("out_s1.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
