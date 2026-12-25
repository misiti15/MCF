"""B11 skeptic 1: independent rebuild from PREREG.md text and the raw 5-minute bars. Imports nothing from code/.
Rebuilds events, P1-P4, horizons, the race, all 24 setups on FIT, the finalists on every sample, their random-day control and
the two-morning ranks, then compares with results/ -> results/sk1_compare.csv. Anything tagged POSTHOC is not in PREREG.md.
Run: B11_DATA=<bars dir> python sk1_rebuild.py     Educational only - not financial advice."""
import glob, os, datetime as dt
import numpy as np, pandas as pd
from scipy import stats
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
T = np.arange(570, 960, 5); IX = {m: i for i, m in enumerate(T)}; B0950, B1550, B1555 = IX[590], IX[950], IX[955]
rng = np.random.default_rng(111)
TWO = ["2025-04-07", "2026-04-02"]

def early_closes():
    """13:00 closes from the NYSE calendar rule: 3 July (Mon-Thu, or none if 4 July is a weekend), Friday after Thanksgiving, 24 Dec Mon-Thu."""
    out = set()
    for y in range(2016, 2027):
        if dt.date(y, 7, 4).weekday() in (1, 2, 3, 4): out.add(f"{y}-07-03")
        thu = [d for d in range(22, 29) if dt.date(y, 11, d).weekday() == 3][0]; out.add(f"{y}-11-{thu + 1:02d}")
        if dt.date(y, 12, 24).weekday() < 4: out.add(f"{y}-12-24")
    return out
EARLY = early_closes()

def load(sym):
    d = pd.concat([pd.read_parquet(f) for f in glob.glob(os.environ["B11_DATA"] + f"/{sym}_*.parquet")])
    d = d[(d.date < "2024-11-01") | (d.date > "2025-02-28")]
    drop = set(EARLY) | ({"2016-02-22"} if sym == "QQQ" else set())
    d = d[~d.date.isin(drop) & d.m.isin(T)]; days = np.array(sorted(d.date.unique()))
    a = {c: d.pivot(index="date", columns="m", values=c).reindex(index=days, columns=T).to_numpy(float) for c in "ohlc"}
    miss = np.isnan(a["c"])
    a["c"] = pd.DataFrame(a["c"]).ffill(axis=1).to_numpy()                 # a bar without trades keeps the last price
    prev = np.c_[np.full(len(days), np.nan), a["c"][:, :-1]]
    for c in "ohl": a[c] = np.where(np.isnan(a[c]), prev, a[c])
    a.update(days=days, miss=miss, row={x: i for i, x in enumerate(days)}); return a
D = {s: load(s) for s in ("SPY", "QQQ")}

def smp(day): return "FIT" if day < "2021" else "CHECK" if day < "2024-11" else "RECENT"

def triggers(s, W, k=None, size=None):
    a = D[s]; n = W // 5; lc = np.log(a["c"]); mv = np.full_like(lc, np.nan); mv[:, n:] = lc[:, n:] - lc[:, :-n]
    out = []; start = int(np.searchsorted(a["days"], "2025-03-01"))
    for i, day in enumerate(a["days"]):
        lo = i - 20
        usual = np.sqrt((mv[lo:i] ** 2).mean(0)) if (lo >= 0 and (i < start or lo >= start)) else np.full(78, np.nan)
        for b in range(B0950 - 1 + n, IX[715] + 1):                        # reference close >= 09:50, trigger close <= 12:00
            mult = mv[i, b] / usual[b]
            if (abs(mult) >= k) if size is None else (abs(mv[i, b]) >= size):
                out.append(dict(sym=s, date=day, i=i, b=b, dir=int(np.sign(mv[i, b])), z=mult, size=abs(a["c"][i, b] - a["c"][i, b - n])))
                break
    return pd.DataFrame(out)
def both(W, k=None, size=None): return pd.concat([triggers(s, W, k, size) for s in D], ignore_index=True)

