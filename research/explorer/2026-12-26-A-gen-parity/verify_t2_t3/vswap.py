"""Verifier's own account swap (Offline recompute). First in-window hit per name, per distinct market-context version, then cut by each account's own name list.
Also every GEN setup on every day with Testing H inputs (S1 panel), and a per-name check without the stacked frame. Educational only — not financial advice."""
import os, sys, json, glob, time, hashlib, importlib.util, random, warnings
warnings.filterwarnings("ignore"); os.environ["MCF_REPLAY_PACKS"] = "0"; sys.path.insert(0, "/home/user/MCF")
import numpy as np, pandas as pd
import mcf.research.arena.indicators as IND
S = "/tmp/claude-0/-home-user-MCF/e836280a-dc7b-5665-867a-c78aa4cde81b/scratchpad/"; OUT = S + "a13_v/"; os.makedirs(OUT, exist_ok=True)
ACC = "gen primary testing testing2 explore1 livelab testingd testinge testingf".split()
SS = pd.read_csv("/home/user/mcf-research/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz")
SS = SS[SS.setup.str.startswith("GEN-") & (SS.seated == 1) & (SS.seat_inferred == 0) & (SS.account != "graveyard") & SS.date.between("2026-12-02", "2026-12-24")]
snaps = {}
def snap(a, d):
    if (a, d) not in snaps: snaps[a, d] = json.load(open(f"{S}live/{a}/setups/{d}.json"))
    return snaps[a, d]
first = SS.sort_values("date", kind="stable").drop_duplicates("setup")
BLK = {r.setup: snap(r.account, r.date)["strategies"][r.setup] for r in first.itertuples()}
orig = IND.compute; cache = {}; CUR = [None]
def comp(df, names=None, context=True):
    if CUR[0] is None or len(df) != CUR[0] or names is None or context: return orig(df, names, context)
    miss = [n for n in names if n not in cache]
    if miss:
        x = orig(df, miss, False)
        for n in miss: cache[n] = x[n].to_numpy()
    return pd.DataFrame({n: cache[n] for n in names}, index=df.index)
IND.compute = comp
mods = {}
def mod(name):
    if name not in mods:
        p = "/home/user/MCF/" + BLK[name]["module"]; sys.path.insert(0, os.path.dirname(p)); sp = importlib.util.spec_from_file_location("lab_" + name, p); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); mods[name] = m
    return mods[name]
