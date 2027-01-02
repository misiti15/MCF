"""GW18: Alpaca news GET (read-only) for the symbols traded 12-02..12-31: every headline that reads like an earnings
RELEASE (results reported), 2026-11-24..2027-01-02. Keys from env, never printed.
Usage: python news_scan.py SYMS.txt OUT.jsonl. Educational only - not financial advice."""
import os, re, json, sys, time, requests
h = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
# same regex as the live fallback (mcf/data/earnings.py NEWS_RX) ...
LIVE = re.compile(r"\b(earnings|quarterly results|Q[1-4] (?:20\d\d )?results|reports? (?:first|second|third|fourth)[- ]quarter)\b", re.I)
# ... and a stricter "results are out" pattern (announcements of a future date excluded)
REL = re.compile(r"\b(reports?|reported|posts?|announces?|delivers?|beats?|miss(es)?|tops?)\b.*\b(results|earnings|EPS|revenue|quarter)\b|\bQ[1-4]\b.*\b(EPS|earnings|results)\b", re.I)
FUT = re.compile(r"\b(to (report|announce|release|host)|will (report|announce|release)|schedul|conference call|date for|webcast)\b", re.I)
syms = open(sys.argv[1]).read().split()
with open(sys.argv[2], "w") as f:
    for i in range(0, len(syms), 40):
        tok = None
        while True:
            p = dict(symbols=",".join(syms[i:i + 40]), start="2026-11-24T00:00:00Z", end="2027-01-02T23:59:59Z", limit=50,
                     include_content="false")
            if tok: p["page_token"] = tok
            for a in range(5):
                try:
                    r = requests.get("https://data.alpaca.markets/v1beta1/news", headers=h, params=p, timeout=30)
                    if r.status_code == 200: break
                except Exception:
                    pass
                time.sleep(3 * (a + 1))
            j = r.json()
            for x in j.get("news", []):
                hl = x.get("headline") or ""
                if LIVE.search(hl) or REL.search(hl):
                    f.write(json.dumps(dict(created=x["created_at"], symbols=x.get("symbols"), headline=hl,
                                            live_rx=bool(LIVE.search(hl)), release=bool(REL.search(hl)) and not FUT.search(hl))) + "\n")
            tok = j.get("next_page_token")
            if not tok: break
            time.sleep(0.31)
        print(i, flush=True) if i % 400 == 0 else None
