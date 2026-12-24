"""T4: real quoted spread per ETF and year at 10:35 / 11:35 / 13:05 on a fixed random sample of 5 days a year (seed 20261224).
First 10 seconds of SIP quotes, median of ask - bid. GET only. Educational only - not financial advice."""
import os, time, requests, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
ROOT = os.environ["B4_DATA"]; H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
sg = pd.read_parquet(f"{ROOT}/panel_sig.parquet", columns=["date", "sym", "c", "split"]); sg = sg[sg.split != "WARM"]
rng = np.random.default_rng(20261224); ds = pd.Series(sorted(sg.date.unique())); pick = [d for _, g in ds.groupby(ds.str[:4]) for d in rng.choice(g.values, 5, replace=False)]
syms = [s for s in sorted(sg.sym.unique()) if s not in ("QQQ", "IWM", "RSP")]
def one(x):
    s, d, c = x; t = pd.Timestamp(d, tz="America/New_York") + pd.Timedelta(minutes=c)
    p = dict(start=t.isoformat(), end=(t + pd.Timedelta(seconds=10)).isoformat(), limit=1000, feed="sip")
    for k in range(7):
        try:
            r = requests.get(f"https://data.alpaca.markets/v2/stocks/{s}/quotes", headers=H, params=p, timeout=30)
            if r.status_code == 200: break
        except requests.RequestException: pass
        time.sleep(2 ** k)
    else: return dict(sym=s, date=d, c=c, n=-1)
    q = pd.DataFrame(r.json().get("quotes") or [])
    if q.empty: return dict(sym=s, date=d, c=c, n=0)
    q = q[(q.ap > q.bp) & (q.bp > 0)]
    return dict(sym=s, date=d, c=c, n=len(q), spread=float((q.ap - q.bp).median()), mid=float(((q.ap + q.bp) / 2).median()))
with ThreadPoolExecutor(16) as ex: q = pd.DataFrame(ex.map(one, [(s, d, c) for s in syms for d in pick for c in (635, 695, 785)]))
q.to_csv(f"{ROOT}/quotes.csv", index=False); q = q[q.n > 0]; q["year"] = q.date.str[:4]; q["bp"] = 1e4 * q.spread / q.mid
t = q.groupby(["sym", "year"]).agg(n=("bp", "size"), spread_usd=("spread", "median"), spread_mean=("spread", "mean"), bp=("bp", "median"), bp_mean=("bp", "mean")).reset_index()
t.round(4).to_csv(os.path.dirname(__file__) + "/../results/t4_spreads.csv", index=False); print("DONE", len(q)); print(t.groupby("sym").bp_mean.mean().round(2).to_string())
