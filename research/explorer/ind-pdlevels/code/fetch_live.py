"""I16 / T3 Live: 1-min SIP bars 09:30 .. 16:00 for every TRADED symbol-day (closed Live trades, run kind 'paper', Graveyard included) whose symbol is not among Hunch's 200
names already on disk (BARS1). Alpaca GET only, keys from the environment (never printed or written), one request at a time, at most ~70 requests a minute.
Copied from ../../ind-bb/code/fetch_live.py (I14; itself I12's / I1's). The SQL reads symbol and date only: no R, no prices.
[I16 change] the DAILY bars (1Day, SIP) 2026-08-20..2026-12-31 for EVERY traded symbol (the 200 names included) keep high, low and close: they give the prior-day high / low and the
14-day ATR as the live code reads them (mcf/data/priors.py: split-adjusted daily bars before the session). Pulled once split-adjusted (-> OUTDIR/../daily_split.parquet) and once raw
(-> daily.parquet; raw / adjusted of a day = the split factor still to come after it, used to drop symbol-days changed by a later split). 2026 dates only: the locked block is never requested.
The prior session's minute bars (env MODE=prev) are NOT needed for the planned form (daily-bar levels); the mode is kept for the fallback only.
usage: fetch_live.py JOURNAL_DIR BARS1 OUTDIR        one parquet per session in OUTDIR; prints DONE at the end.      Educational only - not financial advice."""
import glob, os, sqlite3, sys, time
from pathlib import Path
import pandas as pd, requests
J, B1, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True); A, Z = "2026-10-06", "2026-12-31"
now = pd.Timestamp.now(tz="America/New_York"); HOL = {"2027-01-01"}
assert now.dayofweek > 4 or str(now.date()) in HOL or not (565 <= now.hour * 60 + now.minute <= 965), "market hours"
sd = pd.concat([pd.read_sql("select distinct t.symbol, substr(t.date,1,10) as date from trades t join runs r on r.id=t.run_id where r.kind='paper' and t.exit_time is not null", sqlite3.connect(f"file:{f}?mode=ro", uri=True))
                for f in glob.glob(J + "/*.db") + glob.glob(J + "/graveyard/*.db")]).drop_duplicates()
ALLSYM = sorted(sd[sd.date.between(A, Z)].symbol.unique())
have = {p.stem for p in B1.glob("*.parquet")}; sd = sd[sd.date.between(A, Z) & ~sd.symbol.isin(have)]
if os.environ.get("MODE") == "prev":          # [I14 addition] the session BEFORE each traded day (warm-up of Hunch's bar sigma and 3-min ATR, which carry over from earlier bars), where not already a traded day
    cal = sorted(set(pd.read_parquet(B1 / "SPY.parquet", columns=["close"]).index.strftime("%Y-%m-%d"))); prv = dict(zip(cal[1:], cal[:-1])); tr = set(zip(sd.symbol, sd.date))
    sd = sd.assign(date=sd.date.map(prv)); sd = sd[[k not in tr for k in zip(sd.symbol, sd.date)]].drop_duplicates(); assert sd.date.min() > "2026-09-01"; ALLSYM = []
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; last = [0.0]; nreq = [0]
def get(p, url="https://data.alpaca.markets/v2/stocks/bars"):
    for a in range(8):
        w = last[0] + 0.86 - time.time()
        if w > 0: time.sleep(w)
        last[0] = time.time(); nreq[0] += 1
        try:
            r = requests.get(url, params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, flush=True)
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(5 * (a + 1))
    raise RuntimeError("gave up")
def day(d):
    f = OUT / f"{d}.parquet"
    if f.exists(): return
    syms, out = sorted(sd[sd.date == d].symbol), []
    a = pd.Timestamp(d + " 09:30", tz="America/New_York").tz_convert("UTC"); z = a + pd.Timedelta(minutes=389)
    for i in range(0, len(syms), 60):
        tok = None
        while True:
            p = dict(symbols=",".join(syms[i:i + 60]), timeframe="1Min", start=a.isoformat(), end=z.isoformat(), limit=10000, adjustment="raw", feed="sip")
            if tok: p["page_token"] = tok
            j = get(p)
            for s, b in (j.get("bars") or {}).items():
                x = pd.DataFrame(b)[["t", "o", "h", "l", "c", "v"]]; x.insert(0, "symbol", s); out.append(x)
            tok = j.get("next_page_token")
            if not tok: break
    x = pd.concat(out) if out else pd.DataFrame(columns=["symbol", "t", "o", "h", "l", "c", "v"]); x["t"] = pd.to_datetime(x.t, utc=True).dt.tz_convert("America/New_York")
    x.to_parquet(f); print(d, len(syms), "symbols asked,", x.symbol.nunique(), "with bars,", len(x), "bars, requests so far", nreq[0], flush=True)
print(len(sd), "symbol-days outside the", len(have), "names on disk;", sd.symbol.nunique(), "symbols,", sd.date.nunique(), "sessions", flush=True)
for d in sorted(sd.date.unique()): day(d)
def daily(adj, name):
    f = OUT.parent / name
    if f.exists() or not ALLSYM: return
    out = []
    for i in range(0, len(ALLSYM), 100):
        tok = None
        while True:
            p = dict(symbols=",".join(ALLSYM[i:i + 100]), timeframe="1Day", start="2026-08-20", end="2026-12-31", limit=10000, adjustment=adj, feed="sip")
            if tok: p["page_token"] = tok
            j = get(p)
            for s, b in (j.get("bars") or {}).items():
                x = pd.DataFrame(b)[["t", "o", "h", "l", "c", "v"]]; x.insert(0, "symbol", s); out.append(x)
            tok = j.get("next_page_token")
            if not tok: break
    x = pd.concat(out); x["date"] = x.t.str[:10]; x = x[["symbol", "date", "o", "h", "l", "c", "v"]]; assert x.date.min() >= "2026-08-20"; x.to_parquet(f)
    print(f"daily bars ({adj}):", len(ALLSYM), "symbols asked,", x.symbol.nunique(), "with bars,", len(x), "rows,", x.date.min(), "..", x.date.max(), "requests so far", nreq[0], flush=True)
daily("split", "daily_split.parquet"); daily("raw", "daily.parquet")      # raw = the basis of the fetched minute bars; split-adjusted = the basis of the 200 names' bars on disk
print("DONE")
