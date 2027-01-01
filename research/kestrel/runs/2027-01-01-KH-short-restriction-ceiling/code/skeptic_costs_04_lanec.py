"""KH-16 skeptic (costs) 04 — lane C: C1 under other readings of 'not takeable' (late / previous-day borrow snapshot,
a resting sell above the bid), the trade form's costs (what LR8 on a bar open leaves out) and the paper-only rows.
Educational only - not financial advice.

Source label: bar study, HOLDOUT, Live session bars with the dated borrow flag (52 sessions 2026-10-07..2026-12-23)
unless a row says 2-year history bars. Trade rows: engine "bar study" (KH-04 bar-return event study with costs), short
at the first bar open 09:51..09:55, 1R = 0.25 x atr14, 1R stop, exit +89 min; costs LR8 (mcf.costs), LR8-strict, at the
quote (11:21 half-spread table) and, new here, at the 09:51 quote measured on the Alpaca SIP quotes sample of script 02.
Post hoc, exploratory: counted in SKEPTIC_COSTS.md, never a finalist. Nothing is re-tuned; no new exit, no grid.
"""
import json, os, sys
import numpy as np, pandas as pd

S, OUT = "/home/user/kh16-scratch", sys.argv[1]
nm = pd.read_parquet(f"{S}/panel/holdout_outcomes_names.parquet")
assert nm.session.min() >= "2026-06-01" and nm.session.max() <= "2026-12-23"
nm = nm[nm.in_uliq].copy()
ses = pd.read_csv(f"{S}/panel/sessions.csv", keep_default_na=False).set_index("session")
snap = pd.read_parquet(f"{S}/panel/borrow_snapshots.parquet")
snap["ok"] = snap.shortable.astype(bool) & snap.easy_to_borrow.astype(bool)
b = lambda s: s.fillna(False).astype(bool)  # noqa: E731
rows = []


def sstat(v, name, null=None, **kw):
    v = pd.Series(v).dropna()
    T = len(v)
    se = v.std(ddof=1) / np.sqrt(T) if T > 1 else np.nan
    o = v.sort_values(ascending=False)
    r = dict(row=name, sessions=T, mean=v.mean(), wo_best=o.iloc[1:].mean() if T > 1 else np.nan,
             wo_top2=o.iloc[2:].mean() if T > 2 else np.nan, best_day_share=o.iloc[0] / v.sum() if v.sum() > 0 else np.nan,
             day_t=(v.mean() - (null or 0.0)) / se if T > 1 and se > 0 else np.nan, null=null,
             ci_lo=v.mean() - 1.96 * se, ci_hi=v.mean() + 1.96 * se, **kw)
    rows.append(r)
    return r


lv = nm[(nm.tier == "live") & (nm.session != "2026-10-06")].copy()
lv["top50"] = (lv.rdn950_rk >= 0) & (lv.rdn950_rk < 50)
lv["d950"] = lv.dn950_rank.between(1, 25)
lv["den"] = lv.top50 & lv.d950 & b(lv.ref_ok) & (lv.dn950_left_atr >= 0.25)
lv["restr"] = b(lv.r_e)
lv["free"] = b(lv.ref_ok) & ~lv.restr
lv["bor"] = b(lv.borrow_ok)
# previous snapshot (strictly known before the session's open, whatever the build time)
sd = sorted(snap.snap_date.astype(str).unique())
prev = {}
for d in sorted(lv.session.unique()):
    p = [x for x in sd if x < d]
    prev[d] = snap[snap.snap_date.astype(str) == p[-1]].set_index("symbol").ok if p else None
lv["bor_prev"] = [bool(prev[s].get(y, False)) if prev[s] is not None else np.nan for s, y in zip(lv.session, lv.symbol)]
lv["f15"] = lv.c6_mfill15 >= 0
lv["f1"] = b(lv.c6_hi1 >= lv.c6_thr)
D = lv[lv.den].copy()


def c1(mask_lost, name, d=D, **kw):
    g = d.assign(lost=mask_lost.loc[d.index] if isinstance(mask_lost, pd.Series) else mask_lost).groupby("session").lost
    return sstat(100 * g.mean(), name, null=5.0, names=len(d), lost=int(g.sum().sum()), pooled=100 * float(g.sum().sum() / g.count().sum()), **kw)


