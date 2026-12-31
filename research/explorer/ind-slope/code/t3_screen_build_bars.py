"""I9 / T3 2-year screen, FALLBACK ONLY: fetch the 1-min bars the screen needs when the coordinator's full pull (BARS1 = ../../ind-vwap/code/fetch.py OUTDIR 2025-03-03 LAST) is not
available. If BARS1 exists and covers 2025-12-01..2026-09-15, DO NOT RUN THIS: the screen then needs 0 requests.
Alpaca GET only (market-data bars endpoint; never an order endpoint), keys from env ALPACA_API_KEY / ALPACA_SECRET_KEY, never printed or written. 1-min SIP bars, split-adjusted, for
Hunch's 200 names over the two screen blocks (2025-12-01..2026-03-31 = 83 sessions, 2026-07-01..2026-09-15 = 53 sessions) -> OUTDIR/<SYMBOL>.parquet in fetch.py's layout (09:30..15:59 kept).
usage: t3_screen_build_bars.py OUTDIR          env RPM (default 150, never above 180), MAXREQ (hard cap on requests incl. retries, default 3200), MCF_ROOT
REFUSES to start, and stops between requests, inside 09:25-16:05 ET on weekdays. One thread, throttled. Resumable: a symbol with a file is skipped; finished blocks of an unfinished
symbol are kept in OUTDIR/part/. Expected: at most 14 pages per name (extended-hours minutes are returned and dropped) = at most about 2,800 requests, about 15-20 minutes at 150 a minute.
The locked block 2024-11-01..2025-02-28 is never requested. Scores 0 configurations. Educational only - not financial advice."""
import os, sys, time
from pathlib import Path
import pandas as pd, requests
ROOT = Path(os.environ.get("MCF_ROOT", "/home/user/MCF")); OUT = Path(sys.argv[1]); NY = "America/New_York"
WIN = [("2025-12-01", "2026-03-31"), ("2026-07-01", "2026-09-15")]; assert all(a > "2025-02-28" for a, _ in WIN), "locked block"
RPM = min(float(os.environ.get("RPM", "150")), 180.0); MAXREQ = int(os.environ.get("MAXREQ", "3200")); GAP = 60 / RPM; n_req, last = 0, 0.0


def closed():
    now = pd.Timestamp.now(tz=NY); return now.dayofweek > 4 or not (565 <= now.hour * 60 + now.minute <= 965)


def get(sess, H, p):
    global n_req, last
    for a in range(5):
        assert closed(), "market hours (09:25-16:05 ET): no bulk pull; run again after 16:05 ET (resumable)"
        assert n_req < MAXREQ, f"hard request cap {MAXREQ} reached: stopped (resumable)"
        w = last + GAP - time.time()
        if w > 0: time.sleep(w)
        last = time.time(); n_req += 1
        try:
            r = sess.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, p["symbols"], flush=True)
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(5 * (a + 1))
    raise RuntimeError("gave up")


def one(sess, H, s):
    f = OUT / f"{s}.parquet"
    if f.exists(): return
    parts = []
    for a, z in WIN:
        pf = OUT / "part" / f"{s}_{a}.parquet"
        if not pf.exists():
            t0, t1 = (pd.Timestamp(d, tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for d in (a + " 09:30", z + " 16:00")); tok, rows = None, []
            while True:
                p = dict(symbols=s, timeframe="1Min", start=t0, end=t1, limit=10000, adjustment="split", feed="sip")
                if tok: p["page_token"] = tok
                j = get(sess, H, p); b = pd.DataFrame((j.get("bars") or {}).get(s) or [])
                if len(b):
                    t = pd.to_datetime(b["t"], utc=True).dt.tz_convert(NY); m = t.dt.hour * 60 + t.dt.minute; k = ((m >= 570) & (m < 960)).to_numpy()
                    d = b.loc[k, ["o", "h", "l", "c", "v"]].astype("float32"); d["v"] = b.loc[k, "v"].astype("float64"); d.columns = ["open", "high", "low", "close", "volume"]; d.index = pd.DatetimeIndex(t[k], name="t"); rows.append(d)
                tok = j.get("next_page_token")
                if not tok: break
            d = pd.concat(rows) if rows else pd.DataFrame(columns=["open", "high", "low", "close", "volume"], index=pd.DatetimeIndex([], tz=NY, name="t")); d.to_parquet(pf.with_suffix(".tmp")); pf.with_suffix(".tmp").rename(pf)
        parts.append(pd.read_parquet(pf))
    d = pd.concat([p for p in parts if len(p)]) if any(len(p) for p in parts) else None
    if d is not None: d.to_parquet(f.with_suffix(".tmp")); f.with_suffix(".tmp").rename(f)
    for a, _ in WIN: (OUT / "part" / f"{s}_{a}.parquet").unlink()
    print(s, 0 if d is None else len(d), "bars | requests so far", n_req, flush=True)


if __name__ == "__main__":
    assert closed(), "market hours (09:25-16:05 ET): no bulk pull; run after 16:05 ET"
    H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; (OUT / "part").mkdir(parents=True, exist_ok=True); t0 = time.time(); sess = requests.Session()
    for s in [x for x in (l.split("#")[0].strip() for l in open(ROOT / "research/hunch/universe200.txt")) if x]: one(sess, H, s)
    print("DONE", len(list(OUT.glob("*.parquet"))), "files,", n_req, "requests in", round(time.time() - t0), "s | CONFIGS scored: 0")
