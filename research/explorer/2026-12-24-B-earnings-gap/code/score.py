"""Step 5: walk every signal once on 1-minute bars, charge costs, print every number the PREREG asks for.
Usage: EG_DATA=<dir> python score.py  (needs signals.parquet, spreads.parquet, removed.csv, types.csv, earn.parquet)
Label: 1-minute event backtest. Educational only - not financial advice."""
import json, os, re, sys
import numpy as np, pandas as pd
from scipy import stats as st
D = os.environ["EG_DATA"]; HERE = os.path.dirname(os.path.abspath(__file__)); RES = HERE + "/../results"; ROOT = HERE + "/../../../.."
x = open(ROOT + "/research/outsider_1222/code/download.py").read(); OLD159 = set(" ".join(re.findall(r'(?:ETFS|STOCKS) = """(.*?)"""', x, re.S)).split()) | {"FB", "GOOG"}; assert len(OLD159) == 161
def fees_bp(day, px):                                      # one sell: SEC + TAF, CAT both sides (config/default.yaml; 2016-2024 SEC rates are about 20-28 per $1M)
    sec = 24. if day < "2025-05-14" else 0. if day < "2026-04-04" else 20.6
    return sec / 100 + ((.000195 if day >= "2026-01-01" else .000166) + .0001) / px * 1e4
def walk_loop(z, i, side, stop, e=30, xm=385):
    """(entry, exit price, exit minute, kind). kind: stop / time / late / halted / skip (open at or through the stop) / none (no print at entry)."""
    o, h, l, c, v = (z[k][i] for k in "ohlcv")
    if not v[e] > 0: return None, None, e, "none"
    ep = float(o[e])
    if side * (ep - stop) <= 0: return ep, None, e, "skip"
    for t in range(e, xm + 1):
        if not v[t] > 0: continue
        if t > e and side * (o[t] - stop) <= 0: return ep, float(o[t]), t, "stop"
        if (l[t] <= stop) if side > 0 else (h[t] >= stop): return ep, stop, t, "stop"
    if v[xm] > 0: return ep, float(c[xm]), xm, "time"
    for t in range(xm + 1, 390):
        if v[t] > 0: return ep, float(o[t]), t, "late"
    t = int(np.flatnonzero(v > 0)[-1]); return ep, float(c[t]), t, "halted"
def walk(z, i, side, stop, e=30, xm=385):
    """Same as walk_loop, vectorised (checked equal on random bars in test_walk)."""
    o, h, l, c, v = (z[k][i] for k in "ohlcv")
    if not v[e] > 0: return None, None, e, "none"
    ep = float(o[e])
    if side * (ep - stop) <= 0: return ep, None, e, "skip"
    q = slice(e, xm + 1); hit = (v[q] > 0) & ((l[q] <= stop) if side > 0 else (h[q] >= stop))
    if hit.any():
        t = e + int(hit.argmax()); return ep, (float(o[t]) if t > e and side * (o[t] - stop) <= 0 else stop), t, "stop"
    if v[xm] > 0: return ep, float(c[xm]), xm, "time"
    w = np.flatnonzero(v[xm + 1:390] > 0)
    if len(w): t = xm + 1 + int(w[0]); return ep, float(o[t]), t, "late"
    t = int(np.flatnonzero(v > 0)[-1]); return ep, float(c[t]), t, "halted"
def test_walk(n=4000):
    g = np.random.default_rng(0)
    for _ in range(n):
        p = 50 + np.cumsum(g.normal(0, .15, 390)); o = p + g.normal(0, .05, 390); h = np.maximum(p, o) + abs(g.normal(0, .05, 390)); l = np.minimum(p, o) - abs(g.normal(0, .05, 390)); v = (g.random(390) > g.random() * .9) * 1.
        z = {k: np.where(v > 0, a, np.nan)[None] for k, a in zip("ohlc", (o, h, l, p))}; z["v"] = v[None]; sd = int(g.choice([-1, 1])); st_ = 50 - sd * g.random() * 6
        a, b = walk(z, 0, sd, st_), walk_loop(z, 0, sd, st_); assert a == b, (a, b)
