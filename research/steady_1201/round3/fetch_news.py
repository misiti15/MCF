"""ROUND 3 (B) news: Alpaca news API (GET /v1beta1/news; headline, symbols, created_at, source; no content) for the
month's point-in-time group A+B universe (80 names) (../neutral/out/universe_monthly.csv), window 11:00-16:00 UTC per weekday
(covers 07:00-11:00 ET in EST and EDT), 2026-04-29..2026-11-27 (the account's news history starts 2026-04-29: probed, none earlier); the locked block 2024-11-01..2025-02-28 is never requested.
Keys from env, never printed.  python -I fetch_news.py <out.tsv.gz>   Educational only - not financial advice."""
import os, sys, json, gzip, time, urllib.request, urllib.parse, datetime as dt
import pandas as pd
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
U = pd.read_csv(os.path.dirname(os.path.abspath(__file__)) + "/../neutral/out/universe_monthly.csv")
U = U.groupby("month").sym.apply(list).to_dict()


def get(q):
    url = "https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q)
    for a in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))
        except Exception:
            time.sleep(2 ** (a + 1))
    raise RuntimeError("fetch failed")


with gzip.open(sys.argv[1], "wt") as f:
    f.write("id\tcreated_at\tsource\tsymbols\theadline\n"); n = 0
    d = dt.date(2026, 4, 29)
    while d <= dt.date(2026, 11, 27):
        ds = str(d)
        if d.weekday() < 5 and not ("2024-11-01" <= ds <= "2025-02-28") and ds[:7] in U:
            tok = None
            while True:
                q = {"start": f"{d}T11:00:00Z", "end": f"{d}T16:00:00Z", "limit": 50, "sort": "asc",
                     "include_content": "false", "symbols": ",".join(U[ds[:7]])}
                if tok:
                    q["page_token"] = tok
                j = get(q)
                for i in j["news"]:
                    h = i["headline"].replace("\t", " ").replace("\n", " ")
                    f.write(f"{i['id']}\t{i['created_at']}\t{i['source']}\t{'|'.join(i['symbols'])}\t{h}\n"); n += 1
                tok = j.get("next_page_token")
                if not tok:
                    break
            if d.day == 1 or d.weekday() == 0:
                print(d, n, flush=True)
        d += dt.timedelta(days=1)
print("done", n)
