"""Skeptic 1 (reproduce): G1a and G5 from the frozen documents only, written before reading t2_gates code. 2-year screen.
Educational only - not financial advice."""
import json, os
from pathlib import Path
import numpy as np, pandas as pd
from math import gamma, pi, sqrt


def tsf(x, df):
    """upper tail of Student t by fine trapezoid (no scipy here)."""
    u = np.linspace(0, x, 200001); y = (1 + u * u / df) ** (-(df + 1) / 2) * gamma((df + 1) / 2) / (sqrt(df * pi) * gamma(df / 2))
    return .5 - float(((y[1:] + y[:-1]) / 2 * np.diff(u)).sum())


def tppf975(df):
    a, b = 1., 20.
    for _ in range(50): a, b = ((a + b) / 2, b) if tsf((a + b) / 2, df) > .025 else (a, (a + b) / 2)
    return a


P = Path(os.environ["A10_PANEL"]); OUT = Path(__file__).parent
f = pd.read_parquet(P / "specs.parquet")
flag = pd.read_csv(P / "days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]
sel = np.zeros(len(f), bool)
sel[f[f.in_registry & ~f.lab_seed & f.rankable].drop_duplicates("key").index] = True
assert sel.sum() == 43413
sel &= f.per_day.between(1, 40).to_numpy()
assert sel.sum() == 28450
g = f[sel]
kept = ((g.train_exp_r > 0) & (g.valid_exp_r > 0)).to_numpy()
cell = (2 * (g.side == "short") + g.geom.isin(["hold", "holdtr"])).to_numpy().astype(int)   # 0 long capped 1 long open 2 short capped 3 short open


def load(name, ks):
    z = np.load(P / name); d = z["days"]; assert (z["key"] == f.key.to_numpy(str)).all()
    o = np.argsort(d); o = o[(flag.loc[d[o]] == "").to_numpy()]
    return d[o], {k: z[k][sel][:, o].astype(np.float64) for k in ks}


def gap(x, kp, el, minc=10):
    """cell gap of spec scores weighted by kept specs; x (specs,) or (specs, draws)."""
    x = x[:, None] if x.ndim == 1 else x
    num = 0.; den = 0
    for c in range(4):
        a, b = el & (cell == c) & kp, el & (cell == c) & ~kp
        if a.sum() < minc or b.sum() < minc: continue
        num = num + a.sum() * (np.nanmean(x[a], 0) - np.nanmean(x[b], 0)); den += a.sum()
    r = num / den if den else np.full(x.shape[1], np.nan)
    return r[0] if len(r) == 1 else r


def score(E, N, d=slice(None)):
    n = N[:, d].sum(1)
    with np.errstate(all="ignore"): return np.where(n > 0, E[:, d].sum(1) / n, np.nan)


def weights(D, L, B, rng):
    """day counts per draw, circular blocks of L days."""
    k = int(np.ceil(D / L)); s = rng.integers(0, D, (B, k))
    i = ((s[:, :, None] + np.arange(L)) % D).reshape(B, -1)[:, :D]
    W = np.zeros((D, B)); np.add.at(W, (i.ravel(), np.repeat(np.arange(B), D)), 1)
    return W


def boot(E, N, kp, el, L, B=4000):
    rng = np.random.default_rng(100 + L); W = weights(E.shape[1], L, B, rng); r = []
    for b in range(0, B, 250):
        with np.errstate(all="ignore"): r.append(gap((E @ W[:, b:b+250]) / (N @ W[:, b:b+250]), kp, el))
    return float(np.concatenate(r).std(ddof=1))


def wo_best(E, N, kp, el, k):
    """drop the k days adding most to the gap in its own direction (leave-one-out, greedy)."""
    days = list(range(E.shape[1])); s = np.sign(gap(score(E, N), kp, el)); out = []
    for _ in range(k):
        l = [(s * gap(score(E, N, [d for d in days if d != q]), kp, el), q) for q in days]
        days.remove(min(l)[1]); out.append(min(l)[1])
    return float(gap(score(E, N, days), kp, el)), out


def nofloor(E, N, kp):
    """pooled over days, total excess / total trades per cell"""
    t = w = 0
    for c in range(4):
        a, b = (cell == c) & kp, (cell == c) & ~kp
        t += a.sum() * (E[a].sum() / N[a].sum() - E[b].sum() / N[b].sum()); w += a.sum()
    return float(t / w)


def rec(R, N, m):
    """group raw record, trade-weighted and spec-weighted, and day t"""
    s, n = R[m].sum(0), N[m].sum(0); q = n > 0; dm = s[q] / n[q]; o = np.argsort(-s)
    r = lambda k: float(s[o[k:]].sum() / n[o[k:]].sum())
    return dict(specs=int(m.sum()), trade_avg=r(0), wo_best_day=r(1), wo_top2=r(2), best_day_share="n/a (total <= 0)" if s.sum() <= 0 else float(s.max() / s.sum()),
                day_t=float(dm.mean() / dm.std(ddof=1) * np.sqrt(len(dm))), day_mean=float(dm.mean()), green_days=int((s > 0).sum()), days=int(q.sum()), spec_avg=float(np.nanmean(score(R, N)[m])))


def floor(N, t, d): return (N.sum(1) >= t) & ((N > 0).sum(1) >= d)


def fifth(x, el):
    kp = np.zeros(len(x), bool)
    for c in range(4):
        i = np.flatnonzero(el & (cell == c)); n = int(round(len(i) / 5))
        kp[i[np.argsort(-x[i], kind="stable")[:n]]] = True
    return kp


hd, H = load("history.npz", "NSC"); HN, HE = H["N"], H["S"] - H["C"]; del H
wd, W = load("forward.npz", ["N", "S", "G", "C", "CG"]); assert len(wd) == 49 and len(hd) == 385
N, E, EG, S, G = W["N"], W["S"] - W["C"], W["G"] - W["CG"], W["S"], W["G"]
h1 = wd <= "2026-11-13"; assert h1.sum() == 27
res = {}


def finish(name, En, Eg, Nn, kp, el, hist, extra):
    pair = {}
    b = {f"{k}_{L}d": boot(e, Nn, kp, el, L) for k, e in (("net", En), ("gross", Eg)) for L in (1, 5)}
    nb = max(b["net_1d"], b["net_5d"]); hs = float(np.std(hist, ddof=1)); se = max(nb, hs); sg = max(b["gross_1d"], b["gross_5d"]) * se / nb
    df = len(hist) - 1; tc = tppf975(df)
    for k, e, s_ in (("net", En, se), ("gross", Eg, sg)):
        v = float(gap(score(e, Nn), kp, el)); w1, q = wo_best(e, Nn, kp, el, 1); w2, q2 = wo_best(e, Nn, kp, el, 2)
        pair[k] = dict(gap=v, se=s_, lo=v - tc * s_, hi=v + tc * s_, p=float(2 * tsf(abs(v) / s_, df)), smallest_visible=3.4 * s_, wo_best_day=w1, wo_top2=w2)
    res[name] = dict(boot=b, history_sd=hs, windows=len(hist), df=df, kept=int((kp & el).sum()), rejected=int((~kp & el).sum()), **pair, **extra)


# G1a
el = floor(N, 15, 5)
hist = []
for w in range(7):
    s = slice(385 - 49 * (w + 1), 385 - 49 * w); e = floor(HN[:, s], 15, 5); hist.append(gap(score(HE, HN, s), kept, e))
hist_front = [gap(score(HE, HN, slice(49*w, 49*w+49)), kept, floor(HN[:, 49*w:49*w+49], 15, 5)) for w in range(7)]
finish("G1a", E, EG, N, kept, el, hist, dict(
    H1=dict(net=gap(score(E, N, h1), kept, el), gross=gap(score(EG, N, h1), kept, el)), H2=dict(net=gap(score(E, N, ~h1), kept, el), gross=gap(score(EG, N, ~h1), kept, el)),
    no_floor_pooled=nofloor(E, N, kept), raw_gap=gap(score(S, N), kept, el), hist_sd_from_front=float(np.std(hist_front, ddof=1)),
    raw_kept=rec(S, N, kept & el), raw_rejected=rec(S, N, ~kept & el), gross_kept=rec(G, N, kept & el)))
# G5
N1, N2 = N[:, h1], N[:, ~h1]; e5 = floor(N1, 8, 3) & floor(N2, 8, 3); k5 = fifth(score(E, N, h1), e5)


def g5hist(starts):
    r = []
    for a in starts:
        p, q = slice(a, a + 27), slice(a + 27, a + 49); e = floor(HN[:, p], 8, 3) & floor(HN[:, q], 8, 3)
        r.append(gap(score(HE, HN, q), fifth(score(HE, HN, p), e), e))
    return r


h16, h7 = g5hist([385 - 49 - 22 * i for i in range(16)]), g5hist([385 - 49 * (i + 1) for i in range(7)])
e1 = floor(N1, 1, 1); k0 = fifth(score(E, N, h1), e1)
finish("G5", E[:, ~h1], EG[:, ~h1], N2, k5, e5, h16, dict(
    raw_gap=gap(score(S, N, ~h1), k5, e5), hist_sd_7windows=float(np.std(h7, ddof=1)), no_floor_pooled_anyH1=nofloor(E[:, ~h1], N2, k0),
    raw_kept=rec(S[:, ~h1], N2, k5), raw_rejected=rec(S[:, ~h1], N2, ~k5 & e5)))
v = res["G5"]["net"]["gap"]; s7 = max(res["G5"]["boot"]["net_1d"], res["G5"]["boot"]["net_5d"], res["G5"]["hist_sd_7windows"])
res["G5"]["p_with_7_windows"] = float(2 * tsf(abs(v) / s7, 6))
p = sorted([(res[k]["net"]["p"], k) for k in ("G1a", "G5")]); a = min(1, 2 * p[0][0]); res["holm"] = {p[0][1]: a, p[1][1]: max(a, p[1][0])}
j = OUT / "results.json"; old = json.loads(j.read_text()) if j.exists() else {}
old["gates_2year_screen"] = res; j.write_text(json.dumps(old, indent=1, default=float)); print(json.dumps(res, indent=1, default=float))
