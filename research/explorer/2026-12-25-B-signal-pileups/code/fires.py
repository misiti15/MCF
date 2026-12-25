"""B12 signals: for 343 frozen Setup Generator rules (200 POOL1222 + 143 GEN modules), the first qualifying 5-minute bar per symbol-day.
hits  = per block of symbols, every bar that meets all non-market conditions; also inputs for the breadth columns
merge = adds the market conditions (spy_fo, qqq_fo, breadth, breadth_open), keeps the first bar per symbol-day, counts names per bar.
Same feature code as the 2-year screen (mcf.research.heat, setup_lab, arena.indicators). No earnings blackout (no calendar before 2024).
Usage: MCF_ROOT=<trunk> B12_DATA=<scratch> python fires.py hits old|new [workers] | merge old|new. Educational only - not financial advice."""
import ast, glob, json, os, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(os.environ["MCF_ROOT"]); sys.path.insert(0, str(ROOT)); HERE = Path(__file__).resolve().parents[4]; DATA = Path(os.environ["B12_DATA"])
from mcf.research.arena.indicators import compute
from mcf.research.generator.spec import CONTEXT, WINDOWS
from mcf.research.heat import heat_frame
from mcf.research.setup_lab import extra_features
FIRST = {"old": "2021-01-04", "new": "2025-03-24"}
OPS = {"<=": np.less_equal, "<": np.less, ">=": np.greater_equal, ">": np.greater, "==": np.equal}

def rules():
    """frozen list: id, side (+1/-1), window, floor, conditions, mechanism class (pool only)"""
    p = pd.read_csv(HERE / "research/gen_pool_1222/pool.csv"); R = []
    for i, s, m in zip(p.pool_id, p.spec_json, p.mechanism_class):
        j = json.loads(s); w = WINDOWS[j["window"]]; R.append(dict(id=i, side=1 if j["side"] == "long" else -1, lo=w[0], hi=w[1], adv=float(j["min_adv"]), conds=j["conds"], geom=j["geom"], mech=m, src="POOL"))
    for f in sorted(glob.glob(str(ROOT / "research/generator/modules/GEN*.py"))):
        v = {}
        for n in ast.parse(open(f).read()).body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("SIDE", "GEOM", "WINDOW", "MIN_ADV", "CONDS"): v[n.targets[0].id] = ast.literal_eval(n.value)
        R.append(dict(id=Path(f).stem, side=1 if v["SIDE"] == "long" else -1, lo=v["WINDOW"][0], hi=v["WINDOW"][1], adv=float(v["MIN_ADV"]), conds=[list(c) for c in v["CONDS"]], geom=v["GEOM"], mech="", src="GEN"))
    return R

