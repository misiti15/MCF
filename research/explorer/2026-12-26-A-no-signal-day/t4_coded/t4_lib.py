"""A11 T4: offline trigger recompute of the coded (non-lab) setups with the live classes (Strategy.signals) minute by minute.
Prior-day values by the live functions (mcf.data.priors._daily_part / _profile), universe / in-play / ranks as PaperRunner._contexts.
No R, P/L or what-if. Educational only - not financial advice."""
import os, sys, json, gzip, pickle, datetime as dt
from pathlib import Path
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ["MCF_REPLAY_PACKS"] = "0"
sys.path.insert(0, "/home/user/MCF")
import numpy as np, pandas as pd
from mcf.replay import store
from mcf.data import priors as P
from mcf.strategies.base import DayContext
from mcf.strategies.setups import build_strategies
from mcf.strategies.steady_research import _Day, _eligible_gap, top_gap, SPY
from mcf.backtest.engine import pinned_symbols, universe_ok, in_play_filter, rank_contexts
S = Path("/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad")
NY = "America/New_York"; OUT = S / "t4"
DAYS = [f"2026-12-{x:02d}" for x in (2, 3, 4, 7, 8, 9, 10, 11, 14, 15, 16, 17, 18, 21, 22, 23, 24)]
CODED = {"explore1": ["BEG-GNG-gap-and-go-long", "SR-R10F-inplay-momentum-1100"], "testingf": ["BEG-ORB-orb15-inplay-stopOR"],
         "livelab": ["orb20_a-WB3", "SR-R9D-inplay-sectorstrength-1130"], "testing": ["orb20_a"], "testingd": ["SR-R9F-inplay-momentum-vote"]}
ALLD = sorted(f.name[5:15] for f in (S / "packs_all").glob("1min-*.parquet"))

def pack(d):
    p = S / f"packs_all/full-{d}.parquet"; return p if p.exists() else S / f"packs_all/1min-{d}.parquet"
def rd(p):
    x = store.read_pack(p); x["ts"] = x.ts.dt.tz_convert(NY); return x
def mos(ts): return (ts.dt.hour * 60 + ts.dt.minute - 570).to_numpy()

def vol5(d):
    """symbol -> 78 five-minute volumes of session d and which bins held a bar; plus the last RTH close (split check)."""
    f = OUT / f"vol5-{d}.pkl"
    if f.exists(): return pickle.load(open(f, "rb"))
    x = rd(pack(d)); m = mos(x.ts); x = x[(m >= 0) & (m < 390)]; m = mos(x.ts) // 5
    sy = pd.Categorical(x.symbol); n = len(sy.categories); v = np.zeros((n, 78)); c = np.zeros((n, 78), bool)
    np.add.at(v, (sy.codes, m), x.volume.to_numpy()); c[sy.codes, m] = True
    r = (list(sy.categories), v, c, x.groupby("symbol").close.last().to_dict()); pickle.dump(r, open(f, "wb")); return r

def day_data(d):
    f = OUT / f"day-{d}.pkl"
    if f.exists(): return pickle.load(open(f, "rb"))
    D = pd.Timestamp(d).date(); uni = set()
    for a in CODED: uni |= set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol)
    dy = rd(S / f"packs_all/1day-{d}.parquet"); dy = dy[dy.symbol.isin(uni) & (dy.ts.dt.date >= D - dt.timedelta(days=50))]
    ref = dy.assign(day=dy.ts.dt.date.astype(str)).set_index(["symbol", "day"]).close.to_dict()
    daily = P._daily_part(dy.set_index(["symbol", "ts"]), D)
    prev = [y for y in ALLD if y < d and (D - pd.Timestamp(y).date()).days <= 24]
    acc = {}
    for y in prev:
        sy, v, c, last = vol5(y)
        for i, s in enumerate(sy):
            if s in daily:
                k = ref.get((s, y), np.nan) / last[s]; vv = v[i] / k if np.isfinite(k) and abs(k - 1) > .15 else v[i]
                acc.setdefault(s, []).append((vv, c[i]))
    grid = np.arange(390.); cum = {}
    for s, L in acc.items():        # = priors._profile(five-minute bars, 5): >= 5 sessions with bars, last 14, interpolation
        if len(L) < 5: continue
        cols = np.flatnonzero(np.any([c for _, c in L], axis=0)); y = np.mean([np.cumsum(v)[cols] for v, _ in L[-14:]], axis=0)
        cum[s] = np.interp(grid, np.concatenate([[-1.], cols * 5. + 4]), np.concatenate([[0.], y]))
    x = rd(pack(d)); m = mos(x.ts); x = x[(m >= 0) & (m < 390) & x.symbol.isin(set(daily) | {"SPY", "QQQ"})]
    bars = {s: g.drop(columns="symbol").set_index("ts")[["open", "high", "low", "close", "volume"]] for s, g in x.groupby("symbol")}
    r = dict(bars=bars, daily=daily, cum=cum, prev=prev); pickle.dump(r, open(f, "wb"), 4); return r

