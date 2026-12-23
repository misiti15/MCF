"""MECHPLATEAU step 2: pre-registered +/-1-step neighbours of a lab setup, run through FASTSIG v1.1 (lone setup,
livecal calibrated live path, O2 frozen live book) with LEAVE-OWN-QUOTES-OUT. Educational only - not financial advice.
Research only: simulated broker on stored bars; no orders."""
from __future__ import annotations

import copy
import os
import glob
import json
import re
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fs_lib as F  # noqa: E402  (chdir to wt, imports mcf)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from mcf.replay import harness as H, livecal, store  # noqa: E402
from mcf.strategies import setups as SS  # noqa: E402
from mcf.backtest.engine import pinned_symbols  # noqa: E402

FV = HERE.parent.parent
WF = FV / "r3/walkfwd"


# ---------------------------------------------------------------- per-process memo (speed only; identical outputs)
import mcf.research.arena.indicators as _IND  # noqa: E402
import mcf.strategies.lab_context as _LC  # noqa: E402
_MEMO: dict = {}
_orig_compute = _IND.compute
_orig_add = _LC.add_context


def _fkey(df):
    try:
        return (len(df), int(df.index[0].value), int(df.index[-1].value), float(df["close"].iloc[0]),
                float(df["close"].iloc[-1]))
    except Exception:
        return None


def _compute_memo(df, names=None, context=True):
    k = _fkey(df)
    if k is None or names is None:
        return _orig_compute(df, names=names, context=context)
    kk = ("c", k, frozenset(names), bool(context))
    if kk not in _MEMO:
        if len(_MEMO) > 400000:
            _MEMO.clear()
        _MEMO[kk] = _orig_compute(df, names=names, context=context)
    return _MEMO[kk].copy()


def _add_memo(g, peers, ctxs, ip):
    k = _fkey(g)
    if k is None:
        return _orig_add(g, peers, ctxs, ip)
    kk = ("a", k, tuple(ctxs))
    if kk not in _MEMO:
        _MEMO[kk] = _orig_add(g, peers, ctxs, ip)
    return _MEMO[kk].copy()


_IND.compute = _compute_memo
_LC.add_context = _add_memo

NBDIR = F.WT / "research/mp_nb"
OUT = HERE / "runs"

CONTEXT = {
    "spy_fo": [(">", 0.0), (">", 0.25), (">", 0.5), ("<", 0.0), ("<", -0.25), ("<", -0.5)],
    "qqq_fo": [(">", 0.0), (">", 0.3), (">", 0.6), ("<", 0.0), ("<", -0.3), ("<", -0.6)],
    "breadth": [(">", 0.5), (">", 0.6), (">", 0.7), ("<", 0.5), ("<", 0.4), ("<", 0.3)],
    "breadth_open": [(">", 0.5), (">", 0.65), ("<", 0.5), ("<", 0.35)],
}
ADV_FLOORS = (20e6, 50e6, 95e6, 150e6)
DQ = (-0.10, -0.05, -0.025, 0.025, 0.05, 0.10)


def root(s: str) -> str:
    x = s
    while True:
        y = re.sub(r"-(WB\d+|FD)$", "", x)
        if y == x:
            return x
        x = y


def population():
    T = pd.read_csv(WF / "step2_screens.csv")
    p = T[(T.k == 5) & (T["mode"] == "PRE")]
    st = pd.DataFrame([json.load(open(f)) for f in glob.glob(str(WF / "runs/*/20*/*.stats.json"))])
    E = pd.read_parquet(WF / "enabled_map.parquet")
    rows = []
    for s in p.setup:
        pre = st[(st.setup == s) & (st.kind == "pre-live")].sort_values("day")
        last5 = pre.tail(5)
        rows.append(dict(setup=s, account=last5.account.iloc[0], cfg_day=last5.cfg_day.iloc[0],
                         days=list(last5.day), module=E[E.setup == s].module.dropna().iloc[0]))
    return pd.DataFrame(rows)