def slot(tod): tod = np.asarray(tod, np.int64); return ((tod // 100 * 60 + tod % 100 - 590) // 5).astype(np.int16)

def block(a):
    k, rg, syms, R, names = a; dst = DATA / f"hits_{rg}" / f"{k:03d}.npz"
    if dst.exists(): return k, -1
    fr = []
    for s in syms:
        f = DATA / f"5Min_{rg}" / f"{s.replace('/', '_')}.parquet"
        if not f.exists(): continue
        d = pd.read_parquet(f).drop_duplicates("ts").set_index("ts").astype(float)
        if len(d) < 300: continue
        x = heat_frame(d); x = x.join(extra_features(d, x)); dv = (d.close * d.volume).groupby(d.index.date).sum()
        x["date"] = d.index.date; x["adv20"] = x.date.map(dv.shift(1).rolling(20, min_periods=5).mean())
        g = pd.Series(d.close.to_numpy(), index=d.index)                      # stock's own later moves in %, same session only
        for m in (30, 60): x[f"f{m}"] = (g.reindex(d.index + pd.Timedelta(minutes=m)).to_numpy() / g.to_numpy() - 1) * 100
        x.loc[(x.tod // 100 * 60 + x.tod % 100) > 955 - 60, "f60"] = np.nan
        last = g[(d.index.hour * 60 + d.index.minute) <= 950].groupby(d.index.date[(d.index.hour * 60 + d.index.minute) <= 950]).last(); x["fe"] = (x.date.map(last).to_numpy() / g.to_numpy() - 1) * 100
        x = x[(x.tod >= 950) & (x.tod <= 1500) & x.atr_d.notna() & x.rsi.notna()]; x = x[x.date.astype(str) >= FIRST[rg]]; x["symbol"] = s; fr.append(x)
    if not fr: return k, 0
    df = pd.concat(fr, ignore_index=True); n = compute(df, names=names, context=False); V = {c: n[c].to_numpy(np.float32) for c in names}
    tod = df.tod.to_numpy(); adv = df.adv20.to_numpy(float); H = []
    day = (pd.to_datetime(df.date) - pd.Timestamp("2020-01-01")).dt.days.to_numpy(np.int16); sl = slot(tod); sy = df.symbol.map({s: i for i, s in enumerate(open(HERE / "research/lab_symbols.txt").read().split())}).to_numpy(np.int16)
    for q, r in enumerate(R):
        i = np.flatnonzero((tod >= r["lo"]) & (tod <= r["hi"]) & (adv >= r["adv"]))
        for c, op, v in r["conds"]:
            if c in CONTEXT: continue
            with np.errstate(invalid="ignore"): i = i[OPS[op](V[c][i], np.float32(v))]
        H.append(np.c_[np.full(len(i), q, np.int32), i])
    H = np.concatenate(H); i = H[:, 1]; dst.parent.mkdir(exist_ok=True)
    np.savez_compressed(str(dst) + ".tmp.npz", s=H[:, 0].astype(np.int16), day=day[i], bar=sl[i].astype(np.int8), sym=sy[i], f30=df.f30.to_numpy(np.float16)[i], f60=df.f60.to_numpy(np.float16)[i], fe=df.fe.to_numpy(np.float16)[i],
        aday=day, abar=sl.astype(np.int8), asym=sy, aadv=adv.astype(np.float32), afo=df.fromOpen.to_numpy(np.float32), avd=df.vwapDistPct.to_numpy(np.float32), af30=df.f30.to_numpy(np.float16), af60=df.f60.to_numpy(np.float16), afe=df.fe.to_numpy(np.float16))
    os.rename(str(dst) + ".tmp.npz", dst); return k, len(i)

def merge(rg):
    """context table, then first bar per symbol-day per setup -> fires_<rg>.npz and bars_<rg>.parquet"""
    R = rules(); fs = sorted((DATA / f"hits_{rg}").glob("*.npz")); Z = [np.load(f) for f in fs]; A = pd.DataFrame({k: np.concatenate([z["a" + k] for z in Z]) for k in ("day", "bar", "sym", "adv", "fo", "vd", "f30", "f60", "fe")})
    A["key"] = A.day.astype(np.int64) * 63 + A.bar; g = A.groupby("key"); T = pd.DataFrame({"breadth": (A.vd > 0).groupby(A.key).mean(), "breadth_open": (A.fo > 0).groupby(A.key).mean(), "n": g.size()})
    names = open(HERE / "research/lab_symbols.txt").read().split()
    for c, s in (("spy_fo", "SPY"), ("qqq_fo", "QQQ")): T[c] = A[A.sym == names.index(s)].set_index("key").fo
    for v in (20e6, 50e6, 95e6, 150e6): T[f"n{int(v/1e6)}"] = (A.adv >= v).groupby(A.key).sum()
    B = A[A.adv >= 20e6]
    for k in ("f30", "f60", "fe"): T["all_" + k] = B[k].astype(np.float32).groupby(B.key).mean()        # the average stock's later move
    T["day"], T["bar"] = T.index // 63, T.index % 63; T.reset_index(drop=True).to_parquet(DATA / f"bars_{rg}.parquet")
    mx = int(T.index.max()) + 1; C = {c: np.full(mx, np.nan, np.float32) for c in CONTEXT}
    for c in CONTEXT: C[c][T.index] = T[c].to_numpy(np.float32)
    H = {k: np.concatenate([z[k] for z in Z]) for k in ("s", "day", "bar", "sym", "f30", "f60", "fe")}; key = H["day"].astype(np.int64) * 63 + H["bar"]; ok = np.ones(len(key), bool); o = np.argsort(H["s"], kind="stable"); e = np.searchsorted(H["s"][o], np.arange(len(R) + 1))
    for q, r in enumerate(R):
        i = o[e[q]:e[q + 1]]
        for c, op, v in r["conds"]:
            if c in CONTEXT:
                with np.errstate(invalid="ignore"): ok[i] &= OPS[op](C[c][key[i]], np.float32(v))
    i = np.flatnonzero(ok); u = (H["s"][i].astype(np.int64) * 5000 + H["day"][i]) * 2000 + H["sym"][i]; o = np.lexsort((H["bar"][i], u)); i = i[o]; u = u[o]; i = i[np.r_[True, u[1:] != u[:-1]]]
    np.savez_compressed(DATA / f"fires_{rg}.npz", **{k: v[i] for k, v in H.items()}); print(rg, "bars", len(T), "hits", len(ok), "first fires", len(i))

if __name__ == "__main__":
    rg = sys.argv[2]
    if sys.argv[1] == "merge": merge(rg); sys.exit()
    R = rules(); print("rules", len(R)); names = sorted({c[0] for r in R for c in r["conds"] if c[0] not in CONTEXT}); syms = open(HERE / "research/lab_symbols.txt").read().split(); n = 24
    J = [(i // n, rg, syms[i:i + n], R, names) for i in range(0, len(syms), n)]; J = J[:int(os.environ.get("B12_MAX", 999))]; t = time.time()
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4, maxtasksperchild=4) as p:
        for k, m in p.imap_unordered(block, J): print(k, m, round(time.time() - t), flush=True)
