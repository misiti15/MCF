"""B19 step 4: one row per trade (PREREG.md). SW_DATA=<scratch> python trades.py t1scan | t1 FIT|CHECK | t234 FIT|CHECK
r = stock return minus beta x SPY over the same minutes, in bp, long direction; side = the story's direction. Educational only - not financial advice."""
import glob, sys
from multiprocessing import get_context
import numpy as np, pandas as pd, lib
D = lib.D
def elig(): return pd.read_parquet(D + "/elig.parquet")
def files(kind, days):
    """yield (day, syms, x) for wanted days"""
    for f in sorted(glob.glob(f"{D}/{kind}/*.npz")):
        z = np.load(f); dd = z["day"]; u = [d for d in np.unique(dd) if d in days]
        if u:
            x, s = z["x"], z["sym"]
            for d in u: k = dd == d; yield d, s[k], x[k]
def fopen(o, j):
    """first bar with an open at or after j (per row): index, price; index -1 if none"""
    f = np.isfinite(o[:, j:]); i = np.where(f.any(1), f.argmax(1) + j, -1); return i, np.where(i >= 0, o[np.arange(len(o)), i], np.nan)
def leg(x, off, spy, j, k):
    """raw return and SPY return from the open at bin j to the open at bin k (10-min bins; 38 = 15:50); fallback later bar, then the official close"""
    o = x[:, 0]; i, a = fopen(o, j); q, b = fopen(o, k); b = np.where(q >= 0, b, off); i = np.where((i < 0) | (i >= k), -1, i); so = spy[0]; sa = so[np.maximum(i, 0)]; sb = so[np.minimum(np.where(q >= 0, q, 39), 39)]
    return np.where(i >= 0, b / a - 1, np.nan) * 1e4, (sb / sa - 1) * 1e4, a
def cost(p, beta, early, legs2=True): c = 100 / p; return (1 + c) * np.where(early, 1.4, 1) + np.maximum(c, 1) + .4 + beta * 2
def t234(per):
    e = lib.events(); e = e[lib.period(e.date) == per]; E = elig(); E = E[E.adv >= 5e7]; E = {d: g.set_index("sym") for d, g in E[E.date.isin(set(e.date) | set(e.sig))].groupby("date")}; days = set(e.date) | set(e.sig); X = {}
    for d, s, x in files("b10", days):
        i = np.flatnonzero(s == "SPY")[0]; g = E[d]; k = np.array([q in g.index for q in s]); X[d] = (g.loc[s[k]], x[k], x[i])
    sc = pd.read_parquet(D + "/daily.parquet", columns=["sym", "day", "rc"]); SC = sc[sc.sym == "SPY"].set_index("day").rc
    assert days <= set(X), sorted(days - set(X))[:5]; O = []
    def emit(t, h, g, x, spy, side, j, kind="main"):
        r, m, p = leg(x, g.roff.to_numpy(), spy, j, 38); r2, m2, _ = leg(x, g.roff.to_numpy(), spy, j + 1, 38); b = g.beta.to_numpy(); k = np.isfinite(r) & (side != 0)
        O.append(pd.DataFrame(dict(test=t, role=h.role, ev=h.ev, date=h.date, sym=g.index[k], kind=kind, side=side[k], r=(r - b * m)[k], raw=r[k], spy=m[k], late=(r2 - b * m2)[k], cost=cost(p, b, j < 6)[k], etb=g.etb[k].to_numpy(), dead=g.dead[k].to_numpy(), beta=b[k], atrp=g.atrp[k].to_numpy())))
    for h in e.itertuples():
        g, x, spy = X[h.date]
        if h.test == "T2":
            g0, x0, s0 = X[h.sig]; o = x0[:, 0, 38]; push = g0.roff / o - 1 - g0.beta * (SC[h.sig] / s0[0, 38] - 1); sh = pd.Series(np.nan_to_num(x0[:, 2, 39]), g0.index) * g0.roff / g0.adv; q = pd.DataFrame(dict(push=push, sh=sh)).dropna()
            q = q[q.index.isin(g.index)]; q = q[q.sh.rank(pct=True) > .8]; pr = q.push.rank(pct=True); sd = pd.Series(np.where(pr <= .2, 1, np.where(pr > .8, -1, 0)), q.index).reindex(g.index).fillna(0).to_numpy(); emit("T2", h, g, x, spy, sd, 2)      # 09:50 = bin 2
            a, _, _ = leg(x, g.roff.to_numpy(), spy, 2, 38); p950 = fopen(x[:, 0], 2)[1]; n = len(O) - 1; ov = pd.Series((p950 / (g.pc_adj * g.rfac) - 1) * 1e4, g.index); O[n]["overnight"] = ov.reindex(O[n].sym).to_numpy()
        elif h.test == "T3":
            for t, j in (("T3a", 3), ("T3b", 21)):                                          # 10:00 = bin 3, 13:00 = bin 21; decision price = close of the bar before
                p = pd.DataFrame(x[:, 1, :j]).ffill(axis=1).iloc[:, -1].to_numpy(); G = np.where(p >= 200, 10., 5.); A = g.atrp.to_numpy() * p; ok = p >= 50
                near = np.round(p / G) * G; dist = (near - p) / A; real = np.where(ok & (np.abs(dist) >= .1) & (np.abs(dist) <= .5), np.sign(dist), 0); emit(t, h, g, x, spy, real, j)
                c = np.stack([(np.round(p / G) + z + f) * G for z in (-1, 0, 1) for f in (-.3, .3)]); f = c[np.abs(c - p).argmin(0), np.arange(len(p))]; df = (f - p) / A; fake = np.where(ok & (np.abs(df) >= .1) & (np.abs(df) <= .5), np.sign(df), 0); emit(t, h, g, x, spy, fake, j, "fake"); emit(t, h, g, x, spy, np.where(np.abs(dist) > .5, fake, 0), j, "fakeonly")
        else:
            v = g.ytd if h.test == "T4a" else g.lastyr if h.role == "event" or True else None; pr = v.rank(pct=True).to_numpy(); s = -1 if h.test == "T4a" else 1; emit(h.test, h, g, x, spy, np.where(pr <= .1, s, np.where((pr > .4) & (pr <= .6), -s, 0)).astype(float), 3)
    o = pd.concat(O, ignore_index=True); o.to_parquet(f"{D}/tr234_{per}.parquet"); print(per, o.groupby(["test", "role", "kind"]).agg(n=("r", "size"), days=("date", "nunique")).to_string())
