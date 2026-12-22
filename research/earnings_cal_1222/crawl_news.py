"""earnings_cal_1222 step 1: crawl the Alpaca news feed (GET only, data.alpaca.markets/v1beta1/news) for the MCF universe.
The feed (source fiscal.ai) starts 2026-04-29 in this account, so that is the dataset's first day.
Rate: <= ~40 requests/min before 16:05 ET (live trading shares the keys), <= ~120/min after. Resumable per symbol chunk.
    python research/earnings_cal_1222/crawl_news.py <universe.csv> <outdir>
Writes <outdir>/news_<chunk>.jsonl (id, created_at, symbols, headline, source). Keys from env, never printed.
Educational only - not financial advice."""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests

URL = "https://data.alpaca.markets/v1beta1/news"
START, END = "2026-04-29T00:00:00Z", "2026-12-22T23:59:59Z"
ET = ZoneInfo("America/New_York")
CHUNK = 200


def pause():
    now = datetime.now(ET)
    after = now.hour > 16 or (now.hour == 16 and now.minute >= 5) or now.hour < 7
    time.sleep(0.5 if after else 1.5)


def main():
    uni = pd.read_csv(sys.argv[1])
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    syms = sorted(set(uni.symbol.dropna().astype(str)))
    H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    s = requests.Session(); s.headers.update(H)
    nreq = 0
    for k in range(0, len(syms), CHUNK):
        f = out / f"news_{k // CHUNK:03d}.jsonl"
        if (out / f"news_{k // CHUNK:03d}.done").exists():
            continue
        p = {"symbols": ",".join(syms[k:k + CHUNK]), "start": START, "end": END, "limit": 50, "sort": "asc",
             "include_content": "false"}
        rows = []
        while True:
            for attempt in range(8):
                try:
                    r = s.get(URL, params=p, timeout=60)
                    if r.status_code == 429:
                        time.sleep(30 * (attempt + 1)); continue
                    r.raise_for_status(); break
                except requests.RequestException:
                    time.sleep(10 * (attempt + 1))
            else:
                raise SystemExit(f"chunk {k}: failed after retries")
            j = r.json(); nreq += 1
            rows += [{"id": n["id"], "created_at": n["created_at"], "symbols": n["symbols"], "headline": n["headline"],
                      "source": n.get("source")} for n in j.get("news", [])]
            tok = j.get("next_page_token")
            pause()
            if not tok:
                break
            p["page_token"] = tok
        with f.open("w") as fh:
            for x in rows:
                fh.write(json.dumps(x) + "\n")
        (out / f"news_{k // CHUNK:03d}.done").touch()
        print(f"chunk {k // CHUNK} ({k}..{k + CHUNK}): {len(rows)} articles, {nreq} requests so far, {datetime.now(ET):%H:%M}", flush=True)


if __name__ == "__main__":
    main()
