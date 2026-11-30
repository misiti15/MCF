"""TP1-REWORK-1130 data: the 09:30 SIP 1-minute bar (open = first print, VWAP, volume) and raw SIP daily bars (prior
close, ATR14, consolidated open) for every symbol-day the bench and the live re-score can touch.
Alpaca market-data GET only (historical bars): no orders, no account endpoints. Keys are read from the environment and
never written or logged. The locked block 2024-11-01..2025-02-28 is never requested (asserted).
Usage: python fetch_open.py OUT   ->  OUT/m930.parquet, OUT/daily.parquet.  Educational only - not financial advice."""
import json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, pyarrow.dataset as pads

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
TZ = "America/New_York"; LOCK = ("2024-11-01", "2025-02-28")
HIST, FRESH = Path("/home/user/MCF/data/cache_hist/1Min"), Path("/home/user/MCF/data/cache_fresh/1Min")
URL = "https://data.alpaca.markets/v2/stocks/bars"


def locked(d): return LOCK[0] <= d <= LOCK[1]


def get(params):
    q = URL + "?" + urllib.parse.urlencode(params)
    h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    for k in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(q, headers=h), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001 (retry on proxy resets / 429)
            err = type(e).__name__
            time.sleep(3 * (k + 1))
    raise RuntimeError(f"GET failed after retries ({err})")


def days(src):
    f = pads.field("__index_level_0__")
    b = pads.dataset(str(src / "SPY.parquet")).to_table(columns=["__index_level_0__"]).to_pandas()
    ix = pd.DatetimeIndex(b["__index_level_0__"] if "__index_level_0__" in b else b.index).tz_convert(TZ)
    return sorted(d for d in set(ix.date.astype(str)) if not locked(d))


def m930(job):
    d, syms = job
    assert not locked(d)
    a = pd.Timestamp(f"{d} 09:30", tz=TZ).tz_convert("UTC")
    rows, tok = [], None
    while True:
        p = dict(symbols=",".join(syms), timeframe="1Min", start=a.strftime("%Y-%m-%dT%H:%M:%SZ"),
                 end=(a + pd.Timedelta(seconds=59)).strftime("%Y-%m-%dT%H:%M:%SZ"), feed="sip", adjustment="raw", limit=10000)
        if tok: p["page_token"] = tok
        js = get(p)
        for s, bars in (js.get("bars") or {}).items():
            for b in bars:
                if pd.Timestamp(b["t"]) == a:
                    rows.append((s, d, b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw", 0.0), b.get("n", 0)))
        tok = js.get("next_page_token")
        if not tok: return rows


def daily(job):
    syms, lo, hi = job
    rows, tok = [], None
    while True:
        p = dict(symbols=",".join(syms), timeframe="1Day", start=lo, end=hi, feed="sip", adjustment="raw", limit=10000)
        if tok: p["page_token"] = tok
        js = get(p)
        for s, bars in (js.get("bars") or {}).items():
            for b in bars:
                d = pd.Timestamp(b["t"]).tz_convert(TZ).date().isoformat()
                if not locked(d):
                    rows.append((s, d, b["o"], b["h"], b["l"], b["c"], b["v"]))
        tok = js.get("next_page_token")
        if not tok: return rows


if __name__ == "__main__":
    hs = sorted(p.stem for p in HIST.glob("*.parquet")); fs = sorted(p.stem for p in FRESH.glob("*.parquet"))
    live = sorted(pd.read_csv(OUT / "live_symdays.csv").symbol.unique()) if (OUT / "live_symdays.csv").exists() else []
    dh = days(HIST); df_ = [d for d in days(FRESH) if d >= "2022-11-25"]
    jobs = []
    for d in dh:
        u = sorted(set(hs) | (set(live) if d >= "2026-09-20" else set()))
        jobs += [(d, u[i:i + 300]) for i in range(0, len(u), 300)]
    for d in df_:
        jobs += [(d, fs[i:i + 300]) for i in range(0, len(fs), 300)]
    lived = [d for d in pd.bdate_range("2026-11-05", "2026-11-27").date.astype(str) if d not in dh]
    for d in lived:
        jobs += [(d, live[i:i + 300]) for i in range(0, len(live), 300)]
    print(f"m930 jobs {len(jobs)} over {len(set(j[0] for j in jobs))} dates", flush=True)
    R = []
    with ThreadPoolExecutor(6) as ex:
        for i, r in enumerate(ex.map(m930, jobs)):
            R += r
            if i % 200 == 0: print(i, len(R), flush=True)
    m = pd.DataFrame(R, columns=["symbol", "date", "o930", "h930", "l930", "c930", "v930", "vw930", "n930"]).drop_duplicates(["symbol", "date"])
    assert not m.date.map(locked).any()
    m.to_parquet(OUT / "m930.parquet", index=False); print("m930 rows", len(m), flush=True)
    allsym = sorted(set(hs) | set(fs) | set(live))
    dj = [(allsym[i:i + 50], lo, hi) for i in range(0, len(allsym), 50)
          for lo, hi in (("2022-10-01", "2024-10-31"), ("2025-03-01", "2026-11-28"))]
    R = []
    with ThreadPoolExecutor(6) as ex:
        for r in ex.map(daily, dj):
            R += r
    dd = pd.DataFrame(R, columns=["symbol", "date", "od", "hd", "ld", "cd", "vd"]).drop_duplicates(["symbol", "date"])
    assert not dd.date.map(locked).any()
    dd.to_parquet(OUT / "daily.parquet", index=False); print("daily rows", len(dd))
    print("Educational only - not financial advice.")