def account_cfg(a, d):
    j = json.load(open(S / f"live/{a}/setups/{d}.json")); return dict(strategies=j["strategies"], exits=j.get("exits") or {}, live=j.get("live") or {}, universe=j["universe"], costs={"min_price": 5.0})

class Book:
    """One account-session: static context pieces, then contexts at any cut with ranks as the live runner computes them."""
    def __init__(self, a, d, names=None):
        self.a, self.d, self.D = a, d, pd.Timestamp(d).date(); dd = day_data(d); self.cfg = account_cfg(a, d)
        keep = {k: v for k, v in self.cfg["strategies"].items() if k in (names or CODED[a])}; assert all(v["enabled"] for v in keep.values())
        self.strats = build_strategies({**self.cfg, "strategies": keep})
        uni = set(pd.read_csv(S / f"uni/{a}_{d}.csv.gz", keep_default_na=False, usecols=["symbol"]).symbol)
        eb = set(json.load(open(S / f"live/{a}/earnings/{d}.json"))["symbols"]); pins = pinned_symbols(self.cfg); self.pins = pins
        self.peers = dd["bars"]; st = {}
        import mcf.backtest.engine as E
        for s, p in dd["daily"].items():
            b = dd["bars"].get(s)
            if s not in uni or s in eb or b is None: continue
            c = DayContext(symbol=s, date=self.D, bars=b, prev_close=p["prev_close"], prev_high=p["prev_high"], prev_low=p["prev_low"], atr=p["atr"],
                           avg_dollar_volume=p["adv"], avg_cum_volume=dd["cum"].get(s), sma20=p["sma20"], peers=self.peers)
            u, adv = self.cfg["universe"], p["adv"]
            if s in pins or (p["prev_close"] >= 5 and p["atr"] / p["prev_close"] * 100 >= u["min_atr_pct"] and (np.isnan(adv) or adv >= u["extended_min_avg_dollar_volume"])):
                st[s] = c
        self.uni, self.eb, self.st, self.syms = uni, eb, st, list(st)
        self.rv = [st[s].rvol() for s in self.syms]; self.T = [((c.bars.index.hour * 60 + c.bars.index.minute) - 570).to_numpy() for c in st.values()]
        self.ext = np.array([st[s].avg_dollar_volume < self.cfg["universe"]["min_avg_dollar_volume"] and s not in pins for s in self.syms])
        R = np.full((len(st), 20), np.nan)
        for i, r in enumerate(self.rv): R[i, :min(20, len(r))] = r.to_numpy()[:20]
        self.R = R; self.need = self.cfg["universe"]["extended_min_rvol"]; self.has_sr = any(hasattr(x, "decisions") for x in self.strats)
        # static supersets (speed only): the 60 largest |gap| research-eligible names (the setups rank the top 10 / 20), and gap >= 3 % names
        g = {s: abs(c.bars.open.iloc[0] / c.prev_close - 1) for s, c in st.items() if c.prev_close >= 5 and c.avg_dollar_volume >= 10e6 and self.T[self.pos()[s]][0] == 0} if self.has_sr else {}
        g = {s: _eligible_gap(st[s]) for s in sorted(g, key=lambda s: -g[s])[:400]}; self.sr_ok = set(sorted((s for s in g if np.isfinite(g[s])), key=lambda s: -g[s])[:60])
        self.gng_ok = [s for s, c in st.items() if c.prev_close >= 5 and c.avg_dollar_volume >= 20e6 and (c.bars.open.iloc[0] / c.prev_close - 1) * 100 >= 3]
        self.cache = {}
    def counts(self, cut, last=None):
        """bars per symbol visible when bars starting before minute `cut` are complete; last = {symbol: latest minute Live held}."""
        if not hasattr(self, '_N'): self._N = np.array([np.searchsorted(t, np.arange(391)) for t in self.T])
        n = self._N[:, cut].copy()
        for s, m in (last or {}).items():
            i = self.pos().get(s)
            if i is not None: n[i] = min(n[i], np.searchsorted(self.T[i], m + 1))
        return n
    def pos(self):
        if not hasattr(self, "_pos"): self._pos = {s: i for i, s in enumerate(self.syms)}
        return self._pos
    def ranks(self, n):
        i = np.arange(len(n)); ok = n > 0
        orv = np.where(ok, self.R[i, np.clip(np.minimum(4, n - 1), 0, 19)], np.nan); keep = ok & (~self.ext | (np.nan_to_num(orv, nan=-1) >= self.need))
        k = np.flatnonzero(keep); r20 = np.where(n[k] > 19, self.R[k, 19], np.nan); rank = np.empty(len(k), int); rank[np.argsort(-np.nan_to_num(r20, nan=-1))] = np.arange(1, len(k) + 1)
        return k, r20, {self.syms[j]: (int(rk) if not np.isnan(v) else None) for j, rk, v in zip(k, rank, r20)}
    def ctx(self, s, n, rk, peers):
        c = self.st[s]; m = n[self.pos()[s]]
        x = DayContext(symbol=s, date=self.D, bars=c.bars.iloc[:m], prev_close=c.prev_close, prev_high=c.prev_high, prev_low=c.prev_low, atr=c.atr, avg_dollar_volume=c.avg_dollar_volume,
                       avg_cum_volume=c.avg_cum_volume, sma20=c.sma20, peers=peers, rank_rvol20=rk.get(s)); x._cache["rvol"] = self.rv[self.pos()[s]].iloc[:m]; return x
    def step(self, cut, last=None):
        """[(setup, symbol, side, bar, kind)] the live loop would journal at this poll (before its own dedupe)."""
        n = self.counts(cut, last); k, r20, rk = self.ranks(n); out = []; peers = {s: self.st[s].bars.iloc[:n[self.pos()[s]]] for s in ("SPY", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY") if s in self.pos()}
        for s in ("SPY", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"):       # context symbols are polled even when not in the universe
            if s not in peers and s in self.peers:
                b = self.peers[s]; t = (b.index.hour * 60 + b.index.minute) - 570; peers[s] = b.iloc[:int(np.searchsorted(t, cut))]
        day = None
        for st in self.strats:
            if hasattr(st, "decisions"):
                if day is None: day = _Day([self.ctx(self.syms[j], n, rk, peers) for j in k if self.syms[j] in self.sr_ok])
                cand = [c for c in day.ctxs if c.symbol in top_gap(day, st._k())]
                for c in cand: c.universe = day
            elif st.name.startswith("BEG-GNG"): cand = self.gng(k, n, rk, peers)
            else: cand = [self.ctx(s, n, rk, peers) for s, r in rk.items() if r is not None and r <= 20]
            for c in cand:
                if not st.eligible(c): continue
                L = len(c.bars) - 1
                for sig in st.signals(c):
                    if sig.entry_type == "market":
                        if sig.bar_index != L: continue
                        out.append((st.name, c.symbol, sig.side, f"{c.bars.index[L]:%H%M}", "market")); continue
                    if sig.bar_index >= L or L - sig.bar_index > sig.entry_valid_bars: continue
                    seg = c.bars.iloc[sig.bar_index + 1:]; x = (seg.high >= sig.entry_price) if sig.side == 1 else (seg.low <= sig.entry_price)
                    if not x.any(): continue
                    f = int(np.argmax(x.to_numpy())); out.append((st.name, c.symbol, sig.side, f"{seg.index[f]:%H%M}", "stop" if f == len(seg) - 1 else "late"))
        return out
    def gng(self, k, n, rk, peers):
        """Cheap superset (gap >= 3 %, price and adv floors, 09:49 bar) so generate() runs only where it can fire."""
        kk = {self.syms[j] for j in k}; return [self.ctx(s, n, rk, peers) for s in self.gng_ok if s in kk]

def polls(a, d):
    r = []
    for f in sorted((S / f"polls/{a}/polls/{d}").glob("*.jsonl.gz")):
        for l in gzip.open(f, "rt"): r.append(json.loads(l))
    return sorted(r, key=lambda x: x["t"])
def hm(x): return int(x[:2]) * 60 + int(x[-2:]) - 570