def costs(day, side, ep, xp, kind, s1, s2, ssr):
    """bp of entry price, round trip, on the measured spreads s1 (10:00) and s2 (15:55)."""
    ent = (s1 if ssr and side < 0 else s1 / 2) + 1
    ex = s2 / 2 + max(100 / xp, 1) if kind == "time" else max(s1, s2) / 2 + max(200 / xp, 4)
    return ent + ex + fees_bp(day, ep) + (5 if side < 0 else 0)
def spreads(T, S):
    """Attach s10 / s1555; missing = 75th percentile of the same price x dollar-volume group."""
    w = S.pivot_table(index=["day", "sym"], columns="at", values="sp").rename(columns={"10:00": "s10", "15:55": "s15"}).reset_index(); T = T.merge(w, on=["day", "sym"], how="left")
    g = [pd.cut(T.o1000, [0, 10, 25, 75, 1e9], labels=False), pd.cut(T.adv, [0, 5e7, 1e8, 5e8, 1e15], labels=False)]
    for k in ("s10", "s15"): T[k + "_miss"] = T[k].isna(); T[k] = T[k].fillna(T.groupby(g)[k].transform(lambda q: q.quantile(.75))).fillna(T[k].quantile(.75))
    return T
def run(T, sides, stops=None):
    out = []; last = None
    for r, sd, sp in zip(T.itertuples(), sides, stops if stops is not None else [None] * len(T)):
        k = (r.src, r.day)
        if k != last: z = np.load(f"{D}/day{r.src}/{r.day}.npz"); z = {q: z[q] for q in ("o", "h", "l", "c", "v", "sym")}; last = k; m = pd.DataFrame(z["c"][-1:]).ffill(axis=1).to_numpy()[0]; mo = float(z["o"][-1, 30])
        stop = sp if sp is not None else (r.l30 if sd > 0 else r.h30); ep, xp, t, kind = walk(z, r.i, sd, stop)
        if xp is None: out.append(dict(kind=kind)); continue
        g = sd * (xp / ep - 1) * 1e4; c = costs(r.day, sd, ep, xp, kind, r.s10, r.s15, r.ssr); w = max(abs(ep - stop) / ep * 1e4, 5)
        hs = max(.005 / ep, .5e-4) * 1e4; oc = 2 * (1 + hs) + .25 + (kind == "stop") + (2 if sd < 0 else 0)        # the Outsider's own cost formula
        out.append(dict(kind=kind, entry=ep, exit=xp, xm=t, gross=g, cost=c, net=g - c, w=w, R=(g - c) / w, gR=g / w, onet=g - oc, oR=(g - oc) / w, spy=(m[t] / mo - 1) * 1e4, spyd=(m[385] / mo - 1) * 1e4))
    return pd.concat([T.reset_index(drop=True).assign(side=np.asarray(sides)), pd.DataFrame(out)], axis=1)
def stat(x, col="R", nm=None):
    x = x[x.entry.notna() & x.exit.notna()]
    if len(x) < 2: return dict(name=nm, n=len(x))
    d = x.groupby("day")[col].mean(); s = x.groupby("day")[col].sum(); q = d.sort_values(); n = len(d); se = d.std(ddof=1) / np.sqrt(n); t = d.mean() / se; b = x.groupby("day").net.mean(); u = b.sort_values()
    dt = x.groupby("day").spyd.first(); M = x.groupby(x.day.str[:7])[col].sum()
    return dict(name=nm, n=len(x), days=n, R=d.mean(), se=se, t=t, p=2 * st.t.sf(abs(t), n - 1), lo=d.mean() - 1.96 * se, hi=d.mean() + 1.96 * se, wo1=q[:-1].mean(), wo2=q[:-2].mean(), best_share=s.max() / s.sum() if s.sum() > 0 else None, best_day=s.idxmax(),
        pooledR=x[col].mean(), clipR=x.assign(k=x[col].clip(-3, 3)).groupby("day").k.mean().mean(), grossR=x.groupby("day").gR.mean().mean(), bp=b.mean(), bp_t=b.mean() / (b.std(ddof=1) / np.sqrt(n)), gross_bp=x.groupby("day").gross.mean().mean(), cost_bp=x.cost.mean(), pooled_bp=x.net.mean(),
        clip_bp=x.net.clip(x.net.quantile(.01), x.net.quantile(.99)).mean(), bp_wo1=u[:-1].mean(), win=(x[col] > 0).mean(), green=(d > 0).mean(), months=(M > 0).mean(), stop_share=(x.kind == "stop").mean(), up=d[dt > 25].mean(), n_up=int((dt > 25).sum()), flat=d[dt.abs() <= 25].mean(), n_flat=int((dt.abs() <= 25).sum()), down=d[dt < -25].mean(), n_down=int((dt < -25).sum()))
