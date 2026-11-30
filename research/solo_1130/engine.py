"""SOLO-1130 lots: bench10 (research/ultimate_1119/top10/bench10.py) for the 29 frozen candidates (PREREG.md).
Wraps bench10 as squeeze_1125/gen.py did (SETUPS swapped). Additions, all from the live definitions:
  * geometries `hold` / `holdtr` (mcf/strategies/setups.py: stop 1R, no target; holdtr trails 1R once best >= +1R as
    runner.manage: best from 1-minute highs / lows since entry, the new stop applies from the next minute);
  * block extras: spy_exit_pct (SPY move against the lot since entry, 1-minute closes) and time_stop_min (exit at the
    close of minute entry + N while best < time_stop_min_r);
  * module names keep the setup name (H5V picks its leg from the name suffix, as live);
  * T2 window opened to EARLY (2022-11-01..2022-12-30) and the T2 context gains breadth / breadth_open rebuilt from the
    469 cache_fresh names (lab definition: share above session VWAP / above the day's open, 5-minute bars);
  * every walked symbol-day keeps its 1-minute close grid (09:30..15:59) for the VP-book open marks (-20R halt).
Stages (cwd = repo checkout, WORK = scratch dir):
  python research/solo_1130/engine.py WORK sig1 | walk1 | ctx2 | t2
Locked block 2024-11-01..2025-02-28 is never read (bench10 guards + asserts). Educational only - not financial advice."""
import glob
import json
import math
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path.cwd()))
sys.path.insert(0, str(Path.cwd() / "research/ultimate_1119/top10"))
import bench10 as B  # noqa: E402

HERE = Path(__file__).resolve().parent
TZ = "America/New_York"
EARLY_LO = "2022-11-01"
B.GEOMS.update({"hold": (float("nan"), 1.0), "holdtr": (float("nan"), 1.0)})


def home_blocks():
    cand = pd.read_csv(HERE / "candidates.csv", comment="#", index_col=0)
    out = []
    for s in cand.index:
        hit = None
        for f in sorted(glob.glob("config/*.yaml")):
            if "graveyard" in f:
                continue
            y = yaml.safe_load(open(f)) or {}
            v = (y.get("strategies") or {}).get(s)
            if isinstance(v, dict) and v.get("enabled") and v.get("module"):
                hit = (s, Path(f).name, Path(f).stem.replace("account_", "").replace("default", "primary"), v)
                break
        out.append(hit or (s, None, None, None))
    return out


HB = home_blocks()
B.SETUPS = [(s, f, a) for s, f, a, v in HB if f]
EXTRA = {}
for s, f, a, v in HB:
    if v:
        EXTRA[s] = dict(spy_exit=float(v.get("spy_exit_pct") or 0) or None, tstop=int(v.get("time_stop_min") or 0) or None,
                        tstop_r=float(v.get("time_stop_min_r") or 99))


def load_mod(name, module):     # bench10.load_mod with the setup name kept (H5V reads its leg from it)
    import importlib.util
    p = B.ROOT / module
    sys.path.insert(0, str(p.parent))
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B.load_mod = load_mod
_INV = None


def inv():
    global _INV
    if _INV is None:
        _INV = {x["setup"]: x for x in B.inventory()}
    return _INV


# ------------------------------------------------------------------------------------------------ extended walk
SPY: dict = {}


