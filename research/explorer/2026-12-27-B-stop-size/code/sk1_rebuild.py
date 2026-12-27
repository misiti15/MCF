"""B17 skeptic 1: independent rebuild from the raw 5-minute parquet files (own code; does not import stops.py, score.py or panel.py).
Per sampled symbol: ATR20, entry, stops 0.25/0.5/1/none x exits H/T, costs, compared with trades_<rg>.parquet; 4 events and 5 pool rules re-detected; stop-fill variants.
python sk1_rebuild.py old|new part parts   env B16_DATA, SK1_TMP. Educational only - not financial advice."""
import os, pickle, sys, time
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B16_DATA"]); TMP = Path(os.environ["SK1_TMP"]); TMP.mkdir(exist_ok=True, parents=True); REPO = Path(__file__).resolve().parents[4]
SEED, NSYM = 20261227, 160
EARLY = ["2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"]; OUTAGE = ["2026-12-02", "2026-12-03", "2026-12-15", "2026-12-16"]
SPAN = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23")); STOPS = {"25": .25, "50": .5, "100": 1., "none": np.inf}
RULES = {124: (-1, 95e6, 1100, 1300), 125: (-1, 20e6, 1100, 1300), 132: (1, 95e6, 1130, 1400), 56: (1, 20e6, 1300, 1500), 166: (1, 50e6, 1400, 1500)}

def raw(sym, rg):
    d = pd.read_parquet(D / f"5Min_{rg}" / f"{sym.replace('/', '_')}.parquet"); ny = d.ts.dt.tz_convert("America/New_York"); d["date"] = ny.dt.strftime("%Y-%m-%d"); d["m"] = ny.dt.hour * 60 + ny.dt.minute
    assert not d.date.between("2024-11-01", "2025-02-28").any(); return d.drop_duplicates(["date", "m"]).sort_values(["date", "m"])
def tables(d, cal):
    x = d[(d.m >= 570) & (d.m < 960) & ~(d.date.isin(EARLY) & (d.m >= 780))]; return {c: x.pivot(index="date", columns="m", values=c).reindex(index=cal, columns=range(570, 960, 5)).to_numpy(np.float64) for c in ("open", "high", "low", "close", "volume")}
def facts(d, cal, fac):
    x = d[(d.m >= 570) & (d.m < 960) & ~(d.date.isin(EARLY) & (d.m >= 780))]; g = x.assign(dol=x.close.astype(float) * x.volume).groupby("date"); z = pd.DataFrame(dict(hi=g.high.max(), lo=g.low.min(), cl=g.close.last(), dol=g.dol.sum()), dtype=float).reindex(cal)
    z["op"] = x[x.m == 570].set_index("date").open.astype(float).reindex(cal); z["yc"] = z.cl.ffill().shift(1); z["jump"] = (z.op / z.yc - 1).abs(); tr = z[["hi", "yc"]].max(axis=1) - z[["lo", "yc"]].min(axis=1); tr[z.jump > .4] = np.nan
    z["atr"] = tr.rolling(20, min_periods=20).mean().shift(1); z["adv"] = z.dol.where(z.dol > 0).rolling(20, min_periods=20).mean().shift(1); z["f"] = fac.reindex(cal); z["rawy"] = z.yc * z.f.shift(1); z["yh"], z["yl"] = z.hi.shift(1), z.lo.shift(1); return z
def ff(M): return pd.DataFrame(M).ffill(axis=1).to_numpy()
def beta(G, S, z):
    r = lambda o, c: c / np.c_[o[:, :1], ff(c)[:, :-1]] - 1
    a, b = ff(G["close"]), ff(S["close"]); y = r(G["open"], a); x = r(S["open"], b); y[~(z.jump <= .4).to_numpy()] = np.nan; h = np.isfinite(y).all(1); roll = lambda v: pd.Series(np.where(h, v, np.nan)).rolling(60, min_periods=50).mean().shift(1).to_numpy(); return np.clip(roll((x * y).sum(1)) / roll((x * x).sum(1)), .2, 2.5)