c1(~(D.free & D.bor), "C1 reproduced: not takeable (restriction + dated flag)", claimed=16.63)
c1(D.restr, "C1 restriction only reproduced", claimed=10.82)
late = ses.index[ses.borrow_built_after_0950.astype(str) == "True"]
stale = ses.index[ses.borrow_stale.astype(str) == "True"]
D2 = D[~D.session.isin(late)]
c1(~(D2.free & D2.bor), f"C1 without the {len(set(late) & set(D.session))} sessions whose snapshot was built at or after 09:50", d=D2)
D3 = D[~D.session.isin(late) & ~D.session.isin(stale)]
c1(~(D3.free & D3.bor), "C1 without late-built and without stale snapshots", d=D3)
D4 = D[D.bor_prev.notna()]
c1(~(D4.free & D4.bor_prev.astype(bool)), "C1 with the PREVIOUS snapshot (known before the open on every session)", d=D4)
# the restriction forbids a MARKET short (at the bid); a resting sell above the bid stays legal
c1(~(D.bor) | (D.restr & ~D.f15), "C1 passive-aware: not borrowable, or restricted AND a resting sell not traded through in 15 min")
c1(~(D.bor) | (D.restr & ~D.f1), "C1 passive-aware, 1 minute")
c1(D.restr & ~D.f15, "C1 passive-aware, restriction only, 15 min")
c1(~D.bor, "C1 borrow only (restricted or not)")
cnt = dict(den=len(D), restricted=int(D.restr.sum()), borrow_only=int((D.free & ~D.bor).sum()), both=int((D.restr & ~D.bor).sum()),
           restricted_filled_15=int((D.restr & D.f15).sum()), restricted_filled_1=int((D.restr & D.f1).sum()),
           restricted_by_state=D[D.restr].state.value_counts().to_dict(),
           restricted_common=int((D.restr & b(D.common)).sum()), restricted_lev_inv=int((D.restr & b(D.lev_inv)).sum()),
           borrow_only_common=int((D.free & ~D.bor & b(D.common)).sum()), den_common=int(b(D.common).sum()),
           den_per_session_median=float(D.groupby("session").size().median()),
           sessions_with_zero_lost=int((D.assign(l=~(D.free & D.bor)).groupby("session").l.sum() == 0).sum()))
# C1 on common stock only (funds / leveraged products are a large part of the lost names?)
Dc = D[b(D.common)]
c1(~(Dc.free & Dc.bor), "C1 on common stock only", d=Dc)

# ---------------------------------------------------------------- trade form: costs
T = lv[lv.top50 & b(lv.ts_valid)].copy()
T["tk"] = b(T.common) & T.free & T.bor
t2 = T[b(T.shortable950) & T.tk].copy()


def tstat(d, col, name, **kw):
    g = d.groupby("session")[col].agg(["sum", "count", "mean"])
    n, tot, Tn = int(g["count"].sum()), float(g["sum"].sum()), len(g)
    o = g.sort_values("sum", ascending=False)
    dm = g["mean"]
    se = dm.std(ddof=1) / np.sqrt(Tn) if Tn > 1 else np.nan
    return dict(row=name, n=n, sessions=Tn, avg_R=tot / n if n else np.nan, mean_of_sessions=dm.mean(),
                wo_best=(tot - o["sum"].iloc[0]) / (n - o["count"].iloc[0]) if Tn > 1 else np.nan,
                wo_top2=(tot - o["sum"].iloc[:2].sum()) / (n - o["count"].iloc[:2].sum()) if Tn > 2 else np.nan,
                best_day_share=float(o["sum"].iloc[0] / tot) if tot > 0 else np.nan,
                day_t=dm.mean() / se if Tn > 1 and se > 0 else np.nan, **kw)


tr = []
one_r_bp = t2.one_r / t2.p_e * 1e4
for col, lab in (("ts_gross_R", "gross, bar open to bar price"), ("ts_R_lr8", "LR8 (claimed -0.093)"), ("ts_R_strict", "LR8-strict (claimed -0.151)"),
                 ("ts_R_quote", "at the quote, 11:21 half-spread (claimed -0.287)")):
    tr.append(tstat(t2, col, f"C-T2 {lab}"))
cost = dict(trades=len(t2), median_1R_bp=float(one_r_bp.median()), mean_1R_bp=float(one_r_bp.mean()),
            lr8_cost_R=float((t2.ts_gross_R - t2.ts_R_lr8).mean()), strict_cost_R=float((t2.ts_gross_R - t2.ts_R_strict).mean()),
            quote_cost_R=float((t2.ts_gross_R - t2.ts_R_quote).mean()), full_spread_1121_R=float((t2.ts_R_lr8 - t2.ts_R_quote).mean()),
            hs1121_mean_bp=float(t2.hs_x_bp.mean()), hs1121_median_bp=float(t2.hs_x_bp.median()), stop_rate=float(b(t2.ts_stopped).mean()))
