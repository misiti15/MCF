"""Skeptic, TEST 2: own scoring of t2.py's saved probabilities (no import from ielib / t2_score). Educational only - not financial advice.
Everything here is 2-year backtest bars. usage: PACK=.. T2OUT=.. python skeptic_t2_score.py"""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
PK, O = Path(os.environ["PACK"]), Path(os.environ["T2OUT"]); RES = Path(__file__).parents[1] / "results"
m = json.load(open(PK / "meta.json")); dates = m["dates"]; S = m["symbols"]; nd = len(dates); g0 = m["g0"]
C, F, A, M1 = (np.load(PK / f"raw_{n}.npy") for n in ("c", "filled", "atr", "m1c"))
b = np.arange(g0, g0 + 121); live = (F[:, b] == 0) & np.isfinite(A[:, b]) & (F[:, b + 1] == 0) & np.isfinite(C[:, b]) & np.isfinite(C[:, b + 1])
Y = (C[:, b + 1] > C[:, b]).astype(float); YB = np.where(np.isfinite(M1[:, b + 1]), (C[:, b + 1] > M1[:, b + 1]).astype(float), np.nan)
mon = np.array([d[:7] for d in dates]); mons = [x for x in sorted(set(mon)) if x >= "2025-09"]
idx, base, bbase = [], [], []
for x in mons:                                              # own fold construction and own training base rate
    t = np.flatnonzero(mon == x); r = np.zeros_like(live); r[t] = live[t]; i = np.flatnonzero(r.ravel()); assert np.array_equal(i, np.load(O / f"idx_{x}.npy")), x
    tr = slice(max(0, t[0] - 240), t[0]); k = live[tr]; idx.append(i); base.append(np.full(len(i), Y[tr][k].mean())); bbase.append(np.full(len(i), np.nanmean(YB[tr][k])))
idx, base, bbase = map(np.concatenate, (idx, base, bbase)); y, yb = Y.ravel()[idx], YB.ravel()[idx]; day = idx // (121 * 200); bar = idx // 200; sym = idx % 200; mm = mon[day]
P = {v: np.concatenate([np.load(O / f"{v}_{x}.npy") for x in mons]).astype(float) for v in ["FULL", "NOVWAP", "PLUS", "L-FULL", "L-distance", "L-bands", "L-path", "L-market", "bc_FULL", "bc_NOVWAP", "bc_PLUS"]}
lg = lambda p: np.log(p / (1 - p)); ex = lambda z: 1 / (1 + np.exp(-z)); RNG = np.random.default_rng(7)
def cmp(p, q, y, day, name, boot=False):
    d = pd.DataFrame({"g": (q - y) ** 2 - (p - y) ** 2, "z": (q - y) ** 2, "d": day}).groupby("d").sum(); s = d.g.sum() / d.z.sum(); e = d.g - s * d.z; G = len(d); se = np.sqrt((e ** 2).sum() * G / (G - 1)) / d.z.sum(); c = stats.t.ppf(.975, G - 1)
    r = dict(cmp=name, skill=100 * s, lo=100 * (s - c * se), hi=100 * (s + c * se), t=s / se, wo_best=100 * d.drop(d.g.idxmax()).g.sum() / d.drop(d.g.idxmax()).z.sum(), best_share=d.g.max() / d.g.sum() if d.g.sum() > 0 else np.nan, days=G, n=len(y))
    if boot: w = RNG.integers(0, G, (4000, G)); r["boot_lo"], r["boot_hi"] = 100 * np.quantile(d.g.to_numpy()[w].sum(1) / d.z.to_numpy()[w].sum(1), [.025, .975])
    return r
