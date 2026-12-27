"""B18 skeptic 3 (post hoc): April 2025 day by day, every episode, what the shock definition caught. Educational only - not financial advice."""
import glob, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, lib
from stats import ept, boot
pd.set_option("display.width", 250, "display.max_rows", 400, "display.max_columns", 40); P = __file__.rsplit("/", 2)[0] + "/results/"
x = pd.concat(lib.spy(), ignore_index=True); blk = x.date >= "2025-01-01"
x["rng"] = x.groupby(blk).tr.transform(lambda q: q.rolling(3).mean().shift(1)); x["base"] = x.groupby(blk).tr.transform(lambda q: q.shift(4).rolling(60, min_periods=15).median())
t = lib.shock(); x = x.merge(t, on="date"); x["ret"] = x.groupby(blk).c.pct_change() * 100
A = pd.concat([pd.read_csv(P + f"days_{w}.csv").assign(w=w) for w in ("fit", "hold", "apr")]); A = A[A.delay == 0].merge(x[["date", "rng", "tr"]], on="date")
S = A[A.use == "shock"]; I = S[S.test == "I2"].set_index("date")
print("APRIL raw check from bars (I2 bp positive = FOLLOW the morning)")
R = []
for f in glob.glob(lib.D + "/bars/*.npz"):
    z = np.load(f); d = z["day"]; k = np.isin(z["sym"], ["SPY", "QQQ"]) & (d >= "2025-04-07") & (d <= "2025-04-21")
    if not k.any(): continue
    for q, s, y in zip(d[k], z["sym"][k], z["x"][k]): R.append((q, s, 1e4 * (y[1, 8] / y[1, 1] - 1), 1e4 * (y[0, 38] / y[0, 9] - 1)))
R = pd.DataFrame(R, columns="date sym morning rest".split()); R["follow"] = np.sign(R.morning) * R.rest; q = R.pivot(index="date", columns="sym"); q["csv"] = I[I.w == "apr"].bp; print(q.round(1).to_string()); q.to_csv(P + "sk3_april_days.csv", float_format="%.2f")
a = I[I.w == "apr"].bp; big = a.abs().idxmax(); print("mean", a.mean(), "sum", a.sum(), "biggest", big, a[big], "share", a[big] / a.sum(), "mean w/o", a.drop(big).mean(), "median", a.median(), "t", a.mean() / a.std() * len(a) ** .5, "t w/o", a.drop(big).mean() / a.drop(big).std() * 3, "follow lost on", (a < 0).sum())
T = S.pivot(index="date", columns="test", values="bp"); T["ep"] = S.groupby("date").ep.first(); T["w"] = S.groupby("date").w.first(); T["rng"] = S.groupby("date").rng.first()
g = T.groupby("ep"); E = pd.DataFrame(dict(start=g.apply(lambda q: q.index[0]), end=g.apply(lambda q: q.index[-1]), n=g.size(), w=g.w.first(), rng=g.rng.mean())).join(g[["I1", "I2", "I3", "S1", "S2", "S3", "S4", "S5"]].mean())
j = g.I2; E["I2_top_day"] = j.apply(lambda v: v.abs().idxmax()); E["I2_top_bp"] = j.apply(lambda v: v[v.abs().idxmax()]); E["I2_wo_top"] = j.apply(lambda v: v.drop(v.abs().idxmax()).mean() if len(v) > 1 else np.nan)
E.to_csv(P + "sk3_episodes.csv", float_format="%.2f"); print(E.round(1).to_string())
O = T[T.w != "apr"]; o = E[E.w != "apr"]
print("I2 across the 26 others: follow>0", (o.I2 > 0).sum(), " fade beats 2.4:", (o.I2 < -2.4).sum(), "follow beats 2.4:", (o.I2 > 2.4).sum(), "FIT follow>0", (o.I2[o.w == "fit"] > 0).sum(), "HOLD", (o.I2[o.w == "hold"] > 0).sum())
print("how many others have |mean| >= April scaled:", ((O.I2 / O.rng).groupby(O.ep).mean().abs() >= abs((a / I.rng[a.index]).mean())).sum(), "April scaled", (a / I.rng[a.index]).mean()); aw = a.drop(big); print("April w/o top day scaled", (aw / I.rng[aw.index]).mean(), "rank from most-fade", 1 + ((O.I2 / O.rng).groupby(O.ep).mean() < (aw / I.rng[aw.index]).mean()).sum())
print("single days, |I2| largest"); print(T.I2[T.I2.abs().sort_values(ascending=False).index[:12]].round(0).to_string())
c = {"S1": 10.1, "S2": 12.1, "S3": 12.1, "S4": 11.7, "S5": 10.2, "I1": 2.8, "I2": 2.4, "I3": 2.4}; K = []
O = O.assign(q=pd.qcut(O.rng, 3, labels=["mild", "mid", "severe"]))
print("tercile edges", O.groupby("q").rng.agg(["min", "max", "size"]))
for q_, D in list(O.groupby("q")) + [("ALL", O)]:
    for w in ("fit", "hold", "both"):
        B = D if w == "both" else D[D.w == w]
        for k in c:
            v = B[k]; s = np.sign(v.mean()); b = (s * v).idxmax(); ee = (s * v).groupby(B.ep).sum(); top = ee.idxmax(); lo, hi = np.quantile(boot(v, B.ep), [.05, .95])
            K.append((q_, w, k, len(v), B.ep.nunique(), v.mean(), v.mean() / v.std() * len(v) ** .5, ept(v, B.ep), lo, hi, abs(v.mean()) - c[k], b, s * v[b] / (s * v).sum(), s * v.drop(b).mean() * s, v[B.ep != top].mean(), int((ee > 0).sum())))
