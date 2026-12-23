"""FASTSIG stage 1: one setup, one account-session, through the real calibrated replay path on a pruned universe.
Educational only - not financial advice. Research only (simulated broker; market data from the local store)."""
from __future__ import annotations

import gzip
import json
import os
import pickle
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WT = HERE / "wt"
SP = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad")
os.environ.setdefault("MCF_REPLAY_STORE", str(SP / "rstore"))
os.environ.setdefault("MCF_REPLAY_PACKS", "0")
sys.path.insert(0, str(WT))
# walkfwd: WT is a `git archive` snapshot of the code branch (no .git): read-only git via GIT_DIR, HEAD -> code branch
os.environ["GIT_DIR"] = "/home/user/MCF/.git"
import subprocess as _sp
_CODE_REF = "origin/claude/intraday-trading-system-witis4"
_orig_run = _sp.run
def _run(cmd, *a, **k):
    if isinstance(cmd, list) and cmd and cmd[0] == "git":
        bad = {"fetch", "pull", "push", "commit", "checkout", "reset", "worktree", "gc", "update-ref", "branch", "tag"}
        assert not (set(cmd) & bad), cmd
        cmd = [(_CODE_REF if x == "HEAD" else x) for x in cmd]
    return _orig_run(cmd, *a, **k)
_sp.run = _run
os.chdir(WT)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from mcf.replay import harness as H, livecal, store  # noqa: E402
from mcf.backtest.engine import pinned_symbols, universe_ok  # noqa: E402
from mcf.strategies.base import DayContext  # noqa: E402
from mcf.strategies import setups as SS  # noqa: E402

PARAMS = livecal.load_params(WT / "research/replay_cal/params_v2.json")
_PRI: dict = {}


def full_priors(day) -> dict:
    k = str(day)
    if k not in _PRI:
        p = store.STORE / "priors" / f"{k}.live.pkl.gz"
        with gzip.open(p, "rb") as f:
            _PRI.clear()
            _PRI[k] = pickle.load(f)
    return _PRI[k]


def universe(cfg, day, branch, pri) -> set[str]:
    """As harness.session_inputs(universe='live') with a full pack: live universe.csv (or pack universe) | pinned,
    minus PTP denylist and the recorded earnings blackout; then the account's top_n pool on the FULL priors."""
    from mcf.data.universe import top_n_symbols

    pack_u = set(store.pack_meta(store.pack_path(day)).get("universe") or [])
    live_u = store.live_universe(day, branch) or pack_u or None
    syms = (live_u | pinned_symbols(cfg)) if live_u else set(store.symbols())
    syms -= set(cfg.get("universe", {}).get("ptp_denylist") or [])
    eb = store.earnings_blackout(day, branch)
    if eb is not None:
        syms -= eb
    rows = ((s, p.adv, (p.atr / p.prev_close * 100) if p.prev_close else float("nan")) for s, p in pri.items())
    top = top_n_symbols(rows, cfg.get("universe", {}))
    if top is not None:
        syms &= (top | pinned_symbols(cfg))
    return {s for s in syms if s in pri}


def lone_cfg(account, day, setup):
    cfg = H.account_config(account, day, as_live=True)
    b = cfg["strategies"].get(setup)
    if not b or not b.get("enabled"):
        return None
    for k in list(cfg["strategies"]):
        if k != setup:
            cfg["strategies"][k] = {**(cfg["strategies"][k] or {}), "enabled": False}
    return cfg