# ---- T1 ----
def runs(miss):
    """list of (start, length) of runs of True"""
    d = np.diff(np.r_[0, miss.astype(int), 0]); a = np.flatnonzero(d == 1); return list(zip(a, np.flatnonzero(d == -1) - a))
def scan(f):
    """halts and control candidates, decision-time facts only (nothing after the entry minute)"""
    z = np.load(f); dd, ss, X = z["day"], z["sym"], z["x"]; R = []; g = EL
    for d in np.unique(dd):
        k = np.flatnonzero(dd == d); sp = [i for i in k if ss[i] == "SPY"][0]; spm = np.isnan(X[sp][0]); ge = g.get(d)
        if ge is None: continue
        for i in k:
            if ss[i] == "SPY" or ss[i] not in ge.index: continue
            o, h, l, c, v, n = X[i]; m = np.isnan(o); pc = ge.at[ss[i], "pc_adj"] * ge.at[ss[i], "rfac"]; rr = [(a, L) for a, L in runs(m) if L >= 4]; hh = np.fmax.accumulate(h); ll = np.fmin.accumulate(l); done = False
            for a, L in rr:
                q = a + L                                                                    # reopening minute
                if done or a < 16 or q < 21 or q > 349 or m[a - 10:a].sum() > 1 or spm[a:q].any(): continue
                p5 = o[a - 5] if np.isfinite(o[a - 5]) else c[:a - 5][np.isfinite(c[:a - 5])][-1]; last = c[:a][np.isfinite(c[:a])][-1]; mv = last / p5 - 1
                if abs(mv) < .04 or (hh[q] - ll[q]) / pc < .08: continue
                R.append((d, ss[i], "halt" if L <= 12 else "news", a, L, q, mv, last, o[q], c[q], (hh[q] - ll[q]) / pc, sum(1 for b, _ in rr if b < a), i)); done = L <= 12
            if not rr or rr[0][0] > 16:                                                      # control: no empty run BEFORE the entry (a later halt is allowed: it is not known yet)
                p5 = np.r_[np.full(4, np.nan), o[:-4]]; mv = c / p5 - 1; w = np.flatnonzero((np.abs(mv) >= .04) & ((hh - ll) / pc >= .08)); w = w[(w >= 16) & (w <= min(345, rr[0][0] - 3 if rr else 345))]
                if len(w): q = w[0]; R.append((d, ss[i], "ctl", q - 4, 0, q + 1, mv[q], c[q], np.nan, c[q], (hh[q] - ll[q]) / pc, 0, i))        # entry two minutes after the move's minute = q + 1 + 1
    return pd.DataFrame(R, columns="date sym kind a L q mv last reopen dec rng prior row".split()).assign(f=f)
