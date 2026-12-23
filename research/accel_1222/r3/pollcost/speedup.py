"""POLLCOST step-2 prototype: exact-identity speedups of the live poll, installed as patches (scratch only, never on a
runner). Each one either runs the very same code elsewhere (P1) or skips work whose result is provably unchanged (P2, P3).

P1  parallel lab frames: at a poll, before the setup loop, build the shared lab feature frame (the exact block of
    LabStrategy.generate) for every symbol a lab setup could evaluate this poll, in W forked worker processes, and put
    them in setups._LAB_FRAMES under generate()'s own key. generate() then finds them (cache hit) instead of building
    them one by one. Superset of symbols is harmless (cache only).
P2  add_context memo: setups with the same context columns on the same symbol-poll frame get a fresh .copy() of one
    add_context() result instead of rebuilding it (a fresh object each time, as before).
P3  SR- top-gap clock: steady_research._mos over the whole minute index was evaluated on every context each poll to read
    its first / last element and a count below 15; the same numbers from the first 16 / last element only.
Educational only - not financial advice."""
from __future__ import annotations

import os
import time

import numpy as np
import pandas as pd

W = int(os.environ.get("POLLCOST_W", "1"))
MIN_TODO = int(os.environ.get("POLLCOST_MIN_TODO", "40"))
ON = set((os.environ.get("POLLCOST_ON") or "P1,P2,P3").split(","))
STATS = {"pre_cpu": 0.0, "pre_wall": 0.0, "pre_n": 0}
_G: dict = {}


def _frame(ctx):
    """generate()'s frame block, verbatim (mcf/strategies/setups.py LabStrategy.generate, code a30fd34432)."""
    from mcf.data.bars import resample
    from mcf.research.heat import heat_frame
    from mcf.research.setup_lab import extra_features

    bars = ctx.bars
    d5 = resample(bars, "5min")
    last_end = bars.index[-1] + pd.Timedelta(minutes=1)
    d5 = d5[d5.index + pd.Timedelta(minutes=5) <= last_end]
    if d5.empty:
        return None
    key = (ctx.symbol, str(ctx.date) if hasattr(ctx, "date") else "", len(bars), bars.index[-1])
    hist = d5 if ctx.prior5 is None or ctx.prior5.empty else pd.concat([ctx.prior5, d5])
    f = heat_frame(hist)
    f["atr_d"] = ctx.atr
    f = f.join(extra_features(hist, f)).iloc[-len(d5):].copy()
    f["volume"] = d5["volume"].to_numpy(dtype=float)
    f["gap"] = (float(d5["open"].iloc[0]) / ctx.prev_close - 1) * 100
    f["dist_pdh_atr"] = (ctx.prev_high - f["close"]) / ctx.atr
    f["dist_pdl_atr"] = (f["close"] - ctx.prev_low) / ctx.atr
    return key, f


def _work(i):
    out = []
    for j in i:
        r = _frame(_G["todo"][j])
        if r is not None:
            out.append(r)
    return out


def _precompute(runner):
    from mcf.strategies import setups as S

    labs = [s for s in runner.strategies if isinstance(s, S.LabStrategy)]
    if not labs:
        return
    lo = min((s.window or (950, 1500))[0] for s in labs)
    hi = max((s.window or (950, 1500))[1] for s in labs)
    min_adv = min(s.min_adv for s in labs)
    allow = None if any(s.symbols is None for s in labs) else frozenset().union(*(s.symbols for s in labs))
    todo = []
    for ctx in runner.ctxs.values():
        if ctx.avg_dollar_volume < min_adv or (allow is not None and ctx.symbol not in allow):
            continue
        bk = S.lab_decision_buckets(ctx.bars.index)
        if not bk or not any(lo <= S._hhmm(b + S._FIVE) <= hi for b in bk):
            continue
        b = ctx.bars
        key = (ctx.symbol, str(ctx.date) if hasattr(ctx, "date") else "", len(b), b.index[-1])
        if key in S._LAB_FRAMES:
            continue
        todo.append(ctx)
    if len(todo) < MIN_TODO:
        return
    if len(S._LAB_FRAMES) + len(todo) > 4000:
        S._LAB_FRAMES.clear()                    # generate() would clear it at 4,000 anyway (cache only)
    import multiprocessing as mp

    _G["todo"] = todo
    n = len(todo)
    share = n // (W + 1)                         # the parent builds its own share instead of waiting idle
    mine = list(range(0, share))
    rest = list(range(share, n))
    chunks = [rest[k::W * 4] for k in range(W * 4)]
    pool = mp.get_context("fork").Pool(W)
    try:
        res = pool.map_async(_work, chunks)
        for key, f in _work(mine):
            S._LAB_FRAMES[key] = f
        for part in res.get():
            for key, f in part:
                S._LAB_FRAMES[key] = f
        pool.close()
    finally:
        pool.terminate()
        pool.join()
    _G.clear()


_MEMO: dict = {}


def install():
    from mcf.execution import runner as R
    from mcf.strategies import lab_context as LC
    from mcf.strategies import steady_research as SR

    if "P1" in ON:
        pc0 = R.PaperRunner._bt_precount

        def _bt_precount(self, now):
            t0, c0 = time.perf_counter(), time.process_time()
            try:
                _precompute(self)
            finally:
                STATS["pre_wall"] += time.perf_counter() - t0
                STATS["pre_cpu"] += time.process_time() - c0
                STATS["pre_n"] += 1
            return pc0(self, now)
        R.PaperRunner._bt_precount = _bt_precount

    if "P2" in ON:
        ac0 = LC.add_context
        st0 = R.PaperRunner.step

        def add_context(f, peers, cols, index_priors=None):
            k = (id(f), tuple(cols) if cols else (), id(peers), id(index_priors))
            hit = _MEMO.get(k)
            if hit is not None and hit[0] is f and hit[1] is peers and hit[2] is index_priors:
                return hit[3].copy()
            g = ac0(f, peers, cols, index_priors)
            _MEMO[k] = (f, peers, index_priors, g.copy())
            return g
        LC.add_context = add_context

        def step(self, now):
            _MEMO.clear()
            return st0(self, now)
        R.PaperRunner.step = step

    if "P3" in ON:
        mos = SR._mos

        def _eligible_gap(c):
            b = c.bars
            if b is None or len(b) < 10 or not (c.prev_close and c.prev_close >= 5.0):
                return np.nan
            if not (np.isfinite(c.avg_dollar_volume) and c.avg_dollar_volume >= 10e6):
                return np.nan
            m = mos(b.index[:16])        # strictly increasing minute index from >= 09:30: entries 16+ are >= 15
            if m[0] != 0:
                return np.nan
            n15 = int((m < 15).sum())
            if n15 < 10 or float(b["close"].iloc[n15 - 1]) < 5.0:
                return np.nan
            return abs(float(b["open"].iloc[0]) / c.prev_close - 1)

        def top_gap(day, k):
            key = ("top_gap", k)
            if key not in day.cache:
                rows = []
                for c in day.ctxs:
                    if c.symbol == SR.SPY or c.bars is None or not len(c.bars) or mos(c.bars.index[-1:])[-1] < 14:
                        continue
                    a = _eligible_gap(c)
                    if np.isfinite(a):
                        rows.append((a, c.symbol))
                rows.sort(key=lambda x: (-x[0], x[1]))
                day.cache[key] = [s for _, s in rows[:k]]
            return day.cache[key]
        SR._eligible_gap, SR.top_gap = _eligible_gap, top_gap
