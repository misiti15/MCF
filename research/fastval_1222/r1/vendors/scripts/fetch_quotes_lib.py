"""Fetch Alpaca SIP NBBO (last quote at or before t) for every needed (symbol, time). GET only; keys from env, never printed."""
import os, sys, time, json
import pandas as pd, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(os.path.dirname(os.path.dirname(V)), "baseline"); sys.path.insert(0, B)
import score_method as SM
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
S = requests.Session(); S.headers.update(H)
def get(st):
    s, t = st
    for w in (5, 120, 900):
        for a in range(4):
            try:
                r = S.get(f"https://data.alpaca.markets/v2/stocks/{s}/quotes", params={"start": (t - pd.Timedelta(seconds=w)).isoformat().replace("+00:00", "Z"), "end": t.isoformat().replace("+00:00", "Z"), "feed": "sip", "limit": 20, "sort": "desc"}, timeout=30)
                if r.status_code == 429: time.sleep(2 + a); continue
                q = (r.json().get("quotes") or []) if r.ok else []
                break
            except Exception:
                time.sleep(1 + a); q = []
        for x in q:
            if x["ap"] > 0 and x["bp"] > 0 and x["ap"] >= x["bp"]:
                return (s, t, x["bp"], x["ap"], x["bs"], x["as"], (t - pd.Timestamp(x["t"])).total_seconds())
    return (s, t, np.nan, np.nan, np.nan, np.nan, np.nan)