def t1scan():
    global EL; E = elig(); EL = {d: g.set_index("sym") for d, g in E[E.rng >= .08].groupby("date")}
    with get_context("fork").Pool(4) as p: R = pd.concat(p.map(scan, sorted(glob.glob(D + "/b1/*.npz"))), ignore_index=True)
    R.to_parquet(D + "/t1cand.parquet"); R["per"] = lib.period(R.date); R["dir"] = np.where(R.mv > 0, "up", "down"); print(R.groupby(["kind", "per", "dir"]).agg(n=("sym", "size"), days=("date", "nunique"), L=("L", "median")).to_string()); print("halts by run length", R[R.kind != "ctl"].L.clip(upper=13).value_counts().sort_index().to_dict())
def match():
    """up to 5 controls per halt: same month, direction, half of the day, closest |move|; deterministic"""
    R = pd.read_parquet(D + "/t1cand.parquet"); R["key"] = R.date.str[:7] + np.where(R.mv > 0, "U", "D") + np.where(R.q < 150, "a", "p"); H = R[R.kind == "halt"].copy(); H["hid"] = np.arange(len(H)); C = {k: g for k, g in R[R.kind == "ctl"].groupby("key")}; out = [H]
    for h in H.itertuples():
        g = C.get(h.key)
        if g is not None: j = np.argsort(np.abs(np.abs(g.mv.to_numpy()) - abs(h.mv)), kind="stable")[:5]; x = g.iloc[j].copy(); x["hid"] = h.hid; x["hdate"] = h.date; out.append(x)
    return pd.concat(out)
def t1(per):
    R = match(); R = R[lib.period(R.date) == per]; bad = D + "/t1_unconfirmed.parquet"; E = elig().set_index(["date", "sym"]); O = []
    for f, g in R.groupby("f"):
        z = np.load(f); X = z["x"]; dd, ss = z["day"], z["sym"]; S = {d: X[np.flatnonzero((dd == d) & (ss == "SPY"))[0]][0] for d in g.date.unique()}
        for h in g.itertuples():
            o = X[h.row][0]; so = S[h.date]; e = E.loc[(h.date, h.sym)]; b = e.beta; i0 = h.q + 1
            for t, dur in (("day", None), ("30m", 30)):
                res = []
                for dl in (0, 1):
                    i = fopen(o[None], i0 + dl)[0][0]
                    if i < 0 or i > 350: res.append((np.nan,) * 5); continue
                    x = 380 if dur is None else min(i + dur, 380); q = fopen(o[None], x)[0][0]; ex = o[q] if q >= 0 else e.roff; qi = q if q >= 0 else 389; sp = lambda u: so[u:][np.isfinite(so[u:])][0] if np.isfinite(so[u:]).any() else so[np.isfinite(so)][-1]; m = (sp(qi) / sp(i) - 1) * 1e4; raw = (ex / o[i] - 1) * 1e4; res.append((raw - b * m, raw, m, o[i], qi))
                if not np.isfinite(res[0][0]): continue
                w = np.isnan(o[i0:res[0][4]]); O.append((("T1a" if h.mv < 0 else "T1b") if t == "day" else ("T1c" if h.mv < 0 else "T1d"), "event" if h.kind == "halt" else "control", h.hid, h.date, h.hdate if h.kind == "ctl" else h.date, h.sym, -np.sign(h.mv), res[0][0], res[0][1], res[0][2], res[1][0], res[0][3], b, bool(e.etb), bool(e.dead), h.q, h.L, h.mv, h.reopen / h.last - 1, h.prior, any(L >= 4 for _, L in runs(w)), res[0][4] - i0))
    o = pd.DataFrame(O, columns="test role hid date ev sym side r raw spy late px beta etb dead q L mv jump prior crosses hold".split()); o["cost"] = cost(o.px, o.beta, o.q < 60); o["kind"] = "main"; o.to_parquet(f"{D}/tr1_{per}.parquet"); print(o.groupby(["test", "role"]).agg(n=("r", "size"), days=("date", "nunique"), crosses=("crosses", "mean")).to_string())
if __name__ == "__main__":
    a = sys.argv
    if a[1] == "CHECK" or (len(a) > 2 and a[2] == "CHECK"): import os; assert os.path.exists(__file__.rsplit("/", 2)[0] + "/results/power.csv"), "freeze and power first"
    {"t1scan": t1scan, "t1": lambda: t1(a[2]), "t234": lambda: t234(a[2])}[a[1]]()
