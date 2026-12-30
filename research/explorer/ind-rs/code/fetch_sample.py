"""I5 DRY-RUN sampler (not the bulk pull: that is ../../ind-vwap/code/fetch.py, after 16:05 ET, by the coordinator).
Alpaca GET-only 1-min SIP bars (split-adjusted) for 40 of Hunch's 200 names (SPY, QQQ, every ETF Hunch v2 uses as a peer, the 4 leveraged ETFs v2 reads, 13 stocks)
over ~30 sessions -> one parquet per symbol, same layout as fetch.py (index "t", America/New_York; open, high, low, close float32, volume float64; 09:30..15:59 only).
usage: fetch_sample.py OUTDIR [START END]      default 2026-11-10 2026-12-24 (32 sessions; ends at the main pack's END, so no session after 12-24 is touched)
Safe inside market hours: ONE thread, at most RPM requests a minute (default 24, never above 29) and a HARD cap of MAXREQ requests in total (default 150, never above 150),
retries included; it stops with an error when the cap is reached. Existing files are skipped. Never prints the keys. Educational only - not financial advice."""
import os, sys, time
from pathlib import Path
import pandas as pd, requests
ROOT = Path(os.environ.get("MCF_ROOT", "/home/user/MCF"))
OUT = Path(sys.argv[1]); START, END = (sys.argv[2], sys.argv[3]) if len(sys.argv) > 3 else ("2026-11-10", "2026-12-24")
assert START > "2025-02-28", "locked block"
ETFS = ["SPY", "QQQ", "IWM", "SMH", "SOXX", "XLE", "XLF", "XLK", "XLV", "XLI", "XLP", "XLU", "XLY", "XLC", "IBIT", "GLD", "SLV", "TLT", "EWZ", "XBI", "KRE", "GDX", "IGV"]   # mcf.hunch.v2.ETFS (peers)
SYMS = ETFS + ["TQQQ", "SOXL", "SQQQ", "SOXS"] + ["NVDA", "META", "TSLA", "AAPL", "AMD", "MSFT", "AMZN", "INTC", "MU", "CRWV", "MRNA", "CLSK", "MSTU"]
uni = {l.split("#")[0].strip() for l in open(ROOT / "research/hunch/universe200.txt")}; assert len(SYMS) == 40 == len(set(SYMS)) and set(SYMS) <= uni, sorted(set(SYMS) - uni)
RPM = min(float(os.environ.get("RPM", "24")), 29.0); MAXREQ = min(int(os.environ.get("MAXREQ", "150")), 150); GAP = 60 / RPM; n_req, last = 0, 0.0
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}; sess = requests.Session()


def get(p):
    global n_req, last
    for a in range(3):
        assert n_req < MAXREQ, f"hard request cap {MAXREQ} reached: stopped"
        w = last + GAP - time.time()
        if w > 0: time.sleep(w)
        last = time.time(); n_req += 1
        try:
            r = sess.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=H, timeout=60)
            if r.status_code == 200: return r.json()
            print("http", r.status_code, p["symbols"], flush=True)
        except requests.RequestException as e: print("err", type(e).__name__, flush=True)
        time.sleep(5 * (a + 1))
    raise RuntimeError("gave up")


def one(s):
    f = OUT / f"{s}.parquet"
    if f.exists(): return
    tok, rows = None, []
    while True:
        p = dict(symbols=s, timeframe="1Min", start=START + "T00:00:00Z", end=END + "T23:59:00Z", limit=10000, adjustment="split", feed="sip")
        if tok: p["page_token"] = tok
        j = get(p); b = pd.DataFrame((j.get("bars") or {}).get(s) or [])
        if len(b):
            t = pd.to_datetime(b["t"], utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute; k = ((m >= 570) & (m < 960)).to_numpy()
            d = b.loc[k, ["o", "h", "l", "c", "v"]].astype("float32"); d["v"] = b.loc[k, "v"].astype("float64"); d.columns = ["open", "high", "low", "close", "volume"]; d.index = pd.DatetimeIndex(t[k]); rows.append(d)
        tok = j.get("next_page_token")
        if not tok: break
    if rows: (pd.concat(rows).to_parquet(f.with_suffix(".tmp")), f.with_suffix(".tmp").rename(f))
    print(s, sum(map(len, rows)), "requests so far", n_req, flush=True)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True); t0 = time.time()
    for s in SYMS: one(s)
    print("DONE", len(list(OUT.glob("*.parquet"))), "files,", n_req, "requests in", round(time.time() - t0), "s")
