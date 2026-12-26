"""B13 trades: the first signal per symbol-day of the 111 frozen GEN-POOL-1222 shorts, with outcomes on two fill bases, plus the same-minute average short in easy-to-borrow stocks.
Signals: same feature code as the 2-year screen (heat_frame, extra_features, arena.indicators), as in B12 fires.py. Outcomes: the panel's 5-minute path (generator/data.py sim), short side.
  pub = entry at the signal bar's close, stop filled at its level, production cost (the pool's published basis)
  nx  = entry at the NEXT minute's open (open of the 5-minute bar that starts at the signal close), stop / target re-anchored there, a stop gapped through fills at that bar's open,
        cost = production cost + 1.4 bp (borrow, SEC fee) + 3 bp on every stop fill incl. trailing (at least as strict as LR8). Flat at 15:55.
Usage: MCF_ROOT=<trunk> B13_DATA=<scratch> python build.py five | ctx old|new | fires old|new | merge old|new. Educational only - not financial advice."""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numba, numpy as np, pandas as pd
ROOT = Path(os.environ["MCF_ROOT"]); sys.path.insert(0, str(ROOT)); HERE = Path(__file__).resolve().parents[4]; DATA = Path(os.environ["B13_DATA"])
sys.path.insert(0, str(Path(__file__).parent))
from classes import classes
from mcf.research.arena.indicators import compute
from mcf.research.generator.data import _mult
from mcf.research.generator.spec import CONTEXT, WINDOWS
from mcf.research.heat import heat_frame
from mcf.research.setup_lab import extra_features
GEO = {"t05s1": (.5, 1., 0.), "t1s1": (1., 1., 0.), "t1s05": (1., .5, 0.), "t05s05": (.5, .5, 0.), "hold": (0., 1., 0.), "holdtr": (0., 1., 1.)}; GN = list(GEO)
RNG = {"old": ("2021-01-04", "2024-09-30"), "new": ("2024-10-01", "2026-12-23")}; FLOOR = [20e6, 50e6, 95e6, 150e6]; ATRB = [2., 3., 4.5, 7.]
OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater, "==": np.equal}; D0 = pd.Timestamp("2020-01-01"); ND = 2600
SYMS = open(HERE / "research/lab_symbols.txt").read().split(); CL = classes()

def rules():
    p = pd.read_csv(HERE / "research/gen_pool_1222/pool.csv"); p = p[p.side == "short"]; R = []
    for i, s, m in zip(p.pool_id, p.spec_json, p.mechanism_class):
        j = json.loads(s); w = WINDOWS[j["window"]]; R.append(dict(id=i, lo=w[0], hi=w[1], adv=float(j["min_adv"]), conds=j["conds"], geom=j["geom"], mech=m))
    assert len(R) == 111; return R

@numba.njit(cache=True)
def path(o, h, l, c, tod, end, ent, Rv, cent, tier, up, dn, tr, nxt):
    """short. returns gross R, cost R (production), stop flag, entry; ent = signal rows, end[i] = last row of the session at or before 15:55"""
    n = len(ent); G = np.full(n, np.nan); C = np.full(n, np.nan); K = np.zeros(n, np.int8); E = np.full(n, np.nan)
    for q in range(n):
        i = ent[q]; R = Rv[q]
        if not (R > 0) or end[i] <= i: continue
        if nxt and tod[i + 1] // 100 * 60 + tod[i + 1] % 100 != tod[i] // 100 * 60 + tod[i] % 100 + 5: continue
        e = o[i + 1] if nxt else c[i]; stop = e + dn * R; tgt = e - up * R; mfe = 0.; x = c[end[i]]; k = 0
        for j in range(i + 1, end[i] + 1):
            if h[j] >= stop: x = max(stop, o[j]) if nxt else stop; k = 2; break
            if up > 0 and l[j] <= tgt: x = tgt; k = 1; break
            mfe = max(mfe, (e - l[j]) / R)
            if tr > 0 and mfe >= tr: stop = min(stop, e - (mfe - tr) * R)
        u = .01 * cent[q]; ec = (u + e * 1e-4) * _mult(tod[i]); xc = 0. if k == 1 else u + x * 1e-4 + (2 * u if k == 2 else 0.)
        G[q] = (e - x) / R; C[q] = tier[q] * (ec + xc) / R; K[q] = k; E[q] = e
    return G, C, K, E

