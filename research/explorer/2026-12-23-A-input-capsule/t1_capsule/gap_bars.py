"""[added] Fill the holes in the look-back of the priors: names of D's universe that an earlier session's pack does not hold (each pack
holds only its own day's universe) and names that split. Their whole 24-day 1-minute history is fetched once (Alpaca GET, SIP), put on
D's split basis with D's own daily pack. usage: gap_bars.py <scratch> DAY...   Educational only - not financial advice."""
import json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
W = Path(sys.argv[1]); os.environ["MCF_REPLAY_STORE"] = str(W / "tmstore"); os.environ["MCF_REPLAY_PACKS"] = "0"; sys.path.insert(0, str(W / "wt")); os.chdir(W / "wt")
import pandas as pd
from mcf.replay import store
from lib_t1 import session_symbols
NY = "America/New_York"; now = pd.Timestamp.now(tz=NY)
if now.weekday() < 5 and "09:25" <= now.strftime("%H:%M") < "16:05": sys.exit("market hours: no bulk fetch")
_S = {}
def syms_of(d):
    if d not in _S: _S[d] = set(pd.read_parquet(store.pack_path(d), columns=["symbol"]).symbol.unique().astype(str))
    return _S[d]
def dclose(d):
    x = store.read_pack(store.pack_path(d, "1day")); x["day"] = pd.DatetimeIndex(x.ts).tz_convert(NY).date; return x[x.day < pd.Timestamp(d).date()]
(W / "gap").mkdir(exist_ok=True)
for d in sys.argv[2:]:
    t0 = time.time(); D = pd.Timestamp(d); uni, extra = session_symbols(W, d); want = uni | extra; days = [str(x.date()) for x in pd.bdate_range(D - pd.Timedelta(days=24), D - pd.Timedelta(days=1)) if store.pack_path(x.date()).exists()]
    holes = {x: want - syms_of(x) for x in days}; ref = dclose(d); pj = W / f"priors/{d}.json"
    split = {y for v in (json.loads(pj.read_text())["split_rescaled_prior_days"] if pj.exists() else {}).values() for y in v}   # known splits of an earlier build; on a first build build_priors_t1 rescales them itself
    need = sorted((set().union(*holes.values()) | split) & want)
    def go(c): return store._fetch_bars(c, f"{days[0]}T13:00:00Z", f"{days[-1]}T21:30:00Z", "1Min", batch=len(c))
    with ThreadPoolExecutor(3) as ex: m = pd.concat(list(ex.map(go, [need[i:i + 40] for i in range(0, len(need), 40)])), ignore_index=True)
    dd = store._fetch_bars(need, f"{days[0]}T00:00:00Z", f"{days[-1]}T23:00:00Z", "1Day", batch=100); dd["day"] = pd.DatetimeIndex(dd.ts).tz_convert(NY).date
    j = dd.merge(ref[["symbol", "day", "close"]], on=["symbol", "day"], suffixes=("", "_r")); f = (j.close_r / j.close).groupby(j.symbol).median(); f = f.where((f - 1).abs() > .003, 1.0)
    nof = sorted(set(m.symbol) - set(f.index)); m = m[~m.symbol.isin(nof)]; g = m.symbol.map(f).to_numpy()
    for c in ("open", "high", "low", "close"): m[c] = m[c] * g
    m["volume"] = m["volume"] / g; t = pd.DatetimeIndex(m.ts).tz_convert(NY); m = m[(t.time >= pd.Timestamp("09:30").time()) & (t.time < pd.Timestamp("16:00").time())]
    m.to_parquet(W / f"gap/{d}.parquet"); info = {"names": len(need), "names_only_split": len(split - set().union(*holes.values())), "holes_per_prior_session": {x: len(h) for x, h in holes.items()}, "rows": len(m), "names_with_rows": int(m.symbol.nunique()), "rescaled_for_later_splits": {k: round(float(v), 4) for k, v in f[f != 1].items()}, "no_daily_reference": nof, "seconds": round(time.time() - t0, 1)}
    (W / f"gap/{d}.json").write_text(json.dumps({**info, "need": need})); print(d, info, flush=True)