def bootdiff(a, b, col, n=10000):
    """Day-mean average of a minus that of b; whole calendar days resampled together."""
    A, B = a.dropna(subset=[col]).groupby("day")[col].mean(), b.dropna(subset=[col]).groupby("day")[col].mean(); X = pd.DataFrame(dict(a=A, b=B)); v, w = X.a.to_numpy(), X.b.to_numpy(); g = np.random.default_rng(1224); r = np.empty(n)
    for k in range(n): i = g.integers(0, len(X), len(X)); r[k] = np.nanmean(v[i]) - np.nanmean(w[i])
    return dict(diff=A.mean() - B.mean(), se=r.std(ddof=1), t=(A.mean() - B.mean()) / r.std(ddof=1), days_a=len(A), days_b=len(B))
def load():
    T = pd.read_parquet(D + "/signals.parquet"); K = pd.read_csv(RES + "/removed.csv"); Y = pd.read_csv(RES + "/types.csv", keep_default_na=False); T = T[~T.adj]
    T = T[~T.set_index(["day", "sym"]).index.isin(list(zip(K.day, K.sym)))]; F = set(Y[Y.type == "fund"].sym); T = T[~((T.src == "_dead") & T.sym.isin(F))]
    T["old"] = T.sym.isin(OLD159) & (T.day >= "2021"); T = T[~((T.sym == "GOOG") & T.day.isin(T[T.sym == "GOOGL"].day))]
    T["block"] = np.where(T.old, "OLD", np.where(T.day < "2021", "N1", np.where(T.day < "2025", "N2", "N3"))); T = T.merge(pd.read_parquet(D + "/earn.parquet"), on=["day", "sym"], how="left")
    return spreads(T, pd.read_parquet(D + "/spreads.parquet")).sort_values(["src", "day", "i"]).reset_index(drop=True)
