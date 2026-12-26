"""Inputs per account-day for the offline trigger recompute (A11 T1). Educational only - not financial advice."""
import os, sys, json, functools, warnings; from pathlib import Path
os.environ["MCF_REPLAY_PACKS"] = "0"; warnings.filterwarnings("ignore")
S = Path(os.environ.get("A11_S", "/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad")); HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), "/home/user/MCF"]
import numpy as np, pandas as pd
from mcf.strategies import lab_context as LC, setups as ST
from mcf.backtest.engine import pinned_symbols
from mcf.data.bars import resample
import mcf.research.arena.indicators as IND
DAYS = [f"2026-12-{x}" for x in "02 03 04 07 08 09 10 11 14 15 16 17 18 21 22 23 24".split()]
HALF = "2026-12-24"; COSTS_MIN_PRICE = 5.0
_orig = IND.compute; _ic = {}
def _compute(df, names=None, context=True):          # one indicator build per session, shared by every module (rows are the same frame)
    tok = df.attrs.get("tok"); names = list(names) if names is not None else None
    if tok is None or names is None or context or len(df) != tok[1]: return _orig(df, names, context)
    c = _ic.setdefault(tok, {}); need = [n for n in names if n not in c]
    if need:
        if len(_ic) > 1:
            for k in [k for k in _ic if k != tok]: del _ic[k]
        x = _orig(df, need, False)
        for n in need: c[n] = x[n].to_numpy()
    return pd.DataFrame({n: c[n] for n in names}, index=df.index)
IND.compute = _compute
def snap(a, d): return json.load(open(S / f"live/{a}/setups/{d}.json"))
def earn(a, d):
    p = S / f"live/{a}/earnings/{d}.json"; return set(json.load(open(p))["symbols"]) if p.exists() else set()
@functools.lru_cache(2)
def pri(d): return pd.read_parquet(S / f"pri/{d}.parquet")
@functools.lru_cache(2)
def frame(d, unknown=False):
    f = pd.read_parquet(S / f"frames/{d}.parquet")
    if unknown: f = pd.concat([f[f.symbol.isin(["SPY", "QQQ"])], pd.read_parquet(S / f"frames_unknown/{d}.parquet")], ignore_index=True)      # thin names whose opening ratio can't be rebuilt
    if d == HALF: f = f[f.tod <= 1250]
    f = f.sort_values(["symbol", "ts"], kind="stable").reset_index(drop=True); f["symbol"] = f.symbol.astype(object); f["date"] = pd.Series([d] * len(f), dtype=object); f.index = pd.DatetimeIndex(f.ts); f = f.drop(columns="ts")
    f.attrs["tok"] = (d, len(f)); return f
@functools.lru_cache(2)
def _above(d):
    """Per name and 5-minute bucket: close above own session VWAP / above own open - lab_context._breadth before its mean."""
    b = pd.read_parquet(S / f"five/{d}.parquet"); b["symbol"] = b.symbol.astype(object); b["ts"] = b.ts.dt.tz_convert("America/New_York")
    typ = (b.high + b.low + b.close) / 3; g = b.symbol; cv = b.volume.groupby(g).cumsum(); vw = (typ * b.volume).groupby(g).cumsum() / cv.where(cv != 0); vd = (b.close - vw) / vw * 100; fo = (b.close / b.open.groupby(g).transform("first") - 1) * 100
    return b, np.where(np.isfinite(vd), (vd > 0).astype(float), np.nan), np.where(np.isfinite(fo), (fo > 0).astype(float), np.nan)
@functools.lru_cache(12)
def context(a, d):
    """Context value per 5-minute bar start: index columns and breadth over every name this account polled (priors minus its earnings names, plus index symbols); daily dispersion."""
    b, u, o = _above(d); P = pri(d); pol = (set(P.index) - earn(a, d)) | {"SPY", "QQQ"}; m = b.symbol.isin(pol).to_numpy()
    t = pd.DataFrame({"breadth": u[m], "breadth_open": o[m]}).groupby(b.ts[m].to_numpy()).mean(); t.index = pd.DatetimeIndex(t.index).tz_localize("UTC").tz_convert("America/New_York") if pd.DatetimeIndex(t.index).tz is None else t.index
    for c, s, fn in (("spy_fo", "SPY", LC._index_fo), ("qqq_fo", "QQQ", LC._index_fo), ("qqq_vwap", "QQQ", LC._index_vwap)):
        x = b[b.symbol == s].set_index("ts")[["open", "high", "low", "close", "volume"]]; t[c] = fn(x).reindex(t.index)
    Q = P.loc[[s for s in P.index if s in pol]]; return t, LC.cross_dispersion(Q.prev_ret, Q.adv), len(pol)
_st = {}
def strategy(name, block, sn):
    """LabStrategy exactly as build_strategies makes it from the frozen block and that day's exits / live defaults."""
    cfg = {"exits": sn.get("exits") or {}, "live": {k: v for k, v in (sn.get("live") or {}).items() if k.startswith("lab_")}, "strategies": {name: block}}; k = json.dumps(cfg, sort_keys=True)
    if k not in _st:
        import instr
        r = ST.build_strategies(json.loads(k)); st = r[0] if r else None
        if st is not None: st.instr = instr.load(str(st.mod.__file__), f"lab_{name}")
        _st[k] = (st, list(ST.LOAD_FAILURES))
    return _st[k]
def with_context(f, cols, a, d, module=""):
    """The stacked frame plus only the context columns the setup declares (as add_context does on a copy)."""
    if not cols: return f
    if "BRvwgt0p5-t05s1-long-WB5" in module: f = f.assign(date=f.symbol + "|" + f.date); f.attrs["tok"] = (d, len(f))      # this module groups by `date` only; live that is one name
    t, disp, _ = context(a, d); g = f.copy(deep=False)
    for c in cols: g[c] = disp if c == "disp_prev" else t[c].reindex(f.index).to_numpy(float)
    g.attrs["tok"] = f.attrs["tok"]; return g
def tradable(a, d, sn, unknown=False):
    """Names this account could trade that day: its universe file or its own pins, minus earnings names (partnerships are already out of the universe file by broker attribute; the static denylist is only Live's fallback: KRP, SPH and WES are in every file and Live signalled WES), price / ATR% / volume floors, thin tier only with opening volume >= 3x."""
    P = pri(d); u = sn["universe"]; pins = pinned_symbols({"strategies": sn["strategies"]}); uni = set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol)
    s = ((uni | pins) - earn(a, d)) & set(P.index); P = P.loc[sorted(s)]; pin = P.index.isin(pins)
    ok = (P.prev_close >= COSTS_MIN_PRICE) & (P.atr / P.prev_close * 100 >= u["min_atr_pct"]) & (P.adv >= u["extended_min_avg_dollar_volume"]) & ((P.adv >= u["min_avg_dollar_volume"]) | (P.orv >= u["extended_min_rvol"]))
    if unknown: ok = (P.prev_close >= COSTS_MIN_PRICE) & (P.atr / P.prev_close * 100 >= u["min_atr_pct"]) & (P.adv >= u["extended_min_avg_dollar_volume"]) & (P.adv < u["min_avg_dollar_volume"]) & P.orv.isna(); return P[ok].adv
    return P[ok | pin].adv
def window(st): lo, hi = st.window or (950, 1500); return max(950, lo), min(1500, hi)
