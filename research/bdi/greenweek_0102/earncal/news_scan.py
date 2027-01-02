"""Alpaca news GET scan (read-only): headlines announcing a future earnings-release date. Educational only - not financial advice."""
import os, re, json, time, sys, requests
h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
RX = re.compile(r"(earnings|results|quarter)", re.I)
RX2 = re.compile(r"\b(to (report|announce|release|host|hold|discuss|webcast|issue|publish)|schedul|sets? (the )?date|date for|announces? (date|timing)|conference call|will (report|announce|release|host)|earnings (date|call|release)|confirms?)\b", re.I)
start, end, out = sys.argv[1], sys.argv[2], sys.argv[3]
tok, n, k, pages = None, 0, 0, 0
with open(out, "w") as f:
    while True:
        p = dict(start=start, end=end, limit=50, sort="asc", include_content="false")
        if tok: p["page_token"] = tok
        for a in range(6):
            try:
                r = requests.get("https://data.alpaca.markets/v1beta1/news", headers=h, params=p, timeout=30)
                if r.status_code == 200: break
                time.sleep(5 * (a + 1))
            except Exception:
                time.sleep(5 * (a + 1))
        else:
            print("gave up", r.status_code); break
        j = r.json(); pages += 1
        for x in j.get("news", []):
            n += 1
            t = (x.get("headline") or "") + " | " + (x.get("summary") or "")
            if RX.search(t) and RX2.search(t):
                k += 1
                f.write(json.dumps(dict(id=x["id"], created=x["created_at"], symbols=x.get("symbols"), headline=x.get("headline"), summary=x.get("summary"), source=x.get("source"))) + "\n")
        tok = j.get("next_page_token")
        if pages % 100 == 0: print(pages, n, k, j["news"][-1]["created_at"] if j.get("news") else "", flush=True)
        if not tok: break
        time.sleep(0.31)
print("done", pages, n, k)
