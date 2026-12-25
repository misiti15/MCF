"""B8 T1 / T1b / T4a / T6 / Monday. `python t1_dose.py power` prints n / sd / se only (no slope or sign); `score` runs the tests. 2-year screen. Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd
from lib import *
OUT = Path(__file__).parents[1] / "results"; P = Panel(); main = np.array([d <= MAIN_END for d in P.days])
def yy(r, idx, pre="g"):
    c = P.ctrl(r)[P.slot[idx]]; g = np.asarray(P.a[f"{pre}_{r.side}_{r.geom}"][idx], float); g[~np.isfinite(g)] = np.nan; return np.clip(g, -3, 3) - c, g - c, c
def wd(y, z, day):
    d = pd.DataFrame(dict(y=y, z=z, d=day)).dropna(); d = d[d.groupby("d").y.transform("size") > 1]; q = d.groupby("d")[["y", "z"]].transform("mean"); b, se, t, n, G = slope(d.y - q.y, d.z - q.z, d.d); return b, t, n, G
def hv(r, idx):   # HV1X baseline: own ETF list's non-firing members of that minute (>= 3), else all
    o = np.flatnonzero(np.isin(P.syms[P.sym], list(etfs())) & (P.adv >= r.adv) & (P.tod >= 1400) & np.asarray(P.a["m_full"])); o = o[~np.asarray(P.a["m_HV1X"])[o]]
    v = np.clip(np.asarray(P.a["g_short_t05s1c"][o], float), -3, 3); g = pd.Series(v).groupby(P.slot[o]).agg(["mean", "size"]); g = g["mean"][g["size"] >= 3]
    k = g.reindex(P.slot[idx]).to_numpy(); return np.where(np.isfinite(k), k, P.ctrl(r)[P.slot[idx]])
rows, boot, T4 = [], {}, []
for rank, key, fam, K, (D, sg), *_ in SU.S:
    if rank in SU.NOT_TESTABLE: rows.append(dict(rank=rank, key=key, fam=fam, dose=D, note="NOT TESTABLE")); continue
    r, full = P.trades(rank, key); idx = full[main[P.day[full]]]; y, yu, c = yy(r, idx)
    if key == "HV1X": g = y + c; c = hv(r, idx); y, yu = g - c, np.asarray(P.a["g_short_t05s1c"][idx], float) - c
    day = P.day[idx]; z = rk(sg * P.val(D, idx)); X = controls(P, idx, c, skip=(D,)); b, se, t, n, G, bo = dose(y, z, X, day)
    n_d = np.unique(day, return_counts=True)[1] if len(idx) else np.array([1]); row = dict(rank=rank, key=key, fam=fam, side=r.side, geom=r.geom, dose=("+" if sg > 0 else "-") + D, n=len(idx), n_used=n, days=len(n_d), eff_days=round(len(idx) ** 2 / (n_d ** 2).sum(), 1), sd_y=np.nanstd(y), se=se, mde=2.8 * se,
               distinct=len(np.unique(z[np.isfinite(z)])), testable=len(idx) >= 100 and len(n_d) >= 30)
    if r.conds: a = P.first(P.where(r))
    else: hi, hc = P.hand(key); a = P.first(hi[allbut(hc)])
    if 1: a = a[main[P.day[a]]]; row["parity"] = len(np.intersect1d(a, idx)) / max(len(np.union1d(a, idx)), 1)
    q = np.nanquantile(P.val(D, idx), [.1, .5, .9]) if len(idx) else [np.nan] * 3; row["dose_p10_50_90"] = "/".join(f"{v:.3g}" for v in q)
    rows.append(row)
    if sys.argv[1] == "power": continue
    row.update(b=b, t=t); boot[rank] = bo; row["b_raw"], _, row["t_raw"], *_ = slope(y, z, day); row["b_unclipped"] = dose(yu, z, X, day)[0]
    row["b_within"], row["t_within"], row["n_within"], row["days_within"] = wd(y, z, day)
    if bo: 
        num, den = bo[1], bo[3]; k = np.argmax(num - b * den); row["b_wo_best"] = dose(y[day != bo[0][k]], z[day != bo[0][k]], X[day != bo[0][k]], day[day != bo[0][k]])[0]; row["best_date"] = P.days[bo[0][k]]
    j = np.minimum(idx + 1, P.n - 1); ok = (P.sd[j] == P.sd[idx]) & (P.bar[j] == P.bar[idx] + 1); yl = np.where(ok, yy(r, j)[0], np.nan); row["b_late"] = dose(yl, z, X, day)[0]
    if rank in SU.TRUNC:
        if r.conds: e = P.where(r, drop={D.split("/")[0]})
        else: hi, hc = P.hand(key); e = hi[allbut(hc, "gap" if D.startswith("gap") else "fromOpen")]
        if len(e):
            e = P.first(e); e = e[main[P.day[e]]]; ye, _, ce = yy(r, e); q = dose(ye, rk(sg * P.val(D, e)), controls(P, e, ce, skip=(D,)), P.day[e]); row.update(b_ext=q[0], t_ext=q[2], n_ext=q[3])
    ts = []
    for k in INDICATOR_NAMES:
        v = P.val(k, idx); 
        if np.isfinite(v).mean() < .8 or len(np.unique(v[np.isfinite(v)])) < 2: continue
        q = dose(y, rk(v), controls(P, idx, c, skip=(k,)), day); T4.append(dict(rank=rank, ind=k, b=q[0], t=q[2])); ts += [q[2], -q[2]]
    row["pct_of_random"] = float(np.mean(np.array(ts) < t)); 
    net = P.net(r, idx); row.update({"net_" + k: v for k, v in oneday(net, day).items() if k not in ("n", "days")}); g = np.asarray(P.a[f"g_{r.side}_{r.geom}"][idx], float)
    row.update(gross=np.nanmean(g), cost=np.nanmean(g - net), market=np.nanmean(c), rest=np.nanmean(yu)); row["rest_t"] = tmean(yu, day)[2]
    l = full[~main[P.day[full]]]; yl2, _, cl = yy(r, l); q = dose(yl2, rk(sg * P.val(D, l)), controls(P, l, cl, skip=(D,)), P.day[l]) if len(l) > 14 else [np.nan] * 5; row.update(b_after=q[0], t_after=q[2], n_after=len(l))
F = pd.DataFrame(rows)
if sys.argv[1] == "power": F.to_csv(OUT / "t1_power.csv", index=False); print(F.round(3).to_string()); sys.exit()
# joint wild bootstrap by date
ok = [k for k, b in boot.items() if b]; rng = np.random.default_rng(20261225); W = rng.choice([-1., 1.], (5000, P.n_days)); Z = {}
for k in ok:
    u, s0, Q, _ = boot[k]; num = W[:, u] @ s0; Z[k] = (num / Q, num / np.sqrt((s0 ** 2).sum()))
F = F.set_index("rank"); obs = {k: boot[k][1].sum() / np.sqrt((boot[k][1] ** 2).sum()) for k in ok}
for k in ok: F.loc[k, "p_boot"] = (1 + (Z[k][1] >= obs[k]).sum()) / 5001; F.loc[k, "p_wrong"] = (1 + (Z[k][1] <= obs[k]).sum()) / 5001
te = [k for k in ok if F.testable[k]]; B = np.column_stack([Z[k][0] for k in te]); pooled = F.b[te].mean(); pb = B.mean(1)
def bh(p, q=.1, m=30):
    p = p.dropna().sort_values(); c = np.flatnonzero(p.to_numpy() <= q * np.arange(1, len(p) + 1) / m); return set(p.index[:c[-1] + 1]) if len(c) else set()
S = dict(testable=len(te), signs_right=int((F.b[te] > 0).sum()), signs_95=float(np.quantile((B > 0).sum(1), .95)), pooled=pooled, pooled_se=pb.std(), pooled_p=float((1 + (pb >= pooled).sum()) / 5001),
         bh_right=sorted(bh(F.p_boot[te])), bh_wrong=sorted(bh(F.p_wrong[te])), ext_right=int((F.b_ext > 0).sum()), ext_n=int(F.b_ext.notna().sum()), families={f: dict(b=float(g.b.mean()), n=len(g), se=float(np.column_stack([Z[k][0] for k in g.index]).mean(1).std())) for f, g in F.loc[te].groupby("fam")})
# Monday check (RWN5): same rule on other weekdays
base = np.flatnonzero((P.tod >= 1005) & (P.tod <= 1130) & (P.adv >= 95e6) & P.keep[P.day] & main[P.day] & np.asarray(P.a["m_full"])); va = lambda k: np.asarray(P.a[k][base], float)
base = base[(va("vwap_atr") > 0) & (P.prev("vwap_atr", base) <= 0) & (va("sma50_dist_pct") > 0) & (va("x_fromOpen") < -2) & (va("x_fromOpen") < va("spy_fo")) & (va("volumeRatio") >= .45)]; base = P.first(base)
r5 = rule("RWN5"); y5 = yy(r5, base)[0]; mon = np.array([pd.Timestamp(P.days[d]).dayofweek == 0 for d in P.day[base]]); S["monday"] = dict(zip(("b", "se", "t", "n", "days"), map(float, slope(y5, mon.astype(float), P.day[base])))); S["monday"]["n_mon"] = int(mon.sum())
F.reset_index().to_csv(OUT / "t1_dose.csv", index=False); pd.DataFrame(T4).to_csv(OUT / "t4a_indicators.csv", index=False); (OUT / "t1_summary.json").write_text(json.dumps(S, indent=1)); print(json.dumps(S, indent=1)); print(F.round(3).to_string())