def exits(G, S, t, a, s, atr, stop, tgt, mode="base"):
    """vectorised path: everything as signed price from the entry. a = entry bar. mode base = PREREG; close = judged on bar closes, sold at the next printed open; worst = the stop bar's extreme; thru = a print must go 1 bp past the stop"""
    n = len(t); col = np.arange(78); O, C = G["open"][t], G["close"][t]; H, L = G["high"][t], G["low"][t]; r = np.arange(n); e = O[r, a]; sg = s[:, None]; live = (col >= a[:, None]) & (col < 77) & np.isfinite(C)
    mv = lambda P: sg * (P - e[:, None]); lo = np.where(sg > 0, mv(L), mv(H)); hi = np.where(sg > 0, mv(H), mv(L)); op, cl = mv(O), mv(C); K = -stop * atr; T = tgt * atr; k2 = K[:, None]; t2 = T[:, None]
    bad = live & ((lo <= k2) if mode in ("base", "worst") else (cl <= k2) if mode == "close" else (lo <= k2 - 1e-4 * e[:, None])); good = live & (hi >= t2); hit = bad | good; j = np.where(hit.any(1), hit.argmax(1), 77); on = hit.any(1); first = j == a; oj = op[r, j]
    over = on & ~first & (oj >= T); st = on & ~over & bad[r, j]; tg = on & ~st; both = st & good[r, j]; x = np.where(st, np.where(~first & (oj < K), oj, K), np.where(tg, T, np.nan)); kind = np.where(st, 2, np.where(tg, 1, 0)); late = np.zeros(n, bool); flat = ~on
    if mode == "worst": x = np.where(st, lo[r, j], x)
    if mode == "close":                                                    # next printed open after the breaching close
        nx = pd.DataFrame(op).bfill(axis=1).to_numpy(); x = np.where(st, nx[r, np.minimum(j + 1, 77)], x)
    end = op[:, 77]; m = flat & np.isfinite(end); x[m] = end[m]; miss = flat & ~np.isfinite(end); late |= miss; nxt = np.full(n, np.nan)
    if miss.any():
        fo = G["open"][:, 0]
        for q in np.flatnonzero(miss):
            w = fo[t[q] + 1:t[q] + 6]; w = w[np.isfinite(w)]; nxt[q] = s[q] * (w[0] - e[q]) if len(w) else np.nan
        x[miss] = nxt[miss]
    kind = np.where(flat & (x <= K), 2, kind); spy = np.where(on, S["close"][t, j], S["open"][t, 77]) / S["open"][t, a] - 1; return e, x / e * 1e4, kind, j - a + 1, both, late, spy * 1e4