def walk_ext(T, b, spy=None):
    """bench10.walk_trades + holdtr trail + spy exit + time stop. Returns list of (i, px, kind, xt) and the day grids."""
    hhmm = b.index.hour * 100 + b.index.minute
    mins = b.index.hour * 60 + b.index.minute
    day = b.index.date.astype(str)
    O, H, Lo, C = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    byday = {dd: np.flatnonzero(day == dd) for dd in np.unique(day)}
    res, grids = [], {}
    I = inv()
    for r in T.itertuples():
        ix = byday.get(r.date)
        if ix is None:
            res.append((r.Index, np.nan, -1, -1))
            continue
        if r.date not in grids:
            g = np.full(390, np.nan, np.float32)
            mm = mins[ix] - 570
            ok = (mm >= 0) & (mm < 390)
            g[mm[ok]] = C[ix][ok]
            grids[r.date] = pd.Series(g).ffill().to_numpy(np.float32)
        st = I[r.setup]; ex = EXTRA.get(r.setup, {})
        trail = st["geom"] == "holdtr"
        hm = hhmm[ix]
        sel = ix[(hm >= r.tod) & (hm < 1555)]
        after = ix[hm >= 1555]
        s, e, stop, tgt = r.side, r.entry, r.stop, r.tgt
        R = abs(e - stop)
        best = 0.0
        em = (r.tod // 100) * 60 + r.tod % 100
        spy0 = None
        if ex.get("spy_exit") and spy is not None:
            spy0 = spy.get((r.date, em - 1))
        px = None
        for k in sel:
            if (s == 1 and Lo[k] <= stop) or (s == -1 and H[k] >= stop):
                px, kd, xt = (min(O[k], stop) if s == 1 else max(O[k], stop)), 1, hhmm[k]
                break
            if tgt == tgt and ((s == 1 and H[k] >= tgt + 0.01) or (s == -1 and Lo[k] <= tgt - 0.01)):
                px, kd, xt = tgt, 2, hhmm[k]
                break
            fav = H[k] if s == 1 else Lo[k]
            best = max(best, s * (fav - e) / R)
            if ex.get("tstop") and mins[k] + 1 - em >= ex["tstop"] and best < ex["tstop_r"]:
                px, kd, xt = C[k], 0, hhmm[k] + 1
                break
            if spy0 is not None:
                sp = spy.get((r.date, mins[k]))
                if sp is not None and s * (sp / spy0 - 1) * 100 <= -ex["spy_exit"] + 1e-9:
                    px, kd, xt = C[k], 0, hhmm[k] + 1
                    break
            if trail and best >= 1.0:
                tr = e + s * (best - 1.0) * R
                stop = max(stop, tr) if s == 1 else min(stop, tr)
        if px is None:
            if len(after):
                px, kd, xt = O[after[0]], 0, 1555
            elif len(sel):
                px, kd, xt = C[sel[-1]], 0, hhmm[sel[-1]] + 1
            else:
                res.append((r.Index, np.nan, -1, -1))
                continue
        res.append((r.Index, px, kd, xt))
    return res, grids


def spy_map(bars):
    m = bars.index.hour * 60 + bars.index.minute
    return dict(zip(zip(bars.index.date.astype(str), m), bars["close"].to_numpy(float)))


def walk1_job(args):
    sym, T = args
    if "t1" not in SPY:
        SPY["t1"] = spy_map(B.hist_bars("SPY"))
    res, grids = walk_ext(T, B.hist_bars(sym), SPY["t1"])
    return sym, res, grids


def save_grids(W, tag, allg):
    keys = [(s, d) for s, gs in allg for d in gs]
    arr = np.stack([gs[d] for s, gs in allg for d in gs]) if keys else np.zeros((0, 390), np.float32)
    np.save(Path(W) / f"grids_{tag}.npy", arr.astype(np.float32))
    pd.DataFrame(keys, columns=["symbol", "date"]).to_parquet(Path(W) / f"grids_{tag}.parquet")


def walk1(W):
    sig = pd.concat([pd.read_parquet(p) for p in sorted(Path(W).glob("sig1_*.parquet"))], ignore_index=True)
    B.no_locked(sig["date"].unique())
    jobs = [(s, g) for s, g in sig.groupby("symbol") if (B.CACHE / f"{s}.parquet").exists()]
    out, allg = [], []
    with Pool(3) as p:
        for sym, res, grids in p.imap_unordered(walk1_job, jobs, chunksize=4):
            out.extend(res); allg.append((sym, grids))
    a = pd.DataFrame(out, columns=["i", "px", "kind", "xt"]).set_index("i")
    sig = sig.join(a)
    sig.to_parquet(Path(W) / "trades_t1.parquet")
    save_grids(W, "t1", allg)
    print(len(sig), "T1 signals;", int((sig.kind.isna() | (sig.kind < 0)).sum()), "without 1-min path")


# ------------------------------------------------------------------------------------------------ T2 / EARLY context
def ctx_job(sym):
    b = pd.read_parquet(B.FRESH / "1Min" / f"{sym}.parquet")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
    b = b[(b.index.hour * 100 + b.index.minute >= 930) & (b.index.hour * 100 + b.index.minute < 1600)]
    if not len(b):
        return None
    x = pd.DataFrame({"date": b.index.date.astype(str), "c": b.close.to_numpy(float), "o": b.open.to_numpy(float),
                      "pv": (b.close * b.volume).to_numpy(float), "v": b.volume.to_numpy(float)})
    mn = b.index.hour * 60 + b.index.minute
    t = ((mn - 570) // 5 + 1) * 5 + 570
    x["tod"] = (t // 60) * 100 + t % 60
    g = x.groupby(["date", "tod"]).agg(c=("c", "last"), pv=("pv", "sum"), v=("v", "sum")).reset_index()
    op = x.groupby("date").o.first()
    g["vw"] = g.groupby("date").pv.cumsum() / g.groupby("date").v.cumsum().replace(0, np.nan)
    g["above_vw"] = (g.c > g.vw).astype(float)
    g["above_op"] = (g.c > g.date.map(op)).astype(float)
    return g[["date", "tod", "above_vw", "above_op"]]


def ctx2(W):
    syms = sorted(p.stem for p in (B.FRESH / "1Min").glob("*.parquet"))
    parts = []
    with Pool(3) as p:
        for g in p.imap_unordered(ctx_job, syms, chunksize=8):
            if g is not None:
                parts.append(g)
    a = pd.concat(parts, ignore_index=True)
    br = a.groupby(["date", "tod"]).agg(breadth=("above_vw", "mean"), breadth_open=("above_op", "mean")).reset_index()
    c = pd.read_parquet(B.FRESH / "ctx.parquet")
    c["date"] = c["date"].astype(str)
    c = br.merge(c, on=["date", "tod"], how="left")
    # EARLY (before ctx.parquet starts 2023-01-03): spy_fo / qqq_fo / qqq_vwap from SPY / QQQ 5-minute closes
    for col, sym, kind in (("spy_fo", "SPY", "fo"), ("qqq_fo", "QQQ", "fo"), ("qqq_vwap", "QQQ", "vw")):
        b = pd.read_parquet(B.FRESH / "1Min" / f"{sym}.parquet")
        b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
        b = b[(b.index.hour * 100 + b.index.minute >= 930) & (b.index.hour * 100 + b.index.minute < 1600)]
        mn = b.index.hour * 60 + b.index.minute
        t = ((mn - 570) // 5 + 1) * 5 + 570
        x = pd.DataFrame({"date": b.index.date.astype(str), "tod": (t // 60) * 100 + t % 60, "c": b.close.to_numpy(float),
                          "o": b.open.to_numpy(float), "pv": (b.close * b.volume).to_numpy(float), "v": b.volume.to_numpy(float)})
        g = x.groupby(["date", "tod"]).agg(c=("c", "last"), pv=("pv", "sum"), v=("v", "sum")).reset_index()
        if kind == "fo":
            val = (g.c / g.date.map(x.groupby("date").o.first()) - 1) * 100
        else:
            val = (g.c / (g.groupby("date").pv.cumsum() / g.groupby("date").v.cumsum()) - 1) * 100
        s = pd.Series(val.to_numpy(), index=pd.MultiIndex.from_arrays([g.date, g.tod]))
        miss = c[col].isna() & (c.date < "2023-01-03")
        c[col] = c[col].astype(float)
        c.loc[miss, col] = s.reindex(pd.MultiIndex.from_arrays([c.date[miss], c.tod[miss]])).to_numpy()
    B.no_locked(c.date.unique())
    c.to_parquet(Path(W) / "ctx2.parquet")
    print("ctx2", c.shape, c[["breadth", "breadth_open"]].describe().round(3).to_string())


WCTX: dict = {}


def t2_job(args):
    sym, W = args
    import research.history2y.build_frames as BF
    b = pd.read_parquet(B.FRESH / "1Min" / f"{sym}.parquet")
    b.index = pd.DatetimeIndex(b.index).tz_convert(TZ)
    b = b.sort_index()
    ds = pd.Series(b.index.date.astype(str))
    assert ds.min() >= B.T2_WARM and ds.max() <= B.T2_HI and not ((ds >= B.LOCK[0]) & (ds <= B.LOCK[1])).any()
    d5 = BF.resample(b, "5min")
    if len(d5) < 300:
        return sym, "short", None, {}
    dd = BF.daily_table(b, sym)
    x = BF.build({sym: d5}, log=lambda *_: None)
    if x is None or not len(x):
        return sym, "noframe", None, {}
    x = x.reset_index(names="ts")
    x = x[[c for c in x.columns if not c.startswith(("win_", "r_long", "r_short"))]]
    x = x.merge(dd[["date", "adv20"]], on="date", how="left")
    x["date"] = x["date"].astype(str)
    x = x[(x.date >= EARLY_LO) & (x.date <= B.T2_HI)]
    if not len(x):
        return sym, "nodays", None, {}
    if "ctx" not in WCTX:
        WCTX["ctx"] = pd.read_parquet(Path(W) / "ctx2.parquet")
        sb = pd.read_parquet(B.FRESH / "1Min" / "SPY.parquet")
        sb.index = pd.DatetimeIndex(sb.index).tz_convert(TZ)
        WCTX["spy"] = spy_map(sb)
    f = x.drop(columns=["ts"]).merge(WCTX["ctx"], on=["date", "tod"], how="left")
    f["symbol"] = sym
    f = f.sort_values(["date", "tod"], kind="mergesort").reset_index(drop=True)
    h = B.head_rows_from_1min(sym, b)
    fx = B.with_head(f, h) if len(h) else f
    I = list(inv().values())
    mods = {st["setup"]: load_mod(st["setup"], st["module"]) for st in I}
    o = B.signals(f, fx, I, mods)
    if not len(o):
        return sym, "ok", o, {}
    res, grids = walk_ext(o, b, WCTX["spy"])
    a = pd.DataFrame(res, columns=["i", "px", "kind", "xt"]).set_index("i")
    return sym, "ok", o.join(a), grids


def t2(W):
    syms = sorted(p.stem for p in (B.FRESH / "1Min").glob("*.parquet"))
    out, st, allg = [], {}, []
    with Pool(3) as p:
        for sym, s, o, grids in p.imap_unordered(t2_job, [(x, W) for x in syms]):
            st[s] = st.get(s, 0) + 1
            if o is not None and len(o):
                out.append(o); allg.append((sym, grids))
    T = pd.concat(out, ignore_index=True)
    T.to_parquet(Path(W) / "trades_t2.parquet")
    save_grids(W, "t2", allg)
    json.dump({"symbols": len(syms), "status": st}, open(Path(W) / "t2_status.json", "w"))
    print(len(T), "T2+EARLY signals", st)


if __name__ == "__main__":
    W = Path(sys.argv[1]); W.mkdir(parents=True, exist_ok=True)
    stage = sys.argv[2]
    if stage == "inv":
        for s, f, a, v in HB:
            print(s[:50], f, a, {k: inv()[s][k] for k in ("geom", "w_lo", "w_hi", "min_adv", "refire", "struct", "cwt")} if f else "NO BLOCK", EXTRA.get(s))
    elif stage == "sig1":
        import research.history2y.lib as lib
        lib.DATA = B.DATA
        ms = [m for m in lib.months() if m not in B.LOCKED_MONTHS and not (W / f"sig1_{m}.parquet").exists()]
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as p:
            for r in p.imap_unordered(B.month_job, [(m, str(W)) for m in ms]):
                print(r, flush=True)
    elif stage == "walk1":
        walk1(W)
    elif stage == "ctx2":
        ctx2(W)
    elif stage == "t2":
        t2(W)