K = pd.DataFrame(K, columns="cut per test days eps bp day_t ep_t lo90 hi90 net_either_side best_day best_share bp_wo_day bp_wo_ep eps_same".split()); K.to_csv(P + "sk3_severity.csv", index=False, float_format="%.3f"); print(K[K.cut.isin(["severe", "ALL"])].round(2).to_string())
print("DEFINITION: sessions 2016+ with SPY true range >= 3%, by whether flagged"); m = x[x.n >= 22]; m = m.assign(y=m.date.str[:4], big=m.tr >= 3)
print(m.groupby("y").agg(sessions=("n", "size"), shock=("shock", "sum"), big=("big", "sum"), big_flagged=("shock", lambda v: (v & m.big[v.index]).sum()), med_tr=("tr", "median")).to_string())
print("biggest 25 true ranges that were NOT shock days"); print(m[~m.shock].nlargest(25, "tr")[["date", "tr", "ret", "rng", "base"]].round(2).to_string())
for l, u in (("2022-01-01", "2022-12-31"), ("2023-03-01", "2023-03-31"), ("2024-07-20", "2024-08-20"), ("2025-04-01", "2025-05-02"), ("2026-10-28", "2026-12-24")):
    z = m[(m.date >= l) & (m.date <= u)]; print(l, u, "shock days", z.shock.sum(), list(z.date[z.shock])[:40], "max rng", z.rng.max().round(2), "max ratio", (z.rng / z.base).max().round(2))
    if len(z) < 30: print(z[["date", "tr", "ret", "rng", "base", "shock"]].round(2).to_string())
z = m[m.shock]; print("shock days whose own range was < 1%:", (z.tr < 1).sum(), "<1.5%:", (z.tr < 1.5).sum(), "of", len(z), "median own range", z.tr.median(), "calm-era all", m.tr.median(), "rng known <1.5:", (z.rng < 1.5).sum()); print("non-shock days with rng>=2%:", ((m.rng >= 2) & ~m.shock).sum(), "by year", m[(m.rng >= 2) & ~m.shock].y.value_counts().to_dict())
