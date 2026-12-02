"""STEADY_1201 forward news logger. Fetches one ET calendar day of Alpaca news headlines (GET /v1beta1/news, no
article content) for the liquid universe (round4 out/universe.json: 300 stocks + index/sector/cross-asset ETFs) and
appends the new ones (de-duplicated by news id) to research/steady_1201/newslog/data/news_YYYY-MM-DD.csv, so future
news-drift tests have a real point-in-time history (created_at and the time we first saw it, fetched_at).
Read-only market-data GET; keys from ALPACA_API_KEY / ALPACA_SECRET_KEY, never printed or written.
Usage: python research/steady_1201/newslog/log_news.py [YYYY-MM-DD]   (default: today, ET). Safe to re-run any time.
Educational only - not financial advice."""
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ET = ZoneInfo("America/New_York")
LOCK = ("2024-11-01", "2025-02-28")
COLS = ["id", "created_at", "updated_at", "fetched_at", "source", "author", "symbols", "headline", "url"]


def universe():
    u = json.load(open(os.path.join(HERE, "../round4/out/universe.json")))
    return sorted(set(u["stocks"] + u["index"] + u["sectors"] + u["xasset"]))


def get(q, hdr):
    url = "https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q)
    for a in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=60))
        except Exception as e:
            err = type(e).__name__
            time.sleep(2 ** (a + 1))
    raise RuntimeError(f"news fetch failed ({err})")


def main():
    day = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.now(ET).date()
    assert not (LOCK[0] <= str(day) <= LOCK[1]), "locked research block"
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
    start = dt.datetime.combine(day, dt.time(0, 0), ET).astimezone(dt.timezone.utc)
    end = min(start + dt.timedelta(days=1), dt.datetime.now(dt.timezone.utc))
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    path = os.path.join(HERE, "data", f"news_{day}.csv")
    seen = set()
    if os.path.exists(path):
        with open(path, newline="") as f:
            seen = {r["id"] for r in csv.DictReader(f)}
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    syms = universe(); rows = []
    for i in range(0, len(syms), 50):
        tok = None
        while True:
            q = {"start": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": end.strftime("%Y-%m-%dT%H:%M:%SZ"), "limit": 50,
                 "sort": "asc", "include_content": "false", "symbols": ",".join(syms[i:i + 50])}
            if tok:
                q["page_token"] = tok
            j = get(q, hdr)
            for n in j.get("news", []):
                k = str(n["id"])
                if k in seen:
                    continue
                seen.add(k)
                rows.append({"id": k, "created_at": n.get("created_at", ""), "updated_at": n.get("updated_at", ""),
                             "fetched_at": now, "source": n.get("source", ""), "author": (n.get("author") or "").replace("\n", " "),
                             "symbols": "|".join(n.get("symbols", [])), "headline": (n.get("headline") or "").replace("\n", " "),
                             "url": n.get("url", "")})
            tok = j.get("next_page_token")
            if not tok:
                break
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        if new:
            w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["created_at"]))
    print(f"{day}: +{len(rows)} headlines -> {os.path.relpath(path)} ({len(seen)} total)")


if __name__ == "__main__":
    main()
