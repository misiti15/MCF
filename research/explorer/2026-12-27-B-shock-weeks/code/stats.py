"""B18 inference (PREREG.md). python stats.py fit | power | hold | all | selftest. Educational only - not financial advice."""
import json, sys
import numpy as np, pandas as pd, lib
HERE = __file__.rsplit("/", 2)[0]; V = ["I1", "I2", "S1", "S2", "S3", "S4", "S5"]; COVID = ("2020-01-29", "2020-04-16"); G = np.random.default_rng(1818)
def load(w):
    r = pd.read_csv(f"{HERE}/results/days_{w}.csv"); x = pd.concat(lib.spy()); x["rng"] = x.groupby(x.date >= "2025-01-01").tr.transform(lambda q: q.rolling(3).mean().shift(1)); return r.merge(x[["date", "rng"]], on="date")
def ept(v, ep):
    """t of the day-weighted mean with episodes as clusters"""
    m = v.mean(); s = (v - m).groupby(ep).sum(); g = len(s); return m / (np.sqrt((s ** 2).sum() * g / (g - 1)) / len(v))
def flip(v, ep, n=20000):
    s = v.groupby(ep).sum().to_numpy(); k = G.choice([-1, 1], (n, len(s))); return ((k @ s >= s.sum() - 1e-9).sum() + 1) / (n + 1)
def boot(v, ep, n=5000):
    g = v.groupby(ep).agg(["sum", "size"]).to_numpy(float); i = G.integers(0, len(g), (n, len(g))); return g[i, 0].sum(1) / g[i, 1].sum(1)
def vs_calm(sh, ca, sg):
    """scaled shock minus calm: shock resampled by episode, calm by month, calm weighted to the shock days' year mix; one-sided p"""
    y = sh.date.str[:4].value_counts(normalize=True); ca = ca[ca.date.str[:4].isin(y.index)].copy(); w = ca.date.str[:4].map(y / ca.date.str[:4].value_counts()); a = sg * sh.bp / sh.rng; b = sg * ca.bp / ca.rng
    d = a.mean() - (b * w).sum() / w.sum(); m = ca.date.str[:7]; q = pd.DataFrame(dict(x=b * w, w=w)).groupby(m).sum().to_numpy(); i = G.integers(0, len(q), (5000, len(q))); z = boot(a, sh.ep) - q[i, 0].sum(1) / q[i, 1].sum(1); return d, ((z <= 0).sum() + 1) / 5001
def row(r, t, sg, etb=False):
    d0 = r[(r.test == t) & (r.use == "shock")]; d, d1 = d0[d0.delay == 0], d0[d0.delay == 1]; ca = r[(r.test == t) & (r.use == "calm") & (r.delay == 0)]; g = sg * d.bp; n = g - d.cost; sc = n / d.rng; o = dict(test=t, sign=sg, days=len(d), eps=d.ep.nunique(), move=g.mean(), cost=d.cost.mean(), net=n.mean(), t_gross=ept(g / d.rng, d.ep), t_net=ept(sc, d.ep), day_t=n.mean() / n.std() * len(n) ** .5, p_net=flip(sc, d.ep), p_gross=flip(g / d.rng, d.ep))
    b = n.idxmax(); o["net_wo_day"] = n.drop(b).mean(); o["best_day"] = d.date[b]; o["best_share"] = n[b] / n.sum() if n.sum() > 0 else np.nan; e = n.groupby(d.ep).sum(); o["net_wo_ep"] = n[d.ep != e.idxmax()].mean(); o["eps_pos"] = int((e > 0).sum()); o["net_wo_covid"] = n[~d.date.between(*COVID)].mean(); o["net_wo_nov26"] = n[d.date < "2026-11-01"].mean(); o["net_late"] = (sg * d1.bp - d1.cost).mean()
    x = np.c_[np.ones(len(d)), d.spy]; o["alpha"] = np.linalg.lstsq(x, g, rcond=None)[0][0]; o["long"], o["short"] = d.long.mean(), d.short.mean(); se = (sg * ((d.long if sg > 0 else d.long_etb) + (d.short if sg < 0 else d.short_etb)) / 2 - d.cost); o["net_etb"] = se.mean()   # the sold leg only from easy-to-borrow names
    q = np.quantile(boot(g, d.ep), [.05, .95]); o["lo90"], o["hi90"] = q; o["calm"] = sg * ca.bp.mean(); o["diff_sc"], o["p_diff"] = vs_calm(d, ca, sg); return o
def show(R, f): R = pd.DataFrame(R); R.to_csv(f"{HERE}/results/{f}.csv", index=False, float_format="%.4f"); print(R.round(3).T.to_string()); return R
def fit():
    r = load("fit"); R = []
    for t in V + ["I3"]:
        sg = np.sign(r[(r.test == t) & (r.use == "shock") & (r.delay == 0)].bp.mean()); o = row(r, t, sg); o["moves_on"] = bool(t in V and abs(o["t_gross"]) >= 1.5 and o["net"] > 0 and o["net_wo_covid"] > 0); R.append(o)
    R = show(R, "fit"); json.dump({a: int(b) for a, b in zip(R.test[R.moves_on], R.sign[R.moves_on])}, open(f"{HERE}/results/frozen.json", "w")); print("FROZEN", open(f"{HERE}/results/frozen.json").read())
