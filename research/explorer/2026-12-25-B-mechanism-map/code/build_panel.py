"""B8 panel: the generator's 2-year-screen panel plus gross (cost-free) R, forward moves and the 7 hand-built setups' masks.
Usage: MCF_ROOT=<trunk worktree> python build_panel.py months OUT [workers] | concat OUT. Locked months are refused by the lib.
Educational only - not financial advice."""
import importlib.util, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(os.environ["MCF_ROOT"]); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/bdi/cwt/live"))
import setups as SU
from mcf.research.generator import data as D
from mcf.research.arena import data as AD
from mcf.research.arena.indicators import compute
from mcf.research.generator.spec import CONTEXT, INDICATOR_NAMES, SIDES
G6 = {"t05s1": (.5, 1., 0., 0.), "t1s1": (1., 1., 0., 0.), "t1s05": (1., .5, 0., 0.), "t05s05": (.5, .5, 0., 0.), "hold": (0., 1., 0., 0.), "holdtr": (0., 1., 1., 1.)}
HAND = {"RWN3": ("NM-RWN3-ns3-spyup-early-short", "research/swarm1017/rework-ns/modules/RWN3-ns3-spyup-early-short.py"),
        "RWR4": ("NM-RWR4-ns2-up3-qqqup-slopedn-short", "research/swarm1017/rework-rw/modules/RWR4-ns2-up3-qqqup-slopedn-am-short-t05s1.py"),
        "RWN5": ("NM-RWN5-ns3-mon-weakrs-short-WB3", "research/workbench/NM-RWN5-ns3-mon-weakrs-short/modules/NM-RWN5-ns3-mon-weakrs-short-WB3.py"),
        "HV1X": ("ULT-HV1-etf-late-pop-fade-short-X", "research/ultimate_1119/round5/hunt_volume/H5V.py"),
        "CWT09": ("CWT09-gapdn-vwaploss-g10-short", "research/bdi/cwt/live/CWT09-gapdn-vwaploss-g10-short.py"),
        "ST3": ("ST3-rsi5up-short-pm-t1s1-FD", "research/bdi/fullday/ST3-rsi5up-short-pm-t1s1-FD.py"),
        "RW5": ("RW5-heat30-flowsell-rsi5pop-gapdn-short-FD", "research/bdi/fullday/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD.py")}
EXTRA = ["fromOpen", "heat", "close", "volumeSurge", "vol_climax"]

