#!/usr/bin/env python3
"""KH-02 skeptic (look-ahead / timestamps): availability-lag poller.  Educational only - not financial advice.
GET-only: polls the newest items of the Alpaca news API every 15 s (4 requests / minute) and records the wall
clock at which each id is first seen, to measure first_seen - created_at.  Keys from env, never printed/written.
Usage: skeptic_leak_poll.py OUT.jsonl MINUTES"""
import datetime as dt, json, os, sys, time, urllib.parse, urllib.request
out, minutes = sys.argv[1], float(sys.argv[2])
hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
seen = set(); t_end = time.time() + minutes * 60; first = True
while time.time() < t_end:
    now = dt.datetime.now(dt.timezone.utc)
    q = {"limit": 50, "sort": "desc", "include_content": "false",
         "start": (now - dt.timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        j = json.load(urllib.request.urlopen(urllib.request.Request(
            "https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q), headers=hdr), timeout=30))
        seen_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(out, "a") as fh:
            for n in j.get("news", []):
                if n["id"] in seen:
                    continue
                seen.add(n["id"])
                fh.write(json.dumps({"id": n["id"], "created_at": n["created_at"], "updated_at": n.get("updated_at"),
                                     "first_seen": seen_at, "baseline": first, "source": n.get("source"),
                                     "symbols": n.get("symbols"), "url": n.get("url")}) + "\n")
        first = False
    except Exception as e:
        with open(out + ".err", "a") as fh:
            fh.write(f"{dt.datetime.now(dt.timezone.utc):%H:%M:%S} {type(e).__name__}\n")
    time.sleep(15)
