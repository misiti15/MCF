"""KH-03 stats skeptic, step 6: remaining checks.
 (1) are the frozen cells / the 5-minute cells independent bets?  (event overlap, correlation of day means)
 (2) what the cell-7 drift is made of, with and without a SPY 2-sigma minute, both blocks
 (3) conditions 4b / 4c as tests of a DIFFERENCE (the registered form is a point comparison)
 (4) bar tier against bitcoin regime inside the holdout (they are confounded)
 (5) capture: does the shock's DIRECTION matter, or only that a shock happened?  (same-side vs opposite-side flags)
Educational only - not financial advice. Bar study (2-year history bars / Live session bars), not Live trades.
ROBUSTNESS CHECKS after the single holdout run; nothing here is a finalist.

Usage: python s6_extra.py > out_s6.txt
"""
import json

import numpy as np
import pandas as pd
from scipy import stats as st

from sk_lib import FROZEN, GRID, MINF, S, SETS, day_t, events, fmt, load, reg

rows = load("rows", None)
shocks = load("shocks", None)
cat = load("catalogue", None)
OUT = {}

print("################ (1) independence of the cells ################")
for split in ("dev", "holdout"):
    sh = shocks[shocks.split == split]
    k3 = sh[sh.def_id == "IBIT_1m_K3"][["session", "t", "side"]]
    k4 = sh[sh.def_id == "IBIT_1m_K4"][["session", "t", "side"]]
    et = sh[sh.def_id == "ETHA_1m_K3"][["session", "t", "side"]]
    m = k4.merge(k3, on=["session", "t"])
    near = 0
    k3g = k3.groupby("session").t.apply(np.array).to_dict()
    for s_, t_ in zip(et.session, et.t):
        a = k3g.get(s_)
        near += bool(a is not None and (np.abs(a - t_) <= 2).any())
    print(f" {split.upper()}: {len(m)} of {len(k4)} cell-7 shocks ({100 * len(m) / len(k4):.0f}%) are the same minute as a P0 shock; "
          f"{near} of {len(et)} ether shocks ({100 * near / len(et):.0f}%) lie within 2 minutes of a P0 bitcoin shock")
    r_ = rows[rows.split == split]
    dm = {}
    for no, d, sset in GRID:
        e = events(r_, d, SETS[sset], 5, MINF[sset])
        dm[f"c{no}"] = e.groupby("session").v.mean()
    D = pd.DataFrame(dm)
    cc = D.corr(min_periods=30)
    print(f"   correlation of day means among the eight 5-minute cells: median {np.nanmedian(cc.values[np.triu_indices(8, 1)]):+.2f}; "
          f"cell 7 vs cell 1 {cc.loc['c7', 'c1']:+.2f}, vs cell 10 {cc.loc['c7', 'c10']:+.2f}, vs cell 13 {cc.loc['c7', 'c13']:+.2f}, vs cell 22 {cc.loc['c7', 'c22']:+.2f}")
    # one number for 'is there a 5-minute hedged drift after ANY registered IBIT shock': pool the IBIT 5-minute cells by session
    pool = D[["c1", "c7", "c13"]].mean(axis=1, skipna=True).dropna()
    print(f"   sessions' mean over the three STK 5-minute cells (1, 7, 13): avg {pool.mean():+.2f} bp, day t {day_t(pool.values):+.2f}, sessions {len(pool)}")
    OUT[f"indep_{split}"] = {"k4_in_k3": [len(m), len(k4)], "eth_near_btc": [near, len(et)], "corr": cc.round(2).to_dict()}

