"""B17 post hoc description (prefix an1): what a wider stop changes. python an1_structure.py old|new   env B16_DATA. Reads the frozen trades file, writes results/an1_*_<rg>.csv.
Averages give each event cell / pool group / random side the same weight, as score.answer does. Exit H. POST HOC, tests nothing. Educational only - not financial advice."""
import os, sys, pickle
from pathlib import Path
import numpy as np, pandas as pd
import score as S
from stops import pool_rules
rg = sys.argv[1]; D, RES = S.D, S.RES; AT = {"25": .25, "50": .5, "100": 1.}; ALL = (*AT, "none"); PER = dict(old="MAIN", new="RECENT")[rg]
lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]; days = np.load(D / f"days_{rg}.npy", allow_pickle=True); keep = np.flatnonzero((days >= lo) & (days <= hi)); T = len(keep); yr = np.array([str(x)[:4] for x in days[keep]])
cols = ["src", "fam", "t", "k", "side", "style", "cent", "atrbp", "gap3"] + [f"{p}{s}" for s in ALL for p in ("gH", "kH", "jH", "late")]
e = pd.read_parquet(D / f"trades_{rg}.parquet", columns=cols, filters=[("t", ">=", int(keep[0])), ("t", "<=", int(keep[-1]))]); e["d"] = e.t.astype(int) - keep[0]
e = e[e[[f"gH{s}" for s in AT]].notna().all(axis=1)].reset_index(drop=True); S.prep(e, pool_rules()[2]); W = S.draws(T); print("rows", len(e), "none missing", int(e.gHnone.isna().sum()))
G = {"events": ((e.c >= 100) & (e.c < S.POOL)).to_numpy(), "pool": (e.c >= S.POOL).to_numpy(), "random minutes": (e.c < 100).to_numpy()}; G = {k: v for k, v in G.items() if v.any()}; c, d = e.c.to_numpy(), e.d.to_numpy(); A = e.atrbp.to_numpy(float); g = {s: e[f"gH{s}"].to_numpy(float) for s in ALL}; g["none"] = np.where(np.isnan(g["none"]), g["100"], g["none"]); K = {s: e[f"kH{s}"].to_numpy() == 2 for s in ALL}
ct = e.cent.to_numpy(float); tier = np.where(e.gap3, 3., 1.); ent = (ct + 1) * np.where(e.k < 11, 1.4, 1.); mk = np.maximum(ct, 1.); sp = np.maximum(2 * ct, 4.); C = {s: tier * (ent + np.where(K[s], sp, mk)) + 1.4 for s in ALL}; ante = {"study": tier * (ent + sp) + 1.4, "house": 4 * ct + 2}     # house = mcf/execution/runner.py: 2 x (1 cent + 1 bp) + 2 cents
def wt(m):
    n = np.bincount(c[m]); w = np.zeros(len(e)); w[m] = 1 / n[c[m]]; return w / w.sum()
def mean(v, m):
    """equal-cell mean, day-clustered t (block-inflated as in score), se"""
    i = np.flatnonzero(m); u_, ci = np.unique(c[i], return_inverse=True); n = np.bincount(ci * T + d[i], minlength=len(u_) * T).reshape(len(u_), T).astype(float); z = np.bincount(ci * T + d[i], v[i], minlength=len(u_) * T).reshape(len(u_), T); mu, u = S.infl(z, n); t, _, se = S.stud(np.float64(mu.mean()), u.mean(0), W); return float(mu.mean()), float(t), float(se)
def wq(v, w, q):
    i = np.flatnonzero(w > 0); i = i[np.argsort(v[i], kind="stable")]; cw = np.cumsum(w[i]); return v[i][np.minimum(np.searchsorted(cw, np.asarray(q) * cw[-1]), len(i) - 1)]
def out(R, name): p = pd.DataFrame(R); p.insert(0, "period", PER); p.to_csv(RES / f"an1_{name}_{rg}.csv", index=False, float_format="%.5f"); print("==", name); print(p.round(3).to_string())
R = []
for a, m in G.items():                                                                   # 1 after the stop-out
    for s, x, q_ in [(s, x, q_) for q_ in ("all", "follow", "fade")[:3 if a == "events" else 1] for s, x in AT.items()]:
        k = m & (True if q_ == "all" else (e["style"].to_numpy() > 0) == (q_ == "follow")) & K[s] & (e.latenone.to_numpy() == 0); mv = g["none"] - g[s]; w = wt(k); u, t, se = mean(mv, k); fl = g[s] + x * A; f2 = mean(np.clip(fl, None, 0), k)[0]
        R.append(dict(what=a, side_taken=q_, stop=x, n_stopped=int(k.sum()), days=len(np.unique(d[k])), share_stopped=mean(K[s] * 1., m if q_ == "all" else m & ((e["style"].to_numpy() > 0) == (q_ == "follow")))[0], from_fill_bp=u, day_t=t, se=se, median_bp=wq(mv, w, .5), from_stop_price_bp=mean(g["none"] + x * A, k)[0], gap_through_bp=f2, end_better_than_fill=mean((mv > 0) * 1., k)[0], end_above_entry=mean((g["none"] > 0) * 1., k)[0], end_beyond_2x_stop=mean((g["none"] < -2 * x * A) * 1., k)[0], mean_when_back_bp=mean(mv, k & (mv > 0))[0], mean_when_worse_bp=mean(mv, k & (mv <= 0))[0], minutes_left=mean((78 - e.k.to_numpy(float) - e[f"jH{s}"].to_numpy(float)) * 5 - 5, k)[0]))
