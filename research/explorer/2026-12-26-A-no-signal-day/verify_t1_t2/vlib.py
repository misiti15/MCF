"""Verifier of T1+T2 (own code; nothing imported from t1_/t2_/build). Offline trigger recompute through the LIVE code path:
mcf.data.priors.build_priors on a pack-backed client -> DayContext -> universe_ok / in_play_filter -> LabStrategy.generate.
Educational only - not financial advice."""
import os, sys, json, pickle, datetime as dt
os.environ["OMP_NUM_THREADS"] = "1"; os.environ["MCF_REPLAY_PACKS"] = "0"
from pathlib import Path
S = Path("/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad"); W = S / "v12"; W.mkdir(exist_ok=True)
sys.path[:0] = ["/home/user/MCF", str(S)]
import numpy as np, pandas as pd, yaml
from mcf.replay import store
NY = "America/New_York"
ACC = ["primary", "testing", "testing2", "explore1", "livelab", "testingd", "testinge", "testingf", "gen"]
DAYS = sorted(p.name[:10] for p in (S / "frames").glob("*.parquet"))
def rd(p):
    x = store.read_pack(p); x["ts"] = x.ts.dt.tz_convert(NY); x["symbol"] = x.symbol.astype(str); return x
def minute(d):
    p = S / f"packs_all/full-{d}.parquet"; x = rd(p if p.exists() else S / f"packs_all/1min-{d}.parquet")
    m = x.ts.dt.hour * 60 + x.ts.dt.minute; return x[(m >= 570) & (m < (780 if d == "2026-12-24" else 960))].sort_values(["symbol", "ts"])
def uni(a, d): return set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol)
def earn(a, d):
    p = S / f"live/{a}/earnings/{d}.json"; return set(json.load(open(p)).get("symbols", {})) if p.exists() else set()
def frozen(a, d): return json.load(open(S / f"live/{a}/setups/{d}.json"))
def polls(a, d):
    import gzip; r = {}
    for f in sorted((S / f"polls/{a}/polls/{d}").glob("*.jsonl.gz")):
        for l in gzip.open(f, "rt"):
            j = json.loads(l); r[j["t"]] = j
    return [r[k] for k in sorted(r)]
def five_all(y):
    p = W / f"five_{y}.pkl"
    if p.exists(): return pd.read_pickle(p)
    q = rd(S / f"packs_all/full-{y}.parquet") if (S / f"packs_all/full-{y}.parquet").exists() else rd(S / f"packs_all/1min-{y}.parquet")
    q["ts"] = q.ts.dt.floor("5min"); m = q.ts.dt.hour * 60 + q.ts.dt.minute; q = q[(m >= 570) & (m < 960)]
    b = q.groupby(["symbol", "ts"], sort=True).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).reset_index()
    t = str(p) + str(os.getpid()); b.to_pickle(t); os.replace(t, p); return b
def priors(d):
    p = W / f"pri_{d}.pkl"
    if p.exists(): return pickle.load(open(p, "rb"))
    from mcf.data import priors as P
    D = dt.date.fromisoformat(d); syms = sorted(set().union(*(uni(a, d) for a in ACC)) | {"SPY", "QQQ", "IWM"})
    dy = rd(S / f"packs_all/1day-{d}.parquet"); dy = dy[dy.symbol.isin(syms) & (dy.ts.dt.date < D)]
    later = sorted(f.name[5:15] for f in (S / "packs_all").glob("1day-*.parquet") if f.name[5:15] > d)
    mis = set(syms) - set(dy.symbol)
    if mis and later:
        z = rd(S / f"packs_all/1day-{later[0]}.parquet"); dy = pd.concat([dy, z[z.symbol.isin(mis) & (z.ts.dt.date < D)]])
    ys = sorted(f.name[5:15] for f in (S / "packs_all").glob("1min-*.parquet")); ys = [y for y in ys if y < d and (D - dt.date.fromisoformat(y)).days <= 24]
    ref = dy.assign(day=dy.ts.dt.date.astype(str)).drop_duplicates(["symbol", "day"]).set_index(["symbol", "day"]).close; parts = []
    for y in ys:
        b = five_all(y); b = b[b.symbol.isin(syms)].copy(); last = b.groupby("symbol").close.last()
        r = ref[ref.index.get_level_values(1) == y].droplevel(1); k = (r / last).dropna(); k = k[(k - 1).abs() > .2]
        if len(k):
            g = b.symbol.map(k).fillna(1.0).to_numpy()
            for c in ("open", "high", "low", "close"): b[c] = b[c].astype(float) * g
            b["volume"] = b.volume / g
        parts.append(b)
    f5 = pd.concat(parts)
    def ix(x): return x.set_index(["symbol", "ts"]).sort_index()[["open", "high", "low", "close", "volume"]].astype(float)
    dy, f5 = ix(dy), ix(f5)
    P._bars = lambda dc, sy, st, en, minutes, feed, **k: (dy if minutes is None else f5)
    out = P.build_priors(syms, D, client=object(), log=lambda m: None)
    pickle.dump(out, open(p, "wb")); return out
class Big(dict):
    def clear(self): pass
def cfg_of(a, d):
    base = yaml.safe_load(open("/home/user/MCF/config/default.yaml")); fz = frozen(a, d)
    return {**base, "strategies": fz["strategies"], "exits": fz.get("exits", {}), "live": fz.get("live", {}), "universe": fz["universe"]}
def strategies(cfg, names):
    from mcf.strategies.setups import build_strategies
    c = {**cfg, "strategies": {n: json.loads(json.dumps(cfg["strategies"][n])) for n in names}}
    return {s.name: s for s in build_strategies(c)}
def contexts(a, d, cfg, pri, day):
    from mcf.strategies.base import DayContext
    from mcf.strategies.lab_context import MARKET_KEY, market_daily
    from mcf.backtest.engine import in_play_filter, universe_ok, pinned_symbols
    watch = (uni(a, d) - earn(a, d)) | {"SPY", "QQQ"} | pinned_symbols(cfg)
    peers = {s: day[s] for s in sorted(watch) if s in day}; P = {s: pri[s] for s in watch if s in pri}
    ip = {"SPY": pri["SPY"], MARKET_KEY: market_daily(P)}; pins = pinned_symbols(cfg); cs = []
    for s, b in peers.items():
        p = P.get(s)
        if p is None: continue
        c = DayContext(symbol=s, date=dt.date.fromisoformat(d), bars=b, prev_close=p.prev_close, prev_high=p.prev_high, prev_low=p.prev_low, atr=p.atr, avg_dollar_volume=p.adv, avg_cum_volume=p.avg_cum, avg_move=p.avg_move, prior5=p.tail5, sma20=p.sma20, peers=peers, index_priors=ip)
        if s in pins or universe_ok(c, {**cfg, "strategies": {}}): cs.append(c)
    orv = [c.rvol().iloc[min(4, len(c.bars) - 1)] for c in cs]
    cs, _ = in_play_filter(cs, orv, cfg); return cs, peers, watch
def daybars(d):
    x = minute(d); return {s: g.drop(columns="symbol").set_index("ts")[["open", "high", "low", "close", "volume"]].astype(float) for s, g in x.groupby("symbol")}