# the 09:51 quote measured in script 02 (sample B: D950 & top-50 names with 1R left): ratio to the 11:21 table
qp = f"{OUT}/02c_quotes_entry_0951_rows.csv"
if os.path.exists(qp):
    q = pd.read_csv(qp).dropna(subset=["spread_bp"])
    qt = q[q.grp == "takeable"]
    ratio_mean = float((qt.spread_bp / 2).mean() / qt.hs1121_bp.mean())
    ratio_med = float(qt.half_vs_1121.median())
    cost.update(q0951_takeable_names=len(qt), q0951_half_mean_bp=float(qt.spread_bp.mean() / 2), q1121_half_mean_bp_same_names=float(qt.hs1121_bp.mean()),
                ratio_of_means=ratio_mean, median_ratio=ratio_med, q0951_gate_pass_share=float(qt.gate_pass.mean()))
    for rr, lab in ((ratio_mean, "ratio of means"), (ratio_med, "median ratio")):
        t2[f"R_q0951_{lab[:3]}"] = t2.ts_R_lr8 - 2 * rr * t2.hs_x_bp / one_r_bp
        tr.append(tstat(t2, f"R_q0951_{lab[:3]}", f"C-T2 at the 09:51 quote (LR8 + 2 x 11:21 half-spread x {rr:.2f}, {lab}; SIP sample)"))
# the paper broker's own slip past the stop (Live short stop exits, script 01): LR8's stop cost sits ON TOP of it in
# the journal, the bar study fills the stop at the stop price and adds only LR8's part
c01 = json.load(open(f"{OUT}/01_counts.json"))["live_stop_exits"]
for key, lab in (("median_paper_slip_past_stop_bps", "median"), ("mean_paper_slip_past_stop_bps", "mean")):
    slip = np.where(b(t2.ts_stopped), c01[key] / one_r_bp, 0.0)
    t2[f"R_q_slip_{lab}"] = t2.ts_R_quote - slip
    tr.append(tstat(t2, f"R_q_slip_{lab}", f"C-T2 at the 11:21 quote + Live paper slip past the stop ({lab} {c01[key]:.1f} bp on {c01['n']} Live short stops)"))
    cost[f"stop_slip_R_{lab}"] = float(slip.mean())
# Live spread gate stand-in on the 11:21 table (understated at 09:51): spread <= 30 bp and <= 25% of the stop distance
gate = (2 * t2.hs_x_bp <= 30) & (2 * t2.hs_x_bp / one_r_bp <= 0.25)
cost["gate_pass_share_1121_table"] = float(gate.mean())
tr.append(tstat(t2[gate], "ts_R_lr8", "C-T2 rows passing the live spread gate on the 11:21 table, LR8"))
tr.append(tstat(t2[gate], "ts_R_quote", "C-T2 rows passing the live spread gate on the 11:21 table, at the 11:21 quote"))
# the paper-only rows M4 could not see: top-50 common names restricted at the entry (KH-06's own filter removed them from C-T1)
pr = T[b(T.common) & T.restr]
tr.append(tstat(pr, "ts_R_lr8", "paper-only: top-50 common names RESTRICTED at the entry, LR8 'if they could be sold'") if len(pr) else dict(row="paper-only restricted", n=0))
tr.append(tstat(pr, "ts_R_quote", "paper-only restricted, at the 11:21 quote") if len(pr) else dict(row="paper-only restricted q", n=0))
fr = T[b(T.common) & T.free]
tr.append(tstat(fr, "ts_R_lr8", "top-50 common names FREE of the restriction at the entry (borrow ignored), LR8"))
al = T[b(T.common)]
tr.append(tstat(al, "ts_R_lr8", "top-50 common names, restriction and borrow IGNORED (what a naive screen scores), LR8"))
nb = T[b(T.common) & T.free & ~T.bor]
tr.append(tstat(nb, "ts_R_lr8", "paper-only: top-50 common, free, NOT borrowable (dated flag), LR8") if len(nb) else dict(row="nb", n=0))
# same on the 2-year tier (restriction only)
y2 = nm[(nm.tier == "2y") & (nm.rdn950_rk >= 0) & (nm.rdn950_rk < 50) & b(nm.ts_valid) & b(nm.common) & b(nm.ref_ok)]
tr.append(tstat(y2[b(y2.r_e)], "ts_R_lr8", "2-year history bars: top-50 common names RESTRICTED at the entry, LR8 'if they could be sold'"))
tr.append(tstat(y2[~b(y2.r_e)], "ts_R_lr8", "2-year history bars: top-50 common names free at the entry, LR8"))
pd.DataFrame(rows).to_csv(f"{OUT}/04a_c1_sensitivity.csv", index=False, float_format="%.4f")
pd.DataFrame(tr).to_csv(f"{OUT}/04b_trade_form_costs.csv", index=False, float_format="%.4f")
json.dump({"c1_counts": cnt, "cost": cost}, open(f"{OUT}/04_counts.json", "w"), indent=1, default=float)
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 120)
print(pd.DataFrame(rows)[["row", "sessions", "names", "lost", "mean", "pooled", "wo_best", "wo_top2", "best_day_share", "day_t", "ci_lo", "ci_hi"]].to_string())
print(pd.DataFrame(tr).to_string())
print(json.dumps({"c1_counts": cnt, "cost": cost}, indent=1, default=float))
