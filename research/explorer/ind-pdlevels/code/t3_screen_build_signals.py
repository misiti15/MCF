"""I16 / T3 2-year screen, step 3 (A14's signals.py recipe, as I1 / I5 / I11 / I12 / I14): every Live lab setup -> its first qualifying bar per stock-day on the screen frames, screen R (screen costs) at the
setup's own exit geometry, plus the prior-day / round-number readings of the traded stock at that decision row: the FRAME'S OWN COLUMNS `dist_pdh_atr`, `dist_pdl_atr`, `dist_round_atr`
(mcf/research/setup_lab.extra_features: prior session's RTH high / low of the screen's own bars, the row's 5-min close, the frame's daily ATR `atr_d`) + `close`, `atr_d`. These are the
values the setups' own conditions read on the screen (one form; levels from RTH 1-min bars, not the vendor daily bar: labelled in the write-up). Unsigned here; t3_screen.py builds the
side-signed readings. Input check per job (no R): the level implied by the frame (close +- dist x atr_d) against the prior session's high / low of the screen's daily table.
I14's ../../ind-bb/code/t3_screen_build_signals.py with only the reading block changed and the setup list passed as a file. This step puts R next to a reading: run it only in the scoring phase.
usage: t3_screen_build_signals.py SCREEN_DIR RULES_CSV [one]     ("one" = first job only)      env WORKERS (default 1)
writes SCREEN_DIR/ck/<month>_<part>.sig (+ .json with per-setup errors and the input check). Educational only - not financial advice."""
import glob, json, os, sys, time, warnings, zlib; warnings.filterwarnings("ignore")
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd, yaml
import pyarrow.dataset as pds, pyarrow.parquet as pq
sys.path.insert(0, str(Path(__file__).resolve().parent)); import t3_screen_env as SE  # noqa: E402
X, RES = Path(sys.argv[1]), Path(sys.argv[2]); BF, lib = SE.patch(X)
from mcf.research.generator import data as D  # noqa: E402
from mcf.research.arena import data as AD, indicators as IN  # noqa: E402
_compute, CACHE = IN.compute, {}
def cached(df, names=None, context=True):            # same values as compute(); each indicator is built once per (frame, name)
    if names is None: return _compute(df, names=names, context=context)
    c = CACHE.setdefault((id(df), context), {}); todo = [n for n in dict.fromkeys(names) if n not in c]
    if todo:
        y = _compute(df, names=todo, context=context)
        for n in todo: c[n] = y[n].copy()
    return pd.DataFrame({n: c[n] for n in names}, index=df.index, copy=False)
IN.compute = cached
from mcf.strategies.setups import LabStrategy  # noqa: E402
NP = 2 if SE.universe(X) == "hunch200" else 6; COLS = ["dist_pdh_atr", "dist_pdl_atr", "dist_round_atr", "close", "atr_d"]; K = ["symbol", "date", "tod", "adv20"] + COLS


def configs():
    cf = {}
    for f in sorted(glob.glob(SE.ROOT + "/config/*.yaml")):
        for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
            if isinstance(v, dict) and v.get("type") == "lab" and v.get("module") and (k not in cf or v.get("enabled")): cf[k] = v
    s = pd.read_csv(RES).setup.unique(); return {k: cf[k] for k in sorted(s) if k in cf}, sorted(set(s) - set(cf))