R = [cmp(P["PLUS"], P["FULL"], y, day, "PLUS over FULL", True), cmp(P["FULL"], P["NOVWAP"], y, day, "FULL over NOVWAP", True), cmp(P["FULL"], base, y, day, "FULL over base")] + [cmp(P[g], P["L-FULL"], y, day, g + " over L-FULL") for g in ("L-distance", "L-bands", "L-path", "L-market")]
k = np.isfinite(yb); R += [cmp(P["bc_PLUS"][k], P["bc_FULL"][k], yb[k], day[k], "bounce PLUS over FULL"), cmp(P["bc_FULL"][k], P["bc_NOVWAP"][k], yb[k], day[k], "bounce FULL over NOVWAP"), cmp(P["bc_FULL"][k], bbase[k], yb[k], day[k], "bounce FULL over base")]
# where the PLUS - FULL move sits: common to the whole bar (market-like) or name-specific
z = lg(P["PLUS"]) - lg(P["FULL"]); cm = pd.Series(z).groupby(bar).transform("mean").to_numpy(); print("var share of PLUS-FULL logit move common to the bar", round(cm.var() / z.var(), 3))
R += [cmp(ex(lg(P["FULL"]) + cm), P["FULL"], y, day, "[added] bar-common part of PLUS move"), cmp(ex(lg(P["FULL"]) + z - cm), P["FULL"], y, day, "[added] name-specific part of PLUS move")]
# walk-forward stack: weights fitted on earlier months' out-of-sample guesses only
for v, w in (("PLUS", "FULL"), ("FULL", "NOVWAP")):
    a, dl = lg(P[w]), lg(P[v]) - lg(P[w]); q0, q1 = np.full(len(y), np.nan), np.full(len(y), np.nan); ws = []
    for x in mons[3:]:
        tr, te = mm < x, mm == x
        for cols, q in (([a], q0), ([a, dl], q1)):
            D = np.column_stack([np.ones(len(y))] + cols); T = D[tr]; be = np.zeros(D.shape[1]); be[1] = 1
            for _ in range(5): p = ex(T @ be); be += np.linalg.solve((T * (p * (1 - p))[:, None]).T @ T, T.T @ (y[tr] - p))
            q[te] = ex(D[te] @ be)
        ws.append(be[2])
    u = np.isfinite(q0); print("stack weight on", v, "-", w, np.round(ws, 2)); R.append(cmp(q1[u], q0[u], y[u], day[u], f"[added] walk-forward stack of {v}-{w}"))
R = pd.DataFrame(R); R.to_csv(RES / "skeptic_t2_score.csv", index=False, float_format="%.6f"); pd.set_option("display.width", 220, "display.max_columns", 30); print(R.round(5).to_string())
Q = []
for v, w in (("PLUS", "FULL"), ("FULL", "NOVWAP")):
    M = pd.DataFrame([cmp(P[v][mm == x], P[w][mm == x], y[mm == x], day[mm == x], x) for x in mons]); print(v, w, "months positive of 15:", int((M.skill.iloc[:15] > 0).sum()), M.skill.round(4).tolist())
    g = pd.DataFrame({"g": (P[w] - y) ** 2 - (P[v] - y) ** 2, "z": (P[w] - y) ** 2, "s": sym}).groupby("s").sum(); T = g.g.sum(); o = g.g.sort_values(); print("names better", int((g.g > 0).sum()), "of 200; worst5", [(S[i], round(100 * o[i] / g.z.sum(), 5)) for i in o.index[:5]], "best5", [(S[i], round(100 * o[i] / g.z.sum(), 5)) for i in o.index[-5:]])
    for n in (5, 10):
        for lab, dr in (("worst", o.index[:n]), ("best", o.index[-n:])): h = ~np.isin(sym, dr); Q.append(cmp(P[v][h], P[w][h], y[h], day[h], f"{v} over {w} without {n} {lab} names"))
    e = g.g - T / g.z.sum() * g.z; print("name-clustered t", round(T / np.sqrt((e ** 2).sum()), 2))
h = ~np.isin(sym, [S.index(x) for x in ("SPY", "QQQ")]); Q.append(cmp(P["PLUS"][h], P["FULL"][h], y[h], day[h], "PLUS over FULL no SPY/QQQ")); Q = pd.DataFrame(Q); print(Q.round(5).to_string()); Q.to_csv(RES / "skeptic_t2_names.csv", index=False, float_format="%.6f")
for v in ("FULL", "NOVWAP", "PLUS"):
    c = pd.DataFrame({"bar": bar, "c": -abs(P[v] - .5), "h": (P[v] > .5) == (y > .5), "y": y}); t = c.sort_values(["bar", "c"], kind="stable").groupby("bar").head(40); print(v, "hit all", round(100 * c.h.mean(), 3), "maj", round(100 * (1 - y.mean()), 3), "top40", round(100 * t.h.mean(), 3), "its majority", round(100 * max(t.y.mean(), 1 - t.y.mean()), 3), len(t))
