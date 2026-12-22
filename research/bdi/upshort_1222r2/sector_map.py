"""upshort_1222r2 part B: a price-only sector map (no sector data exists in the journals or Alpaca assets).

Each lab-universe symbol is assigned to the sector / industry ETF whose DAILY returns it correlates with most, over a
fit window that ENDS BEFORE every scored month: 2023-10-02..2024-09-30 (Alpaca daily bars, adjustment=all, GET only).
The scored history starts 2024-10-01, and the rule-19 locked block 2024-11-01..2025-02-28 is never read (this script
reads no lab frame and no daily.parquet row at all; the symbol list comes from data/universe.csv + the frame folder
names of one open month).
  best corr < 0.30, or < 120 common fit days -> "unmapped".
Also recorded (information only): the runner-up ETF, the margin, and the residual correlation (SPY beta removed from
both the stock and the ETF) so a reader can see whether the pick is more than "it moves with the market".

    python research/bdi/upshort_1222r2/sector_map.py <scratch>     -> sector_map.csv + sector_map_check.txt (this folder)
Educational only - not financial advice. Keys come from ALPACA_API_KEY / ALPACA_SECRET_KEY (never logged).
"""
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import requests

HERE = Path(__file__).resolve().parent
ROOT = Path("/home/user/MCF")
S = Path(sys.argv[1]); S.mkdir(parents=True, exist_ok=True)
URL = "https://data.alpaca.markets/v2/stocks/bars"
FIT = ("2023-10-02", "2024-09-30")
ETFS = ["XLK", "XLF", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "SMH", "XBI", "KRE", "XHB", "XRT", "IGV"]
MIN_CORR, MIN_DAYS = 0.30, 120


def get(sess, params):
    wait = 1.0
    for _ in range(8):
        try:
            r = sess.get(URL, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(wait); wait = min(wait * 2, 60); continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("gave up")


def fetch(symbols):
    p = S / "fit_daily.parquet"
    if p.exists():
        return pd.read_parquet(p)
    sess = requests.Session()
    sess.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    rows = []
    for i in range(0, len(symbols), 100):
        params = {"symbols": ",".join(symbols[i:i + 100]), "timeframe": "1Day", "start": "2023-09-25", "end": FIT[1],
                  "feed": "sip", "adjustment": "all", "limit": 10000}
        while True:
            j = get(sess, params)
            for s, bars in (j.get("bars") or {}).items():
                rows += [(s, b["t"][:10], b["c"]) for b in bars]
            tok = j.get("next_page_token")
            if not tok:
                break
            params["page_token"] = tok
        params.pop("page_token", None)
        print("fit daily", i, len(rows), flush=True)
    d = pd.DataFrame(rows, columns=["symbol", "date", "close"])
    d.to_parquet(p)
    return d


def main():
    syms = set(ds.dataset(str(ROOT / "research/history2y/data/frames/month=2025-10"), format="parquet")
               .to_table(columns=["symbol"]).column("symbol").unique().to_pylist())
    syms |= set(ds.dataset(str(ROOT / "research/history2y/data/frames/month=2026-11"), format="parquet")
                .to_table(columns=["symbol"]).column("symbol").unique().to_pylist())
    syms = sorted(syms | set(ETFS) | {"SPY"})
    d = fetch(syms)
    d = d[(d.date >= "2023-09-25") & (d.date <= FIT[1])]
    px = d.pivot(index="date", columns="symbol", values="close").sort_index()
    ret = px.pct_change().loc[FIT[0]:]
    assert ret.index.max() <= FIT[1] < "2024-10-01"
    E = ret[ETFS]
    spy = ret["SPY"]
    def resid(x):
        ok = x.notna() & spy.notna()
        b = np.cov(x[ok], spy[ok])[0, 1] / spy[ok].var()
        return x - b * spy
    ER = E.apply(resid)
    out = []
    for s in ret.columns:
        if s in ETFS or s == "SPY":
            continue
        x = ret[s]
        ok = x.notna() & E.notna().all(1)
        n = int(ok.sum())
        if n < MIN_DAYS:
            out.append(dict(symbol=s, sector="unmapped", corr=np.nan, fit_days=n, reason="history"))
            continue
        c = E[ok].corrwith(x[ok]).sort_values(ascending=False)
        xr = resid(x)
        cr = ER[ok].corrwith(xr[ok])
        best = c.index[0]
        out.append(dict(symbol=s, sector=best if c.iloc[0] >= MIN_CORR else "unmapped", corr=round(c.iloc[0], 3),
                        best_etf=best, second=c.index[1], margin=round(c.iloc[0] - c.iloc[1], 3), fit_days=n,
                        resid_corr=round(cr[best], 3), resid_best=cr.idxmax(), resid_best_corr=round(cr.max(), 3),
                        reason="" if c.iloc[0] >= MIN_CORR else "corr<0.30"))
    M = pd.DataFrame(out).sort_values("symbol")
    M.to_csv(HERE / "sector_map.csv", index=False)
    known = {"AAPL": "XLK", "MSFT": "XLK/IGV", "NVDA": "SMH", "AMD": "SMH", "MU": "SMH", "AVGO": "SMH", "JPM": "XLF",
             "GS": "XLF", "BAC": "XLF/KRE", "ZION": "KRE", "XOM": "XLE", "CVX": "XLE", "OXY": "XLE", "UNH": "XLV",
             "PFE": "XLV", "LLY": "XLV", "MRNA": "XBI", "CAT": "XLI", "GE": "XLI", "UPS": "XLI", "HD": "XLY/XHB",
             "DHI": "XHB", "LEN": "XHB", "AMZN": "XLY", "TSLA": "XLY", "PG": "XLP", "KO": "XLP", "WMT": "XLP/XRT",
             "COST": "XLP/XRT", "NEE": "XLU", "DUK": "XLU", "LIN": "XLB", "FCX": "XLB", "PLD": "XLRE", "AMT": "XLRE",
             "META": "XLC", "GOOGL": "XLC", "NFLX": "XLC", "CRM": "IGV", "NOW": "IGV", "ADBE": "IGV", "TGT": "XRT"}
    Mi = M.set_index("symbol")
    lines = ["Educational only - not financial advice.", f"sector_map sanity check (fit {FIT[0]}..{FIT[1]}, raw daily-return corr)",
             "symbol expected -> assigned (corr, runner-up, residual-corr best)"]
    hit = tot = 0
    for s, e in known.items():
        if s not in Mi.index:
            lines.append(f"{s:6s} {e:8s} -> not in universe"); continue
        r = Mi.loc[s]
        ok = r.sector in e.split("/")
        tot += 1; hit += ok
        lines.append(f"{s:6s} {e:8s} -> {r.sector:8s} ({r['corr']}, 2nd {r.get('second')}, resid {r.get('resid_best')}) {'OK' if ok else 'MISS'}")
    lines.append(f"known names in sensible sector: {hit}/{tot}")
    lines.append("counts per sector: " + ", ".join(f"{k} {v}" for k, v in M.sector.value_counts().items()))
    lines.append(f"corr quartiles (mapped): {M[M.sector != 'unmapped']['corr'].quantile([.25, .5, .75]).round(3).tolist()}")
    lines.append(f"raw pick == residual pick: {(M.best_etf == M.resid_best).mean():.2%} of names with history")
    (HERE / "sector_map_check.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
