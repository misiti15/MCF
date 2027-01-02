"""top5_0102: rebuild the 1-minute bar cache the round-5 bench needs for tonight's four setups (the round-5 T2 / T3
caches are no longer on disk). Same request and format as research/history2y/download.py (Alpaca market-data GET, SIP,
adjustment=split, RTH via rth(normalize()), tz America/New_York index, open/high/low/close/volume), but only for the
symbol-days of the setups' raw hits (one multi-symbol request per session). Writes <out>/<WIN>/cache/1Min/<SYM>.parquet
(scratch, deleted after the run). Dates are asserted inside T3 / T2, so the locked block 2024-11-01..2025-02-28 is never
requested. Keys from env, never printed.
    cwd = engine root;  python build_cache.py <rawdir> <out> [threads]
Educational only - not financial advice."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
sys.path.insert(0, "research/history2y"); sys.path.insert(0, ".")
import download as D  # noqa: E402
from mcf.data.bars import normalize, rth  # noqa: E402

PARTB = ["ULT-05-withgap-cont-long", "NM-ETF-late-dip-di-long", "CWT05-flush-m05-v5-long", "ST3-rsi5up-short-pm-t1s1-FD"]
RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30")}
raw, out = Path(sys.argv[1]), Path(sys.argv[2]); nthr = int(sys.argv[3]) if len(sys.argv) > 3 else 4


def day(args):
    d, syms = args
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    nxt = (pd.Timestamp(d) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    params = {"symbols": ",".join(syms), "timeframe": "1Min", "start": f"{d}T00:00:00Z", "end": f"{nxt}T00:00:00Z", "feed": "sip",
              "adjustment": "split", "limit": 10000}
    rows = []
    while True:
        j = D._get(sess, params)
        for s, bars in (j.get("bars") or {}).items():
            rows += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        tok = j.get("next_page_token")
        if not tok:
            break
        params["page_token"] = tok
    return rows


for win, (a, b) in RANGE.items():
    H = pd.concat([pd.read_parquet(f, columns=["setup", "symbol", "date"]) for f in sorted(raw.glob(f"raw_{win}_*.parquet"))])
    H["setup"] = H.setup.astype(str); H = H[H.setup.isin(PARTB)][["symbol", "date"]].drop_duplicates()
    H["symbol"] = H.symbol.astype(str); H["date"] = H.date.astype(str)
    assert H.date.min() >= a and H.date.max() <= b and b < "2024-11-01"
    jobs = [(d, sorted(g.symbol)) for d, g in H.groupby("date")]
    with ThreadPoolExecutor(nthr) as ex:
        rows = [r for part in ex.map(day, jobs) for r in part]
    X = pd.DataFrame(rows, columns=["symbol", "t", "open", "high", "low", "close", "volume"])
    dst = out / win / "cache/1Min"; dst.mkdir(parents=True, exist_ok=True)
    n = 0
    for s, g in X.groupby("symbol"):
        df = g.drop(columns=["symbol", "t"]); df.index = pd.DatetimeIndex(pd.to_datetime(g.t.to_numpy(), utc=True))  # unnamed index, as download.py writes it
        df = rth(normalize(df.sort_index()))
        df.to_parquet(dst / f"{s}.parquet"); n += len(df)
    got = X.assign(date=pd.to_datetime(X.t, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"))[["symbol", "date"]].drop_duplicates()
    miss = H.merge(got, on=["symbol", "date"], how="left", indicator=True)
    print(win, "symbol-days wanted", len(H), "got", int((miss._merge == "both").sum()), "symbols", X.symbol.nunique(), "bars", n, flush=True)