def prefilter(st, cfg, day, syms, pri) -> tuple[list[str], dict, dict]:
    """Symbols on which this setup has >= 1 qualifying bar in its window over the whole session (causal features)."""
    gates = []
    for s in syms:
        p = pri[s]
        if p.adv < st.min_adv and s not in pinned_symbols(cfg):
            continue
        if st.symbols is not None and s not in st.symbols:
            continue
        gates.append(s)
    ctx_syms = set(getattr(st, "context_symbols", None) or ()) | {"SPY", "QQQ"}
    peers = store.load_day(day, sorted(ctx_syms))
    keep, n_gen = [], 0
    pf = getattr(st, "prefilter", None)
    bars = {}
    chunk = {}
    for i, s in enumerate(gates):
        if i % 300 == 0:                       # load bars in chunks of 300 symbols (memory)
            chunk = store.load_day(day, gates[i:i + 300])
        b = chunk.get(s)
        p = pri[s]
        if b is None or b.empty:
            continue
        if pf and pf.startswith(("gap_le:", "gap_ge:")) and p.prev_close:
            g = (float(b["open"].iloc[0]) / p.prev_close - 1) * 100
            x = float(pf.split(":", 1)[1])
            if not (g <= x if pf.startswith("gap_le:") else g >= x):
                continue
        ctx = DayContext(symbol=s, date=day, bars=b, prev_close=p.prev_close, prev_high=p.prev_high,
                         prev_low=p.prev_low, atr=p.atr, avg_dollar_volume=p.adv, avg_cum_volume=p.avg_cum,
                         avg_move=p.avg_move, prior5=getattr(p, "tail5", None), sma20=getattr(p, "sma20", float("nan")),
                         peers={**peers, s: b}, index_priors={k: pri[k] for k in ("SPY", "QQQ") if k in pri})
        if not universe_ok(ctx, cfg):
            continue
        n_gen += 1
        try:
            if st.generate(ctx):
                keep.append(s); bars[s] = b
        except Exception:
            keep.append(s); bars[s] = b          # unknown: keep (the runner decides)
    return keep, bars, {"gates": len(gates), "generated": n_gen, "kept": len(keep)}


_CACHE: dict = {}


def frame_cache(day):
    k = str(day)
    if k not in _CACHE:
        import pyarrow.parquet as pq
        p = HERE / "cache" / f"{k}.parquet"
        _CACHE.clear()
        if not p.exists():
            _CACHE[k] = None
        else:
            df = pq.read_table(p).to_pandas()
            df["symbol"] = df["symbol"].astype(str)
            idx = {}
            sy = df["symbol"].to_numpy()
            brk = np.flatnonzero(sy[1:] != sy[:-1]) + 1
            st = np.r_[0, brk]; en = np.r_[brk, len(sy)]
            for a, b in zip(st, en):
                idx[sy[a]] = (int(a), int(b))
            _CACHE[k] = (df, idx)
    return _CACHE[k]


ROWWISE: dict = {}


def _rowwise_test(st, f, symv, ctxs, peers, ip, k=150, lo=950, hi=1500):
    """True when the setup's mask over many symbols stacked equals the per-symbol masks (row-wise mask), on the first
    k symbols of the first session it meets (plus every symbol with a hit there)."""
    from mcf.strategies.lab_context import add_context

    brk = np.flatnonzero(symv[1:] != symv[:-1]) + 1
    st_, en_ = np.r_[0, brk], np.r_[brk, len(symv)]
    sel = list(range(min(k, len(st_))))
    rows = np.concatenate([np.arange(st_[i], en_[i]) for i in sel])
    g = f.iloc[rows]
    try:
        whole = np.asarray(st.mod.mask(add_context(g, peers, ctxs, ip) if ctxs else g), dtype=bool)
        parts = np.concatenate([np.asarray(st.mod.mask(add_context(f.iloc[st_[i]:en_[i]], peers, ctxs, ip) if ctxs
                                                       else f.iloc[st_[i]:en_[i]]), dtype=bool) for i in sel])
        tod = g["tod"].to_numpy()
        win = (tod >= lo) & (tod <= hi)
        if not (parts & win).any():
            return None                       # no hit to compare on: undecided (per-symbol this session)
        return bool((whole == parts).all())
    except Exception:
        return False


