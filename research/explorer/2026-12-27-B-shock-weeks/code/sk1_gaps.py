"""sk1: explain the gaps, then recompute the I2 verdict. Educational only - not financial advice."""
import os, numpy as np, pandas as pd, sk1_rebuild as k, net
R = k.R; D = k.D; g = np.random.default_rng(5); mine = pd.read_csv(R + "/sk1_days.csv"); sh = mine[mine.test == "I1"].drop_duplicates("date")
o = pd.concat([pd.read_csv(R + f"/days_{q}.csv") for q in ("fit", "hold")]); o = o[o.use == "shock"]
E = pd.read_parquet(D + "/elig.parquet"); E = E[E.date.isin(sh.date)]; B = k.bars(set(sh.date))
r = net.pages("bars", ["SPY", "QQQ"], "2026-11-25T14:30:00Z", "2026-11-25T20:59:00Z", timeframe="10Min", adjustment="raw")
for s, v in r.items():
    v = {q["t"][11:16]: q for q in v}; print("2026-11-25", s, "bars", len(v), {t: (v[t]["o"], v[t]["c"]) for t in ("14:30", "14:40", "14:50", "15:50", "16:00", "17:00", "18:00", "19:00", "20:00", "20:50") if t in v})
r = net.pages("bars", ["CPAY"], "2021-10-11T13:30:00Z", "2021-10-11T19:59:00Z", timeframe="10Min", adjustment="raw"); print("CPAY without as-of", len(r.get("CPAY", [])))
s = pd.read_parquet(D + "/spy_daily.parquet"); print(s[s.date.between("2026-11-23", "2026-11-30")][["date", "o", "h", "l", "c"]].to_string())
# 1. index legs, two references; 2. opening-gap filter: how many names it drops per day and why
rows = []; fl = []; ed = {a: q.set_index("sym") for a, q in E.groupby("date")}
def ffill(x): return pd.DataFrame(x).ffill(axis=1).values
def variant(day, filt):
    s, x = B[day]; e = ed[day].reindex(s); c = ffill(x[:, 1]); op = np.where(np.isfinite(x[:, 0]), x[:, 0], np.c_[np.full(len(s), np.nan), c[:, :-1]])
    i = [list(s).index(q) for q in ("SPY", "QQQ")]; st = ~np.isin(s, ["SPY", "QQQ"]); rg = np.abs(x[:, 0, 0] / e.rc.values - 1); gp = np.abs(e.gap.values)
    k1 = gp <= rg + .05; nanfirst = st & ~np.isfinite(x[:, 0, 0]); big = st & np.isfinite(rg) & (gp > rg + .05); w = st & (k1 if filt == "theirs" else ~big if filt == "fixed" else True)
    b = 2 / 3 * e.beta.values + 1 / 3; out = {}; f = lambda t: op[:, 38] / op[:, t] - 1; mv = lambda t: c[:, t - 1] / c[:, 1] - 1; sp = i[0]; gm = e.gap.values[sp]
    for t, (sc, t0) in {"S1": (-(mv(9) - b * mv(9)[sp]), 9), "S2": (-(e.gap - e.beta * gm).values, 3), "S3": (-(e.prev - e.beta * e.prevm).values, 3), "S4": (-e.braw.values, 3), "S5": (mv(33) - b * mv(33)[sp], 33)}.items():
        h = f(t0) - b * f(t0)[sp]; ok = np.where(w & np.isfinite(sc) & np.isfinite(h))[0]; q = ok[np.argsort(sc[ok], kind="stable")]; n = int(len(q) * .1); out[t] = 5e3 * (h[q[-n:]].mean() - h[q[:n]].mean())
    return out, nanfirst.sum(), big.sum(), st.sum()
for day, ep in sh[["date", "ep"]].itertuples(index=False):
    s, x = B[day]; i = [list(s).index(q) for q in ("SPY", "QQQ")]; f = 1e4 * (x[i, 0, 38] / x[i, 0, 9] - 1)
    m1 = 1e4 * (x[i, 1, 8] / x[i, 0, 2] - 1); m2 = 1e4 * (x[i, 1, 8] / x[i, 1, 1] - 1)
    rows.append((day, ep, *m1, *m2, *f, np.mean(np.sign(m1) * f), np.mean(np.sign(m2) * f)))
    a, n1, n2, ns = variant(day, "theirs"); b = variant(day, "fixed")[0]; fl.append((day, ep, ns, n1, n2, *a.values(), *b.values()))
