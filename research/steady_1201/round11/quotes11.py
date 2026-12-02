"""ROUND 11 (cost audit) step 2: SIP NBBO around every Primary paper fill (Alpaca market-data GET only).
 market orders : prevailing NBBO at submitted_at and at filled_at (+ sizes)
 stop orders   : prevailing NBBO at filled_at, and the first NBBO in [filled_at - 60 s, filled_at] whose touch crossed the
                 stop (bid <= stop for a sell stop, ask >= stop for a buy stop) = estimated trigger time
 limit orders  : prevailing NBBO at filled_at
Window 2026-10-06..2026-12-01 only (the locked block 2024-11-01..2025-02-28 is never requested).
Usage: python quotes11.py DATADIR.  Educational only - not financial advice."""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, requests

D = sys.argv[1] if __name__ == "__main__" else None
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
U = "https://data.alpaca.markets/v2/stocks/{}/quotes"
S = requests.Session(); S.headers.update(H)


def lock_ok(ts):
    d = str(ts)[:10]
    assert not ("2024-11-01" <= d <= "2025-02-28"), d


def q(sym, start, end, limit, sort):
    lock_ok(start); lock_ok(end)
    p = {"start": start, "end": end, "limit": limit, "feed": "sip", "sort": sort}
    for a in range(6):
        try:
            r = S.get(U.format(sym), params=p, timeout=30)
            if r.status_code == 429:
                time.sleep(1 + a); continue
            r.raise_for_status(); return r.json().get("quotes") or []
        except requests.RequestException:
            time.sleep(1 + a)
    return []


def ok(x):
    return x["bp"] > 0 and x["ap"] > 0 and x["ap"] >= x["bp"] and (x["ap"] - x["bp"]) / x["bp"] < 0.05


def prevailing(sym, ts):
    t = pd.Timestamp(ts)
    for back in (30, 600):
        for x in q(sym, (t - pd.Timedelta(seconds=back)).isoformat(), t.isoformat(), 50, "desc"):
            if ok(x):
                return (x["bp"], x["ap"], x.get("bs", np.nan), x.get("as", np.nan), x["t"])
    return (np.nan,) * 4 + (None,)


def trigger(sym, ts, stop, sell):
    t = pd.Timestamp(ts)
    xs = q(sym, (t - pd.Timedelta(seconds=60)).isoformat(), t.isoformat(), 10000, "asc")
    for x in xs:
        if ok(x) and ((sell and x["bp"] <= stop) or (not sell and x["ap"] >= stop)):
            return (x["bp"], x["ap"], x["t"])
    return (np.nan, np.nan, None)



def main():
    o = pd.read_parquet(f"{D}/orders.parquet")
    f = o[o.status == "filled"].copy().reset_index(drop=True)
    jobs = []
    for i, r in f.iterrows():
        if r.type == "market":
            jobs.append((i, "sub", r.symbol, r.submitted_at, None, None))
        jobs.append((i, "fill", r.symbol, r.filled_at, None, None))
        if r.type == "stop":
            jobs.append((i, "trig", r.symbol, r.filled_at, float(r.stop_price), r.side == "sell"))


    def run(j):
        i, k, sym, ts, stop, sell = j
        return (i, k, trigger(sym, ts, stop, sell) if k == "trig" else prevailing(sym, ts))


    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(run, jobs))
    for i, k, v in res:
        if k == "trig":
            f.loc[i, ["trig_bid", "trig_ask", "trig_t"]] = v
        else:
            f.loc[i, [f"{k}_bid", f"{k}_ask", f"{k}_bs", f"{k}_as", f"{k}_qt"]] = v
    f.to_parquet(f"{D}/fills_q.parquet")
    print(len(f), "filled orders;", int(f.fill_bid.notna().sum()), "with a fill-time quote;",
          int(f.get("sub_bid", pd.Series()).notna().sum()), "with a submit-time quote;", int(f.get("trig_t", pd.Series()).notna().sum()), "stop triggers found")


if __name__ == "__main__":
    main()