if __name__ == "__main__":
    test_walk(); T = load(); T = T[(T.rv15 >= 5) | T.hold].reset_index(drop=True); g = np.sign(T.gap).astype(int); A = run(T, g); A["loud"] = A.rv15 >= 5; new = A.block != "OLD"; ab = A.gap.abs(); v1 = A.loud & A.hold
    W = run(T[(T.rv15 >= 5) & T.fail].reset_index(drop=True), -g[(T.rv15 >= 5) & T.fail]); A.to_parquet(D + "/trades.parquet"); W.to_parquet(D + "/trades_v9.parquet")
    V = {"V1 frozen rule": v1, "V2 relvol >= 3": (A.rv15 >= 3) & A.hold, "V3 long": v1 & (A.side > 0), "V4 short": v1 & (A.side < 0), "V5 earnings": v1 & (A.earn == "earnings"), "V6 not earnings": v1 & (A.earn == "not"), "V7 gap 5-10%": v1 & (ab < .1), "V8 gap >= 10%": v1 & (ab >= .1),
         "V9 failed gap, against": None, "V10 fresh news": v1 & (A.p5 * A.gap < 0), "V11 $20-100M": v1 & (A.adv < 1e8), "V12 >= $100M": v1 & (A.adv >= 1e8)}
    P = lambda n, m: W[W.block != "OLD"] if m is None else A[m & new]
    R = pd.DataFrame([stat(P(n, m), nm=n) for n, m in V.items()]); o = R.p.sort_values(); h = pd.Series(np.minimum(1, np.maximum.accumulate(o.to_numpy() * (len(o) - np.arange(len(o))))), index=o.index); R["holm"] = h
    for b in ("N1", "N2", "N3"): Q = [stat(x[x.block == b]) for x in (P(n, m) for n, m in V.items())]; R[b], R[b + "_t"], R[b + "_days"] = [[q.get(k) for q in Q] for k in ("R", "t", "days")]
    R.to_csv(RES + "/configs.csv", index=False)
    x = A[v1 & new]; ok = x[x.exit.notna()]; B = [stat(x[m], nm=n) for n, m in {"N1": x.block == "N1", "N1 2016-18": x.day < "2019", "N1 w/o 2020": x.day < "2020", "N2": x.block == "N2", "N3": x.block == "N3", "no uptick-rule shorts": ~((x.side < 0) & x.ssr),
         "easy to borrow, alive": x.etb_today.astype(bool) & (x.status == "active"), "tradable (both)": ~((x.side < 0) & x.ssr) & (x.etb_today.astype(bool) | (x.side > 0)) & (x.status == "active"), "known type only": x.src != "_dead"}.items()] + [stat(A[v1 & ~new], nm="OLD 159 names"), stat(A[v1 & ~new & (A.day >= "2025")], nm="OLD 2025-26")]
    B += [stat(x[x.day.str[:4] == y], nm=y) for y in sorted(x.day.str[:4].unique())]; hx = x.copy(); hx.loc[(hx.kind == "halted") & (hx.R > -1), "R"] = -1; B += [stat(hx, nm="halted at -1R"), stat(x, "oR", "Outsider cost formula")]; pd.DataFrame(B).to_csv(RES + "/blocks.csv", index=False)
    c2 = A[A.loud & ~A.hold & new]; c1 = A[(A.rv15 < 3) & A.hold & new]; J = dict(c1=stat(c1), c2=stat(c2), v1_vs_c2_bp=bootdiff(ok, c2, "net"), v1_vs_c2_R=bootdiff(ok, c2, "R"))
    for b in (1., 1.5): y = ok.assign(h=ok.net - b * ok.side * ok.spy, hR=(ok.net - b * ok.side * ok.spy) / ok.w); J[f"c3_beta{b}"] = dict(bp=y.groupby("day").h.mean().mean(), **{k: v for k, v in stat(y, "hR").items() if k in ("R", "t", "wo1", "best_share")})
    f = ok.reset_index(drop=True); fl = -f.side.to_numpy(); sp = np.where(fl > 0, f.entry * (1 - f.w / 1e4), f.entry * (1 + f.w / 1e4)); O = run(f[T.columns], fl, sp); q = np.random.default_rng(1224); dy = f.day.astype("category").cat.codes.to_numpy(); nd = dy.max() + 1; cn = np.bincount(dy)
    s = [np.nanmean(np.bincount(dy, np.where(q.random(len(f)) < .5, f.R, O.R), nd) / cn) for _ in range(1000)]; J["c4"] = dict(v1=float(ok.groupby("day").R.mean().mean()), p95=float(np.quantile(s, .95)), pct=float((np.array(s) < ok.groupby("day").R.mean().mean()).mean()), always_opposite=stat(O))
    J["counts"] = dict(kinds=x.kind.value_counts().to_dict(), missing_spread=int(x.s10_miss.sum()), earn=x.earn.value_counts().to_dict(), dead=int((x.src == "_dead").sum()), names=int(x.sym.nunique()), by_block={b: int((x.block == b).sum()) for b in ("N1", "N2", "N3")}, spread_1000=x.s10.describe().round(1).to_dict())
    json.dump(J, open(RES + "/controls.json", "w"), indent=1, default=float)
    pd.set_option("display.width", 250, "display.max_columns", 60); print(R.round(3).T.to_string()); print(pd.DataFrame(B).round(3)[["name", "n", "days", "R", "t", "wo1", "bp", "grossR"]].to_string()); print(json.dumps(J, indent=1, default=float))