S = ["S1", "S2", "S3", "S4", "S5"]
I = pd.DataFrame(rows, columns="date ep m1spy m1qqq m2spy m2qqq fspy fqqq bar_open last_price".split()); I.to_csv(R + "/sk1_i2.csv", index=False, float_format="%.4f")
F = pd.DataFrame(fl, columns=["date", "ep", "stocks", "no_first_bar", "gap_mismatch"] + S + [q + "_fixed" for q in S]); F.to_csv(R + "/sk1_gapfilter.csv", index=False, float_format="%.3f")
print("sign differs by reference:\n", I[(I.bar_open - I.last_price).abs() > .01].round(2).to_string()); print(F.sort_values("no_first_bar", ascending=False).head(10)[["date", "stocks", "no_first_bar", "gap_mismatch"] + S + [q + "_fixed" for q in S]].round(1).to_string())
F["per"] = np.where(F.date < "2021", "FIT", "HOLD"); F.loc[F.date.between("2025-04-07", "2025-04-21"), "per"] = "APR"
W = o[(o.delay == 0)].pivot(index="date", columns="test", values="bp")[S]; q = F.set_index("date"); z = (q[S] - W).abs(); print("residual vs their file, their conventions: max", z.max().round(4).to_dict()); print(F.groupby("per")[S + [q + "_fixed" for q in S] + ["no_first_bar", "gap_mismatch"]].mean().round(2).T.to_string())
# 3. inference, own code
rng = mine[(mine.test == "I2") & (mine.delay == 0)].set_index("date").rng
def ept(v, ep): u = v - v.mean(); a = np.array([u[ep == e].sum() for e in np.unique(ep)]); n = len(a); return v.mean() * len(v) / np.sqrt((a ** 2).sum() * n / (n - 1))
def flip(v, ep):
    a = np.array([v[ep == e].sum() for e in np.unique(ep)]); n = len(a); sg = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1).astype(np.int8); return (sg @ a >= a.sum() - 1e-9).mean()
def ev(v, ep, dates, cost, tag):
    r = rng.loc[dates].values; v = np.asarray(v, float); ep = np.asarray(ep); n = v - cost; b = n.argmax(); e = pd.Series(n).groupby(ep).sum(); cv = ~pd.Series(dates).between("2020-01-29", "2020-04-16").values
    print(f"{tag}: days {len(v)} eps {len(e)} move {v.mean():.3f} net {n.mean():.3f} t_gross {ept(v / r, ep):.3f} t_net {ept(n / r, ep):.3f} day_t {n.mean() / n.std(ddof=1) * len(n) ** .5:.3f} p_net {flip(n / r, ep):.4f} p_gross {flip(v / r, ep):.4f} wo_best_day {np.delete(n, b).mean():.3f} ({dates[b]}, share {n[b] / n.sum():.2f}) wo_best_ep {n[ep != e.idxmax()].mean():.3f} eps_pos {(e > 0).sum()} wo_covid {n[cv].mean():.3f} wo_nov26 {n[np.array(dates) < '2026-11-01'].mean():.3f}")
for nm, P in (("FIT", I[I.date < "2021"]), ("HOLD", I[(I.date > "2021") & ~I.date.between("2025-04-07", "2025-04-21")])):
    for ref in ("last_price", "bar_open"): ev(-P[ref], P.ep, list(P.date), 2.4, f"I2 reversed {nm} ref={ref}, PREREG episodes")
    e2 = P.ep.replace(6, 5); ev(-P.last_price, e2, list(P.date), 2.4, f"I2 reversed {nm} ref=last_price, merged ep")
X = F.merge(sh[["date"]]); a = X[X.date < "2021"]; c = o[(o.test == "S4") & (o.delay == 0)].set_index("date").cost
for col in ("S4", "S4_fixed"): ev(a[col], a.ep, list(a.date), c.loc[a.date].values, "FIT " + col)
