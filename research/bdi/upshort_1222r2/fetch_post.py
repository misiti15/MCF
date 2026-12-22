"""upshort_1222r2: the 15:00-15:55 5-minute bars the lab frames leave out (frames stop at the 15:00 decision bar), so
the A1 "hold to 15:55 with a 1R stop" exit can be scored. Alpaca GET only (feed sip, adjustment split, as the frames).
Dates = open lab sessions only (lib.daily() never returns the locked block 2024-11-01..2025-02-28); symbols per date =
names with adv20 >= $90M that day (the scored universe uses >= $95M).
    python research/bdi/upshort_1222r2/fetch_post.py <scratch>   -> <scratch>/post1500.parquet
Educational only - not financial advice. Keys from ALPACA_API_KEY / ALPACA_SECRET_KEY (never logged).
"""
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

ROOT = Path("/home/user/MCF")
sys.path.insert(0, str(ROOT))
from research.history2y import lib  # noqa: E402

S = Path(sys.argv[1])
URL = "https://data.alpaca.markets/v2/stocks/bars"
LOCK = ("2024-11-01", "2025-02-28")


def one(args):
    date, syms = args
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    rows = []
    for i in range(0, len(syms), 150):
        params = {"symbols": ",".join(syms[i:i + 150]), "timeframe": "5Min", "start": f"{date}T15:00:00-05:00",
                  "end": f"{date}T15:50:00-05:00", "feed": "sip", "adjustment": "split", "limit": 10000}
        # the offset is fixed below per date (EST/EDT) by building the window in New York time
        st = pd.Timestamp(f"{date} 15:00", tz="America/New_York"); en = pd.Timestamp(f"{date} 15:50", tz="America/New_York")
        params["start"], params["end"] = st.isoformat(), en.isoformat()
        wait = 1.0
        while True:
            try:
                r = sess.get(URL, params=params, timeout=60)
            except requests.RequestException:
                time.sleep(wait); wait = min(wait * 2, 60); continue
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(wait); wait = min(wait * 2, 60); continue
            r.raise_for_status()
            j = r.json()
            for s, bars in (j.get("bars") or {}).items():
                rows += [(s, date, b["t"], b["h"], b["l"], b["c"]) for b in bars]
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
    return rows


def main():
    d = lib.daily()
    d = d[d.adv20 >= 90e6]
    ds_ = d.date.astype(str)
    assert not ((ds_ >= LOCK[0]) & (ds_ <= LOCK[1])).any()
    jobs = [(str(k), sorted(g.symbol)) for k, g in d.groupby("date")]
    out = []
    with ThreadPoolExecutor(4) as ex:
        for n, rows in enumerate(ex.map(one, jobs)):
            out += rows
            if n % 25 == 0:
                print(n, len(jobs), len(out), flush=True)
    x = pd.DataFrame(out, columns=["symbol", "date", "t", "high", "low", "close"])
    t = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York")
    x["tod"] = ((t + pd.Timedelta(minutes=5)).dt.hour * 100 + (t + pd.Timedelta(minutes=5)).dt.minute).astype(int)
    x.drop(columns="t").to_parquet(S / "post1500.parquet")
    print("done", len(x))


if __name__ == "__main__":
    main()
