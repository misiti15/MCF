"""A12 rig: replay ONE recorded account-day through the real live runner, in exact or cached mode (AMENDMENTS 24-27).

Session replay. Research tool only: no orders, nothing written into a checkout (except missing priors in its data/replay).
CLI:   python -W ignore rig.py --run CHECKOUT --account explore1 --day 2026-12-07 --mode cached --out DIR
API:   import rig; rig.use(CHECKOUT); res = rig.run_day("explore1", "2026-12-07", mode="cached", names=None, until="10:06", hook=fn, out=DIR)

Cached mode: the runner's own _step, _contexts, eligible, generate, _enter run unchanged and see every name. Only maths is
served from memory, each piece only when it is known to be the same as what the live code would compute:
  5-minute bars   mcf.data.bars.resample(bars, "5min") of a bar prefix handed out by the replay feed -> prefix of the day's bars
  lab frame       setups._LAB_FRAMES -> prefix of the whole-day frame, only if the bars are an unaltered prefix of the pack
  masks           st.mod.mask(frame prefix) -> prefix of the whole-day mask, only if every context column (breadth, SPY / QQQ)
                  of this poll equals the whole-day one on those bars; otherwise the real mask is computed
  breadth         per poll from the bars that poll had (late names counted as they stood), not from the whole day
  opening volume  DayContext.rvol prefix;  minute numbers of a bar index (_mos, _hm);  pinned_symbols(cfg) per config object
Anything not recognised (cut, holed or edited bars) falls through to the real code.
Assumption left: features and masks are causal row by row. `selfcheck` tests it on random samples.
Educational only - not financial advice."""
from __future__ import annotations

import argparse, gc, gzip, hashlib, importlib, json, os, pickle, sqlite3, sys, time
from pathlib import Path

CACHE = Path("/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/rig/cache")
NY = "America/New_York"
BREADTH = ("breadth", "breadth_open")
np = pd = None
ROOT = None


def use(checkout: str):
    """Select the checkout whose mcf package is run. Once per process, before anything imports mcf."""
    global np, pd, ROOT
    p = Path(checkout).resolve()
    if ROOT is not None and ROOT != p:
        raise RuntimeError("one checkout per process")
    if ROOT is None:
        assert "mcf" not in sys.modules, "mcf already imported"
        sys.path.insert(0, str(p)); os.chdir(p); ROOT = p
        import numpy, pandas
        np, pd = numpy, pandas
        import mcf
        assert Path(mcf.__file__).resolve().parents[1] == p, mcf.__file__
    return p


def _sha(*paths) -> str:
    h = hashlib.sha256()
    for q in paths:
        h.update(Path(q).read_bytes())
    return h.hexdigest()[:12]


def _dump(obj, p: Path):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f".{os.getpid()}.tmp")
    with open(tmp, "wb") as f:
        pickle.dump(obj, f, protocol=5)
    tmp.replace(p)


OPS = {"<": lambda a, v: a < v, "<=": lambda a, v: a <= v, ">": lambda a, v: a > v, ">=": lambda a, v: a >= v,
       "==": lambda a, v: a == v}


def _gates(mod, path) -> dict | None:
    """{context column: [(op, number)]} when the module's source uses its context columns ONLY through the generator's
    CONDS loop (column op number, bar by bar); None for every other module."""
    mod = getattr(mod, "_mod", mod)
    conds, cols = getattr(mod, "CONDS", None), getattr(mod, "CONTEXT", None)
    src = Path(path).read_text()
    if not conds or not isinstance(cols, (list, tuple)) or "for nm, op, v in CONDS:" not in src:
        return None
    body = src.split('"""', 2)[2]
    for c in cols:
        for l in body.splitlines():
            t = l.strip()
            if f"'{c}'" in t.replace('"', "'") and not t.startswith(("CONTEXT", "LAYERS", "#", f"('{c}',", f'("{c}",')):
                return None
    if any(o not in OPS for n, o, v in conds if n in cols):
        return None
    return {c: [(o, float(v)) for n, o, v in conds if n == c] for c in cols}


# ------------------------------------------------------------------------------------------------ cached maths
class _Light:
    """rvol() of a bar prefix inside _contexts: length and single values without building a Series."""
    __slots__ = ("s", "n")

    def __init__(self, s, n):
        self.s, self.n = s, n

    def __len__(self):
        return self.n

    @property
    def iloc(self):
        return self

    def __getitem__(self, i):
        if not isinstance(i, (int, np.integer)):
            return self.s.iloc[: self.n].iloc[i]
        if not -self.n <= i < self.n:
            raise IndexError("single positional indexer is out-of-bounds")
        return self.s.array[i if i >= 0 else self.n + i]

    def __getattr__(self, k):
        return getattr(self.s.iloc[: self.n], k)