def prefilter_cached(st, cfg, day, syms, pri):
    """As prefilter(), but the setup's mask runs on the per-session frame store (build_cache.py); symbols not in the
    store (ADV < 20M) fall back to the live code's own frame build."""
    from mcf.strategies.lab_context import add_context

    c = frame_cache(day)
    if c is None:
        return prefilter(st, cfg, day, syms, pri)
    df, idx = c
    u, co = cfg["universe"], cfg["costs"]
    floor = min(u.get("extended_min_avg_dollar_volume", u["min_avg_dollar_volume"]), u["min_avg_dollar_volume"])
    pins = pinned_symbols(cfg)
    gates = []
    for s in syms:
        p = pri[s]
        if p.adv < st.min_adv and s not in pins:
            continue
        if st.symbols is not None and s not in st.symbols:
            continue
        if s not in pins and not (p.prev_close >= co["min_price"] and p.atr / p.prev_close * 100 >= u.get("min_atr_pct", 0.0)
                                  and (np.isnan(p.adv) or p.adv >= floor)):
            continue
        gates.append(s)
    pf = getattr(st, "prefilter", None)
    ctxs = st.context
    peers = None
    if ctxs:
        cs = set(getattr(st, "context_symbols", None) or ()) | {"SPY", "QQQ"}
        peers = store.load_day(day, sorted(cs))
    ip = {k: pri[k] for k in ("SPY", "QQQ") if k in pri}
    lo, hi = st.window or (950, 1500)
    lo, hi = max(950, lo), min(1500, hi)
    keep, miss, n = [], [], 0
    cols = [x for x in df.columns if x not in ("symbol", "ts")]
    have = [s for s in gates if s in idx]
    miss = [s for s in gates if s not in idx]
    if pf and pf.startswith(("gap_le:", "gap_ge:")):
        x = float(pf.split(":", 1)[1])
        g = df["gap"].to_numpy()
        have = [s for s in have if ((g[idx[s][0]] <= x) if pf.startswith("gap_le:") else (g[idx[s][0]] >= x))]
    n = len(have)
    if have:
        rows = np.concatenate([np.arange(*idx[s]) for s in have])
        sub = df.iloc[rows]
        f = sub[cols].astype({k: "float64" for k in cols if str(sub[k].dtype) == "float32"})
        f.index = pd.DatetimeIndex(sub["ts"])
        symv = sub["symbol"].to_numpy()
        mode = ROWWISE.get(st.name)
        if mode is None:
            mode = _rowwise_test(st, f, symv, ctxs, peers, ip, k=10**9, lo=lo, hi=hi)
            if mode is not None:
                ROWWISE[st.name] = mode
            mode = bool(mode)
        if mode:
            if ctxs:
                f = add_context(f, peers, ctxs, ip)
            tod = f["tod"].to_numpy()
            try:
                m = np.asarray(st.mod.mask(f), dtype=bool) & (tod >= lo) & (tod <= hi)
                keep = sorted(set(symv[m]))
            except Exception:
                mode = False
        if not mode:
            brk = np.flatnonzero(symv[1:] != symv[:-1]) + 1
            for a, b in zip(np.r_[0, brk], np.r_[brk, len(symv)]):
                g = f.iloc[a:b]
                if ctxs:
                    g = add_context(g, peers, ctxs, ip)
                try:
                    tod = g["tod"].to_numpy()
                    if (np.asarray(st.mod.mask(g), dtype=bool) & (tod >= lo) & (tod <= hi)).any():
                        keep.append(symv[a])
                except Exception:
                    keep.append(symv[a])
    k2, bars, pf2 = prefilter(st, cfg, day, miss, pri) if miss else ([], {}, {"generated": 0})
    bars_k = store.load_day(day, sorted(set(keep))) if keep else {}
    bars_k.update(bars)
    return keep + k2, bars_k, {"gates": len(gates), "cached_masks": n, "fallback_built": pf2.get("generated", 0),
                               "kept": len(keep) + len(k2)}