def reversal(ev, hold=None, log=True):
    """against-the-spike return in bp, next open -> close `hold` minutes after entry (or 15:55)."""
    v = []
    for e in ev.itertuples():
        a = D[e.sym]; x = B1550 if hold is None else min(e.b + hold // 5, B1550); r = a["c"][e.i, x] / a["o"][e.i, e.b + 1]
        v.append(-e.dir * 1e4 * (np.log(r) if log else r - 1))
    return np.array(v)
def byday(ev, col): return ev.groupby("date")[col].mean()
def st(x):
    x = np.asarray(x, float); n = len(x); se = x.std(ddof=1) / n ** .5; t = x.mean() / se
    return dict(n=n, est=x.mean(), t=t, p=2 * stats.t.sf(abs(t), n - 1), wo=(x.sum() - x.max()) / (n - 1), share=x.max() / x.sum() if x.sum() > 0 else np.nan)
CMP = []
def cmp(group, item, mine, theirs, tol, note=""):
    ok = (pd.isna(mine) and pd.isna(theirs)) or abs(mine - theirs) <= tol
    CMP.append(dict(group=group, item=item, rebuilt=np.round(mine, 5), reported=theirs, diff=np.round(mine - theirs, 5), tolerance=tol, match=ok, note=note))
def note(group, item, mine, text): CMP.append(dict(group=group, item=item, rebuilt=np.round(mine, 5) if not isinstance(mine, str) else mine, reported=np.nan, diff=np.nan, tolerance=np.nan, match="", note=text))
def pick(ser, name):
    k = np.array([smp(d) for d in ser.index])
    return {"FIT+CHECK": ser[k != "RECENT"], "FIT": ser[k == "FIT"], "CHECK": ser[k == "CHECK"], "RECENT": ser[k == "RECENT"],
            "RECENT w/o discovery days": ser[(k == "RECENT") & ~ser.index.isin(TWO)]}[name]
SAM = ["FIT+CHECK", "FIT", "CHECK", "RECENT", "RECENT w/o discovery days"]

# ---- events against counts.csv and t1_days.csv
E = {}; cnt = pd.read_csv(RES + "/counts.csv")
for W, k in [(15, 2.5), (15, 3), (15, 4), (15, 6), (30, 3), (30, 4)]: E[W, k] = both(W, k)
E[15, "size1pct"] = both(15, size=.01)
for (W, k), ev in E.items():
    for s in D:
        r = cnt[(cnt.sym == s) & (cnt.W == W) & (cnt.k == str(k))].iloc[0]; x = ev[ev.sym == s]; sp = x.date.map(smp)
        cmp("events", f"{s} W{W} {k} n", len(x), r.n, 0)
        for q in ("FIT", "CHECK", "RECENT"):
            for nm, sg in (("up", 1), ("dn", -1)): cmp("events", f"{s} W{W} {k} {q}_{nm}", ((sp == q) & (x.dir == sg)).sum(), r[f"{q}_{nm}"], 0)
td = pd.read_csv(RES + "/t1_days.csv"); ev = E[15, 3]; ev["rev"] = reversal(ev)
x = ev.assign(cm=ev.b.map(lambda b: T[b] + 5)).merge(td[td.trigger == "W15 k3"], on=["date", "sym"], how="outer", suffixes=("", "_a"), indicator=True)
cmp("events", "W15 k3 event list: rows in only one list", (x._merge != "both").sum(), 0, 0)
cmp("events", "W15 k3: rows with other trigger bar or direction", ((x.cm != x.close_min) | (x.dir != x.dir_a)).sum(), 0, 0)
cmp("events", "W15 k3: largest reversal-return gap, bp", (x.rev - x.rev_bp).abs().max(), 0, 1e-3)

# ---- P1-P4
t1 = pd.read_csv(RES + "/t1_primary.csv").set_index(["test", "sample"])
p1 = byday(ev, "rev")
up = ev[ev.dir == 1].copy(); adj = []
spk = {s: set(ev[ev.sym == s].date) for s in D}
for e in up.itertuples():
    a = D[e.sym]; sel = np.array([d[:4] == e.date[:4] and d not in spk[e.sym] for d in a["days"]])
    adj.append(e.rev + 1e4 * np.log(a["c"][sel, B1550] / a["o"][sel, e.b + 1]).mean())
up["adj"] = adj; p2 = byday(up, "adj")
for nm, ser in (("P1", p1), ("P2", p2)):
    for q in SAM:
        s_, r = st(pick(ser, q)), t1.loc[(nm, q)]
        for a_, b_, tol in (("n", "n_days", 0), ("est", "est", .01), ("t", "t", .002), ("p", "p", .001), ("wo", "wo_best_day", .01), ("share", "best_day_share", .001)):
            cmp(nm, f"{q} {b_}", s_[a_], r[b_], tol)
e25 = E[15, 2.5]; e25["rev"] = reversal(e25); e25["az"] = e25.z.abs(); dose = e25.groupby("date")[["rev", "az"]].mean()
for q in SAM:
    z = pick(dose, q); cmp("P3", f"{q} rho", stats.spearmanr(z.rev, z.az)[0], t1.loc[("P3", q)].est, .0002); cmp("P3", f"{q} days", len(z), t1.loc[("P3", q)].n_days, 0)
a = D["SPY"]; rg = pd.Series((a["h"].max(1) - a["l"].min(1)) / a["o"][:, 0], a["days"]); sh = {}
for blk in (rg[rg.index < "2025"], rg[rg.index > "2025-02"]):
    m20 = blk.rolling(20).mean().shift(1); med = m20.rolling(250).median(); sh.update((m20 > med)[med.notna()].to_dict())
for q in SAM:
    z = pick(p1, q); g = z.index.map(lambda d: sh.get(d)); A, C = z[[v is not None and bool(v) for v in g]], z[[v is not None and not v for v in g]]
    w = stats.ttest_ind(A, C, equal_var=False); r = t1.loc[("P4", q)]
    for n_, m_, v_, tol in (("est", A.mean() - C.mean(), r.est, .01), ("t", w.statistic, r.t, .002), ("p", w.pvalue, r.p, .002), ("shaky days", len(A), r.n_shaky, 0), ("calm days", len(C), r.n_calm, 0)):
        cmp("P4", f"{q} {n_}", m_, v_, tol)

# ---- horizons (simple returns) and the race
main = ev[ev.date.map(smp) != "RECENT"].copy()
rep = {15: -.04, 30: .21, 60: .80, 120: 3.19, None: 2.87}
for h, v in rep.items(): main["x"] = reversal(main, h, log=False); cmp("horizons", f"P1 cell, {h or '15:55'}, simple returns, 598 days", byday(main, "x").mean(), v, .01)
main["simple"] = reversal(main, None, False)
for sg, v, n in ((1, -1.41, 251), (-1, 8.33, 383)):
    z = byday(main[main.dir == sg], "simple"); cmp("horizons", f"dir {sg:+d} 15:55 mean", z.mean(), v, .01); cmp("horizons", f"dir {sg:+d} days", len(z), n, 0)
def race(e):
    a = D[e.sym]; c = a["c"][e.i, e.b]; hi, lo = a["h"][e.i, e.b + 1:B1550 + 1], a["l"][e.i, e.b + 1:B1550 + 1]; q = e.size / 2
    U, L = hi >= c + q - 1e-9, lo <= c - q + 1e-9; u, l = (U.argmax() if U.any() else 999), (L.argmax() if L.any() else 999)
    if u == l: return "tie" if u < 999 else "neither"
    return "added" if (u < l) == (e.dir == 1) else "given"
main["race"] = [race(e) for e in main.itertuples()]
rr = pd.crosstab(main.date, main.race, normalize="index").mean() * 100
for nm, v in (("given", 48.4), ("added", 51.1), ("tie", .4), ("neither", .1)): cmp("race", nm + " %", rr.get(nm, 0), v, .11, "day average")

# baseline race: every same-year non-spike day of the index, same clock, same % distances; sign = that day's own prior 15-min move
def base_race(e):
    a = D[e.sym]; ok = np.array([d[:4] == e.date[:4] and d not in spk[e.sym] for d in a["days"]]); f = e.size / 2 / a["c"][e.i, e.b]
    c = a["c"][ok, e.b][:, None]; dr = np.sign(a["c"][ok, e.b] - a["c"][ok, e.b - 3]); S_ = slice(e.b + 1, B1550 + 1)
    U, L = a["h"][ok, S_] >= c * (1 + f), a["l"][ok, S_] <= c * (1 - f)
    u, l = np.where(U.any(1), U.argmax(1), 999), np.where(L.any(1), L.argmax(1), 999); w = dr != 0
    return ((u < l).mean() + (l < u).mean()) * 50, ((u == l) & (u == 999)).mean() * 100, np.where(dr > 0, l < u, u < l)[w].mean() * 100
br = pd.DataFrame([base_race(e) for e in main.itertuples()], index=main.date).groupby(level=0).mean().mean()
for v, r, nm in zip(br, (45.9, 7.9, 46.0), ("each way, random sign", "neither", "given back, prior-move sign")): cmp("race", "ordinary days " + nm + " %", v, r, .2)
# years and the 30 wider cells
yy = pd.read_csv(RES + "/t2_years.csv").set_index("year"); al = ev.assign(s=reversal(ev, None, False)); q = byday(al, "s")
for y, g in q.groupby(q.index.str[:4]): cmp("years", y + " mean bp", g.mean(), yy.loc[y].mean_bp, .01)
cc = pd.read_csv(RES + "/t2_cells.csv")
for (W, k), z in E.items():
    if (W, k) == (15, 3): continue
    z = z[z.date < "2024-11"].copy(); nm = f"W{W} " + (k if isinstance(k, str) else f"k{k}")
    for h in (15, 30, 60, 120, 1555):
        z["x"] = reversal(z, None if h == 1555 else h, False); s_ = st(byday(z, "x")); r = cc[(cc.cell == nm) & (cc.horizon == h)].iloc[0]
        cmp("wider cells", f"{nm} {h} mean bp", s_["est"], r.mean_bp, .01); cmp("wider cells", f"{nm} {h} day t", s_["t"], r.day_t, .01)
    if k in (6, "size1pct"):
        for q_, g in (("FIT", z[z.date < "2021"]), ("CHECK", z[z.date > "2021"])): s_ = st(byday(g, "x")); note("POSTHOC", f"{nm} to 15:55, {q_} only", s_["est"], f"t {s_['t']:.2f}, {s_['n']} days, w/o best day {s_['wo']:+.1f}")
# ---- setups
FEE = dict(sec=20.6e-6, taf=.000195, cat=.00005)     # rates in force on 2026-12-23; per-trade TAF cap never reached at normal size
def walk(a, i, b, side, dist, tgt):
    """raw exit from bar b's open. arrays allowed for i. returns exit price and reason."""
    e = a["o"][i, b]; stop, goal = e - side * dist, e + side * dist
    for j in range(b, B1555):
        o, h, l = a["o"][i, j], a["h"][i, j], a["l"][i, j]
        adv, fav = (l, h) if side == 1 else (h, l)
        if side * (adv - stop) <= 1e-9: return (o if side * (o - stop) < 0 else stop), "stop"
        if tgt and side * (fav - goal) >= .01 - 1e-9: return goal, "target"
    return a["o"][i, B1555], "time"
def netR(side, e, x, why, dist):
    c = e * 1e-4 + (max(.02, 4e-4 * x) if why == "stop" else 0 if why == "target" else max(.01, 1e-4 * x))
    c += (x if side == 1 else e) * FEE["sec"] + FEE["taf"] + 2 * FEE["cat"]
    return (side * (x - e) - c) / dist, c / e * 1e4
def trades(ev, fade, entry, tgt, late=0):
    rows = []
    for v in ev.itertuples():
        a = D[v.sym]; side = -v.dir if fade else v.dir; b = v.b + 1
        if entry == "third":
            c0 = a["c"][v.i, v.b]; g = side * (a["c"][v.i, v.b + 1:v.b + 13] - c0) >= v.size / 3 - 1e-9
            if not g.any(): continue
            b = v.b + 1 + g.argmax() + 1
        b += late; e = a["o"][v.i, b]; px, why = walk(a, v.i, b, side, v.size, tgt); R, c = netR(side, e, px, why, v.size)
        rows.append((v.date, v.sym, side, b, e, v.size, px, why, R, side * (px - e) / v.size, c))
    return pd.DataFrame(rows, columns="date sym side b e dist px why R gross cost".split())
fit = pd.read_csv(RES + "/t3_fit.csv").set_index("setup"); mine = {}
for trig, W, k in (("W15k3", 15, 3), ("W30k3", 30, 3), ("W15k4", 15, 4)):
    f = E[W, k][E[W, k].date < "2021"]
    for sd in ("fade", "follow"):
        for en in ("next", "third"):
            for ex in ("eod", "1R"):
                nm = f"{sd}|{trig}|{en}|{ex}"; t = trades(f, sd == "fade", en, ex == "1R"); s_ = st(byday(t, "R")); mine[nm] = s_["t"] if s_["est"] > 0 and s_["n"] >= 40 else -9
                cmp("24 setups FIT", nm + " avg_R", s_["est"], fit.loc[nm].avg_R, .0002); cmp("24 setups FIT", nm + " day_t", s_["t"], fit.loc[nm].day_t, .003)
                cmp("24 setups FIT", nm + " trades", len(t), fit.loc[nm].trades, 0)
top = sorted(mine, key=mine.get)[::-1][:2]; FIN = ["fade|W15k3|third|1R", "fade|W15k4|next|eod"]
cmp("24 setups FIT", "same two finalists picked", float(top == FIN), 1, 0)
chk = pd.read_csv(RES + "/t3_check.csv").set_index(["setup", "sample"]); tt = pd.read_csv(RES + "/t3_trades.csv")
yr = {}
for nm in FIN:
    _, tr, en, ex = nm.split("|"); t = trades(E[15, int(tr[-1])], True, en, ex == "1R"); s = byday(t, "R")
    for q in SAM:
        s_, r = st(pick(s, q)), chk.loc[(nm, q.replace("w/o discovery", "w/o 2 discovery"))]
        for a_, b_, tol in (("n", "days", 0), ("est", "avg_R", .0002), ("t", "day_t", .003), ("wo", "wo_best_day", .0002), ("share", "best_day_share", .002)): cmp(nm, f"{q} {b_}", s_[a_], r[b_], tol)
        z = t[t.date.isin(pick(s, q).index)]; cmp(nm, f"{q} trades", len(z), r.trades, 0)
    z = t[t.date < "2024-11"]; cmp(nm, "FIT+CHECK gross_R", byday(z, "gross").mean(), chk.loc[(nm, "FIT+CHECK")].gross_R, .0002)
    cmp(nm, "FIT+CHECK cost_bp", byday(z, "cost").mean(), chk.loc[(nm, "FIT+CHECK")].cost_bp, .15, "day average; the analyst may average differently")
    h = tt[tt.strategy == nm].merge(t, left_on=["day", "symbol"], right_on=["date", "sym"], how="outer", suffixes=("_a", ""))
    cmp(nm, "trade list: unmatched rows", h[["R", "R_a"]].isna().any(axis=1).sum(), 0, 0)
    cmp(nm, "trade by trade: largest R gap", (h.R - h.R_a).abs().max(), 0, .0005); cmp(nm, "trade by trade: different exit reason", (h.exit_reason.str[:4] != h.why.str[:4]).sum(), 0, 0)
    # bar lines
    a = D["SPY"]; ud = pd.Series(np.sign(a["c"][:, B1555] - a["c"][:, B0950 - 1]), a["days"]); m = pick(s, "FIT+CHECK")
    for l, g in (("SPY-up", 1), ("SPY-down", -1)): cmp(nm, f"FIT+CHECK {l} days avg_R", m[(ud.reindex(m.index) > 0) == (g > 0)].mean(), chk.loc[(nm, f"FIT+CHECK {l} days")].avg_R, .0002, "unchanged SPY counts as down; without that %d flat day(s) down = %.4f" % ((ud.reindex(m.index) == 0).sum(), m[ud.reindex(m.index) == -1].mean()) if g < 0 else "")
    cmp(nm, "FIT+CHECK one bar late avg_R", pick(byday(trades(E[15, int(tr[-1])], True, en, ex == "1R", 1), "R"), "FIT+CHECK").mean(), chk.loc[(nm, "FIT+CHECK one bar late")].avg_R, .0002)
    cmp(nm, "positive years of 9", (m.groupby(m.index.str[:4]).mean() > 0).sum(), {"A": 3, "B": 2}["AB"[FIN.index(nm)]], 0)
    # random-day control: outcomes of every eligible day for each trade, then draws; the day is shared by a day's SPY and QQQ trades or not
    spd = {q: set(E[15, int(tr[-1])].query("sym==@q").date) for q in D}; pool = []
    for v in z.itertuples():
        A = D[v.sym]; r = {}
        for i, d in enumerate(A["days"]):
            if d[:4] == v.date[:4] and d not in spd[v.sym] and d < "2024-11" and not A["miss"][i].any():
                e = A["o"][i, v.b]; ds = v.dist / v.e * e; px, why = walk(A, i, v.b, v.side, ds, ex == "1R"); r[d] = netR(v.side, e, px, why, ds)[0]
        pool.append(r)
    dn = pd.factorize(z.date)[0]; nd = dn.max() + 1; nt = np.bincount(dn)
    ind = np.array([np.fromiter(r.values(), float)[rng.integers(0, len(r), 1000)] for r in pool])
    m1 = np.array([np.bincount(dn, ind[:, j]) / nt for j in range(1000)]).mean(1)
    share = np.zeros((nd, 1000))
    for d in range(nd):
        w = np.flatnonzero(dn == d); ks = sorted(set.intersection(*[set(pool[q]) for q in w])); M = np.array([[pool[q][k_] for k_ in ks] for q in w]).mean(0); share[d] = M[rng.integers(0, len(M), 1000)]
    m2 = share.mean(0); act = m.mean()
    cmp(nm, "random-day control percentile", (m1 < act).mean() * 100, {"A": 78, "B": 24}["AB"[FIN.index(nm)]], 5, "1,000 random draws, other seed")
    cmp(nm, "random-day control mean", m1.mean(), {"A": -.065, "B": -.044}["AB"[FIN.index(nm)]], .005); cmp(nm, "random-day control 95th pct", np.quantile(m1, .95), {"A": .002, "B": .064}["AB"[FIN.index(nm)]], .01)
    note("POSTHOC", nm + " control percentile, SPY and QQQ moved to the same random day", (m2 < act).mean() * 100, f"95th pct {np.quantile(m2, .95):+.3f}R vs actual {act:+.3f}R")

# ---- the two mornings
R = p1.rename("r").to_frame(); sm = ev.assign(s=reversal(ev, None, False)).groupby("date").s.mean()
for d, v, rk in ((TWO[0], -169, 684), (TWO[1], 8.5, 341)):
    cmp("two mornings", d + " reversal, simple bp", sm[d], v, .6); cmp("two mornings", d + " rank of 712", (sm > sm[d]).sum() + 1, rk, 1)
    for s in D:
        b = ev[(ev.date == d) & (ev.sym == s)]; note("two mornings", f"{d} {s} trigger close (min after midnight)", float(T[b.b.iloc[0]] + 5) if len(b) else "none", "dir %s, first qualifying bar" % (b.dir.iloc[0] if len(b) else ""))
for s, r7, r2 in (("SPY", 392, 88), ("QQQ", 426, 108)):
    a = D[s]; c = a["c"]; mv = np.abs(np.log(c[:, 6:IX[715] + 1] / c[:, 3:IX[715] - 2])).max(1) * 1e4; f = pd.Series(mv, a["days"])
    for d, v in zip(TWO, (r7, r2)): cmp("two mornings", f"{s} {d} biggest 15-min morning move bp", f[d], v, .5, "log move, simple would be %.1f" % ((np.exp(f[d] / 1e4) - 1) * 1e4)); note("two mornings", f"{s} {d} rank of that move", float((f > f[d]).sum() + 1), f"of {len(f)} sessions")

# ---- attempts to break the null (all POSTHOC)
m = pick(p1, "FIT+CHECK"); lo, hi = np.quantile(m, [.05, .95])
note("POSTHOC", "P1 winsorised at 5/95%", m.clip(lo, hi).mean(), "t %.2f, 598 days" % st(m.clip(lo, hi))["t"])
note("POSTHOC", "P1 median: Wilcoxon p", stats.wilcoxon(m).pvalue, "median %.2f bp, %.1f%% positive" % (m.median(), (m > 0).mean() * 100))
w = st(m[m.index < "2021"]), st(m[m.index >= "2021"]); q = stats.ttest_ind(m[m.index < "2021"], m[m.index >= "2021"], equal_var=False); note("POSTHOC", "P1 FIT minus CHECK", w[0]["est"] - w[1]["est"], f"t {q.statistic:.2f}, p {q.pvalue:.3f}")
note("POSTHOC", "P1 mean reversal in units of the spike size", (ev.assign(u=ev.rev / (ev["size"] / ev.apply(lambda e: D[e.sym]["c"][e.i, e.b], axis=1) * 1e4)).pipe(lambda d: d[d.date < "2024-11"]).groupby("date").u.mean()).pipe(lambda u: st(u)["est"]), "multiple of spike size; t %.2f" % st(ev.assign(u=ev.rev / (ev["size"] / ev.apply(lambda e: D[e.sym]["c"][e.i, e.b], axis=1) * 1e4)).pipe(lambda d: d[d.date < "2024-11"]).groupby("date").u.mean())["t"])
allp1 = p1; note("POSTHOC", "P1 all samples pooled incl. RECENT", st(allp1)["est"], "t %.2f, %d days" % (st(allp1)["t"], len(allp1)))
def rv0(ev):   # enter at the trigger close instead of the next open
    return np.array([-e.dir * 1e4 * np.log(D[e.sym]["c"][e.i, B1550] / D[e.sym]["c"][e.i, e.b]) for e in ev.itertuples()])
main["r0"] = rv0(main); note("POSTHOC", "P1 entered at the trigger close, FIT+CHECK", byday(main, "r0").mean(), "t %.2f" % st(byday(main, "r0"))["t"])
# live report: are its trigger days the ones this rebuild finds?
u = ev[(ev.sym == "SPY") & (ev.date >= "2026-10-06")]
note("live triggers", "SPY W15 k3 days since 2026-10-06", float(len(u)), "; ".join(f"{e.date[5:]} {(T[e.b]+5)//60}:{(T[e.b]+5)%60:02d} {'up' if e.dir>0 else 'down'}" for e in u.itertuples()))
note("live triggers", "QQQ W15 k3 days since 2026-10-06", float(len(ev[(ev.sym == "QQQ") & (ev.date >= "2026-10-06")])), "report says 15, 12 shared; shared here %d" % len(set(u.date) & set(ev[ev.sym == "QQQ"].date)))
v = pd.concat([pd.read_parquet(f) for f in glob.glob(os.environ["B11_DATA"] + "/SPY_*.parquet")]).pipe(lambda d: d[~d.date.isin(EARLY)])
g = v[v.m >= 780].groupby("date").v.sum() / v.groupby("date").v.sum(); note("data", "SPY kept days with < 25% of volume after 13:00 (hidden half days)", float((g < .25).sum()), " ".join(g[g < .25].index[:9]))
c = pd.DataFrame(CMP); c.to_csv(RES + "/sk1_compare.csv", index=False); k = c[c.match != ""]
print(len(k), "compared,", (k.match == True).sum(), "match"); pd.set_option("display.width", 250, "display.max_colwidth", 210, "display.max_rows", 200)
print(k[k.match != True].to_string()); print(c[c.match == ""][["item", "rebuilt", "note"]].to_string()); print(c[c.item.str.contains("percentile|control")].to_string())
