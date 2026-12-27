"""A14: every lab setup ever seated Live -> its first qualifying bar per symbol-day on the 2-year screen frames, with screen R (production costs) at the
setup's own exit geometry. Months 2026-01..03, 2026-08..09-15 (outside the locked block and both holdouts; 2025-12 and 2026-07 are warm-up only). One job per month.
Educational only - not financial advice.   python signals.py <work dir>"""
import sys, os, glob, json, zlib, warnings; warnings.filterwarnings("ignore")
from multiprocessing import Pool
sys.path[:0] = ["/home/user/MCF"]
import numpy as np, pandas as pd, yaml
from mcf.research.generator import data as D
from mcf.research.arena import data as AD, indicators as IN
_compute, CACHE = IN.compute, {}
def cached(df, names=None, context=True):            # same values as compute(); each indicator is built once per (frame, name)
    if names is None: return _compute(df, names=names, context=context)
    c = CACHE.setdefault((id(df), context), {}); todo = [n for n in dict.fromkeys(names) if n not in c]
    if todo:
        y = _compute(df, names=todo, context=context)
        for n in todo: c[n] = y[n]
    return pd.DataFrame({n: c[n] for n in names}, index=df.index, copy=False)
IN.compute = cached
from mcf.strategies.setups import LabStrategy
W = sys.argv[1]; R = "/home/user/MCF"; MONTHS = ["2026-01", "2026-02", "2026-03", "2026-08", "2026-09"]; NP = 6

def configs():
    cf = {}
    for f in sorted(glob.glob(f"{R}/config/*.yaml")):
        for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
            if isinstance(v, dict) and v.get("type") == "lab" and v.get("module") and (k not in cf or v.get("enabled")): cf[k] = v
    s = pd.read_csv(f"{W}/setup_sessions.csv.gz", usecols=["setup"], low_memory=False).setup.unique()
    return {k: cf[k] for k in sorted(s) if k in cf}, sorted(set(s) - set(cf))

def job(a):
    m, part = a; ck = f"{W}/ck/{m}_{part}.parquet"
    if os.path.exists(ck): return m, pd.read_parquet(ck), json.load(open(ck + ".json"))
    lib = AD._lib(); df = lib.load_month(m, context=True); df["symbol"] = df["symbol"].astype(str)
    d = lib.daily(); d = d[d.date.astype(str) >= "2025-12-01"].sort_values(["symbol", "date"]); d["ret"] = d.groupby("symbol").close.pct_change().clip(-.5, .5) * 100
    x = d[d.adv20 >= 95e6].groupby("date").ret.std(); df["disp_prev"] = df.date.map(x.shift(1).to_dict())
    spy = df[df.symbol == "SPY"]; df["spy_prng"] = df.date.map((spy.dist_pdh_atr + spy.dist_pdl_atr).groupby(spy.date).first().to_dict())
    us = sorted(df.symbol.unique()); df = df[(df.adv20.to_numpy(float) >= 20e6) & df.symbol.isin([u for u in us if zlib.crc32(u.encode()) % NP == part])].reset_index(drop=True); CACHE.clear()
    out = AD.outcomes(df); a = pd.Timestamp(m + "-01")
    ht = pd.read_parquet(D.HEADTAIL, columns=["symbol", "date", "tod", "h", "l", "c"], filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht["symbol"] = ht.symbol.astype(str); ht["date"] = pd.to_datetime(ht.date).dt.date; ht = ht[ht.tod > 1500].merge(df[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"])
    P = pd.concat([pd.DataFrame(dict(symbol=df.symbol, date=df.date, tod=df.tod.astype("int64"), h=df.high.astype(float), l=df.low.astype(float), c=df.close.astype(float), fi=np.arange(len(df)))), ht.assign(fi=-1)], ignore_index=True)
    P["tod"] = P.tod.astype("int64"); P = P.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    g = P.groupby(["symbol", "date"], sort=False).ngroup().to_numpy(); last = np.r_[np.flatnonzero(g[1:] != g[:-1]), len(P) - 1]; dend = last[g].astype("int64")
    fi = P.fi.to_numpy(); f2 = np.zeros(len(df), "int64"); f2[fi[fi >= 0]] = np.flatnonzero(fi >= 0)
    Rv = .25 * df.atr_d.to_numpy(float); cm = np.where((df.gap.abs().to_numpy() >= 20) | (df.close.to_numpy() < 5), 3., 1.)
    for s in ("long", "short"):
        for q, (u, dn, tr, ta) in D.SIMG.items(): out[f"{s}_{q}"] = D.sim(P.h.to_numpy(float), P.l.to_numpy(float), P.c.to_numpy(float), P.tod.to_numpy(), dend, f2, Rv, cm, 1 if s == "long" else -1, u, dn, tr, ta)
    cf, _ = configs(); rows, err = [], {}; tod = df.tod.to_numpy(); adv = df.adv20.to_numpy(float); sym = df.symbol.to_numpy(); sd = df.groupby(["symbol", "date"], sort=False).ngroup().to_numpy()
    for k, v in cf.items():
        try:
            st = LabStrategy(k, v["module"], window=v.get("window"), symbols=v.get("symbols"), geom=v.get("geom")); lo, hi = v.get("window") or (950, 1500)
            pre = adv >= float(v.get("min_adv") or 0)
            if st.symbols is not None: pre &= np.isin(sym, list(st.symbols))
            hit = np.flatnonzero(np.asarray(st.mod.mask(df), bool) & pre & (tod >= max(950, lo)) & (tod <= min(1500, hi)))      # adv20 and the name list are fixed per symbol-day, so filtering after the mask is exact
            hit = hit[np.r_[True, sd[hit][1:] != sd[hit][:-1]]] if len(hit) else hit
            side = "long" if st.side == 1 else "short"; gm = "hold" if st.structural else st.geom
            rows.append(pd.DataFrame(dict(setup=k, symbol=sym[hit], date=df.date.astype(str).to_numpy()[hit], tod=tod[hit], side=st.side, r=np.asarray(out[f"{side}_{gm}"])[hit])))
        except Exception as e: err[k] = f"{type(e).__name__}: {e}"[:200]
    x = pd.concat(rows); json.dump(err, open(ck + ".json", "w")); x.to_parquet(ck); print(m, part, len(x), flush=True); return m, x, err

if __name__ == "__main__":
    os.makedirs(f"{W}/ck", exist_ok=True)
    with Pool(4, maxtasksperchild=2) as p: res = p.map(job, [(m, i) for m in MONTHS for i in range(NP)], chunksize=1)
    x = pd.concat([r[1] for r in res], ignore_index=True); x = x[x.date <= "2026-09-15"]; assert not x.date.between("2024-11-01", "2025-02-28").any()
    x.to_parquet(f"{W}/sig.parquet", index=False); err = {}
    for r in res: err.update(r[2])
    cf, miss = configs(); n = x.groupby("setup").size().reindex(list(cf), fill_value=0)
    json.dump(dict(rows=len(x), sessions=int(x.date.nunique()), lab_setups=len(cf), not_lab_or_no_config=miss, errors=err, zero_signals=sorted(n[n == 0].index), per_setup=n.to_dict()), open(f"{W}/signals.json", "w"), indent=1)
    print(len(x), x.date.nunique(), len(cf), len(miss), "errors", len(err), err, "zero", (n == 0).sum())