def breadth_table(day):
    """Per-session breadth / breadth_open per 5-minute bucket over the whole live watchlist (every symbol with priors),
    exactly lab_context._breadth over the full-day bars (setup-independent; cached in data/)."""
    from mcf.strategies import lab_context as LC
    p = HERE / "data" / f"breadth_{day}.parquet"
    if p.exists():
        return pd.read_parquet(p)
    pri = full_priors(day)
    bars = store.load_day(day, sorted(pri))
    t = getattr(LC, "_breadth_orig", LC._breadth)(bars)
    t.to_parquet(p)
    return t


def _inject_breadth(day):
    from mcf.strategies import lab_context as LC
    tab = breadth_table(day)
    if not hasattr(LC, "_breadth_orig"):
        LC._breadth_orig = LC._breadth
    LC._breadth = lambda peers: tab
    LC._CACHE.clear()


_BOOK: dict = {}


def live_book(account, day, setup):
    """The FROZEN live book of the account that session: every other setup's live lot (symbol, side, entry, exit, UTC)
    and the first live halt time (any setup's 'halted' / account loss-limit / shock-v skip)."""
    if "pool" not in _BOOK:
        p = pd.read_parquet(SP / "fastval/baseline/_all_live.parquet",
                            columns=["setup", "symbol", "side", "date", "entry_time", "exit_time", "account"])
        p["eu"] = pd.to_datetime(p.entry_time, utc=True, format="ISO8601").astype("int64")
        p["xu"] = pd.to_datetime(p.exit_time, utc=True, format="ISO8601").astype("int64")
        _BOOK["pool"] = p
        a = pd.read_parquet(HERE / "data/live_signals_allsetups.parquet")
        a = a[a.reason.fillna("").str.contains("halted|scaled loss limit|shock-v|^daily loss limit", regex=True)].copy()
        a["t"] = pd.to_datetime(a.ts, utc=True, format="ISO8601").astype("int64")
        _BOOK["halt"] = a.groupby(["account", "day"]).t.min().to_dict()
    p = _BOOK["pool"]
    x = p[(p.account == account) & (p.date == str(day)) & (p.setup != setup)]
    book = {s: (g.side.to_numpy(), g.eu.to_numpy(), g.xu.to_numpy()) for s, g in x.groupby("symbol")}
    return book, _BOOK["halt"].get((account, str(day)))


def book_hook(account, day, setup, inner):
    """harness hook: the calibrated hook, then the runner's risk.check sees the frozen live book of the other setups
    (opposite side held, lot cap, account halt) so its own consequences (retries, refires) follow as live."""
    book, halt = live_book(account, day, setup)
    stats = {"halted": 0, "opposite side held": 0, "lot cap": 0}

    def hook(r, client, quotes, feed, clock, **kw):
        inner(r=r, client=client, quotes=quotes, feed=feed, clock=clock, **kw)
        orig = r.risk.check

        def check(sig, px):
            t = clock.now.tz_convert("UTC").value
            if halt is not None and t >= halt:
                stats["halted"] += 1
                return False, "halted"
            b = book.get(sig.symbol)
            if b is not None:
                op = (b[1] <= t) & (b[2] > t)
                if (op & (b[0] != sig.side)).any():
                    stats["opposite side held"] += 1
                    return False, "opposite side held"
                if op.sum() + len(r.lots.get(sig.symbol) or {}) >= max(1, int(getattr(r, "max_lots", 3) or 3)):
                    stats["lot cap"] += 1
                    return False, "lot cap"
            return orig(sig, px)
        r.risk.check = check
    hook.stats = stats
    return hook