def power():
    """smallest true move (bp, before costs) each test would show in HOLD with 80% chance, from FIT's scaled residuals and HOLD's episode lengths"""
    r = load("fit"); h = lib.sample(); h = h[(h.use == "shock") & (lib.period(h.date) == "HOLD")]; x = pd.concat(lib.spy()); rg = x.tr.groupby(x.date >= "2025-01-01").transform(lambda q: q.rolling(3).mean().shift(1)); rg = h.date.map(dict(zip(x.date, rg))).to_numpy(); ep = pd.factorize(h.ep)[0]; m = max(len(json.load(open(f"{HERE}/results/frozen.json"))), 1); R = []
    for t in V:
        d = r[(r.test == t) & (r.use == "shock") & (r.delay == 0)]; v = d.bp / d.rng; e = v - v.mean(); gb = e.groupby(d.ep); s2 = e.var(); k = gb.size(); rho = np.clip(((gb.sum() ** 2).sum() / (k * s2).sum() - 1) / ((k ** 2).sum() / k.sum() - 1), 0, .5)
        sd = np.sqrt(s2); L = np.bincount(ep); se = sd * np.sqrt((L + rho * L * (L - 1)).sum()) / len(ep); from_scipy = __import__("scipy.stats", fromlist=["t"]).t; R.append(dict(test=t, rho=rho, cost=d.cost.mean(), needs_move=d.cost.mean() + (from_scipy.ppf(1 - .05 / m, len(L) - 1) + .84) * se * rg.mean()))
    show(R, "power")
def hold():
    r = load("hold"); F = json.load(open(f"{HERE}/results/frozen.json")); R = [row(r, t, s) for t, s in F.items()]
    if not R: print("nothing moved on: verdict FAIL"); return
    p = sorted(range(len(R)), key=lambda i: R[i]["p_net"]); c = 0
    for k, i in enumerate(p): c = max(c, min(1, R[i]["p_net"] * (len(R) - k))); R[i]["holm"] = c
    for o in R:
        base = min(o["net"], o["net_wo_day"], o["net_wo_ep"], o["net_wo_nov26"], o["net_late"]) > 0 and o["best_share"] < .5 and (o["test"][0] == "I" or (o["alpha"] > o["cost"] and o["net_etb"] > 0))
        o["verdict"] = "PASS" if base and o["holm"] < .05 and o["p_diff"] < .05 else "PROMISING" if base and o["p_net"] < .15 and o["eps_pos"] >= 9 and o["p_diff"] < .15 else "FAIL"
    show(R, "hold")
def all_():
    S = {t: int(s) for t, s in pd.read_csv(f"{HERE}/results/fit.csv")[["test", "sign"]].itertuples(index=False)}; r = load("hold"); show([row(r, t, s) for t, s in S.items()], "hold_all"); f = load("fit"); a = load("apr"); A = []
    for t in V + ["I3"]:
        q = pd.concat([f, r]); q = q[(q.test == t) & (q.use == "shock") & (q.delay == 0)]; e = (q.bp / q.rng).groupby(q.ep).mean(); raw = q.bp.groupby(q.ep).mean(); x = a[(a.test == t) & (a.delay == 0)]; A.append(dict(test=t, apr_bp=x.bp.mean(), apr_long=x.long.mean(), apr_short=x.short.mean(), others_mean=q.bp.mean(), others_lo=raw.min(), others_hi=raw.max(), rank_of_27=int((e > (x.bp / x.rng).mean()).sum() + 1), same_sign=int((np.sign(raw) == np.sign(x.bp.mean())).sum())))
    show(A, "april")
def selftest():
    """null and planted 1.0-range effect on fake days: p uniform-ish, effect found"""
    ep = pd.Series(np.repeat(np.arange(14), [5, 12, 5, 13, 10, 12, 5, 5, 5, 15, 9, 10, 7, 31])); P = [flip(pd.Series(G.normal(0, 1, len(ep))), ep, 999) for _ in range(400)]; Q = [flip(pd.Series(G.normal(.4, 1, len(ep))), ep, 999) for _ in range(200)]; print("null p<.05:", np.mean(np.array(P) < .05), " planted .4 sd found:", np.mean(np.array(Q) < .05)); v = pd.Series(G.normal(0, 1, len(ep))); assert abs(ept(v, pd.Series(range(len(v)))) - v.mean() / v.std() * len(v) ** .5) < .02
if __name__ == "__main__": {"fit": fit, "power": power, "hold": hold, "all": all_, "selftest": selftest}[sys.argv[1]]()