print("\n################ (2) what the 5-minute drift is made of ################")
for split in ("dev", "holdout"):
    r_ = rows[rows.split == split]
    for lab, d, sset, h in (("cell 7", "IBIT_1m_K4", "STK", 5), ("cell 1", "IBIT_1m_K3", "STK", 5), ("cell 13", "IBIT_5m_K3", "STK", 5)):
        rr = r_[(r_.def_id == d) & (r_.delay == 2) & r_.symbol.isin(SETS[sset]) & r_[f"valid_{h}"].astype(bool)].copy()
        rr["raw"] = rr[f"raw_bp_{h}"]
        rr["trig_credit"] = -rr.bT * rr[f"trig_bp_{h}"]
        rr["spy_credit"] = -rr.bS * rr[f"spy_bp_{h}"]
        rr["H"] = rr[f"H_bp_{h}"]
        rr["spy2"] = (rr.spy_z_t.abs() >= 2) | (rr.spy_z_tm1.abs() >= 2)
        g = rr.groupby("event_id").agg(session=("session", "first"), k=("symbol", "size"), spy2=("spy2", "first"), H=("H", "mean"),
                                       raw=("raw", "mean"), trig_credit=("trig_credit", "mean"), spy_credit=("spy_credit", "mean"),
                                       trig=(f"trig_bp_{h}", "mean"), spy=(f"spy_bp_{h}", "mean"))
        g = g[g.k >= MINF[sset]]
        for sub_lab, sub in (("all", g), ("SPY 2-sigma minute", g[g.spy2]), ("no SPY 2-sigma", g[~g.spy2])):
            parts = {c: reg(sub, c) for c in ("H", "raw", "trig_credit", "spy_credit", "trig", "spy")}
            print(f" {split.upper():7s} {lab:7s} {sub_lab:19s} n {parts['H']['n']:3d}/{parts['H']['sessions']:3d} | H {parts['H']['avg']:+6.2f} (t {parts['H']['day_t']:+.2f}) = "
                  f"stocks {parts['raw']['avg']:+6.2f} (t {parts['raw']['day_t']:+.2f}) + trigger leg {parts['trig_credit']['avg']:+6.2f} (t {parts['trig_credit']['day_t']:+.2f}) "
                  f"+ SPY leg {parts['spy_credit']['avg']:+6.2f} (t {parts['spy_credit']['day_t']:+.2f}) | IBIT itself {parts['trig']['avg']:+.2f}, SPY itself {parts['spy']['avg']:+.2f}")
            OUT[f"decomp_{split}_{lab}_{sub_lab}"] = parts

print("\n################ (3) conditions 4b / 4c as difference tests (holdout) ################")
r_ = rows[rows.split == "holdout"]
for key in ("P0", "c7"):
    d, sset, h = FROZEN[key]
    ev = events(r_, d, SETS[sset], h, MINF[sset])
    ctl = events(r_, d, SETS["CTL"], h, 3)
    m = ev.merge(ctl[["event_id", "v"]].rename(columns={"v": "ctl"}), on="event_id")
    m["x"] = m.v - m.ctl
    print(f" {key}: cell minus 1x-fund control, paired by event: {fmt(reg(m, 'x'))}")
    spy = events(r_, "SPY_1m_K3", SETS[sset], h, MINF[sset])
    a, b = ev.groupby("session").v.mean(), spy.groupby("session").v.mean()
    w = st.ttest_ind(a, b, equal_var=False)
    print(f" {key}: cell avg {a.mean():+.2f} ({len(a)} sessions) vs after SPY 3-sigma shocks {b.mean():+.2f} ({len(b)} sessions): difference {a.mean() - b.mean():+.2f} bp, "
          f"Welch t {w.statistic:+.2f}, one-sided p {w.pvalue / 2 if w.statistic > 0 else 1 - w.pvalue / 2:.3f}")
    OUT[f"diff_{key}"] = {"minus_ctl": reg(m, "x"), "vs_spy": [float(a.mean() - b.mean()), float(w.statistic)]}

print("\n################ (4) holdout: bar tier vs bitcoin regime ################")
ses = pd.read_csv(f"{S}/sessions.csv")
cl = {}
for d_ in ses[ses.good.astype(bool)].session:
    z = np.load(f"{S}/bars/{d_}.npz", allow_pickle=False)
    c = np.asarray(z["C"], float)[[str(s) for s in z["syms"]].index("IBIT")]
    c = c[np.isfinite(c)]
    cl[d_] = c[-1]
cl = pd.Series(cl).sort_index()
tr20 = np.log(cl.shift(1)) - np.log(cl.shift(21))
d, sset, h = FROZEN["c7"]
ev = events(r_, d, SETS[sset], h, MINF[sset])
ev["tier"] = ev.event_id.map(shocks.set_index("event_id").tier)
ev["up"] = ev.session.map(tr20) > 0
print(" cell 7 holdout, tier x trailing-20-session bitcoin trend:")
for (t_, u_), sub in ev.groupby(["tier", "up"]):
    print(f"   tier {t_:4s} trend {'up  ' if u_ else 'down'}: {fmt(reg(sub))}")
