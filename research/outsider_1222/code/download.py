"""Outsider data pull: Alpaca SIP 1-min + daily bars (GET only, keys from env, never printed).
Stores one parquet per symbol, RTH 09:30-15:59 ET only (1-min), split/dividend adjusted (adjustment=all).
The locked block 2024-11-01..2025-02-28 is never requested."""
import os, sys, time, requests, pandas as pd, concurrent.futures as cf
OUT = "/home/user/outsider_data"
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
URL = "https://data.alpaca.markets/v2/stocks/bars"
WINDOWS = [("2021-01-01", "2024-10-31"), ("2025-03-01", "2026-12-22")]
ETFS = """SPY QQQ IWM DIA MDY XLK XLF XLE XLV XLY XLP XLI XLB XLU XLRE XLC SMH XBI KRE XOP XME XRT ITB IYR GDX GDXJ IBB OIH
KWEB FXI EEM EFA EWZ TLT IEF HYG LQD GLD SLV USO UNG VXX UVXY TQQQ SQQQ SOXL SOXS SPXL SPXS TNA TZA LABU ARKK""".split()
STOCKS = """AAPL MSFT NVDA AMZN GOOGL META TSLA AMD NFLX AVGO ORCL CRM ADBE INTC MU QCOM TXN AMAT LRCX KLAC MRVL SMCI PLTR
SNOW SHOP UBER ABNB COIN MSTR RIVN LCID NIO BABA PDD JD PYPL ROKU ZM DOCU CRWD PANW NET DDOG ZS JPM BAC WFC C GS MS SCHW
V MA AXP XOM CVX OXY COP SLB HAL DVN UNH JNJ PFE MRK ABBV LLY MRNA BMY GILD CVS WMT COST TGT HD LOW NKE SBUX MCD DIS BA
CAT DE GE F GM T VZ KO PEP PG CCL AAL DAL UAL MARA RIOT SOFI HOOD AFRM DKNG GME AMC CVNA ENPH FSLR""".split()
UNIVERSE = ETFS + STOCKS

def fetch(sym, tf, start, end):
    rows, tok = [], None
    while True:
        p = {"symbols": sym, "timeframe": tf, "start": start + "T00:00:00Z", "end": end + "T23:59:59Z",
             "limit": 10000, "adjustment": "all", "feed": "sip"}
        if tok: p["page_token"] = tok
        for a in range(6):
            try:
                r = requests.get(URL, headers=H, params=p, timeout=60)
                if r.status_code == 429: time.sleep(5 * (a + 1)); continue
                r.raise_for_status(); break
            except Exception as e:
                time.sleep(3 * (a + 1))
        else:
            raise RuntimeError(f"fail {sym}")
        j = r.json(); rows += j.get("bars", {}).get(sym, []); tok = j.get("next_page_token")
        if not tok: return rows

def one(sym):
    try:
        f1, fd = f"{OUT}/m1/{sym}.parquet", f"{OUT}/d1/{sym}.parquet"
        if not os.path.exists(fd):
            d = sum((fetch(sym, "1Day", s, e) for s, e in WINDOWS), [])
            if d:
                df = pd.DataFrame(d).rename(columns={"t": "ts", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "n": "trades", "vw": "vwap"})
                df["ts"] = pd.to_datetime(df["ts"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
                df.to_parquet(fd, index=False)
        if not os.path.exists(f1):
            parts = []
            for s, e in WINDOWS:
                b = fetch(sym, "1Min", s, e)
                if not b: continue
                df = pd.DataFrame(b).rename(columns={"t": "ts", "o": "open", "h": "high", "l": "low", "c": "close", "v": "volume", "n": "trades", "vw": "vwap"})
                df["ts"] = pd.to_datetime(df["ts"], utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
                m = df.ts.dt.hour * 60 + df.ts.dt.minute
                df = df[(m >= 570) & (m < 960)]
                for c in ["open", "high", "low", "close", "vwap"]: df[c] = df[c].astype("float32")
                df["volume"] = df["volume"].astype("float64"); df["trades"] = df["trades"].astype("int32")
                parts.append(df)
            if parts: pd.concat(parts).to_parquet(f1, index=False, compression="zstd")
        return sym, "ok"
    except Exception as e:
        return sym, f"ERR {e}"

if __name__ == "__main__":
    syms = sys.argv[1:] or UNIVERSE
    t = time.time()
    with cf.ThreadPoolExecutor(8) as ex:
        for s, st in ex.map(one, syms):
            print(f"{time.time()-t:7.0f}s {s} {st}", flush=True)