out(R, "after_stop"); R = []
for a, m in G.items():                                                                   # 2 split of the improvement in average R (identity per trade)
    for s0, s1 in (("25", "50"), ("50", "100"), ("25", "100")):
        x0, x1 = AT[s0], AT[s1]; r0 = (g[s0] - C[s0]) / (x0 * A); r1 = (g[s1] - C[s1]) / (x1 * A); tot, tt, _ = mean(r1 - r0, m); z = mean(r0 * (x0 / x1 - 1), m)[0]; sv = mean((C[s0] - C[s1]) / (x1 * A), m)[0]; p, pt, pse = mean((g[s1] - g[s0]) / (x1 * A), m); assert abs(tot - z - sv - p) < 1e-6
        R.append(dict(what=a, step=f"{x0} to {x1}", n=int(m.sum()), netR_from=mean(r0, m)[0], netR_to=mean(r1, m)[0], gain=tot, size_only=z, saved_stop_cost=sv, price=p, price_t=pt, price_se=pse, share_size=z / tot, share_cost=sv / tot, share_price=p / tot, size_only_predicted_netR=mean(r0, m)[0] * x0 / x1))
out(R, "split"); R = []
for a, m in G.items():                                                                   # 3 by year
    for y in np.unique(yr):
        k = m & (yr[d] == y)
        for s in ("50", "100", "none"): u, t, se = mean(g[s] - g["25"], k); R.append(dict(what=a, year=y, stop=AT.get(s, "none"), n=int(k.sum()), days=len(np.unique(d[k])), price_bp=u, day_t=t, se=se, netR=mean((g[s] - C[s]) / (AT[s] * A), k)[0] if s in AT else np.nan))
out(R, "by_year"); R = []
for a, m in G.items():                                                                   # 4 practical side + 5 no stop
    w = wt(m)
    for s in ALL:
        x = AT.get(s, np.nan); lt = e[f"late{s}"].to_numpy() == 1; mins = (e[f"jH{s}"].to_numpy(float) - 1) * 5 + np.where(K[s] & (e[f"jH{s}"].to_numpy() + e.k.to_numpy() < 77), 2.5, 0); r = dict(what=a, stop=AT.get(s, "none"), n=int(m.sum()), minutes_mean=float(w @ mins), minutes_median=float(wq(mins, w, .5)), late_share=float(w @ lt), stopped=mean(K[s] * 1., m)[0]); u, t, _ = mean(g[s], m); r |= dict(gross_bp=u, gross_t=t, cost_bp=mean(C[s], m)[0]); u, t, _ = mean(g[s] - C[s], m); r |= dict(net_bp=u, net_bp_t=t); u, t, _ = mean(g[s] - g["25"], m); r |= dict(price_vs_25_bp=u, price_vs_25_t=t)
        if s in AT:
            pos = .125 / (x * A) * 1e4; r |= dict(stop_bp_median=float(wq(x * A, w, .5)), position_pct_equity_median=float(wq(pos, w, .5)), position_pct_equity_mean=float(w @ pos), positions_at_200pct=200 / float(w @ pos), pct_equity_hours_per_1R=float(w @ (pos * mins / 60)), net_R=mean((g[s] - C[s]) / (x * A), m)[0]); r |= {f"pass_015R_{q}": float(w @ (v / (x * A) <= .15)) for q, v in ante.items()}
        R.append(r)
out(R, "practical"); R = []
for a, m in G.items():                                                                   # 6 spread of single-trade net R
    w = wt(m)
    for s, x in AT.items():
        r = (g[s] - C[s]) / (x * A); mu, t, se = mean(r, m); sd = float(np.sqrt(w @ (r - mu) ** 2)); q = wq(r, w, [.01, .05, .5, .95, .99]); dz = np.bincount(d[m], (w * r)[m], T); b = m & (d != dz.argmax()); cells = np.unique(c[m]); v = [mean(r, m & (c == z)) for z in cells]; cs = np.median([z[2] for z in v]); cn = np.median([(m & (c == z)).sum() for z in cells]); cd = np.median([len(np.unique(d[m & (c == z)])) for z in cells])
        R.append(dict(what=a, stop=x, n=int(m.sum()), netR=mu, day_t=t, wo_best_day=mean(r, b)[0], sd_R=sd, p01=q[0], p05=q[1], median=q[2], p95=q[3], p99=q[4], win_share=float(w @ (r > 0)), trades_if_independent=(2.8 * sd / .05) ** 2, cell_median_n=cn, cell_median_se=cs, design_effect=cs ** 2 * cn / sd ** 2, sessions_needed_005R=cd * (2.8 * cs / .05) ** 2, sessions_needed_same_bp=cd * (2.8 * cs / (.05 * .25 / x)) ** 2))
out(R, "spread")
import resource; print("peak MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024)