def run(d):
    t0 = time.time(); cache.clear(); random.seed(d)
    f = pd.read_parquet(f"{S}frames/{d}.parquet"); 
    if d.endswith("12-24"): f = f[f.tod <= 1250]
    f = f.sort_values(["symbol", "ts"], kind="stable"); f["symbol"] = f.symbol.astype(object); f.index = pd.DatetimeIndex(f.pop("ts")); f["date"] = d; CUR[0] = len(f)
    sym = f.symbol.to_numpy(); tod = f.tod.to_numpy(); gap = f.gap.to_numpy()
    P = pd.read_parquet(f"{S}pri/{d}.parquet"); uni, earn, trad, trad_file = {}, {}, {}, {}
    for a in ACC:
        U = pd.read_csv(f"{S}uni/{a}_{d}.csv.gz", keep_default_na=False).drop_duplicates("symbol").set_index("symbol"); q = f"{S}live/{a}/earnings/{d}.json"; earn[a] = set(json.load(open(q))["symbols"]) if os.path.exists(q) else set(); uni[a] = set(U.index) - earn[a]
        u = snap(a, d)["universe"]; k = P.loc[[s for s in P.index if s in uni[a]]]; k = k[(k.prev_close >= 5) & (100 * k.atr / k.prev_close >= u["min_atr_pct"]) & (k.adv >= u["min_avg_dollar_volume"])]; trad[a] = k.adv.to_dict()   # thin tier is irrelevant: GEN floors are higher
        fa = U.adv.astype(float).to_dict(); trad_file[a] = {s: fa.get(s, v) for s, v in trad[a].items()}
    # own market context
    b = pd.read_parquet(f"{S}five/{d}.parquet").sort_values(["symbol", "ts"]); b["ts"] = b.ts.dt.tz_convert("America/New_York"); b["symbol"] = b.symbol.astype(str); b["pv"] = (b.high + b.low + b.close) / 3 * b.volume
    cs = b.groupby("symbol")[["pv", "volume"]].cumsum(); b["vw"] = cs.pv / cs.volume.replace(0, np.nan); b["o0"] = b.groupby("symbol").open.transform("first"); b["up"] = np.where(b.vw.notna(), b.close > b.vw, np.nan); b["upo"] = (b.close > b.o0).astype(float)
    ix = {s: b[b.symbol == s].set_index("ts") for s in ("SPY", "QQQ")}; q = ix["QQQ"]
    def ctx(names):
        z = b[b.symbol.isin(names | {"SPY", "QQQ"})].groupby("ts")[["up", "upo"]].mean()
        return {"breadth": z.up, "breadth_open": z.upo, "spy_fo": 100 * (ix["SPY"].close / ix["SPY"].open.iloc[0] - 1), "qqq_fo": 100 * (q.close / q.open.iloc[0] - 1), "qqq_vwap": 100 * (q.close - q.vw) / q.vw}
    x = "drop10"; dr = lambda s: int(hashlib.sha256(("A13|" + s).encode()).hexdigest(), 16) % 10 == 0
    pol = {a: uni[a] for a in ACC}; pol[x] = {s for s in uni["gen"] if not dr(s)}; trad[x] = {s: v for s, v in trad["gen"].items() if not dr(s)}; trad_file[x] = trad[x]
    C = {a: ctx(pol[a]) for a in pol}; sup = set().union(*[set(t) for t in trad.values()]); insup = pd.Series(sym).isin(sup).to_numpy()
    seats = SS[SS.date == d].set_index("setup").account.to_dict(); R = []; H = []; nm = 0; chk = [0, 0, 0]; allsy = np.unique(sym[insup])
    for s in sorted(BLK):
        blk = BLK[s]; own = snap(seats[s], d)["strategies"][s] if s in seats else blk; m = mod(s); cols = blk.get("context") or []; cols = [cols] if isinstance(cols, str) else list(cols); lo, hi = blk.get("window") or (950, 1500); lo, hi = max(lo, 950), min(hi, 1500); pf = blk.get("prefilter")
        assert not blk.get("refire"), s; only = blk.get("symbols"); only = [only] if isinstance(only, str) else only; assert only != ["module"]
        same_block = all(own.get(k) == blk.get(k) for k in ("module", "context", "min_adv", "window", "refire", "prefilter", "symbols", "geom", "type")); ver = {}
        for a in (ACC + [x] if s in seats else ["primary"]):
            key = tuple(C[a][c].to_numpy().tobytes() for c in cols)
            if key not in ver:
                g = f.copy(deep=False)
                for c in cols: g[c] = C[a][c].reindex(f.index).to_numpy(float)
                M = np.asarray(m.mask(g), bool); nm += 1; w = M & (np.isin(sym, only) if only else insup) & (tod >= lo) & (tod <= hi)
                if pf: v = float(pf.split(":")[1]); w &= (gap <= v) if pf.startswith("gap_le") else (gap >= v)
                i = np.flatnonzero(w); hs = {}
                for j in i: hs.setdefault(sym[j], int(tod[j]))
                if (blk.get("geom") or getattr(m, "GEOM", "t1s1")) == "S":
                    for n in list(hs):
                        h = g[sym == n].drop(columns=["symbol", "date"]); m.mask(h); j = int(np.flatnonzero(h.tod.to_numpy() == hs[n])[0]); px = h.close.iloc[j]; sd = 1 if m.SIDE == "long" else -1; sp = m.stop_price(h, j)
                        if not (np.isfinite(sp) and sd * (px - sp) > 0): del hs[n]
                if a in ("gen", "primary"):    # per-name evaluation as live: single-name frame, no symbol column
                    for n in list(hs)[:3] + random.sample(list(allsy), 3):
                        h = g[sym == n].drop(columns=["symbol", "date"]); mm = np.asarray(m.mask(h), bool); chk[0] += 1; chk[1] += int((mm != M[sym == n]).any())
                ver[key] = hs
            hs = ver[key]
            for basis, T in (("prior", trad[a]), ("file", trad_file[a])):
                e = {n: t for n, t in hs.items() if (T.get(n, -1) >= blk["min_adv"] or (only and blk.get("pin_symbols") and float(P.adv.get(n, 0)) >= blk["min_adv"]))}
                R.append(dict(date=d, setup=s, home=seats.get(s), k=a, basis=basis, td=bool(e), n=len(e), hits=hash(tuple(sorted(e.items()))), nnames=sum(v >= blk["min_adv"] for v in T.values()), ctx=hash(key), same_block=same_block, min_adv=blk["min_adv"]))
                if basis == "prior" and (a == seats.get(s) or a == "primary"): H += [(d, s, a, n, t) for n, t in e.items()]
    pd.DataFrame(R).to_parquet(f"{OUT}sw_{d}.parquet"); pd.DataFrame(H, columns=["date", "setup", "k", "symbol", "tod"]).to_parquet(f"{OUT}h_{d}.parquet"); print(d, "masks", nm, "per-name checks/diff", chk[:2], round(time.time() - t0), "s", flush=True)
for d in sys.argv[1:]: run(d)
