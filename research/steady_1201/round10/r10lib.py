"""STEADY_1201 ROUND 10 shared library: concentration, market-neutral pairing, path exits and entry order type on the
round-9 "in play" universe.

Re-uses round 9 (r9lib: symbol list, daily bars, minute bars, quote_at; round-6 r6lib: costs and statistics) with
three changes, all about fetching:
  * every Alpaca GET is "patient" (30 s pause and retry after the round-9 retry budget is spent), and every bulk fetch
    writes resumable parts, so a rate-limit stop loses nothing (round 9 lost a CHECK quote run that way);
  * the opening activity is read from 15-minute bars 04:00-09:45 (premarket volume, 09:30-09:45 volume, the 09:30 open
    and the 09:45 price) instead of 1-minute bars; eligibility uses the 09:30-09:45 trade count (>= 150 trades) instead
    of ">= 10 traded minutes";
  * NBBO quotes are fetched on demand through a resumable cache keyed (date, sym, g) where g = minutes after 09:30 and
    the quote is the newest valid NBBO with timestamp <= g + 2 s (same quote_at definition as rounds 8-9).
Locked block 2024-11-01..2025-02-28 is never requested (asserted in every fetch path). Alpaca market-data GET only; no
orders; no secrets written. Educational only - not financial advice."""
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
os.environ.setdefault("R9DATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/r10data")
sys.path.insert(0, str(HERE.parent / "round9"))
import r9lib as L9  # noqa: E402

R6 = L9.R6
DATA = L9.DATA
TZ, LOCK, SEC, MINUTE, LAT = L9.TZ, L9.LOCK, L9.SEC, L9.MINUTE, L9.LAT
SPLITS = L9.SPLITS
DSEG = L9.DSEG
ETFS, SECTORS = L9.ETFS, L9.SECTORS
G5 = list(range(30, 381, 5)) + [385]          # 10:00, 10:05, ..., 15:50, 15:55: entry / exit-check grid
DEC = [30, 45, 60, 75, 90, 105, 120]           # decision times 10:00 .. 11:30 (every 15 min)
_get = L9.get


def patient_get(url, params):
    for att in range(40):
        try:
            return _get(url, params)
        except RuntimeError:
            time.sleep(30)
    raise RuntimeError(f"GET failed after patient retries {url}")


L9.get = patient_get
get = patient_get
sessions = L9.sessions
symbols = L9.symbols
assert_open = L9.assert_open
open_ns = L9.open_ns
pmap = L9.pmap
STATS = L9.STATS


def iso(ns):
    return L9.iso(ns)


# --------------------------------------------------------------------------------------------- opening activity
def open15(day, syms):
    """15-minute bars 04:00-09:45 ET for syms -> DataFrame(sym, pmv, v15, n15, o930, c15)."""
    assert_open(day)
    s = iso(pd.Timestamp(f"{day} 04:00", tz=TZ).tz_convert("UTC").value)
    e = iso(pd.Timestamp(f"{day} 09:45", tz=TZ).tz_convert("UTC").value - 1)
    t930 = pd.Timestamp(f"{day} 09:30", tz=TZ).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")

    def one(chunk):
        res = []; tok = None
        while True:
            p = {"symbols": ",".join(chunk), "timeframe": "15Min", "start": s, "end": e, "feed": "sip",
                 "limit": 10000, "adjustment": "split"}
            if tok:
                p["page_token"] = tok
            j = get("https://data.alpaca.markets/v2/stocks/bars", p)
            for sym, bl in (j.get("bars") or {}).items():
                for b in bl:
                    res.append((sym, b["t"][:19] + "Z", b["o"], b["c"], b["v"], b.get("n", 0)))
            tok = j.get("next_page_token")
            if not tok:
                return res
    rows = sum(pmap(one, [syms[i:i + 100] for i in range(0, len(syms), 100)], 16), [])
    D = pd.DataFrame(rows, columns=["sym", "t", "o", "c", "v", "n"])
    pm = D[D.t < t930].groupby("sym").v.sum()
    r = D[D.t == t930].set_index("sym")
    out = pd.DataFrame({"sym": syms})
    out["pmv"] = out.sym.map(pm).fillna(0.0)
    out["v15"] = out.sym.map(r.v); out["n15"] = out.sym.map(r.n)
    out["o930"] = out.sym.map(r.o); out["c15"] = out.sym.map(r.c)
    return out


