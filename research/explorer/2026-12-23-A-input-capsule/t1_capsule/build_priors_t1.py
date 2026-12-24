"""Priors of session D rebuilt with the live prep's own function (mcf.data.priors.build_priors) - REBUILT, not recorded.
Differences from fastval r3/build_priors.py: symbols = union of the morning universes (not pack metadata); prior sessions' 1-minute
packs are put on D's split basis [added] (live fetched all history split-adjusted as of D's morning); names absent from an earlier
session's pack get their own history (gap_bars.py) [added] - the plain recipe leaves ~8% of names with holes in their look-back.
usage: build_priors_t1.py <scratch> DAY...   Educational only - not financial advice."""
import gzip, json, os, pickle, sys, threading, time
from pathlib import Path
W = Path(sys.argv[1])
os.environ["MCF_REPLAY_STORE"] = str(W / "tmstore"); os.environ["MCF_REPLAY_PACKS"] = "0"
sys.path.insert(0, str(W / "wt")); os.chdir(W / "wt")
import numpy as np, pandas as pd
from mcf.replay import store
from mcf.data.priors import build_priors
from lib_t1 import session_symbols, exact_symbols
NY = "America/New_York"
def daily(d):
    x = store.read_pack(store.pack_path(d, "1day")); x["day"] = pd.DatetimeIndex(x.ts).tz_convert(NY).date; return x
class Cl(store.StoreHistClient):
    ref = None; log_ = None; gap = None; need = set(); lock = threading.Lock()   # build_priors reads in threads: without the lock a thread could see a day before its rescale
    def _day(self, d, minutes):
        with self.lock: return self._day1(d, minutes)
    def _day1(self, d, minutes):
        k = (d, minutes)
        if k in self.cache: return self.cache[k]
        x = super()._day(d, minutes)
        if x is None: return None
        q = daily(d); q = q[q.day < d]; q = q.merge(self.ref, on=["symbol", "day"], suffixes=("", "_r"))
        q = q.sort_values("day").groupby("symbol").tail(1); f = (q.close_r / q.close).set_axis(q.symbol); f = f[(f - 1).abs() > .003]
        if len(f):
            self.log_[str(d)] = {s: round(float(v), 5) for s, v in f.items()}
            g = x.symbol.map(f).fillna(1.0).to_numpy()
            for c in ("open", "high", "low", "close"): x[c] = x[c] * g
            x["volume"] = x["volume"] / g
        if self.gap is not None:   # [added] names with holes / splits: their own re-fetched history replaces the pack rows
            y = self.gap[self.gap.day == d].drop(columns="day"); y["ts"] = pd.DatetimeIndex(y.ts).tz_convert(NY)
            if minutes > 1:
                y["ts"] = y["ts"].dt.floor(f"{minutes}min")
                y = y.sort_values(["symbol", "ts"], kind="mergesort").groupby(["symbol", "ts"]).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum")).reset_index()
            x = pd.concat([x[~x.symbol.isin(self.need)], y[x.columns]], ignore_index=True)
        self.cache[k] = x; return x
for d in sys.argv[2:]:
    t = time.time(); D = pd.Timestamp(d).date(); uni, extra = session_symbols(W, d); syms = sorted(uni | extra)
    dd = daily(D); dd = dd[dd.day < D]; prev = max(dd.day)
    days = [x.date() for x in pd.bdate_range(D - pd.Timedelta(days=24), D - pd.Timedelta(days=1))]
    used = [str(x) for x in days if store.pack_path(x).exists()]
    cl = Cl(D, dd.drop(columns="day"), {}); cl.ref = dd[["symbol", "day", "close"]]; cl.log_ = {}
    gi = json.loads((W / f"gap/{d}.json").read_text()); cl.need = set(gi.pop("need")); cl.gap = pd.read_parquet(W / f"gap/{d}.parquet"); cl.gap["day"] = pd.DatetimeIndex(cl.gap.ts).tz_convert(NY).date
    p = build_priors(syms, D, feed="sip", exact_symbols=[], client=cl, log=lambda m: None)
    ex = [s for s in exact_symbols(d) if s in p]; pe = build_priors(ex, D, feed="sip", exact_symbols=ex, client=cl, log=lambda m: None) if ex else {}
    last5 = max(x.tail5.index.max() for x in p.values() if x.tail5 is not None and len(x.tail5))
    assert last5.date() < D and prev < D
    o = W / "priors"; o.mkdir(exist_ok=True); (o / f"{d}.pkl").write_bytes(pickle.dumps(p, 5)); (o / f"{d}.exact.pkl").write_bytes(pickle.dumps(pe, 5))
    info = {"label": "REBUILT from bar packs with mcf.data.priors.build_priors (decafa46d4), NOT the object live used", "symbols_asked": len(syms), "symbols_built": len(p),
            "no_prior": sorted(set(syms) - set(p)), "last_daily_date": str(prev), "last_5min_bar": str(last5), "minute_packs_used": used, "no_volume_profile": sum(x.avg_cum is None for x in p.values()),
            "split_rescaled_prior_days": cl.log_, "gap_fill": gi, "last_tail5_session_is_prev": sum(x.tail5 is not None and len(x.tail5) > 0 and x.tail5.index[-1].date() == prev for x in p.values()), "exact_symbols": len(pe), "seconds": round(time.time() - t, 1)}
    (o / f"{d}.json").write_text(json.dumps(info)); info["no_prior"] = len(info["no_prior"]); print(d, info, flush=True)
