"""WB-TOP25-1216: GET-only Alpaca SIP 1-minute bars (split-adjusted, RTH) for a symbol list over one or more date
ranges, with research/history2y/download.py's own request helper (_get: backoff on 429/5xx) and mcf.data.bars
normalize/rth (same format as data/cache_hist: America/New_York index = bar start). One process, a few I/O threads
(memory rule: <= 2 worker processes). Locked block 2024-11-01..2025-02-28 is never requested.
Usage: cwd = engine root; python fetch_new.py OUTDIR SYMFILE START:END[,START:END...] [threads] [DAYS.parquet]
(END exclusive). DAYS.parquet (symbol, date): keep only those sessions of each symbol (disk: the 2-year scoring walk
needs bars only on the symbol-days with raw hits; symbols absent from DAYS keep every session). Keys from env, never logged. Educational only - not financial advice."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
sys.path.insert(0, str(Path.cwd()))
from research.history2y.download import _get  # noqa
from mcf.data.bars import normalize, rth  # noqa

LOCK = ("2024-11-01", "2025-03-01")


KEEP = {}
# WB-QUEUE-1222: optional global request limiter (FETCH_RPM requests per minute across all threads) so the pull can run
# before 16:05 ET under the shared-key budget (~60/min); unset = no limit (after 16:05 ET).
import threading
_RPM = float(os.environ.get("FETCH_RPM", "0") or 0)
_LK = threading.Lock(); _NEXT = [0.0]


def _pace():
    if _RPM <= 0:
        return
    with _LK:
        now = time.time(); t = max(now, _NEXT[0]); _NEXT[0] = t + 60.0 / _RPM
    if t > now:
        time.sleep(t - now)


def fetch(sym, out, ranges):
    p = out / f"{sym}.parquet"
    if p.exists():
        return sym, "skip", 0
    s = requests.Session()
    s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    ts, o, h, l, c, v = [], [], [], [], [], []
    try:
        for a, b in ranges:
            assert b <= LOCK[0] or a >= LOCK[1], "locked block never requested"
            prm = {"symbols": sym, "timeframe": "1Min", "start": a + "T00:00:00Z", "end": b + "T00:00:00Z", "feed": "sip",
                   "adjustment": "split", "limit": 10000}
            while True:
                _pace()
                j = _get(s, prm)
                bars = (j.get("bars") or {}).get(sym, [])
                ts += [x["t"] for x in bars]; o += [x["o"] for x in bars]; h += [x["h"] for x in bars]
                l += [x["l"] for x in bars]; c += [x["c"] for x in bars]; v += [x["v"] for x in bars]
                tok = j.get("next_page_token")
                if not tok:
                    break
                prm["page_token"] = tok
    except Exception as e:  # noqa
        return sym, "failed " + type(e).__name__, 0
    if not ts:
        return sym, "empty", 0
    df = pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": v}, index=pd.DatetimeIndex(pd.to_datetime(ts, utc=True)))
    df = rth(normalize(df))
    df = df[~df.index.duplicated()].sort_index()
    if sym in KEEP:
        df = df[pd.Index(df.index.date.astype(str)).isin(KEEP[sym])]
        if not len(df):
            return sym, "no kept days", 0
    df = df.astype({"open": "float32", "high": "float32", "low": "float32", "close": "float32", "volume": "float32"})
    tmp = p.with_suffix(".tmp")
    df.to_parquet(tmp, compression="zstd"); tmp.replace(p)
    return sym, "ok", len(df)


if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    syms = Path(sys.argv[2]).read_text().split()
    ranges = [tuple(r.split(":")) for r in sys.argv[3].split(",")]
    th = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    if len(sys.argv) > 5:
        d = pd.read_parquet(sys.argv[5])
        KEEP.update({s: set(g.astype(str)) for s, g in d.groupby("symbol").date})
    t0 = time.time(); bad = []
    with ThreadPoolExecutor(th) as ex:
        for i, (sym, st, n) in enumerate(ex.map(lambda s: fetch(s, out, ranges), syms)):
            if st not in ("ok", "skip"):
                bad.append(f"{sym} {st}")
            if i % 100 == 0:
                print(i, sym, st, n, round(time.time() - t0), flush=True)
    (out / "failed.txt").write_text("\n".join(bad) + ("\n" if bad else ""))
    print("done", len(syms), "bad", len(bad), bad[:20], round(time.time() - t0), flush=True)