def run_one(setup, account, day, out_dir: Path | None = None, prune: bool = True, cached: bool = True,
            book: bool = False, keep_from: Path | None = None, cfg_day=None) -> dict:
    t0, c0 = time.time(), resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    day = pd.Timestamp(str(day)).date()
    branch = H.data_branch(account)
    cfg = lone_cfg(account, pd.Timestamp(str(cfg_day)).date() if cfg_day else day, setup)
    if cfg is None:
        return {"setup": setup, "account": account, "day": str(day), "enabled": False}
    pri = full_priors(day)
    syms = universe(cfg, day, branch, pri)
    strategies = SS.build_strategies(cfg)
    st = [s for s in strategies if s.name == setup][0]
    from mcf.strategies.lab_context import BREADTH_COLS
    if set(st.context or ()) & set(BREADTH_COLS):
        _inject_breadth(day)
    t1 = time.time()
    if keep_from is not None:      # re-run of a finished lone run: its signal symbols are the only ones that can act
        try:
            ks = sorted(set(pd.read_csv(keep_from).symbol.astype(str)) & syms)
        except (pd.errors.EmptyDataError, FileNotFoundError, AttributeError):
            ks = []
        keep, bars_all, pf = ks, (store.load_day(day, ks) if ks else {}), {"kept": len(ks), "from": "lone run signals"}
    elif prune and isinstance(st, SS.LabStrategy):
        keep, bars_all, pf = (prefilter_cached if cached else prefilter)(st, cfg, day, syms, pri)
    else:
        keep, bars_all, pf = sorted(syms), store.load_day(day, sorted(syms)), {"kept": len(syms)}
    t2 = time.time()
    extra = (set(getattr(st, "context_symbols", None) or ()) | set(getattr(st, "daily_context_symbols", None) or ())
             | pinned_symbols(cfg)) & set(pri)
    use = set(keep) | extra
    bars = {s: bars_all[s] for s in sorted(use) if s in bars_all}   # v1.1: symbol order as the replay (sorted)
    for s in sorted(use - set(bars)):
        b = store.load_day(day, [s]).get(s) if s else None
        if b is not None:
            bars[s] = b
    bars = dict(sorted(bars.items()))
    priors = {s: pri[s] for s in use if s in pri}
    cal = livecal.Calibrator(PARAMS, branch, day)
    hook = book_hook(account, day, setup, cal) if book else cal
    short = livecal.shortable_for(PARAMS, branch, day)
    t3 = time.time()
    res = H.run_session(cfg, day, bars, priors, fills="costs", limit_fill="through", exact=False, check=0,
                        log=lambda m: None, hook=hook, shortable=short)
    t4 = time.time()
    c1 = resource.getrusage(resource.RUSAGE_SELF).ru_utime + resource.getrusage(resource.RUSAGE_SELF).ru_stime
    stats = {"setup": setup, "account": account, "day": str(day), "enabled": True, "universe": len(syms),
             "prefilter": pf, "symbols_run": len(bars), "polls": res["stats"]["polls"],
             "t_cfg": round(t1 - t0, 2), "t_prefilter": round(t2 - t1, 2), "t_inputs": round(t3 - t2, 2),
             "t_run": round(t4 - t3, 2), "wall": round(t4 - t0, 2), "cpu": round(c1 - c0, 2),
             "live_cal": cal.notes, "book": getattr(hook, "stats", None)}
    if out_dir is not None:
        o = Path(out_dir) / account / str(day)
        o.mkdir(parents=True, exist_ok=True)
        for k in ("signals", "trades", "whatif"):
            x = res[k]
            if len(x) and "strategy" in x:
                x = x[x.strategy == setup]
            x.to_csv(o / f"{setup}.{k}.csv.gz", index=False)
        (o / f"{setup}.stats.json").write_text(json.dumps(stats, default=str))
    stats["res"] = res
    return stats


if __name__ == "__main__":
    st = run_one(sys.argv[1], sys.argv[2], sys.argv[3], HERE / "runs")
    st.pop("res", None)
    print(json.dumps(st, default=str, indent=1))
