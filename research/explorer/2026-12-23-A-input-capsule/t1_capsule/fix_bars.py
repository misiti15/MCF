"""1-minute + daily packs of each session with every symbol of that morning's universes (all accounts) + SPY/QQQ + names the
frozen setups list. Symbols absent from the pack are re-fetched (Alpaca GET, SIP, split-adjusted); the pack's own 'universe' metadata is
replaced by D's as-traded union, so a reader can never fall back to a later universe. For 12-02 / 12-15 the daily pack is the
original. Writes <scratch>/tmstore/packs/. usage: fix_bars.py <scratch> <packs_all> <packs_orig> DAY...
Educational only - not financial advice."""
import json, os, sys, time
from pathlib import Path
W, PA, PO = map(Path, sys.argv[1:4]); DAYS = sys.argv[4:]
os.environ["MCF_REPLAY_STORE"] = str(W / "tmstore"); os.environ["MCF_REPLAY_PACKS"] = "0"
sys.path.insert(0, str(W / "wt")); os.chdir(W / "wt")
import pandas as pd
from mcf.replay import store, packs
from lib_t1 import session_symbols
def as_of(dx, d):
    """Daily bars re-fetched today carry splits made after D; undo them: factor = raw close / adjusted close on D itself (or the last bar before)."""
    s = store._session(); lo = (pd.Timestamp(d) - pd.Timedelta(days=10)).date(); y = sorted(set(dx.symbol))
    j = store._get(s, "https://data.alpaca.markets/v2/stocks/bars", {"symbols": ",".join(y), "timeframe": "1Day", "start": f"{lo}T00:00:00Z", "end": f"{(pd.Timestamp(d) + pd.Timedelta(days=1)).date()}T00:00:00Z", "feed": "sip", "adjustment": "raw", "limit": 10000})
    raw = {k: (pd.Timestamp(v[-1]["t"]), v[-1]["c"]) for k, v in (j.get("bars") or {}).items()}; last = dx.sort_values("ts").groupby("symbol").tail(1).set_index("symbol"); f = {}
    for k in y:
        assert k in raw and raw[k][0] == last.ts[k], k
        q = raw[k][1] / last.close[k]; f[k] = 1.0 if abs(q - 1) < .003 else float(q)
    g = dx.symbol.map(f).to_numpy(); dx = dx.copy()
    for c in ("open", "high", "low", "close"): dx[c] = dx[c] * g
    dx["volume"] = dx["volume"] / g; return dx, {k: round(v, 5) for k, v in f.items() if v != 1.0}