# ----------------------------------------------------------------------------------------------- quote cache
class QuoteCache:
    """Resumable on-demand NBBO cache for one split. ensure(keys) fetches the missing (date, sym, g) quotes in 20k
    chunks, writing each chunk to R10DATA/qc_SPLIT/ before the next one starts."""

    def __init__(self, split):
        self.dir = DATA / f"qc_{split}"
        self.dir.mkdir(exist_ok=True)
        self.d = {}
        for f in sorted(self.dir.glob("*.parquet")):
            q = pd.read_parquet(f)
            self.d.update({(a, b, int(c)): (x, y) for a, b, c, x, y in zip(q.date, q.sym, q.g, q.bid, q.ask)})

    def ensure(self, keys, workers=64, B=20000):
        need = sorted({(d, s, int(g)) for d, s, g in keys} - set(self.d))
        if not need:
            return 0
        for d in sorted({k[0] for k in need}):
            assert_open(d)
        t0 = time.time()
        print(f"quote cache: fetching {len(need)}", flush=True)
        for i in range(0, len(need), B):
            ch = need[i:i + B]
            r = pmap(lambda x: L9.quote_at(x[1], open_ns(x[0]) + x[2] * MINUTE + LAT), ch, workers)
            f = self.dir / f"{int(time.time() * 1000)}_{i:08d}.parquet"
            pd.DataFrame([(d, s, g, b, a) for (d, s, g), (b, a) in zip(ch, r)],
                         columns=["date", "sym", "g", "bid", "ask"]).to_parquet(f)
            self.d.update({k: v for k, v in zip(ch, r)})
            print(f"  {i + len(ch)}/{len(need)} {STATS} {time.time() - t0:.0f}s", flush=True)
        return len(need)

    def get(self, d, s, g):
        return self.d.get((d, s, int(g)), (np.nan, np.nan))

    def arrays(self, dates, syms, gs):
        b = np.full(len(dates), np.nan); a = np.full(len(dates), np.nan)
        for i, k in enumerate(zip(dates, syms, gs)):
            x = self.d.get((k[0], k[1], int(k[2])))
            if x is not None:
                b[i], a[i] = x
        return b, a


# -------------------------------------------------------------------------------------------------- tick data
def trades_window(sym, t0_ns, t1_ns):
    """all SIP trades with t0 < t <= t1 -> (t_ns array, price array, size array)."""
    d = pd.Timestamp(int(t0_ns), tz="UTC").tz_convert(TZ).strftime("%Y-%m-%d")
    assert_open(d)
    T, P, S = [], [], []; tok = None
    while True:
        p = {"start": iso(t0_ns + 1), "end": iso(t1_ns), "limit": 10000, "feed": "sip"}
        if tok:
            p["page_token"] = tok
        j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/trades", p)
        for x in j.get("trades") or []:
            T.append(np.datetime64(x["t"][:26].rstrip("Z"), "ns").astype(np.int64)); P.append(x["p"]); S.append(x["s"])
        tok = j.get("next_page_token")
        if not tok:
            break
    return np.array(T, np.int64), np.array(P, float), np.array(S, float)


def quotes_window(sym, t0_ns, t1_ns, limit=10000):
    """valid NBBO quotes with t0 < t <= t1 -> (t_ns, bid, ask, bid size, ask size); one page (enough for 90 s)."""
    d = pd.Timestamp(int(t0_ns), tz="UTC").tz_convert(TZ).strftime("%Y-%m-%d")
    assert_open(d)
    j = get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
            {"start": iso(t0_ns + 1), "end": iso(t1_ns), "limit": limit, "feed": "sip"})
    rows = [(np.datetime64(q["t"][:26].rstrip("Z"), "ns").astype(np.int64), q["bp"], q["ap"], q["bs"], q["as"])
            for q in j.get("quotes") or [] if q["bp"] > 0 and q["ap"] > q["bp"]]
    if not rows:
        return (np.zeros(0, np.int64),) + (np.zeros(0),) * 4
    a = np.array(rows, dtype=float)
    return a[:, 0].astype(np.int64), a[:, 1], a[:, 2], a[:, 3], a[:, 4]


# --------------------------------------------------------------------------------------------------- costs
def nonspread(px, w, side):
    return R6.nonspread(px, w, side)


def bterm(px):
    return R6.bterm(px)