def load_mod(path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("mp_probe", F.WT / path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def quantile_ref(conds, days, min_adv, window):
    """Reference distribution of each numeric stock condition's indicator: in-window 5-minute bars of ADV-qualified
    symbols in the frame stores of the plateau sessions (market data only)."""
    names = sorted({c[0] for c in conds})
    vals = {n: [] for n in names}
    lo, hi = window
    for d in days:
        c = F.frame_cache(pd.Timestamp(d).date())
        if c is None:
            continue
        df, idx = c
        pri = F.full_priors(pd.Timestamp(d).date())
        syms = [s for s in idx if s in pri and pri[s].adv >= min_adv]
        cols = [x for x in df.columns if x not in ("symbol", "ts")]
        rows = np.concatenate([np.arange(*idx[s]) for s in syms])
        sub = df.iloc[rows]
        f = sub[cols].astype({k: "float64" for k in cols if str(sub[k].dtype) == "float32"})
        f.index = pd.DatetimeIndex(sub["ts"])
        f["symbol"] = sub["symbol"].to_numpy(); f["date"] = str(d)
        x = _orig_compute(f, names=names, context=False)       # per symbol-day panel rows (exact, exactness_vec.txt)
        tod = f["tod"].to_numpy()
        w = (tod >= lo) & (tod <= hi)
        for n in names:
            a = x[n].to_numpy(dtype=np.float32).astype(float)[w]
            vals[n].append(a[np.isfinite(a)])
    return {n: np.concatenate(v) if v else np.array([]) for n, v in vals.items()}


def neighbours(setup, module_path, block):
    """Pre-registered grid. Returns list of dicts: id, axis, step, conds, window, min_adv."""
    m = load_mod(module_path)
    conds = [tuple(c) for c in getattr(m, "CONDS", [])]
    ctx = set(getattr(m, "CONTEXT", []) or [])
    win = tuple(block.get("window") or getattr(m, "WINDOW", (950, 1500)))
    adv = float(block.get("min_adv") or getattr(m, "MIN_ADV", 0) or 0)
    base = dict(conds=conds, window=win, min_adv=adv)
    out = [dict(id="C", axis="centre", step=0, **base)]
    return m, conds, ctx, win, adv, out


def build_grid(setup, module_path, block, days):
    m, conds, ctx, win, adv, out = neighbours(setup, module_path, block)
    if not conds:
        return out, {"note": "no CONDS: centre only"}
    num = [(i, c) for i, c in enumerate(conds) if c[0] not in CONTEXT and c[1] in ("<=", ">=", "<", ">")]
    ref = quantile_ref([c for _, c in num], days, adv, win) if num else {}
    info = {}
    for i, c in num:
        a = ref.get(c[0], np.array([]))
        if len(a) < 200:
            info[c[0]] = "too few reference values"
            continue
        q0 = float((a <= c[2]).mean())
        info[c[0]] = dict(q0=round(q0, 4), n=int(len(a)))
        for dq in DQ:
            q = min(0.99, max(0.01, q0 + dq))
            v = float(np.quantile(a, q))
            if np.isclose(v, c[2]):
                continue
            cc = list(conds)
            cc[i] = (c[0], c[1], v)
            out.append(dict(id=f"T{i}{'+' if dq > 0 else '-'}{abs(dq):.3f}", axis=f"cond{i}:{c[0]}", step=dq,
                            conds=cc, window=win, min_adv=adv))
    for i, c in enumerate(conds):
        if c[0] in CONTEXT:
            lst = [x for x in CONTEXT[c[0]] if (x[0] in (">", ">=")) == (c[1] in (">", ">="))]
            vs = sorted(x[1] for x in lst)
            if c[2] in vs:
                j = vs.index(c[2])
                for jj, sgn in ((j - 1, -1), (j + 1, 1)):
                    if 0 <= jj < len(vs):
                        cc = list(conds)
                        cc[i] = (c[0], c[1], vs[jj])
                        out.append(dict(id=f"X{sgn:+d}", axis=f"ctx:{c[0]}", step=sgn, conds=cc, window=win,
                                        min_adv=adv))
    lo, hi = win
    for nm, w2, ax, st in (("Wlo-", (_add(lo, -30), hi), "win_lo", -1), ("Wlo+", (_add(lo, 30), hi), "win_lo", 1),
                           ("Whi-", (lo, _add(hi, -30)), "win_hi", -1), ("Whi+", (lo, _add(hi, 30)), "win_hi", 1)):
        a, b = w2
        if a < 950 or b > 1500 or a >= b:
            continue
        out.append(dict(id=nm, axis=ax, step=st, conds=conds, window=(a, b), min_adv=adv))
    if adv in ADV_FLOORS:
        j = ADV_FLOORS.index(adv)
        for jj, sgn in ((j - 1, -1), (j + 1, 1)):
            if 0 <= jj < len(ADV_FLOORS):
                out.append(dict(id=f"A{sgn:+d}", axis="adv", step=sgn, conds=conds, window=win,
                                min_adv=ADV_FLOORS[jj]))
    return out, info


def _add(x, mins):
    """HHMM + minutes."""
    h, m = divmod(int(x), 100)
    t = h * 60 + m + mins
    return (t // 60) * 100 + t % 60


def write_module(setup, module_path, nb):
    txt = (F.WT / module_path).read_text()
    NBDIR.mkdir(parents=True, exist_ok=True)
    tag = re.sub(r"[^A-Za-z0-9]", "_", f"{setup[:60]}_{nb['id']}")
    p = NBDIR / f"{tag}.py"
    add = (f"\n\n# MECHPLATEAU neighbour {nb['id']} ({nb['axis']} step {nb['step']})\n"
           f"CONDS = {[tuple(c) for c in nb['conds']]!r}\nWINDOW = {tuple(int(x) for x in nb['window'])!r}\n"
           f"MIN_ADV = {float(nb['min_adv'])!r}\n")
    p.write_text(txt + add)
    return str(p.relative_to(F.WT))


_FAMQ: dict = {}


def family_keys(setup, day):
    """(symbol, decision second) keys of live signals of ANY setup of the target's parent family that day."""
    if "sig" not in _FAMQ:
        a = pd.read_parquet(HERE / "data/live_signals_allsetups.parquet", columns=["day", "ts", "symbol", "strategy"])
        a["root"] = a.strategy.map(root)
        a["k"] = pd.to_datetime(a.ts, utc=True, format="ISO8601").dt.tz_convert("America/New_York").dt.floor("s")
        _FAMQ["sig"] = a
    a = _FAMQ["sig"]
    x = a[(a.root == root(setup)) & (a.day == str(day))]
    ks = set()
    for s, t in zip(x.symbol, x.k):
        for dt in (-1, 0, 1):
            ks.add((str(s), (t + pd.Timedelta(seconds=dt)).value))
    return ks


def run_nb(setup, account, day, cfg_day, nb, module_rel, out_dir: Path):
    t0 = time.time()
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    day = pd.Timestamp(str(day)).date()
    branch = H.data_branch(account)
    cfg = F.lone_cfg(account, pd.Timestamp(str(cfg_day)).date(), setup)
    if cfg is None:
        return {"setup": setup, "nb": nb["id"], "day": str(day), "enabled": False}
    cfg = copy.deepcopy(cfg)
    b = cfg["strategies"][setup]
    b["module"] = module_rel
    b["window"] = [int(nb["window"][0]), int(nb["window"][1])]
    b["min_adv"] = float(nb["min_adv"])
    pri = F.full_priors(day)
    syms = F.universe(cfg, day, branch, pri)
    st = [s for s in SS.build_strategies(cfg) if s.name == setup][0]
    from mcf.strategies.lab_context import BREADTH_COLS
    if set(st.context or ()) & set(BREADTH_COLS):
        F._inject_breadth(day)
    t1 = time.time()
    if isinstance(st, SS.LabStrategy):
        keep, bars_all, pf = F.prefilter_cached(st, cfg, day, syms, pri)
    else:
        keep, bars_all, pf = sorted(syms), store.load_day(day, sorted(syms)), {"kept": len(syms)}
    t2 = time.time()
    extra = (set(getattr(st, "context_symbols", None) or ()) | set(getattr(st, "daily_context_symbols", None) or ())
             | pinned_symbols(cfg)) & set(pri)
    use = set(keep) | extra
    bars = {s: bars_all[s] for s in sorted(use) if s in bars_all}
    for s in sorted(use - set(bars)):
        bb = store.load_day(day, [s]).get(s) if s else None
        if bb is not None:
            bars[s] = bb
    bars = dict(sorted(bars.items()))
    priors = {s: pri[s] for s in use if s in pri}
    cal = livecal.Calibrator(F.PARAMS, branch, day)
    fk = family_keys(setup, day)
    n0 = len(cal.recorded)
    cal.recorded = {k: v for k, v in cal.recorded.items() if k not in fk}      # LEAVE-OWN-QUOTES-OUT
    hook = F.book_hook(account, day, setup, cal)
    short = livecal.shortable_for(F.PARAMS, branch, day)
    res = H.run_session(cfg, day, bars, priors, fills="costs", limit_fill="through", exact=False, check=0,
                        log=lambda m: None, hook=hook, shortable=short)
    t4 = time.time()
    c1 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    stats = {"setup": setup, "nb": nb["id"], "axis": nb["axis"], "step": nb["step"], "account": account,
             "day": str(day), "cfg_day": str(cfg_day), "enabled": True, "prefilter": pf, "symbols_run": len(bars),
             "quotes_removed": n0 - len(cal.recorded), "t_setup": round(t1 - t0, 2), "t_prefilter": round(t2 - t1, 2),
             "t_run": round(t4 - t2, 2), "wall": round(t4 - t0, 2), "cpu": round(c1 - c0, 2),
             "book": hook.stats}
    o = out_dir / setup[:90] / str(day)
    o.mkdir(parents=True, exist_ok=True)
    x = res["trades"]
    if len(x) and "strategy" in x:
        x = x[x.strategy == setup]
    x.to_csv(o / f"{nb['id']}.trades.csv.gz", index=False)
    (o / f"{nb['id']}.stats.json").write_text(json.dumps(stats, default=str))
    return stats


# ---------------------------------------------------------------- fast path (speed only): one pass per (setup, session)
def keepsets(setup, account, day, cfg_day, grid, module_rel_c):
    """Candidate symbols per neighbour: symbols with >= 1 bar where the neighbour's own module mask (the setup's mask
    code, neighbour CONDS / WINDOW) is true inside its window, evaluated PER SYMBOL on the frame store (exact; the
    runner then re-evaluates everything live-style). Same gates as fs_lib.prefilter_cached."""
    from mcf.strategies.lab_context import add_context
    dday = pd.Timestamp(str(day)).date()
    branch = H.data_branch(account)
    cfg = F.lone_cfg(account, pd.Timestamp(str(cfg_day)).date(), setup)
    b = cfg["strategies"][setup]
    b["module"] = module_rel_c
    pri = F.full_priors(dday)
    syms = F.universe(cfg, dday, branch, pri)
    st = [s for s in SS.build_strategies(cfg) if s.name == setup][0]
    from mcf.strategies.lab_context import BREADTH_COLS
    if set(st.context or ()) & set(BREADTH_COLS):
        F._inject_breadth(dday)
    c = F.frame_cache(dday)
    df, idx = c
    u, co = cfg["universe"], cfg["costs"]
    floor = min(u.get("extended_min_avg_dollar_volume", u["min_avg_dollar_volume"]), u["min_avg_dollar_volume"])
    pins = pinned_symbols(cfg)
    lo_adv = min(float(nb["min_adv"]) for nb in grid)
    gates = []
    for s in syms:
        p = pri[s]
        if p.adv < lo_adv and s not in pins:
            continue
        if st.symbols is not None and s not in st.symbols:
            continue
        if s not in pins and not (p.prev_close >= co["min_price"] and p.atr / p.prev_close * 100 >= u.get("min_atr_pct", 0.0)
                                  and (np.isnan(p.adv) or p.adv >= floor)):
            continue
        gates.append(s)
    miss = [s for s in gates if s not in idx]
    pf = getattr(st, "prefilter", None)
    if miss or (pf and not str(pf).startswith(("gap_le:", "gap_ge:"))):
        return None                      # not supported by the fast path -> standard path
    if pf:                               # same gap prefilter as fs_lib.prefilter_cached
        x_ = float(pf.split(":", 1)[1]); gg = df["gap"].to_numpy()
        gates = [s for s in gates if ((gg[idx[s][0]] <= x_) if pf.startswith("gap_le:") else (gg[idx[s][0]] >= x_))]
    ctxs = st.context
    peers = None
    if ctxs:
        cs = set(getattr(st, "context_symbols", None) or ()) | {"SPY", "QQQ"}
        peers = store.load_day(dday, sorted(cs))
    ip = {k: pri[k] for k in ("SPY", "QQQ") if k in pri}
    cols = [x for x in df.columns if x not in ("symbol", "ts")]
    mod = st.mod
    keep = {nb["id"]: [] for nb in grid}
    vk = _keep_vector(st, mod, grid, gates, df, idx, cols, peers, ctxs, ip, pri, pins, dday)
    if vk is not None:
        return vk
    # vectorised indicator pass over all gate symbols at once (per symbol-day panel rows: identical to per-symbol);
    # results are placed in the per-symbol memo under the exact key the module's mask will look up.
    names = [c[0] for c in getattr(mod, "CONDS", []) if c[0] not in (set(ctxs or ()) | set(CONTEXT))]
    if names and os.environ.get("MP_VEC", "1") == "1":
        rows = np.concatenate([np.arange(*idx[s]) for s in gates]) if gates else np.array([], int)
        if len(rows):
            sub = df.iloc[rows]
            big = sub[cols].astype({k: "float64" for k in cols if str(sub[k].dtype) == "float32"})
            big.index = pd.DatetimeIndex(sub["ts"])
            big["symbol"] = sub["symbol"].to_numpy(); big["date"] = str(dday)
            X = _orig_compute(big, names=names, context=False)
            off = 0
            for s in gates:
                a0, b0 = idx[s]
                n_ = b0 - a0
                sub1 = df.iloc[a0:b0]
                g1 = sub1[cols].astype({k: "float64" for k in cols if str(sub1[k].dtype) == "float32"})
                g1.index = pd.DatetimeIndex(sub1["ts"])
                xs = X.iloc[off:off + n_].copy(); xs.index = g1.index
                off += n_
                k1 = _fkey(g1)
                if k1 is not None:
                    _MEMO[("c", k1, frozenset(names), False)] = xs
    for s in gates:
        a0, b0 = idx[s]
        sub = df.iloc[a0:b0]
        g = sub[cols].astype({k: "float64" for k in cols if str(sub[k].dtype) == "float32"})
        g.index = pd.DatetimeIndex(sub["ts"])
        if ctxs:
            g = add_context(g, peers, ctxs, ip)
        tod = g["tod"].to_numpy()
        adv = pri[s].adv
        for nb in grid:
            if adv < float(nb["min_adv"]) and s not in pins:
                continue
            mod.CONDS = [tuple(x) for x in nb["conds"]]
            mod.WINDOW = tuple(int(x) for x in nb["window"])
            lo, hi = max(950, int(nb["window"][0])), min(1500, int(nb["window"][1]))
            try:
                if (np.asarray(mod.mask(g), dtype=bool) & (tod >= lo) & (tod <= hi)).any():
                    keep[nb["id"]].append(s)
            except Exception:
                keep[nb["id"]].append(s)
    return keep


def run_nb_fast(setup, account, day, cfg_day, nb, module_rel, out_dir: Path, keep: list):
    """As run_nb with the candidate symbols given; no candidates -> no trades possible (runner skipped)."""
    t0 = time.time()
    c0 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    o = out_dir / setup[:90] / str(day)
    o.mkdir(parents=True, exist_ok=True)
    if not keep:
        pd.DataFrame().to_csv(o / f"{nb['id']}.trades.csv.gz", index=False)
        stats = {"setup": setup, "nb": nb["id"], "axis": nb["axis"], "step": nb["step"], "account": account,
                 "day": str(day), "enabled": True, "prefilter": {"kept": 0, "fast": True}, "symbols_run": 0,
                 "runner_skipped": True, "wall": round(time.time() - t0, 2), "cpu": 0.0}
        (o / f"{nb['id']}.stats.json").write_text(json.dumps(stats))
        return stats
    dday = pd.Timestamp(str(day)).date()
    branch = H.data_branch(account)
    cfg = copy.deepcopy(F.lone_cfg(account, pd.Timestamp(str(cfg_day)).date(), setup))
    b = cfg["strategies"][setup]
    b["module"] = module_rel
    b["window"] = [int(nb["window"][0]), int(nb["window"][1])]
    b["min_adv"] = float(nb["min_adv"])
    pri = F.full_priors(dday)
    st = [s for s in SS.build_strategies(cfg) if s.name == setup][0]
    from mcf.strategies.lab_context import BREADTH_COLS
    if set(st.context or ()) & set(BREADTH_COLS):
        F._inject_breadth(dday)
    extra = (set(getattr(st, "context_symbols", None) or ()) | set(getattr(st, "daily_context_symbols", None) or ())
             | pinned_symbols(cfg)) & set(pri)
    use = set(keep) | extra
    bars = store.load_day(dday, sorted(use))
    bars = dict(sorted((k, v) for k, v in bars.items() if v is not None))
    priors = {s: pri[s] for s in use if s in pri}
    cal = livecal.Calibrator(F.PARAMS, branch, dday)
    fk = family_keys(setup, dday)
    n0 = len(cal.recorded)
    cal.recorded = {k: v for k, v in cal.recorded.items() if k not in fk}
    hook = F.book_hook(account, dday, setup, cal)
    short = livecal.shortable_for(F.PARAMS, branch, dday)
    t2 = time.time()
    res = H.run_session(cfg, dday, bars, priors, fills="costs", limit_fill="through", exact=False, check=0,
                        log=lambda m: None, hook=hook, shortable=short)
    t4 = time.time()
    c1 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    x = res["trades"]
    if len(x) and "strategy" in x:
        x = x[x.strategy == setup]
    x.to_csv(o / f"{nb['id']}.trades.csv.gz", index=False)
    stats = {"setup": setup, "nb": nb["id"], "axis": nb["axis"], "step": nb["step"], "account": account,
             "day": str(day), "enabled": True, "prefilter": {"kept": len(keep), "fast": True}, "symbols_run": len(bars),
             "quotes_removed": n0 - len(cal.recorded), "t_run": round(t4 - t2, 2), "wall": round(t4 - t0, 2),
             "cpu": round(c1 - c0, 2), "book": hook.stats}
    (o / f"{nb['id']}.stats.json").write_text(json.dumps(stats, default=str))
    return stats


def _standard_mask(mod):
    import inspect
    try:
        src = inspect.getsource(mod)
    except Exception:
        return False
    src = src.split("\n\n# MECHPLATEAU neighbour")[0]
    if "Workbench layer" in src or "def mask(df) -> np.ndarray:\n    x = compute(df, names=" not in src:
        return False
    tail = src[src.index("def mask"):]
    return tail.rstrip().endswith("return np.asarray(m, dtype=bool)")


def _keep_vector(st, mod, grid, gates, df, idx, cols, peers, ctxs, ip, pri, pins, dday):
    """Vectorised version of the standard GEN template mask over all gate symbols at once (exact: per symbol-day panel
    rows; market-wide context columns mapped by timestamp, verified per run on 25 symbols against add_context)."""
    from mcf.strategies.lab_context import add_context
    if not gates or not _standard_mask(mod) or os.environ.get("MP_VEC", "1") != "1":
        return None
    ctxset = set(getattr(mod, "CONTEXT", []) or [])
    names = sorted({c[0] for nb in grid for c in nb["conds"] if c[0] not in ctxset})
    rows = np.concatenate([np.arange(*idx[s]) for s in gates])
    sub = df.iloc[rows]
    big = sub[cols].astype({k: "float64" for k in cols if str(sub[k].dtype) == "float32"})
    big.index = pd.DatetimeIndex(sub["ts"])
    sym = sub["symbol"].to_numpy().astype(str)
    big["symbol"] = sym; big["date"] = str(dday)
    X = _orig_compute(big, names=names, context=False) if names else pd.DataFrame(index=big.index)
    ts = big.index.asi8
    ctxv = {}
    if ctxset:
        lens = {s: idx[s][1] - idx[s][0] for s in gates}
        ref = max(gates, key=lambda s: lens[s])
        a0, b0 = idx[ref]
        s1 = df.iloc[a0:b0]
        g = s1[cols].astype({k: "float64" for k in cols if str(s1[k].dtype) == "float32"})
        g.index = pd.DatetimeIndex(s1["ts"])
        gc = _orig_add(g, peers, ctxs, ip)
        for nm in ctxset:
            mp = pd.Series(gc[nm].to_numpy(float), index=gc.index.asi8) if nm in gc.columns else pd.Series(dtype=float)
            ctxv[nm] = pd.Series(ts).map(mp).to_numpy(float)
        # verification on up to 25 symbols: mapped context == add_context per symbol
        for s in gates[:25]:
            a0, b0 = idx[s]
            s1 = df.iloc[a0:b0]
            g = s1[cols].astype({k: "float64" for k in cols if str(s1[k].dtype) == "float32"})
            g.index = pd.DatetimeIndex(s1["ts"])
            gc = _orig_add(g, peers, ctxs, ip)
            sel = sym == s
            for nm in ctxset:
                A = gc[nm].to_numpy(float) if nm in gc.columns else np.full(len(gc), np.nan)
                B = ctxv[nm][sel]
                if not (np.array_equal(np.isnan(A), np.isnan(B)) and np.array_equal(np.nan_to_num(A), np.nan_to_num(B))):
                    return None
    tod = big["tod"].to_numpy(dtype=float)
    advs = np.array([pri[s].adv for s in sym], dtype=float)
    pin = np.array([s in pins for s in sym])
    keep = {}
    with np.errstate(invalid="ignore"):
        for nb in grid:
            W = tuple(int(x) for x in nb["window"])
            m = (tod >= W[0]) & (tod <= W[1])
            for nm, op, v in nb["conds"]:
                if nm in ctxset:
                    a = ctxv[nm]
                else:
                    a = X[nm].to_numpy(dtype=np.float32).astype(float)
                    v = float(np.float32(v))
                if op == "<=":
                    m &= a <= v
                elif op == "<":
                    m &= a < v
                elif op == ">=":
                    m &= a >= v
                elif op == ">":
                    m &= a > v
                else:
                    m &= a == v
            lo, hi = max(950, W[0]), min(1500, W[1])
            m &= (tod >= lo) & (tod <= hi)
            m &= (advs >= float(nb["min_adv"])) | pin
            keep[nb["id"]] = sorted(set(sym[m]))
    return keep
