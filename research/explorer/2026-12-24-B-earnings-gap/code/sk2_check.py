"""Skeptic 2: AFTER-THE-FACT checks of V1 (never a new verdict). 1-minute event backtest. Usage: EG_DATA=<dir> python sk2_check.py
Is the FAIL caused by double-counted spread, missing-quote fill, entry minute, exit time, stop width, R floor or weighting? Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
import score as S
D, RES = S.D, S.RES; rows = []
A = pd.read_parquet(D + "/trades.parquet"); Q = pd.read_parquet(D + "/spreads.parquet"); W = pd.read_parquet(D + "/trades_v9.parquet")
q = Q[Q["at"] == "10:00"].set_index(["day", "sym"])[["bid", "ask", "n"]].add_suffix("10"); q2 = Q[Q["at"] == "15:55"].set_index(["day", "sym"])[["bid", "ask"]].add_suffix("15")
A = A.join(q, on=["day", "sym"]).join(q2, on=["day", "sym"]); A = A[A.entry.notna() & A.exit.notna() & (A.block != "OLD")].reset_index(drop=True); m = A.loud & A.hold; V = A[m].reset_index(drop=True); C2 = A[A.loud & ~A.hold].reset_index(drop=True)
def add(group, name, x, R, bp):
    """day-mean R and bp, t, w/o best day, best-day share, pooled, blocks"""
    y = pd.DataFrame(dict(day=x.day.values, block=x.block.values, R=np.asarray(R, float), bp=np.asarray(bp, float))).dropna(); r = dict(group=group, name=name, n=len(y), days=y.day.nunique())
    for c in ("R", "bp"):
        d = y.groupby("day")[c].mean(); s = y.groupby("day")[c].sum(); u = d.sort_values(); r.update({c: d.mean(), c + "_t": d.mean() / d.std() * len(d) ** .5, c + "_wo1": u[:-1].mean(), c + "_wo2": u[:-2].mean(), c + "_wo1pct": u[:-max(1, len(u) // 100)].mean(), c + "_best_share": s.max() / s.sum() if s.sum() > 0 else np.nan, c + "_pooled": y[c].mean()})
    sm = y.groupby("day").agg(s=("R", "sum"), k=("R", "size")); mu = y.R.mean(); r["R_pooled_t"] = mu * len(y) / np.sqrt(((sm.s - mu * sm.k) ** 2).sum())
    for b in ("N1", "N2", "N3"): z = y[y.block == b].groupby("day")[["R", "bp"]].mean(); r[b + "_R"], r[b + "_R_t"], r[b + "_bp"], r[b + "_bp_t"] = z.R.mean(), z.R.mean() / z.R.std() * len(z) ** .5, z.bp.mean(), z.bp.mean() / z.bp.std() * len(z) ** .5
    rows.append(r)
sd = V.side; add("base", "V1 net", V, V.R, V.net); add("base", "V1 gross", V, V.gR, V.gross)
for b in (1., 1.5): h = V.gross - b * sd * V.spy; add("gross", f"gross hedged SPY x{b}", V, h / V.w, h)
for n, k in {"long": sd > 0, "short, not uptick-rule": (sd < 0) & ~V.ssr, "short, uptick-rule": (sd < 0) & V.ssr, "w/o uptick-rule shorts": ~((sd < 0) & V.ssr)}.items(): add("gross", "gross " + n, V[k], V.gR[k], V.gross[k]); add("side", "net " + n, V[k], V.R[k], V.net[k])
# --- fill reality: where does the 10:00 bar open sit against the first quote of 10:00?
ok = V.bid10.notna() & (V.ask10 > V.bid10); mid = (V.bid10 + V.ask10) / 2; half = (V.ask10 - V.bid10) / 2; far = np.where(sd > 0, V.ask10, V.bid10); pos = sd * (V.entry - mid) / half
fill = dict(n=int(ok.sum()), missing=int((~ok).sum()), median=float(pos[ok].median()), mean_clip2=float(pos[ok].clip(-2, 2).mean()), at_or_through_far=float((pos[ok] >= .99).mean()), at_near=float((pos[ok] <= -.99).mean()), inside=float((pos[ok].abs() < .99).mean()),
            open_vs_mid_bp=float((sd * (V.entry / mid - 1) * 1e4)[ok].mean()), open_vs_mid_bp_median=float((sd * (V.entry / mid - 1) * 1e4)[ok].median()), half_bp=float((half / mid * 1e4)[ok].mean()), touch_minus_charged_bp=float((sd * (far / V.entry - 1) * 1e4 - V.s10 / 2)[ok].mean()))
def cost(x, ep, xp, kind, s1, s2, miss=None): return np.array([S.costs(*a) for a in zip(x.day, x.side, ep, xp, kind, s1, s2, x.ssr)])
fee = lambda x: np.array([S.fees_bp(d, p) for d, p in zip(x.day, x.entry)])
z0 = np.zeros(len(V)); nosp = cost(V, V.entry, V.exit, V.kind, z0, z0)
add("cost", "no spread at entry (open = the fill, all else charged)", V, (V.net + np.where(V.ssr & (sd < 0), V.s10, V.s10 / 2)) / V.w, V.net + np.where(V.ssr & (sd < 0), V.s10, V.s10 / 2))
u = V[ok].copy(); f0 = pd.Series(far, V.index)[ok]; w = (abs(f0 - np.where(u.side > 0, u.l30, u.h30)) / f0 * 1e4).clip(lower=5); g = u.side * (u.exit / f0 - 1) * 1e4; c = u.cost - np.where(u.ssr & (u.side < 0), u.s10, u.s10 / 2); add("cost", "buy the actual 10:00 ask / sell the bid (quote known)", u, (g - c) / w, g - c); add("cost", "same trades, as scored", u, u.R, u.net)
half_all = cost(V, V.entry, V.exit, V.kind, V.s10 / 2, V.s15 / 2); add("cost", "half the measured spreads", V, (V.gross - half_all) / V.w, V.gross - half_all); add("cost", "zero spread, LR8 + fees only", V, (V.gross - nosp) / V.w, V.gross - nosp)
nob = np.where(V.ssr & (sd < 0), V.s10 / 2, 0) + np.where(sd < 0, 5, 0); add("cost", "no uptick-rule surcharge, no borrow", V, (V.net + nob) / V.w, V.net + nob)
k = ~V.s10_miss & ~V.s15_miss; add("cost", "only trades with both quotes measured", V[k], V.R[k], V.net[k]); add("cost", "only trades with a filled-in quote", V[~k], V.R[~k], V.net[~k])
s = V.copy(); gb = [pd.cut(A.o1000, [0, 10, 25, 75, 1e9], labels=False), pd.cut(A.adv, [0, 5e7, 1e8, 5e8, 1e15], labels=False)]
for a in ("s10", "s15"): md = A[a].where(~A[a + "_miss"]).groupby(gb).transform("median")[m].reset_index(drop=True); s[a] = s[a].where(~s[a + "_miss"], md)
c = cost(s, s.entry, s.exit, s.kind, s.s10, s.s15); add("cost", "missing quotes at the MEDIAN, not 75th pct", V, (V.gross - c) / V.w, V.gross - c)
for q_ in (.9, .95): k = V.s10 <= V.s10.quantile(q_); add("cost", f"drop widest {1 - q_:.0%} spreads", V[k], V.R[k], V.net[k])
# --- break-even
gR, cR = V.groupby("day").gR.mean().mean(), (V.cost / V.w).groupby(V.day).mean().mean(); gB, cB = V.groupby("day").gross.mean().mean(), V.groupby("day").cost.mean().mean()
be = dict(gross_R=gR, cost_R=cR, cost_multiple_for_zero_R=gR / cR, gross_bp=gB, cost_bp=cB, multiple_bp=gB / cB, floor_cost_R_zero_spread=float((pd.Series(nosp) / V.w).groupby(V.day).mean().mean()), floor_cost_bp=float(pd.Series(nosp).groupby(V.day).mean().mean()))
# --- spread buckets known at entry
for lo, hi in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 1e9)): k = (V.s10 > lo) & (V.s10 <= hi); add("spread bucket", f"spread {lo}-{hi:g} bp", V[k], V.R[k], V.net[k]); add("spread bucket gross", f"spread {lo}-{hi:g} bp gross", V[k], V.gR[k], V.gross[k])
rat = V.s10 / V.w
for lo, hi in ((0, .02), (.02, .05), (.05, .1), (.1, 9)): k = (rat > lo) & (rat <= hi); add("spread/stop bucket", f"spread/stop {lo}-{hi}", V[k], V.R[k], V.net[k])
for lo, hi in ((0, 100), (100, 200), (200, 400), (400, 800), (800, 1e9)): k = (V.w > lo) & (V.w <= hi); add("stop width", f"stop {lo}-{hi:g} bp", V[k], V.R[k], V.net[k])
for fl in (50, 100, 200): add("R floor", f"R floor {fl} bp", V, V.net / V.w.clip(lower=fl), V.net)
add("R floor", "R = 1 daily range (atr) instead of stop", V, V.net / (V.atrp * 1e4), V.net); lo_, hi_ = V.net.quantile([.01, .99]); add("clip", "net bp clipped 1/99", V, V.R.clip(-3, 3), V.net.clip(lo_, hi_)); lo_, hi_ = V.gross.quantile([.01, .99]); add("clip", "gross clipped 1/99", V, V.gR.clip(-3, 3), V.gross.clip(lo_, hi_))
# --- other entry / exit minutes, and no stop
def rewalk(e, xm, nostop=False):
    out = []; last = None
    for r in V.itertuples():
        if (r.src, r.day) != last: z = np.load(f"{D}/day{r.src}/{r.day}.npz"); z = {a: z[a] for a in "ohlcv"}; last = (r.src, r.day)
        stop = r.l30 if r.side > 0 else r.h30; ep, xp, t, kind = S.walk(z, r.i, r.side, (0. if r.side > 0 else 1e9) if nostop else stop, e, xm)
        if xp is None: out.append((np.nan, np.nan, np.nan, np.nan)); continue
        g = r.side * (xp / ep - 1) * 1e4; n = g - S.costs(r.day, r.side, ep, xp, kind, r.s10, r.s15, r.ssr); w = max(abs(ep - stop) / ep * 1e4, 5); out.append((n / w, n, g / w, g))
    return np.array(out).T
for n, a in {"check: same as V1": (30, 385), "entry 10:01": (31, 385), "entry 10:05": (35, 385), "exit 10:30": (30, 60), "exit 12:00": (30, 150), "exit 14:00": (30, 270), "exit 15:59": (30, 389), "no stop": (30, 385, True)}.items(): X = rewalk(*a); add("timing", n, V, X[0], X[1]); add("timing gross", n + " gross", V, X[2], X[3])
# --- C2
add("C2", "C2 net", C2, C2.R, C2.net); add("C2", "C2 gross", C2, C2.gR, C2.gross)
for fl in (50, 100, 200): add("C2", f"C2 R floor {fl} bp", C2, C2.net / C2.w.clip(lower=fl), C2.net)
for lo, hi in ((0, 50), (50, 100), (100, 200), (200, 400), (400, 1e9)): k = (C2.w > lo) & (C2.w <= hi); add("C2", f"C2 stop {lo}-{hi:g} bp", C2[k], C2.R[k], C2.net[k])
c2 = dict(C2_w=C2.w.describe().round(1).to_dict(), V1_w=V.w.describe().round(1).to_dict(), C2_share_R_from_w_lt_100=float(C2.R[C2.w < 100].sum() / C2.R.sum()), C2_n_lt100=int((C2.w < 100).sum()), C2_costR=float((C2.cost / C2.w).groupby(C2.day).mean().mean()), V1_minus_C2={f"floor{fl}": S.bootdiff(V.assign(q=V.net / V.w.clip(lower=fl)), C2.assign(q=C2.net / C2.w.clip(lower=fl)), "q", 2000) for fl in (5, 100, 200)}, gross_bp=S.bootdiff(V, C2, "gross", 2000))
T = pd.DataFrame(rows); T.to_csv(RES + "/sk2_checks.csv", index=False); J = dict(label="1-minute event backtest, after the fact", fill=fill, breakeven=be, c2=c2, rows=len(T), entry_cuts=int(T.group.isin(["side", "spread bucket", "spread/stop bucket", "stop width"]).sum())); json.dump(J, open(RES + "/sk2_checks.json", "w"), indent=1, default=float)
pd.set_option("display.width", 260, "display.max_columns", 60, "display.max_rows", 200); print(T[["name", "n", "days", "R", "R_t", "R_wo1", "R_wo2", "R_best_share", "R_pooled", "R_pooled_t", "bp", "bp_t", "bp_wo1", "bp_wo1pct", "bp_best_share", "bp_pooled", "N1_R", "N2_R", "N3_R", "N1_bp", "N2_bp", "N3_bp", "N1_bp_t", "N2_bp_t", "N3_bp_t"]].round(3).to_string()); print(json.dumps(J, indent=0, default=float))