def raw_1min(syms, d):
    """As-traded (adjustment=raw) 1-minute bars: what live saw on D. A split-adjusted re-fetch weeks later is scaled by later splits."""
    from concurrent.futures import ThreadPoolExecutor
    def go(chunk):
        s = store._session(); q = {"symbols": ",".join(chunk), "timeframe": "1Min", "start": f"{d}T13:00:00Z", "end": f"{d}T21:00:00Z", "feed": "sip", "adjustment": "raw", "limit": 10000}; rows = []
        while True:
            j = store._get(s, "https://data.alpaca.markets/v2/stocks/bars", q)
            for y, bb in (j.get("bars") or {}).items(): rows += [(y, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bb]
            if not j.get("next_page_token"): return rows
            q["page_token"] = j["next_page_token"]
    with ThreadPoolExecutor(3) as ex: rows = [r for x in ex.map(go, [syms[i:i + 100] for i in range(0, len(syms), 100)]) for r in x]
    x = pd.DataFrame(rows, columns=["symbol", "ts", "open", "high", "low", "close", "volume"]); x["ts"] = pd.to_datetime(x["ts"], utc=True); return x
PK = store.PACKS; PK.mkdir(parents=True, exist_ok=True)
I = json.loads((W / "inputs.json").read_text())
out = json.loads((W / "bars_fix.json").read_text()) if (W / "bars_fix.json").exists() else {}
now = pd.Timestamp.now(tz="America/New_York")
if now.weekday() < 5 and "09:25" <= now.strftime("%H:%M") < "16:05": sys.exit("market hours: no bulk fetch")
for d in DAYS:
    t0 = time.time(); orig = d in ("2026-12-02", "2026-12-15")
    uni, extra = session_symbols(W, d); want = uni | extra
    m = store.read_pack(PA / f"1min-{d}.parquet"); have = set(m.symbol); rep = {"universe_union": len(uni), "extra_named": sorted(extra - uni), "in_pack": len(have), "missing_before": len(want - have)}
    cand = set(want)
    if orig:   # names that had bars in the original partial pack
        o = store.read_pack(PO / f"1min-{d}.parquet"); rep["orig_only_symbols"] = len(set(o.symbol) - have); cand |= set(o.symbol)
        def cmp(m):
            j = o.merge(m, on=["symbol", "ts"], suffixes=("", "_n")); q = (j.close / j.close_n - 1).abs(); r = (j.close / j.close_n).groupby(j.symbol).median()
            return {"orig_rows": len(o), "matched_rows": len(j), "close_differs_pct": round(100 * float((q > 1e-9).mean()), 4), "vol_differs_pct": round(100 * float((j.volume != j.volume_n).mean()), 4), "rescaled_symbols": {k: round(float(v), 4) for k, v in r[(r - 1).abs() > .003].items()}}
        rep["orig_vs_split_adjusted_refetch"] = cmp(m); m = raw_1min(sorted(cand | have), d)
        t = pd.DatetimeIndex(m["ts"]).tz_convert("America/New_York"); m = m[(t >= pd.Timestamp(f"{d} 09:30", tz=t.tz)) & (t < pd.Timestamp(f"{d} 16:00", tz=t.tz))]
        rep["orig_vs_raw_refetch_used"] = cmp(m); have = cand | have; rep["in_final"] = m.symbol.nunique()
    miss = sorted(cand - have)
    if miss:
        x = packs.fetch_safe(miss, f"{d}T13:00:00Z", f"{d}T21:00:00Z", "1Min", log=print)
        if len(x):
            t = pd.DatetimeIndex(x["ts"]).tz_convert("America/New_York")
            x = x[(t.date == pd.Timestamp(d).date()) & (t.time >= pd.Timestamp("09:30").time()) & (t.time < pd.Timestamp("16:00").time())]
            m = pd.concat([m, x], ignore_index=True)
    rep["still_missing_in_universe"] = sorted(uni - set(m.symbol)); rep["still_missing_other"] = sorted((cand - uni) - set(m.symbol))
    meta = {**store.pack_meta(PA / f"1min-{d}.parquet"), "universe": sorted(uni), "universe_source": "union of the accounts' universe.csv built on the morning of D (A2 capsule)"}
    p1 = PK / f"1min-{d}.parquet"; p1.unlink(missing_ok=True); store.write_pack(m, p1, meta)
    src1 = (PO if orig else PA) / f"1day-{d}.parquet"; dy = store.read_pack(src1); md = sorted(uni | extra); m2 = sorted(set(md) - set(dy.symbol))
    if m2:
        lo = (pd.Timestamp(d) - pd.Timedelta(days=80)).date()
        dx = packs.fetch_safe(m2, f"{lo}T00:00:00Z", f"{(pd.Timestamp(d) + pd.Timedelta(days=1)).date()}T00:00:00Z", "1Day", log=print); dx, fx = as_of(dx, d); rep["daily_refetched_rescaled"] = fx; dy = pd.concat([dy, dx], ignore_index=True)
    store.write_pack(dy, PK / f"1day-{d}.parquet", {**store.pack_meta(src1), "universe": [], "source_pack": "original" if orig else "release/refetch"})
    rep["daily_missing_before"] = len(m2); rep["daily_still_missing"] = sorted(set(md) - set(dy.symbol)); rep["seconds"] = round(time.time() - t0, 1)
    out[d] = rep; (W / "bars_fix.json").write_text(json.dumps(out, indent=0)); print(d, {k: (v if not isinstance(v, list) or len(v) < 25 else len(v)) for k, v in rep.items()}, flush=True)
# every earlier pack of the 24-day look-back, as is
for f in PA.glob("*.parquet"):
    if not (PK / f.name).exists(): (PK / f.name).symlink_to(f.resolve())