def month(args):
    m, out = args
    dst = out / "months" / m
    if (dst / "ok").exists(): return m, "cached"
    if m in AD.LOCKED_MONTHS: raise PermissionError(m)
    df = AD._lib().load_month(m, context=True)
    df = df[df["adv20"].to_numpy(float) >= D.MIN_ADV].reset_index(drop=True); df["symbol"] = df["symbol"].astype(str)
    ind = compute(df, names=list(INDICATOR_NAMES), context=False)
    a = pd.Timestamp(m + "-01")
    ht = pd.read_parquet(D.HEADTAIL, columns=["symbol", "date", "tod", "h", "l", "c"], filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date
    ht = ht[ht["tod"] > 1500].merge(df[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"], how="inner")
    P = pd.concat([pd.DataFrame({"symbol": df.symbol, "date": df.date, "tod": df.tod.astype(np.int64), "h": df.high.astype(float), "l": df.low.astype(float), "c": df.close.astype(float), "_fi": np.arange(len(df))}),
                   pd.DataFrame({"symbol": ht.symbol, "date": ht.date, "tod": ht.tod.astype(np.int64), "h": ht.h.astype(float), "l": ht.l.astype(float), "c": ht.c.astype(float), "_fi": -1})], ignore_index=True)
    P = P.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    sc, dc = pd.factorize(P.symbol)[0], pd.factorize(P.date)[0]
    new = np.r_[True, (sc[1:] != sc[:-1]) | (dc[1:] != dc[:-1])]
    last = np.r_[np.flatnonzero(new)[1:] - 1, len(P) - 1]; dend = last[np.cumsum(new) - 1].astype(np.int64)
    fi = P._fi.to_numpy(); f2P = np.full(len(df), -1, np.int64); f2P[fi[fi >= 0]] = np.flatnonzero(fi >= 0)
    c = df.close.to_numpy(float); Rv = .25 * df.atr_d.to_numpy(float)
    cm = np.where((np.abs(df.gap.to_numpy(float)) >= 20) | (c < 5), 3., 1.)
    ph, pl, pc, pt = P.h.to_numpy(float), P.l.to_numpy(float), P.c.to_numpy(float), P.tod.to_numpy(np.int64)
    pm = pt // 100 * 60 + pt % 100; res = {}
    for s in SIDES:
        sd = 1 if s == "long" else -1
        for g, (up, dn, trr, tra) in G6.items():
            res[f"g_{s}_{g}"] = D.sim(ph, pl, pc, pt, dend, f2P, Rv, cm * 0, sd, up, dn, trr, tra)
            res[f"r_{s}_{g}"] = D.sim(ph, pl, pc, pt, dend, f2P, Rv, cm, sd, up, dn, trr, tra)
    end = dend[f2P]; d45 = dend.copy(); d45[f2P] = np.minimum(f2P + 9, end)          # HV1X: 45-minute time stop
    for pre, k in (("g", 0), ("r", 1)): res[f"{pre}_short_t05s1c"] = D.sim(ph, pl, pc, pt, d45, f2P, Rv, cm * k, -1, .5, 1., 0., 0.)
    res["m_full"] = pt[end] == 1555                                                    # the path reaches the 15:55 bar
    with np.errstate(all="ignore"):
        res["fwd_eod"] = (pc[end] - c) / Rv
        for k in (6, 12):
            j = np.minimum(f2P + k, end); res[f"fwd_{k*5}"] = np.where(pm[j] - pm[f2P] == 5 * k, (pc[j] - c) / Rv, np.nan)
    for k, (name, path) in HAND.items():
        sp = importlib.util.spec_from_file_location("lab_" + name, ROOT / path); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
        x = df if getattr(mod, "SYMBOLS", None) is None else df[df.symbol.isin(mod.SYMBOLS)].reset_index()
        y = x.drop(columns="index", errors="ignore"); v = np.asarray(mod.mask(y), bool)
        if k == "HV1X":                                                                # every condition but the pop, before thinning
            q = mod.features(y); w = {**mod.P["X"], "ret3": -np.inf}; o = np.zeros(len(df), bool); o[x["index"].to_numpy()] = mod.leg_mask(q, "X", w); res["o_HV1X"] = o
        z = np.zeros(len(df), bool); z[x["index"].to_numpy() if "index" in x else slice(None)] = v; res["m_" + k] = z
    for rank, key, *_ in SU.S:                                                         # each GEN module's own mask, plus its liquidity floor
        if key.startswith("GEN"):
            f, = (ROOT / "research/generator/modules").glob(key + "-*.py"); sp = importlib.util.spec_from_file_location("gen_%d" % rank, f); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
            res["m_%d" % rank] = np.asarray(mod.mask(df), bool) & (df.adv20.to_numpy(float) >= mod.MIN_ADV)
    tod = df.tod.to_numpy(); uni = (tod >= 950) & (tod <= 1500) & ~D._blackout(df.symbol.to_numpy(), df.date.to_numpy())
    dst.mkdir(parents=True, exist_ok=True)
    def sv(k, v, t): np.save(dst / f"{k}.npy", np.asarray(v)[uni].astype(t))
    for k, v in res.items(): sv(k, v, bool if k[:2] in ("m_", "o_") else np.float16)
    for k in INDICATOR_NAMES: sv(k, ind[k].to_numpy(np.float32), np.float16)
    for k in CONTEXT: sv(k, df[k].to_numpy(np.float32), np.float16)
    for k in EXTRA: sv("x_" + k, df[k].to_numpy(np.float32), np.float32 if k == "close" else np.float16)
    sv("tod", tod, np.int16); sv("adv20", df.adv20.to_numpy(np.float32), np.float32)
    sv("date", df.date.map(lambda d: d.year * 10000 + d.month * 100 + d.day).to_numpy(), np.int32)
    pd.Series(df.symbol.to_numpy()[uni]).to_frame("symbol").to_parquet(dst / "symbol.parquet")
    (dst / "ok").touch(); return m, int(uni.sum())

def concat(out):
    ms = sorted(p for p in (out / "months").iterdir()); syms = [pd.read_parquet(p / "symbol.parquet").symbol for p in ms]
    names = pd.Index(sorted(set().union(*[set(s.unique()) for s in syms]))); code = np.concatenate([names.get_indexer(s) for s in syms]).astype(np.int32)
    for f in sorted(p.name for p in ms[0].glob("*.npy")):
        np.save(out / f"a_{f}", np.concatenate([np.load(p / f) for p in ms]))
        for p in ms: (p / f).unlink()
    d = np.load(out / "a_date.npy"); assert not ((d >= 20241101) & (d <= 20250228)).any()
    np.save(out / "sym.npy", code); np.save(out / "sd.npy", pd.factorize(code.astype(np.int64) * 10**8 + d)[0].astype(np.int32))
    day, days = pd.factorize(d); np.save(out / "day.npy", day.astype(np.int32)); assert (np.diff(days) != 0).all()
    pd.Series([f"{x//10000}-{x//100%100:02d}-{x%100:02d}" for x in days]).to_csv(out / "days.csv", index=False, header=["date"]); names.to_series().to_csv(out / "syms.csv", index=False, header=["symbol"])
    print("rows", len(d), "days", len(days), "symbols", len(names))

if __name__ == "__main__":
    out = Path(sys.argv[2])
    if sys.argv[1] == "months":
        from multiprocessing import get_context
        t = time.time()
        with get_context("spawn").Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 3, maxtasksperchild=2) as p:
            for m, n in p.imap_unordered(month, [(m, out) for m in AD.months("all")]): print(m, n, round(time.time() - t), flush=True)
    else: concat(out)