def job(a):
    m, part = a; ck = f"{X}/ck/{m}_{part}"
    if os.path.exists(ck + ".json"): return m, part, json.load(open(ck + ".json"))
    assert m not in lib.LOCKED_MONTHS and m in SE.MONTHS; us = SE.symbols(X); mine = [u for u in us if zlib.crc32(u.encode()) % NP == part]
    ds = pds.dataset(f"{lib.DATA}/frames/month={m}", format="parquet"); ld = lambda s, c=None: ds.to_table(columns=c, filter=pds.field("symbol").isin(s)).to_pandas()
    df = ld(mine); df["date"] = pd.to_datetime(df.date).dt.date; df["symbol"] = df.symbol.astype(str); df = df.merge(lib.load_context(m), on=["date", "tod"], how="left").sort_values(["symbol", "date", "tod"], kind="mergesort")
    d = lib.daily(); d = d[d.date.astype(str) >= "2025-12-01"].sort_values(["symbol", "date"]); d["ret"] = d.groupby("symbol").close.pct_change().clip(-.5, .5) * 100
    x = d[d.adv20 >= 95e6].groupby("date").ret.std(); df["disp_prev"] = df.date.map(x.shift(1).to_dict())
    spy = ld(["SPY"], ["date", "tod", "dist_pdh_atr", "dist_pdl_atr"]).sort_values(["date", "tod"]); spy["date"] = pd.to_datetime(spy.date).dt.date; df["spy_prng"] = df.date.map((spy.dist_pdh_atr + spy.dist_pdl_atr).groupby(spy.date).first().to_dict())
    df = df[(df.adv20.to_numpy(float) >= 20e6) & (df.date.astype(str) <= SE.LAST)].reset_index(drop=True); CACHE.clear(); out = AD.outcomes(df); a0 = pd.Timestamp(m + "-01")
    ht = pd.concat([pd.read_parquet(f, columns=["symbol", "date", "tod", "h", "l", "c"], filters=[("symbol", "in", mine), ("date", ">=", a0), ("date", "<", a0 + pd.offsets.MonthBegin(1))]) for f in glob.glob(f"{X}/extra/ht_*.parquet")])
    ht["symbol"] = ht.symbol.astype(str); ht["date"] = pd.to_datetime(ht.date).dt.date; ht = ht[ht.tod > 1500].merge(df[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"])
    P = pd.concat([pd.DataFrame(dict(symbol=df.symbol, date=df.date, tod=df.tod.astype("int64"), h=df.high.astype(float), l=df.low.astype(float), c=df.close.astype(float), fi=np.arange(len(df)))), ht.assign(fi=-1)], ignore_index=True)
    P["tod"] = P.tod.astype("int64"); P = P.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    g = P.groupby(["symbol", "date"], sort=False).ngroup().to_numpy(); last = np.r_[np.flatnonzero(g[1:] != g[:-1]), len(P) - 1]; dend = last[g].astype("int64")
    fi = P.fi.to_numpy(); f2 = np.zeros(len(df), "int64"); f2[fi[fi >= 0]] = np.flatnonzero(fi >= 0)
    Rv = .25 * df.atr_d.to_numpy(float); cm = np.where((df.gap.abs().to_numpy() >= 20) | (df.close.to_numpy() < 5), 3., 1.)
    for s in ("long", "short"):
        for q, (u, dn, tr, ta) in D.SIMG.items(): out[f"{s}_{q}"] = D.sim(P.h.to_numpy(float), P.l.to_numpy(float), P.c.to_numpy(float), P.tod.to_numpy(), dend, f2, Rv, cm, 1 if s == "long" else -1, u, dn, tr, ta)
    del P, ht
    # prior-day / round-number readings of the traded stock at the decision row: the frame's own columns (what the setups' conditions read on the screen)
    q = pd.DataFrame(dict(symbol=df.symbol, date=df.date.astype(str), tod=df.tod.astype("int16"), adv20=df.adv20.to_numpy(), **{c_: df[c_].to_numpy(float) for c_ in COLS}))
    dl = lib.daily().sort_values(["symbol", "date"]); dl["ph"] = dl.groupby("symbol").high.shift(1); dl["pl"] = dl.groupby("symbol").low.shift(1); dl["date"] = dl.date.astype(str); dl["symbol"] = dl.symbol.astype(str)
    z = q[["symbol", "date"]].merge(dl[["symbol", "date", "ph", "pl"]], on=["symbol", "date"], how="left"); inw = (df.tod.to_numpy() >= 950) & (df.tod.to_numpy() <= 1500); tol = np.maximum(0.011, 2e-4 * q.close.to_numpy())
    eh = np.abs(q.close + q.dist_pdh_atr * q.atr_d - z.ph.to_numpy()).to_numpy(); el = np.abs(q.close - q.dist_pdl_atr * q.atr_d - z.pl.to_numpy()).to_numpy()
    chk = dict(frame_rows_0950_1500=int(inw.sum()), **{f"missing_{c_}": int((inw & q[c_].isna().to_numpy()).sum()) for c_ in COLS}, rows_compared=int((inw & np.isfinite(eh) & np.isfinite(el)).sum()),
               pdh_mismatch=int((inw & (eh > tol)).sum()), pdl_mismatch=int((inw & (el > tol)).sum()))      # input against input: the frame's implied level = the prior session's RTH high / low in the screen's daily table
    cf, _ = configs(); rows, err = [], {}; tod = df.tod.to_numpy(); adv = df.adv20.to_numpy(float); sym = df.symbol.to_numpy(); sdk = df.groupby(["symbol", "date"], sort=False).ngroup().to_numpy()
    for k, v in cf.items():
        try:
            st = LabStrategy(k, v["module"], window=v.get("window"), symbols=v.get("symbols"), geom=v.get("geom")); lo, hi = v.get("window") or (950, 1500); pre = adv >= float(v.get("min_adv") or 0)
            if st.symbols is not None: pre &= np.isin(sym, list(st.symbols))
            hit = np.flatnonzero(np.asarray(st.mod.mask(df), bool) & pre & (tod >= max(950, lo)) & (tod <= min(1500, hi))); hit = hit[np.r_[True, sdk[hit][1:] != sdk[hit][:-1]]] if len(hit) else hit
            side = "long" if st.side == 1 else "short"; gm = "hold" if st.structural else st.geom
            rows.append(q.iloc[hit][K].assign(setup=k, side=st.side, geom=gm, r=np.asarray(out[f"{side}_{gm}"])[hit]))
        except Exception as ex: err[k] = f"{type(ex).__name__}: {ex}"[:200]
    x = pd.concat(rows) if rows else pd.DataFrame(columns=K + ["setup", "side", "geom", "r"]); x.to_parquet(ck + ".sig", index=False); err["__check__"] = chk; json.dump(err, open(ck + ".json", "w")); print(m, part, "signals", len(x), "frame rows", len(df), "setup errors", len(err), flush=True); return m, part, err


if __name__ == "__main__":
    os.makedirs(f"{X}/ck", exist_ok=True); J = [(m, i) for m in SE.MONTHS if m in lib.months() for i in range(NP)]; t = time.time()
    if len(sys.argv) > 3: print(job(J[0])); sys.exit()
    with Pool(int(os.environ.get("WORKERS", "1")), maxtasksperchild=1) as p: res = p.map(job, J, chunksize=1)
    e = {}; [e.update({k: v for k, v in r[2].items() if k != "__check__"}) for r in res]; print("alignment + pack check per job:", [(r[0], r[1], r[2].get("__check__")) for r in res]); cf, miss = configs(); print("DONE", round(time.time() - t), "s | lab setups run", len(cf), "| Live setups without a lab module (not in the screen)", len(miss), "| setup errors", e)