def pool(sym, d, mkt, rg):
    """5 pool rules from their written conditions, on the plain bar series. Returns rule, date, start bar number of the first signal"""
    x = d.reset_index(drop=True); c, h, l, o, v = (x[q].astype(float) for q in ("close", "high", "low", "open", "volume")); g = x.date; ds = pd.DataFrame(dict(h=h.groupby(g).max(), l=l.groupby(g).min(), c=c.groupby(g).last(), o=o.groupby(g).first(), dv=(c * v).groupby(g).sum())); pc = ds.c.shift(1)
    tr = pd.concat([ds.h - ds.l, (ds.h - pc).abs(), (ds.l - pc).abs()], axis=1).max(axis=1); atr = g.map(tr.rolling(14, min_periods=10).mean().shift(1)); adv = g.map(ds.dv.shift(1).rolling(20, min_periods=5).mean()); op = g.map(ds.o); gap = g.map((ds.o / pc - 1) * 100)
    vw = ((h + l + c) / 3 * v).groupby(g).cumsum() / v.groupby(g).cumsum(); above = (c - vw) / vw * 100; ago = above.shift(3); lost = (above < 0) & (ago >= 0); d1 = c.diff(); up, dn = d1.clip(lower=0).rolling(14).sum(), (-d1.clip(upper=0)).rolling(14).sum(); rsi = (100 - 100 / (1 + up / dn.replace(0, np.nan))).where(dn != 0, 100.); rsi[:14] = np.nan
    s20 = c.rolling(20).mean(); d20 = (c / s20 - 1) * 100; sl = (s20 / s20.shift(5) - 1) * 100; e = lambda n: c.ewm(span=n, adjust=False).mean(); ed = (e(9) - e(21)) / e(21) * 100; cm = x.m + 5; tod = cm // 60 * 100 + cm % 60; key = pd.MultiIndex.from_arrays([x.date, x.m]); sf, qf = (pd.Series(mkt[q].reindex(key).to_numpy()) for q in ("SPY", "QQQ"))
    f = np.float32; F = lambda a: a.astype(f); cond = {124: (F(qf) < 0) & (F(d20) >= f(.32)) & lost, 125: (F((c - op) / atr) <= f(-.78)) & (F(gap) <= f(-1.2)) & (F(sf) < 0) & lost, 132: (F(qf) > f(.6)) & (F(rsi - rsi.shift(3)) <= f(-9.1)) & (F(d20) >= f(.59)), 56: (F(qf) < f(-.3)) & (F(sl) >= f(.46)) & lost, 166: (F(ed) >= f(.15)) & (F(sf) < f(-.25)) & lost}; R = []
    for q, (s, fl, a, b) in RULES.items():
        w = cond[q] & (adv >= fl) & (tod >= a) & (tod <= b) & atr.notna() & rsi.notna(); y = x[w].drop_duplicates("date"); R.append(pd.DataFrame(dict(rule=q, date=y.date, k=(y.m - 570) // 5)))
    return pd.concat(R)
def events(G, z, ok):
    """first signal of the day: 1 opening-range break, 3 yesterday's high/low break, 5 one-ATR day, 10 VWAP stretch; walked with plain running values"""
    C = ff(G["close"]); H, L, V = G["high"], G["low"], G["volume"]; v = np.nan_to_num(V); w = np.cumsum(np.nan_to_num((H + L + G["close"]) / 3 * V), 1) / np.maximum(np.cumsum(v, 1), 1); real = np.isfinite(G["close"]); near = pd.DataFrame(real.astype(float)).T.rolling(3, min_periods=1).max().T.to_numpy() > 0; yc, atr = z.yc.to_numpy()[:, None], z.atr.to_numpy()[:, None]; op = z.op.to_numpy()[:, None]; yh, yl = z.yh.to_numpy()[:, None], z.yl.to_numpy()[:, None]
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore"); oh, ol = np.nanmax(H[:, :4], 1)[:, None], np.nanmin(L[:, :4], 1)[:, None]
        c = {(1, 1): C > oh, (1, -1): C < ol, (3, 1): (C > yh) & (op < yh), (3, -1): (C < yl) & (op > yl), (5, 1): C >= yc + atr, (5, -1): C <= yc - atr, (10, 1): C >= w + .75 * atr, (10, -1): C <= w - .75 * atr}
    R = []
    for (e, s), m in c.items(): m = m & near & ok[:, None]; k = np.where(m.any(1), m.argmax(1), -1); t = np.flatnonzero((k >= 4) & (k <= 51)); R.append(pd.DataFrame(dict(ev=e, side=s, t=t, k=k[t])))
    return pd.concat(R)
def cost(k, ent_k, cent, gap3, basis="study"):
    c = (np.where(ent_k + 1 < 12, 1.4, 1.) * (cent + 1) + np.where(k == 2, np.maximum(2 * cent, 4), np.where(k == 1, 0, np.maximum(cent, 1)))) * np.where(gap3, 3, 1) + 1.4; return c
def ctx(rg):
    spy = raw("SPY", rg); cal = sorted(x for x in spy.date.unique() if x <= "2026-12-23"); use = np.array([x not in EARLY + OUTAGE for x in cal]); S = {k: v[use] for k, v in tables(spy, cal).items()}; S["close"] = ff(S["close"]); mk = {}
    for q in ("SPY", "QQQ"): x = raw(q, rg); mk[q] = pd.Series((x.close.astype(float) / x.groupby("date").open.transform("first") - 1).to_numpy() * 100, index=pd.MultiIndex.from_arrays([x.date, x.m]))
    return cal, use, S, mk, pd.read_parquet(D / "factor.parquet")
def sample(rg):
    sym = pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["sym"]; k = pd.read_csv(REPO / "research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv", keep_default_na=False); etb = set(k[(k.kind == "STOCK") & (k.etb.astype(str) == "True")].symbol)
    have = [s for s in sorted(etb & set(sym)) if s != "SPY" and (D / f"5Min_{rg}/{s.replace('/', '_')}.parquet").exists()]; return sorted(np.random.default_rng(SEED).choice(have, NSYM, replace=False)), {s: i for i, s in enumerate(sym)}
def one(sym, i, rg, C):
    cal, use, S, mk, fac = C; d = raw(sym, rg); f = fac[fac.symbol == sym].set_index("date").f; Zf = facts(d, cal, f); G = {k: v[use] for k, v in tables(d, cal).items()}; z = Zf[use]; b = beta(G, S, z); pct = z.atr / z.yc
    core = ((z.rawy >= 5) & pct.between(.015, .12) & (z.jump <= .4)).to_numpy() & np.isfinite(b) & z.f.notna().to_numpy(); big = core & (z.adv >= 50e6).to_numpy(); evok = ((z.rawy >= 5) & pct.between(.015, .12) & (z.jump <= .4) & (z.adv >= 50e6)).to_numpy() & np.isfinite(b) & np.isfinite(G["open"][:, 4])
    lo, hi = SPAN[rg]; inn = (z.index >= lo) & (z.index <= hi); T = pd.read_parquet(D / f"trades_{rg}.parquet", filters=[("i", "==", i)]); T = T[inn[T.t]].reset_index(drop=True)
    pe = pool(sym, d, mk, rg) if rg == "old" else pd.DataFrame(dict(rule=[], date=[], k=[])); pe["t"] = pd.Index(z.index).get_indexer(pe.date); pe = pe[pe.t >= 0]; pe = pe[inn[pe.t.astype(int)] & core[pe.t.astype(int)]]; ee = events(G, z, evok); ee = ee[inn[ee.t]]
    if not len(T): return None, pe.assign(i=i), ee.assign(i=i), dict(i=i, sym=sym, n=0)
    t, k, s = T.t.to_numpy(int), T.k.to_numpy(int), T.side.to_numpy(float); a = k + 1; atr = z.atr.to_numpy()[t]; el = np.where(T.src == 1, core[t], big[t]); O = T[["src", "fam", "i", "t", "k", "side", "style"]].copy(); O["elig"] = el; X = {}
    for x, tg in (("H", np.inf), ("T", .5)):
        for nm, st in STOPS.items():
            e, g, kd, j, bo, la, spy = exits(G, S, t, a, s, atr, st, tg); O[f"g{x}{nm}_m"] = g; O[f"h{x}{nm}_m"] = g - s * b[t] * spy; O[f"k{x}{nm}_m"] = np.where(np.isfinite(e), kd, -1); O[f"j{x}{nm}_m"] = j
            for q in "ghkj": O[f"{q}{x}{nm}"] = T[f"{q}{x}{nm}"]
    for md in ("close", "worst", "thru"):
        for nm in ("25", "50", "100"): O[f"{md}{nm}"] = exits(G, S, t, a, s, atr, STOPS[nm], np.inf, md)[1]
    O["cent_m"] = 1e4 * .01 / (e * z.f.to_numpy()[t]); O["cent"] = T.cent; O["atr_m"] = atr / e * 1e4; O["atrbp"] = T.atrbp; O["gap3"] = T.gap3; O["gap3_m"] = z.jump.to_numpy()[t] >= .2; O["nof"] = ~np.isfinite(e); O["late_entry"] = T.late_entry
    fchg = (z.f / z.f.shift(1) - 1).abs() > .04; near = fchg.astype(float).rolling(21, min_periods=1).max().to_numpy() > 0; O["split21"] = near[t]; O["splitday"] = fchg.to_numpy()[t]; O["gapbars"] = [int((~np.isfinite(G["close"][tt, aa:])).sum()) for tt, aa in zip(t, a)]
    return O, pe.assign(i=i), ee.assign(i=i), dict(i=i, sym=sym, n=len(T), eligible_days=int((big & inn).sum()), ctrl=int(((T.src == 2) & (T["style"] == 1)).sum()), splits=int((fchg.to_numpy() & inn).sum()))
if __name__ == "__main__":
    rg, p, P = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); t0 = time.time(); C = ctx(rg); L, ix = sample(rg); A, B, E, M = [], [], [], []
    for s in L[p::P]: a, b, e, m = one(s, ix[s], rg, C); A.append(a); B.append(b); E.append(e); M.append(m)
    A = pd.concat([a for a in A if a is not None], ignore_index=True); f = A.select_dtypes("float64").columns; A.to_parquet(TMP / f"{rg}_{p}.parquet"); pd.concat(B).to_parquet(TMP / f"pool_{rg}_{p}.parquet"); pd.concat(E).to_parquet(TMP / f"ev_{rg}_{p}.parquet"); pd.DataFrame(M).to_csv(TMP / f"meta_{rg}_{p}.csv", index=False); print(rg, p, len(M), "symbols", len(A), "rows", round(time.time() - t0), "s")
