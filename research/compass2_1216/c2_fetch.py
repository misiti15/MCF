"""COMPASS2 step 0: GET-only Alpaca market-data fetch (SIP, raw) for the Compass recompute. Keys from env, never printed.
  1-min bars: SPY QQQ IWM (VWAP, turn timing).  15-min bars: the 200 Hunch names + 11 SPDR sectors (breadth_open at
  15-min marks: the close of the 15-min bar that starts at T-15 = the last 1-min close before T, open = 09:30 open).
Windows: 2024-09-03..2024-10-31 and 2025-03-01..<end>. The rule-19 locked block 2024-11-01..2025-02-28 is never requested.
    python c2_fetch.py <outdir> <end YYYY-MM-DD>
Educational only - not financial advice."""
import os, sys, time
from pathlib import Path
import pandas as pd, requests

ROOT = Path(__file__).resolve().parents[2]
URL = "https://data.alpaca.markets/v2/stocks/bars"
OUT = Path(sys.argv[1]); END = sys.argv[2]
WINS = [("2024-09-03", "2024-10-31"), ("2025-03-01", END)]
U = [ln.split()[0] for ln in (ROOT / "research/hunch/universe200.txt").read_text().splitlines() if ln.strip() and not ln.startswith("#")]
SEC = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC"]
def chunks(a, b, months=3):
    out, lo = [], pd.Timestamp(a)
    while lo <= pd.Timestamp(b):
        hi = min(lo + pd.DateOffset(months=months) - pd.Timedelta(days=1), pd.Timestamp(b))
        out.append((str(lo.date()), str(hi.date()))); lo = hi + pd.Timedelta(days=1)
    return out


s = requests.Session(); s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})


def get(syms, tf, a, b):
    params = {"symbols": ",".join(syms), "timeframe": tf, "start": f"{a}T13:00:00Z", "end": f"{b}T21:30:00Z", "feed": "sip",
              "adjustment": "raw", "limit": 10000}
    rows = []
    while True:
        for k in range(8):
            r = s.get(URL, params=params, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(2 ** k); continue
            r.raise_for_status(); break
        j = r.json()
        for sym, v in (j.get("bars") or {}).items():
            for x in v:
                x["S"] = sym
            rows += v
        tok = j.get("next_page_token")
        if not tok:
            break
        params["page_token"] = tok
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    df["ts"] = pd.to_datetime(df.t, utc=True).dt.tz_convert("America/New_York")
    df = df.rename(columns=dict(o="open", h="high", l="low", c="close", v="volume", S="symbol"))
    m = df.ts.dt.hour * 60 + df.ts.dt.minute
    df = df[(m >= 570) & (m < 960)]
    return df[["symbol", "ts", "open", "high", "low", "close", "volume", "vw"]]


def run(tag, syms, tf, step):
    """Requests run on 4 threads of this one process over quarter-sized date chunks (page latency, not CPU, binds)."""
    from concurrent.futures import ThreadPoolExecutor
    p = OUT / f"{tag}.parquet"
    if p.exists():
        return
    jobs = []
    for a, b in WINS:
        for lo, hi in chunks(a, b):
            for i in range(0, len(syms), step):
                jobs.append((syms[i:i + step], lo, hi))
    def one(j):
        x = get(j[0], tf, j[1], j[2]); print(tag, j[1], j[0][0], len(x), flush=True); return x
    with ThreadPoolExecutor(4) as ex:
        parts = list(ex.map(one, jobs))
    df = pd.concat(parts, ignore_index=True)
    d = df.ts.dt.strftime("%Y-%m-%d")
    assert not ((d >= "2024-11-01") & (d <= "2025-02-28")).any()
    df.to_parquet(p)


OUT.mkdir(parents=True, exist_ok=True)
run("idx1m", ["SPY", "QQQ", "IWM"], "1Min", 3)
run("names15", sorted(set(U + SEC)), "15Min", 25)