class Cached:
    """Installed on a runner before the session; see the module docstring."""

    def __init__(self, r, feed, day, account, log=print, disk=True):
        from mcf.replay import fast
        from mcf.strategies import setups as S
        self.r, self.feed, self.S, self.fast, self.log = r, feed, S, fast, log
        self.fs = fast.FastSession(r, feed.bars, pd.Timestamp(day).date())
        self.day, self.account, self.disk = str(day), account, disk
        self.reg_ix = {}       # id(index of that prefix) -> (index, symbol, k)
        self.reg = {}          # id(bars prefix) -> (prefix, symbol, k)
        self.d5 = {}           # symbol -> (whole-day 5-minute bars, index of the first 1-minute bar after each bucket)
        self.n = dict(mask_cached=0, mask_real_context=0, mask_real_other=0, resample_cached=0, resample_real=0,
                      breadth_polls=0, breadth_real=0)
        self.tab = (None, None, {})
        self.memo, self.ctxm = {}, (None, {})
        self.t = {}

    # warm-up: frames, whole-day masks and the breadth pieces, before any patch is in place
    def warm(self):
        from mcf.data.bars import resample
        from mcf.strategies import lab_context as LC
        fs, t0 = self.fs, time.time()
        code = _sha(ROOT / "mcf/research/heat.py", ROOT / "mcf/research/setup_lab.py", ROOT / "mcf/data/bars.py", ROOT / "mcf/data/priors.py")
        fp = CACHE / "frames" / f"{self.day}.{code}.pkl"
        have = {}
        if self.disk and fp.exists():
            with open(fp, "rb") as f:
                have = pickle.load(f)
        from mcf.backtest import engine
        orig_pinned = engine.pinned_symbols
        self.pinned = orig_pinned(self.r.cfg)
        engine.pinned_symbols = lambda cfg: self.pinned
        syms, self.pairs = [], []              # setup + name pairs that can ever pass the static part of eligible()
        for s, b in fs.bars.items():
            p = self.r.priors.get(s)
            if p is None:
                continue
            g = (float(b["open"].iloc[0]) / p.prev_close - 1) * 100 if p.prev_close else float("nan")
            q = [(st.name, s) for st in fs.lab if self._may(st, s, p, g)] if self._reachable(s, b, p) else []
            self.pairs += q
            if q:
                syms.append(s)
        engine.pinned_symbols = orig_pinned
        new = 0
        for s in syms:
            b, p, h = fs.bars[s], self.r.priors[s], have.get(s)
            tag = (len(b), float(b["close"].to_numpy().sum()), float(p.prev_close), float(p.atr))
            if h is not None and h[0] == tag or (h is not None and repr(h[0]) == repr(tag)):
                f, d5 = h[1], h[2]
                fs.frames[s] = f
                if f is not None:
                    fs.ends[s] = (d5.index + pd.Timedelta(minutes=5)).as_unit("ns").asi8
                    fs.tod[s] = f["tod"].to_numpy()
            else:
                d5 = resample(b, "5min")
                fs.frame(s); new += 1
                have[s] = (tag, fs.frames.get(s), d5)
            self.d5[s] = (d5, self.feed.ns[s].searchsorted((d5.index + pd.Timedelta(minutes=5)).as_unit("ns").asi8))
        self.t["frames_s"], self.t["frames_new"] = round(time.time() - t0, 1), new
        if self.disk and new > 50:
            _dump(have, fp)
        del have
        # the names' share of breadth per 5-minute bar, from the live code's own formula on the whole day
        t0 = time.time()
        self.sy = list(fs.bars)
        self.si = {s: i for i, s in enumerate(self.sy)}
        self.ctx_cols = {st.name: tuple(st.context) for st in fs.lab if st.context}
        self.use_breadth = any(set(BREADTH) & set(c) for c in self.ctx_cols.values())
        mk = CACHE / "masks" / f"{self.account}_{self.day}.pkl"
        disk = {}
        full = len(self.r.priors) > 1000
        if self.disk and full and mk.exists():
            with open(mk, "rb") as f:
                disk = pickle.load(f)
        univ = hashlib.sha256(("|".join(sorted(fs.bars)) + code + _sha(ROOT / "mcf/strategies/lab_context.py")).encode()).hexdigest()[:12]
        if self.use_breadth:
            bkey = ("breadth", univ, tuple(self.sy[:3]))
            if bkey not in disk:
                rows = breadth_rows(fs.bars)
                bk = pd.DatetimeIndex(sorted(rows["bucket"].unique()))
                bi = {v: j for j, v in enumerate(bk.as_unit("ns").asi8)}
                A, O = np.full((len(self.sy), len(bk)), np.nan), np.full((len(self.sy), len(bk)), np.nan)
                i = rows["sym"].map(self.si).to_numpy()
                j = np.array([bi[v] for v in pd.DatetimeIndex(rows["bucket"]).as_unit("ns").asi8])
                A[i, j], O[i, j] = rows["breadth"].to_numpy(), rows["breadth_open"].to_numpy()
                disk[bkey] = (bk, A.astype("float32"), O.astype("float32"))      # 0, 1 or NaN: exact in float32
            self.bk, A, O = disk[bkey]
            self.A, self.O = A.astype(float), O.astype(float)
            n, m = len(self.sy), len(self.bk)
            self.E = np.full((n, m), 10 ** 6)
            x = [s for s in self.sy[:: max(1, n // 300)]]                        # the rig's formula = this checkout's formula
            sub, ref = [self.si[s] for s in x], LC._breadth({s: fs.bars[s] for s in x})
            with np.errstate(all="ignore"):
                for c, X in zip(BREADTH, (self.A, self.O)):
                    y = pd.Series(np.nansum(X[sub], 0) / np.isfinite(X[sub]).sum(0), index=self.bk).dropna()
                    assert np.array_equal(y.to_numpy(), ref[c].dropna().to_numpy()), "breadth formula differs from the rig's"
            ends = (self.bk + pd.Timedelta(minutes=5)).as_unit("ns").asi8
            self.bend = ends
            for x, s in enumerate(self.sy):
                self.E[x] = self.feed.ns[s].searchsorted(ends)
        # whole-day masks
        self._table = LC.context_table
        self.wtab = {}
        for c in set(self.ctx_cols.values()):
            self.wtab[c] = self._make(fs.bars, c, self._mean(self.A, self.O, len(self.bk)) if set(BREADTH) & set(c) else None)
        self.wctx = {n: self.wtab[c] for n, c in self.ctx_cols.items()}
        self.gates = {st.name: g for st in fs.lab if st.context and (g := _gates(st.mod, ROOT / st.params["module"]))}
        LC.context_table = lambda peers, cols: self.wtab[c] if peers is fs.bars and (c := tuple(cols)) in self.wtab else self._table(peers, cols)
        by = {}
        for n, x in self.pairs:
            by.setdefault(n, []).append(x)
        fresh = 0
        for st in fs.lab:
            key = (st.name, _sha(ROOT / st.params["module"]), tuple(st.context), univ)
            d = disk.get(key)
            if d is None:
                disk[key] = {x: None if (m := fs.full_mask(st.name, x)) is None else np.packbits(m).tobytes()
                             for x in by.get(st.name, ())}
                fresh += 1
            else:
                for x, v in d.items():
                    f = fs.frames.get(x)
                    fs.masks[(st.name, x)] = None if v is None or f is None else np.unpackbits(
                        np.frombuffer(v, np.uint8))[: len(f)].astype(bool)
        LC.context_table = self._table
        if self.disk and full and fresh:
            _dump(disk, mk)
        LC._CACHE.clear()
        self.t["masks_s"], self.t["masks_new"] = round(time.time() - t0, 1), fresh
        return self

    def _reachable(self, s, b, p):
        """A guess at the runner's universe and in-play filters, only to choose what to warm up: a name it gets wrong
        is computed on demand during the run, never dropped."""
        from mcf.backtest.engine import is_extended, universe_ok
        from mcf.strategies.base import DayContext
        c = DayContext(symbol=s, date=self.fs.today, bars=b, prev_close=p.prev_close, prev_high=p.prev_high, prev_low=p.prev_low,
                       atr=p.atr, avg_dollar_volume=p.adv, avg_cum_volume=p.avg_cum)
        if not universe_ok(c, self.r.cfg):
            return False
        if s in self.pinned or not is_extended(c, self.r.cfg):
            return True
        v = c.rvol().iloc[min(4, len(b) - 1)]
        return bool(v >= self.r.cfg["universe"].get("extended_min_rvol", 0.0))

    @staticmethod
    def _may(st, s, p, gap):
        if p.adv < st.min_adv or (st.symbols is not None and s not in st.symbols):
            return False
        if getattr(st, "ticker_split", None) and not st.trades_symbol(s):
            return False
        if st.prefilter and st.prefilter.startswith(("gap_le:", "gap_ge:")):
            x = float(st.prefilter.split(":", 1)[1])
            return gap <= x if st.prefilter.startswith("gap_le:") else gap >= x
        return True

    # ---- serving
    def on_slice(self, sym, k, df, old=None):
        if old is not None:
            self.reg.pop(id(old), None)
            self.reg_ix.pop(id(old.index), None)
        self.reg[id(df)] = (df, sym, k)
        ix = df.index
        self.reg_ix[id(ix)] = (ix, sym, k)
        self.fs.on_slice(sym, k, df, old)

    def known(self, df):
        e = self.reg.get(id(df))
        return e if e is not None and e[0] is df else None

    def resample(self, df, rule):
        e = self.known(df) if rule == "5min" else None
        if e is None:
            self.n["resample_real"] += 1
            return self._resample(df, rule)
        _, s, k = e
        if s not in self.d5:
            x = self._resample(self.fs.bars[s], "5min")
            self.d5[s] = (x, self.feed.ns[s].searchsorted((x.index + pd.Timedelta(minutes=5)).as_unit("ns").asi8))
        d5, end = self.d5[s]
        j = int(np.searchsorted(end, k, side="right"))      # buckets whose bars are all in this prefix
        if j < len(d5) and (int(end[j - 1]) if j else 0) < k:
            self.n["resample_real"] += 1                    # the last bucket is only partly here: real code
            return self._resample(df, rule)
        self.n["resample_cached"] += 1
        return d5.iloc[:j].copy()

    def context_table(self, peers, cols):
        """Context table of this poll: breadth from the bars each name had at this poll, index columns by the live code."""
        cols = tuple(cols)
        if peers is self.fs.bars and cols in self.wtab:
            return self.wtab[cols]
        if not peers:
            return self._table(peers, cols)
        if self.tab[0] is not peers or self.tab[1] != len(peers):       # one dict per poll
            self.tab = (peers, len(peers), {})
        memo = self.tab[2]
        if cols in memo:
            return memo[cols]
        wants = any(c in BREADTH for c in cols)
        if wants and "b" not in memo:
            memo["b"] = self._breadth_now(peers)
        b = memo["b"] if wants else None
        if wants and b is None:
            self.n["breadth_real"] += 1
            t = self._table(peers, cols)
        else:
            t = self._make(peers, cols, b)
        memo[cols] = t
        return t

    def _make(self, peers, cols, b):
        from mcf.strategies import lab_context as LC
        out = {}
        for c in cols:
            if c in LC.DAILY_COLS or c in LC.MARKET_DAILY_COLS:
                continue
            if c in BREADTH:
                out[c] = b[c]
            elif c in LC.INDEX_VWAP_COLS:
                out[c] = LC._index_vwap(peers.get(LC.INDEX_VWAP_COLS[c]))
            else:
                out[c] = LC._index_fo(peers.get(LC.INDEX_COLS[c]))
        return pd.DataFrame(out)

    def _breadth_now(self, peers):
        K = np.zeros(len(self.sy), dtype=np.int64)
        last = 0
        for s, b in peers.items():
            e = self.known(b)
            if e is None or e[1] != s:
                return None
            K[self.si[s]] = e[2]
            last = max(last, int(self.feed.ns[s][e[2] - 1]))
        self.n["breadth_polls"] += 1
        m = int(np.searchsorted(self.bend, last + 60_000_000_000, side="right"))   # buckets that can be complete
        A, O, E = self.A[:, :m], self.O[:, :m], self.E[:, :m]
        full = E <= K[:, None]
        S0 = np.concatenate([np.zeros((len(K), 1), np.int64), E[:, :-1]], axis=1) if m else E
        part = np.argwhere(~full & (S0 < K[:, None]))
        A, O = np.where(full, A, np.nan), np.where(full, O, np.nan)
        if len(part):                                  # a late name whose last 5-minute bar is only partly here
            sub = {self.sy[i]: peers[self.sy[i]] for i in dict.fromkeys(part[:, 0])}
            rows = breadth_rows(sub).set_index(["sym", "bucket"])
            for i, j in part:
                x = rows.loc[(self.sy[i], self.bk[j])]
                A[i, j], O[i, j] = float(x["breadth"]), float(x["breadth_open"])
        return self._mean(A, O, m)

    def _mean(self, A, O, m):
        out = {}
        for c, X in (("breadth", A), ("breadth_open", O)):
            n = np.isfinite(X).sum(axis=0)
            with np.errstate(invalid="ignore", divide="ignore"):
                out[c] = np.where(n > 0, np.nansum(X, axis=0) / n, np.nan)
        return pd.DataFrame(out, index=self.bk[:m])

    def add_context(self, f, peers, cols, index_priors=None):
        """The live add_context, done once per poll, name and column set (several setups ask for the same columns)."""
        cols = tuple(cols or ())
        if not cols or f.attrs.get("replay_prefix") is None or self.known(peers.get(f.attrs["replay_prefix"][0])) is None:
            return self._add(f, peers, cols, index_priors)
        if self.ctxm[0] is not peers:
            self.ctxm = (peers, {})
        k = (id(f), cols)
        e = self.ctxm[1].get(k)
        if e is None or e[0] is not f or e[1] is not index_priors:
            e = self.ctxm[1][k] = (f, index_priors, self._add(f, peers, cols, index_priors))
        return e[2]

    def mask(self, name, mod, f):
        key = f.attrs.get("replay_prefix") if hasattr(f, "attrs") else None
        if key is not None:
            m = self.fs.full_mask(name, key[0])
            if m is not None and len(m) >= key[1] == len(f):
                cols = self.ctx_cols.get(name)
                if not cols or self._same_context(name, cols, f):
                    self.n["mask_cached"] += 1
                    return m[: key[1]]
                self.n["mask_real_context"] += 1
                return mod.mask(f.copy())
        self.n["mask_real_other"] += 1
        return mod.mask(f.copy())

    def _same_context(self, name, cols, f):
        tab, F = self.wctx[name], self.fs.frames[f.attrs["replay_prefix"][0]]
        for c in cols:
            if c not in tab:
                continue                               # daily columns: one constant value all session
            k = (name, c, f.attrs["replay_prefix"][0])
            w = self.memo.get(k)
            if w is None:
                w = self.memo[k] = tab[c].reindex(F.index).to_numpy(dtype=float)
            a, w = f[c].to_numpy(dtype=float), w[: len(f)]
            if np.array_equal(a, w, equal_nan=True):
                continue
            g = self.gates.get(name, {}).get(c)        # generator module: the column is only compared with fixed numbers
            if g is None or not all(np.array_equal(OPS[op](a, v), OPS[op](w, v)) for op, v in g):
                return False
        return True

    def install(self):
        from mcf.backtest import engine
        from mcf.data import bars as B
        from mcf.strategies import lab_context as LC
        from mcf.strategies.base import DayContext
        S, me = self.S, self
        self._resample = B.resample
        self._undo = [(S, "_LAB_FRAMES", S._LAB_FRAMES), (B, "resample", B.resample),
                      (LC, "context_table", LC.context_table), (LC, "add_context", LC.add_context), (engine, "pinned_symbols", engine.pinned_symbols),
                      (DayContext, "rvol", DayContext.rvol)]
        fs = self.fs

        class Frames(dict):
            def get(self, key, default=None):
                sym, day, n, last = key
                b = getattr(S, "_LAB_D5", [None])[0]        # the bars generate() is working on
                e = me.known(b) if b is not None else None
                if e is not None and e[1] == sym and e[2] == n and b.index[-1] == last:
                    f = fs.prefix_frame(sym, last)
                    if f is not None:
                        return f
                return dict.get(self, key, default)

        class Mod:
            def __init__(self, mod, name):
                self.__dict__["_mod"], self.__dict__["_name"] = mod, name

            def __getattr__(self, k):
                return getattr(self._mod, k)

            def mask(self, f):
                return me.mask(self._name, self._mod, f)

        S._LAB_FRAMES = Frames()
        self._add = LC.add_context
        B.resample, LC.context_table, LC.add_context = self.resample, self.context_table, self.add_context
        memo, orig = {}, engine.pinned_symbols

        def pinned(cfg):
            if id(cfg) not in memo:
                memo[id(cfg)] = (cfg, orig(cfg))
            return memo[id(cfg)][1]

        engine.pinned_symbols = pinned
        self.fast._RVOL.clear()
        self.fast._RVOL_FULL_OK[0] = False             # always the exact prefix, also in length
        frvol, RV = self.fast._fast_rvol, self.fast._RVOL
        flag = self.flag = [False]

        def rvol(ctx):                                 # inside _contexts only single values are read: no Series needed
            if flag[0]:
                e = RV.get(id(ctx.bars))
                if e is not None and e[0] is ctx.bars:
                    return _Light(e[1], e[2])
            return frvol(ctx)

        DayContext.rvol = rvol
        ctxs = self.r._contexts                        # the runner's own method, only told apart by the flag

        def contexts(*a, **k):
            flag[0] = True
            try:
                return ctxs(*a, **k)
            finally:
                flag[0] = False

        self.r._contexts = contexts
        for name, fn in (("steady_research", "_mos"), ("beginner_setups", "_hm")):
            try:
                m = importlib.import_module(f"mcf.strategies.{name}")
                real = getattr(m, fn)
            except (ImportError, AttributeError):
                continue
            self._undo.append((m, fn, real))
            setattr(m, fn, self._clock(real))
        for st in fs.lab:
            st.mod = Mod(st.mod, st.name)
        self.feed.on_slice = self.on_slice
        return self

    def _clock(self, real):
        """_mos / _hm (minute numbers of a bar index), served from the whole day's for an index the feed handed out."""
        whole = {}

        def g(index):
            e = self.reg_ix.get(id(index))
            if e is None or e[0] is not index:
                return real(index)
            a = whole.get(e[1])
            if a is None:
                a = whole[e[1]] = real(self.fs.bars[e[1]].index)
            return a[: e[2]].copy()
        return g

    def uninstall(self):
        for o, k, v in self._undo:
            setattr(o, k, v)
        for st in self.fs.lab:
            st.mod = getattr(st.mod, "_mod", st.mod)
        self.fast._RVOL.clear()

    def selfcheck(self, samples=200, seed=0):
        """Random (name, 5-minute bar): frame and every lab mask rebuilt by the real code from the cut bars vs served."""
        self.uninstall()
        return self.fs.check(samples, seed)


def breadth_rows(peers):
    """The per-name rows inside lab_context._breadth (same formula, before the average over names)."""
    from mcf.strategies import lab_context as LC
    d = LC._bucket_frame(peers)
    d["day"] = d["bucket"].dt.date
    typ = (d["high"] + d["low"] + d["close"]) / 3
    key = [d["sym"], d["day"]]
    cv = d["volume"].groupby(key).cumsum()
    vw = (typ * d["volume"]).groupby(key).cumsum() / cv.where(cv != 0)
    vd = (d["close"] - vw) / vw * 100
    fo = (d["close"] / d["open"].groupby(key).transform("first") - 1) * 100
    return pd.DataFrame({"sym": d["sym"], "bucket": d["bucket"],
                         "breadth": np.where(np.isfinite(vd), (vd > 0).astype(float), np.nan),
                         "breadth_open": np.where(np.isfinite(fo), (fo > 0).astype(float), np.nan)})


# ------------------------------------------------------------------------------------------------ call log
def _r(x):
    d = getattr(x, "model_dump", None)
    if d is not None:
        return {k: str(v) for k, v in d().items() if v is not None}
    return x if isinstance(x, (int, float, str, bool, type(None))) else str(x)


class CallLog:
    """Order of every broker / quote / data call the runner makes, on the replay clock. Pure observer."""

    def __init__(self, clock):
        self.clock, self.rows, self.depth = clock, [], 0

    def wrap(self, obj, what, names):
        for n in names:
            f = getattr(obj, n, None)
            if callable(f):
                setattr(obj, n, self._w(f, f"{what}.{n}"))

    def _w(self, f, name):
        def g(*a, **k):
            if self.depth == 0:                         # calls the simulator makes to itself are not the runner's
                self.rows.append([str(self.clock.now), name, [_r(x) for x in a], {q: _r(v) for q, v in k.items()}])
            self.depth += 1
            try:
                return f(*a, **k)
            finally:
                self.depth -= 1
        return g


CLIENT = ("get_account", "get_clock", "get_asset", "get_orders", "get_order_by_id", "get_all_positions", "cancel_order_by_id",
          "cancel_orders", "replace_order_by_id", "close_position", "close_all_positions", "submit_order")


def names_for_faults(account, day, checkout_signals, n=200, universe=()):
    """Amendment 26 subset: every name with a journal row, SPY / QQQ / IWM / DIA, the rest by lowest sha256(symbol)."""
    must = set(checkout_signals) | {"SPY", "QQQ", "IWM", "DIA"}
    rest = sorted((s for s in universe if s not in must), key=lambda s: hashlib.sha256(s.encode()).hexdigest())
    return sorted(must | set(rest[: max(0, n - len(must))]))


def inputs(account, day):
    from mcf.replay import harness
    cfg = harness.account_config(account, day, as_live=True)
    bars, pri, notes = harness.session_inputs(cfg, day, universe="live", branch=harness.data_branch(account))
    return cfg, bars, pri, notes


def run_day(account, day, mode="cached", names=None, until=None, hook=None, out=None, cfg_edit=None, siglog=False,
            check=0, disk=True, log=print, given=None):
    """One account-day. names: iterable of symbols to keep. until: "HH:MM". hook(r=, client=, quotes=, feed=, clock=, day=,
    cached=) runs last, after the calibrator, the cache and the call log are in place. cfg_edit(cfg) may change the config
    before anything is built. given: (cfg, bars, priors, notes) to reuse. Returns harness.run_session's dict with keep=True
    plus calls, polls_s (per-poll wall seconds), siglog."""
    from mcf.replay import harness, livecal
    t0 = time.time()
    cfg, bars, pri, notes = given or inputs(account, day)
    cfg = json.loads(json.dumps(cfg, default=str))
    if cfg_edit is not None:
        cfg = cfg_edit(cfg) or cfg
    if names is not None:
        keep = set(names)
        pri = {s: p for s, p in pri.items() if s in keep}
        bars = {s: b for s, b in bars.items() if s in keep}
    b = harness.data_branch(account)
    P = livecal.load_params(ROOT / "research/replay_cal/params_v2.json")
    cal = livecal.Calibrator(P, b, day)
    t_in = time.time() - t0
    box = {}
    polls, gens = [], {}

    def on(r, client, quotes, feed, clock, day, **k):
        box.update(r=r, clock=clock)
        cal(r=r, client=client, quotes=quotes, feed=feed, clock=clock, day=day)
        if mode == "cached":
            box["c"] = c = Cached(r, feed, day, account, log, disk).warm().install()
        elif mode != "exact":
            raise ValueError(mode)
        box["cl"] = cl = CallLog(clock)
        cl.wrap(client, "broker", CLIENT)
        cl.wrap(quotes, "data", ("get_stock_latest_quote", "get_stock_bars"))
        if siglog:
            for st in r.strategies:
                st.signals = _sig(st, st.signals, gens, r)
        step = r.step

        def timed(now):
            t = time.perf_counter()
            try:
                return step(now)
            finally:
                polls.append((str(now)[11:19], round(time.perf_counter() - t, 3)))
                if len(polls) % 15 == 0:
                    gc.collect()                       # between polls, not inside a timed one
                if os.environ.get("RIG_V"):
                    print(polls[-1], file=sys.stderr, flush=True)
        r.step = timed
        if hook is not None:
            hook(r=r, client=client, quotes=quotes, feed=feed, clock=clock, day=day, cached=box.get("c"))
        gc.collect(); gc.freeze(); gc.disable()        # swept every 15 polls instead (see `timed`)
        box["t_run"] = time.time()

    u = pd.Timestamp(f"{day} {until}", tz=NY) if until else None
    try:
        res = harness.run_session(cfg, day, bars, pri, hook=on, shortable=livecal.shortable_for(P, b, day), log=lambda m: None,
                                  check=0, exact=True, until=u, keep=True)
    finally:
        c = box.get("c")
        if c is not None:
            c.uninstall()
        gc.enable(); gc.unfreeze()
    res["calls"], res["polls_s"], res["siglog"] = box["cl"].rows, polls, gens
    import resource
    res["rig"] = {"account": account, "day": str(day), "mode": mode, "hash_seed": os.environ.get("PYTHONHASHSEED"), "checkout": str(ROOT), "names": None if names is None else len(pri),
                  "until": until, "inputs_s": round(t_in, 1), "warm": None if c is None else c.t, "session_s": round(time.time() - box["t_run"], 1),
                  "total_s": round(time.time() - t0, 1), "polls": len(polls), "live_polls": cal.notes.get("polls"), "cal": cal.notes,
                  "served": None if c is None else c.n, "max_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024,
                  "inputs": notes, "missing_modules": cfg.get("_replay_missing_modules"), "config_commit": cfg.get("_replay_config_commit"),
                  "source": "Session replay", "note": "Educational only - not financial advice"}
    if c is not None and check:
        res["rig"]["selfcheck"] = c.fs.check(check)
    if out is not None:
        save(res, out)
    return res


def _sig(st, real, gens, r):
    def signals(ctx):
        o = real(ctx)
        for s in o:
            m = str(ctx.bars.index[s.bar_index])[11:16]
            k = (st.name, s.symbol, m)
            e = gens.get(k)
            t = str(r._now)[11:19]
            fresh = int(s.entry_type != "market" or s.bar_index == len(ctx.bars) - 1)
            if e is None:
                gens[k] = [t, t, 1, fresh]
            else:
                e[1] = t; e[2] += 1; e[3] = max(e[3], fresh)
        return o
    return signals


def state(r):
    """Trading state at the end of the run, in a stable text form."""
    out = {"moments": sorted(map(list, r.moments)), "last_entry": sorted([*k, v] for k, v in r.last_entry.items()),
           "seen": sorted(map(list, r.seen)), "blocked": sorted([*k, str(v)] for k, v in r.blocked.items()),
           "lab_bucket": {s: [str(b), sorted(x)] for s, (b, x) in sorted(r.lab_bucket.items())}, "entered": len(r.entered)}
    st = r.risk.state
    out["risk"] = {k: str(sorted(v, key=str) if isinstance(v, (set, frozenset)) else v) for k, v in sorted(vars(st).items())}
    return out


def save(res, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    for k in ("signals", "trades", "whatif"):
        res[k].to_csv(out / f"{k}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    with gzip.open(out / "calls.jsonl.gz", "wt") as f:
        for x in res["calls"]:
            f.write(json.dumps(x, default=str) + "\n")
    if res["siglog"]:
        with gzip.open(out / "generated.csv.gz", "wt") as f:
            f.write("setup,symbol,bar,first_poll,last_poll,times,ever_fresh\n")
            for k, v in res["siglog"].items():
                f.write(",".join(map(str, (*k, *v))) + "\n")
    (out / "state.json").write_text(json.dumps(state(res["runner"]), indent=0, default=str))
    (out / "polls.json").write_text(json.dumps(res["polls_s"]))
    (out / "rig.json").write_text(json.dumps({**res["rig"], "signals": len(res["signals"]), "trades": len(res["trades"]),
                                              "calls": len(res["calls"])}, indent=1, default=str))


# ------------------------------------------------------------------------------------------------ compare two outputs
def _norm(p, ids):
    """Text of one file with order / client ids replaced by their order of first appearance."""
    import re
    raw = gzip.open(p, "rt").read() if str(p).endswith(".gz") else Path(p).read_text()
    pat = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|\bsim-?\d+\b")
    raw = re.sub(r"(mcf-flatten-[A-Z.]+-)\d{14}", r"\1T", raw)   # the broker code stamps these ids with the computer's own clock
    return pat.sub(lambda m: ids.setdefault(m.group(0), f"id{len(ids)}"), raw)


def compare(a, b, files=("calls.jsonl.gz", "signals.csv.gz", "trades.csv.gz", "whatif.csv.gz", "state.json", "generated.csv.gz")):
    """{file: None if equal, else (line number, line in a, line in b)}; the id map runs across files."""
    ia, ib, out = {}, {}, {}
    for f in files:
        pa, pb = Path(a) / f, Path(b) / f
        if not pa.exists() and not pb.exists():
            continue
        if not (pa.exists() and pb.exists()):
            out[f] = "only in one folder"; continue
        x, y = _norm(pa, ia).splitlines(), _norm(pb, ib).splitlines()
        d = next(((i + 1, p[:300], q[:300]) for i, (p, q) in enumerate(zip(x, y)) if p != q), None)
        out[f] = None if d is None and len(x) == len(y) else (d or ("length", len(x), len(y)))
    return out


def _main():
    if "PYTHONHASHSEED" not in os.environ:              # the runner walks sets of names: their order follows the hash seed
        os.environ["PYTHONHASHSEED"] = "0"
        os.execv(sys.executable, [sys.executable, "-W", "ignore", *sys.argv])
    ap = argparse.ArgumentParser()
    ap.add_argument("--compare", nargs=2)
    ap.add_argument("--run"); ap.add_argument("--account"); ap.add_argument("--day")
    ap.add_argument("--mode", default="cached", choices=["cached", "exact"])
    ap.add_argument("--names", help="file, one symbol per line"); ap.add_argument("--until"); ap.add_argument("--out")
    ap.add_argument("--hook", help="path/to/file.py:function"); ap.add_argument("--siglog", action="store_true")
    ap.add_argument("--check", type=int, default=0)
    a = ap.parse_args()
    if a.compare:
        d = compare(*a.compare); print(json.dumps(d, indent=1)); sys.exit(any(v is not None for v in d.values()))
    names = Path(a.names).read_text().split() if a.names else None
    out = str(Path(a.out).resolve()) if a.out else None
    hook = None
    hp = a.hook and [str(Path(a.hook.rsplit(":", 1)[0]).resolve()), a.hook.rsplit(":", 1)[1]]
    use(a.run)
    if hp:
        import importlib.util
        sp = importlib.util.spec_from_file_location("rig_hook", hp[0]); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        hook = getattr(m, hp[1])
    r = run_day(a.account, a.day, a.mode, names, a.until, hook, out, siglog=a.siglog, check=a.check)
    print(json.dumps({**r["rig"], "signals": len(r["signals"]), "trades": len(r["trades"])}, default=str), flush=True)
    os._exit(0)                                        # everything is saved: skip minutes of freeing memory


if __name__ == "__main__":
    _main()