def bars5(s, rg):
    f = DATA / f"5Min_{rg}" / f"{s.replace('/', '_')}.parquet"
    if not f.exists(): return None
    d = pd.read_parquet(f).drop_duplicates("ts").set_index("ts").sort_index().astype(float); return d if len(d) >= 300 else None

def _five(s):                                                                     # recent period: 1-minute cache -> 5-minute bars, adv20 from 1-minute dollar volume as in the frames
    f = Path(os.environ["B13_1MIN"]) / f"{s.replace('/', '_')}.parquet"
    if not f.exists(): return 0
    d = pd.read_parquet(f); dd = d.index.date; assert not any(pd.Timestamp("2024-11-01").date() <= x <= pd.Timestamp("2025-02-28").date() for x in np.unique(dd))
    b = d.resample("5min", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna(subset=["open"])
    b["dv"] = (d.close * d.volume).groupby(pd.DatetimeIndex(d.index).floor("5min")).sum().reindex(b.index); b.index.name = "ts"
    b.reset_index().to_parquet(DATA / "5Min_new" / f"{s.replace('/', '_')}.parquet", index=False); return len(b)

def feats(s, rg, extra=True):
    d = bars5(s, rg)
    if d is None: return None, None
    x = heat_frame(d)
    if extra: x = x.join(extra_features(d, x))
    x["o"] = d.open; x["ix"] = np.arange(len(d)); ds = d.index.strftime("%Y-%m-%d"); x["ds"] = ds; dv = (d["dv"] if "dv" in d else d.close * d.volume).groupby(d.index.date).sum()
    x["date"] = d.index.date; x["adv20"] = x.date.map(dv.shift(1).rolling(20, min_periods=5).mean()); x["pc"] = x.date.map(d.close.groupby(d.index.date).last().shift(1))
    a, b = RNG[rg]; return x, ((x.tod >= 950) & (x.tod <= 1500) & x.atr_d.notna() & x.rsi.notna() & (x.ds >= a) & (x.ds <= b)).to_numpy()

def slot(t): t = np.asarray(t, np.int64); return (t // 100 * 60 + t % 100 - 590) // 5
def dayno(ds): return (pd.to_datetime(ds) - D0).days.to_numpy() if hasattr(pd.to_datetime(ds), "days") else np.asarray((pd.to_datetime(pd.Series(ds)) - D0).dt.days)

def ctx1(a):
    s, rg = a; x, m = feats(s, rg, False)
    if x is None or not m.any(): return None
    x = x[m]; k = dayno(x.ds.to_numpy()) * 63 + slot(x.tod); z = np.zeros((ND * 63, 3), np.int32); z[k, 0] = 1; z[k, 1] = x.vwapDistPct > 0; z[k, 2] = x.fromOpen > 0
    return s, np.flatnonzero(z[:, 0]), z[k, 1].astype(np.int8), z[k, 2].astype(np.int8), (k, x.fromOpen.to_numpy(np.float32)) if s in ("SPY", "QQQ") else None

def ctx(rg):
    Z = np.zeros((ND * 63, 3)); T = {}
    with Pool(4) as p:
        for r in p.imap_unordered(ctx1, [(s, rg) for s in SYMS], chunksize=8):
            if r is None: continue
            s, k, v, f, q = r; Z[k, 0] += 1; Z[k, 1] += v; Z[k, 2] += f
            if q: a = np.full(ND * 63, np.nan, np.float32); a[q[0]] = q[1]; T[s] = a
    with np.errstate(all="ignore"): np.savez(DATA / f"ctx_{rg}.npz", breadth=(Z[:, 1] / Z[:, 0]).astype(np.float32), breadth_open=(Z[:, 2] / Z[:, 0]).astype(np.float32), spy_fo=T["SPY"], qqq_fo=T["QQQ"], n=Z[:, 0])

def black(rg):
    f = ROOT / "research/bdi/earnings/data/earnings_yf.parquet"; er = pd.read_parquet(f, columns=["symbol", "date"]).dropna(); d = np.array(pd.to_datetime(er.date).dt.strftime("%Y-%m-%d"), "datetime64[D]"); B = {}
    for k in range(-4, 5):
        for s, x in zip(er.symbol.astype(str), np.busday_offset(d, k, roll="forward").astype(str)): B.setdefault(s, set()).add(x)
    return B

def block(a):
    k, rg, syms = a; R = rules(); C = np.load(DATA / f"ctx_{rg}.npz"); C = {c: C[c] for c in CONTEXT}; names = sorted({c[0] for r in R for c in r["conds"] if c[0] not in CONTEXT}); B = black(rg)
    fac = pd.read_parquet(DATA / f"factor_{rg}.parquet"); out = []; days = np.arange(ND); na = len(ATRB) + 1
    S = np.zeros((ND * 63 * na * 4, 13), np.float32)                              # n, gross x6, cost x6 of the average tradable short, by day x bar x ATR bin x liquidity band
    for s in syms:
        x, m = feats(s, rg)
        if x is None or not m.any(): continue
        td = x.tod.to_numpy(np.int64); ds = x.ds.to_numpy(); q = np.flatnonzero(m); y = x.iloc[q].reset_index(drop=True); y["symbol"] = s; n = compute(y, names=names, context=False); V = {c: n[c].to_numpy(np.float32) for c in names}
        # last row at or before 15:55 of each session
        code = pd.factorize(ds)[0]; good = np.flatnonzero(td <= 1555); last = np.zeros(code.max() + 1, np.int64); last[code[good]] = good; end = last[code]
        o, h, l, c = (x[z].to_numpy(float) for z in ("o", "high", "low", "close")); Rv = .25 * y.atr_d.to_numpy(float); t = y.tod.to_numpy(); adv = y.adv20.to_numpy(float); atrp = 4 * Rv / c[q] * 100
        cent = 1 / y.ds.map(fac[fac.symbol == s].set_index("date").f).fillna(1.).to_numpy(float)     # split-adjusted bars: one cent of that day's share, in the bars' price units
        raw = c[q] / cent; tier = np.where((np.abs(y.gap.to_numpy(float)) >= 20) | (raw < 5), 3., 1.); one = np.ones(len(q)); tierp = np.where((np.abs(y.gap.to_numpy(float)) >= 20) | (c[q] < 5), 3., 1.); key = dayno(ds[q]) * 63 + slot(t); bl = np.array([z in B.get(s, ()) for z in ds[q]])
        ok = ~bl & (adv >= 20e6); P = {}
        for g, (up, dn, tr) in GEO.items(): P[g] = path(o, h, l, c, td, end, q, Rv, cent, tier, up, dn, tr, True), path(o, h, l, c, td, end, q, Rv, one, tierp, up, dn, tr, False)
        top = {g: (1.4e-4 + 3e-4 * (P[g][0][2] == 2)) * P[g][0][3] / Rv * 1.0 for g in GEO}
        if CL.tradable[CL.symbol == s].iloc[0]:
            w = ok & np.isfinite(P["hold"][0][0]) & np.isfinite(atrp); kk = (key * na + np.searchsorted(ATRB, atrp)) * 4 + np.searchsorted(FLOOR, adv, "right") - 1; kk = kk[w]; S[kk, 0] += 1
            for j, g in enumerate(GN): S[kk, 1 + j] += P[g][0][0][w]; S[kk, 7 + j] += (P[g][0][1] + top[g])[w]
        for r_, r in enumerate(R):
            i = np.flatnonzero(ok & (t >= r["lo"]) & (t <= r["hi"]) & (adv >= r["adv"]))
            for c_, op, v in r["conds"]:
                with np.errstate(invalid="ignore"): i = i[OPS[op]((C[c_][key[i]] if c_ in CONTEXT else V[c_][i]).astype(np.float16).astype(np.float32), np.float32(np.float16(v)))]
            if not len(i): continue
            i = i[np.r_[True, np.diff(key[i] // 63) != 0]]; g = r["geom"]; A, Z = P[g]
            out.append(pd.DataFrame(dict(rule=r_, sym=s, date=ds[q][i], tod=t[i], pub=(Z[0] - Z[1])[i], nx_g=A[0][i], nx_c=(A[1] + top[g])[i], nx_k=A[2][i], pub_g=Z[0][i], close=raw[i], atrp=atrp[i], adv=adv[i], gap=y.gap.to_numpy()[i], chg=(c[q] / y.pc.to_numpy(float) - 1)[i] * 100, fo=y.fromOpen.to_numpy()[i])))
    np.save(DATA / f"tmpS_{rg}_{k}.npy", S); d = pd.concat(out) if out else pd.DataFrame(); d.to_parquet(DATA / f"tmpT_{rg}_{k}.parquet"); return k, len(d)

NB = -(-len(SYMS) // 16)
def fires(rg):
    n = 16; f = DATA / f"S_{rg}.npz"; S, done = 0, []; t = time.time()
    if f.exists(): z = np.load(f); S, done = z["S"], list(z["done"])
    J = [(i // n, rg, SYMS[i:i + n]) for i in range(0, len(SYMS), n)]; J = [j for j in J if j[0] not in done]; pend = []
    def save():                                                                   # control sums and the list of blocks in them are saved together; a block's own file goes only afterwards
        np.savez(DATA / f"S_{rg}.tmp.npz", S=S, done=np.array(done)); os.replace(DATA / f"S_{rg}.tmp.npz", f); [g.unlink() for g in pend]; pend.clear()
    with Pool(4, maxtasksperchild=4) as p:
        for k, m in p.imap_unordered(block, J):
            g = DATA / f"tmpS_{rg}_{k}.npy"; S = S + np.load(g).astype(np.float64); pend.append(g); done.append(k)
            if len(done) % 20 == 0: save(); print(len(done), NB, round(time.time() - t), flush=True)
    save(); print("done", len(done), round(time.time() - t))

def merge(rg):
    R = rules(); Z = np.load(DATA / f"S_{rg}.npz"); assert sorted(Z["done"]) == list(range(NB)) and len(list(DATA.glob(f"tmpT_{rg}_*.parquet"))) == NB; S = Z["S"].reshape(ND * 63, len(ATRB) + 1, 4, 13); d = pd.concat([pd.read_parquet(f) for f in sorted(DATA.glob(f"tmpT_{rg}_*.parquet"))], ignore_index=True)
    key = dayno(d.date.to_numpy()) * 63 + slot(d.tod); ab = np.searchsorted(ATRB, d.atrp); fl = np.array([FLOOR.index(r["adv"]) for r in R])[d.rule]; g = np.array([GN.index(r["geom"]) for r in R])[d.rule]
    cum = S[:, :, ::-1].cumsum(2)[:, :, ::-1]; allv = cum.sum(1)                   # liquidity floor f = bands f and above
    with np.errstate(all="ignore"):
        for tag, A in (("m", allv[key, fl]), ("v", cum[key, ab, fl])):             # m = every tradable stock at that minute, v = same ATR bin only (at least 5 names)
            i = np.arange(len(d)); n = A[:, 0]; d[tag + "_n"] = n; d[tag + "_g"] = np.where(n >= 5, A[i, 1 + g] / n, np.nan); d[tag + "_c"] = np.where(n >= 5, A[i, 7 + g] / n, np.nan)
    c = CL.set_index("symbol"); d["kind"] = d.sym.map(c.kind); d["etb"] = d.sym.map(c.etb); d["id"] = np.array([r["id"] for r in R])[d.rule]; d["mech"] = np.array([r["mech"] for r in R])[d.rule]; d["geom"] = np.array(GN)[g]
    assert not d.date.between("2024-11-01", "2025-02-28").any(); d.to_parquet(DATA / f"trades_{rg}.parquet"); print(rg, len(d), d.date.min(), d.date.max(), d.date.nunique())

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "five":
        (DATA / "5Min_new").mkdir(exist_ok=True)
        with Pool(4) as p: print(sum(p.imap_unordered(_five, SYMS, chunksize=8)))
    else: {"ctx": ctx, "fires": fires, "merge": merge}[a[1]](a[2])