x = ev.groupby("session").agg(v=("v", "mean"), live=("tier", lambda s: float(s.iloc[0] == "live")), up=("up", lambda s: float(s.iloc[0])))
X = np.column_stack([np.ones(len(x)), x.live, x.up])
b, res, rk, sv = np.linalg.lstsq(X, x.v.values, rcond=None)
e = x.v.values - X @ b
cov = np.linalg.inv(X.T @ X) * (e @ e) / (len(x) - 3)
print(f"   day-mean regression: const {b[0]:+.2f}, Live-tier {b[1]:+.2f} (t {b[1] / np.sqrt(cov[1, 1]):+.2f}), trend-up {b[2]:+.2f} (t {b[2] / np.sqrt(cov[2, 2]):+.2f}); "
      f"Live-tier sessions with trend up: {int(((x.live == 1) & (x.up == 1)).sum())} of {int(x.live.sum())}; 2-year-tier with trend up: {int(((x.live == 0) & (x.up == 1)).sum())} of {int((x.live == 0).sum())}")

print("\n################ (5) capture: same-side vs opposite-side flags (catalogue INFRA: information only) ################")
names = SETS["STK"]
for split in ("dev", "holdout"):
    c_ = cat[(cat.split == split) & cat.top25.astype(bool) & cat.symbol.isin(names)].copy()
    c_["sgn"] = np.where(c_.side == "long", 1, -1)
    c_["mid"] = np.arange(len(c_))
    e = rows[(rows.split == split) & (rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.symbol.isin(names) & rows.has_entry.astype(bool)]
    m = e.merge(c_[["session", "symbol", "sgn", "m_ext", "ext_px", "atr14", "move_atr", "mid"]], on=["session", "symbol"], suffixes=("", "_mv"))
    rem = m.sgn * (m.ext_px - m.F_e) / m.atr14_mv >= 0.5 * m.move_atr          # at least half the move still to come from the entry
    before = m.m_e < m.m_ext
    same = m[before & rem & (m.sgn == m.side)].mid.nunique()
    opp = m[before & rem & (m.sgn == -m.side)].mid.nunique()
    n_long, n_short = int((c_.sgn > 0).sum()), int((c_.sgn < 0).sum())
    bt = st.binomtest(same, same + opp, 0.5, alternative="greater").pvalue if same + opp else float("nan")
    print(f" {split.upper()}: {len(c_)} top-25 moves in the 18 stocks ({n_long} long, {n_short} short). A P0 shock in the SAME direction came first with half the move left: {same}; "
          f"a shock in the OPPOSITE direction came first with half the move left: {opp}; same / opposite {same / max(opp, 1):.2f} (binomial p {bt:.3f})")
    # the 'half the move left' test is easier after an opposite shock (price was pushed away from the extreme), so also
    # count on timing alone: a shock whose entry falls between the move's own decision point and its extreme
    m2 = e.merge(c_[["session", "symbol", "sgn", "m_dec", "m_ext", "mid"]], on=["session", "symbol"])
    inw = (m2.m_e > m2.m_dec) & (m2.m_e < m2.m_ext)
    same_w = m2[inw & (m2.sgn == m2.side)].mid.nunique()
    opp_w = m2[inw & (m2.sgn == -m2.side)].mid.nunique()
    pre = (m2.m_e <= m2.m_dec) & (m2.m_e > m2.m_dec - 30)                      # entry in the 30 minutes BEFORE the move starts
    same_p = m2[pre & (m2.sgn == m2.side)].mid.nunique()
    opp_p = m2[pre & (m2.sgn == -m2.side)].mid.nunique()
    print(f"   timing only, entry inside the move (after its decision point, before its extreme): same direction {same_w}, opposite {opp_w}; "
          f"entry in the 30 minutes BEFORE the move's decision point: same {same_p}, opposite {opp_p}")
    OUT[f"capture_dir_{split}"] = {"same": int(same), "opposite": int(opp), "moves": int(len(c_)), "same_inside": int(same_w),
                                   "opp_inside": int(opp_w), "same_before": int(same_p), "opp_before": int(opp_p)}

json.dump(OUT, open("out_s6.json", "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
