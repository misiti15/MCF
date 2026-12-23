import os, json, urllib.request, urllib.parse
out=[]; tok=None
while True:
    q={"symbols":"SPY","timeframe":"1Min","start":"2026-10-06T13:00:00Z","end":"2026-12-22T00:00:00Z","limit":"10000","feed":os.environ.get("ALPACA_DATA_FEED","iex"),"adjustment":"raw"}
    if tok: q["page_token"]=tok
    req=urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?"+urllib.parse.urlencode(q),
        headers={"APCA-API-KEY-ID":os.environ["ALPACA_API_KEY"],"APCA-API-SECRET-KEY":os.environ["ALPACA_SECRET_KEY"]})
    d=json.load(urllib.request.urlopen(req,timeout=60))
    out+= [(b["t"],b["c"]) for b in d["bars"].get("SPY",[])]
    tok=d.get("next_page_token")
    if not tok: break
with open("spy_1m.csv","w") as f:
    f.write("t,c\n"); [f.write(f"{t},{c}\n") for t,c in out]
print(len(out))
