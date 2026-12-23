"""Fetch Alpaca SIP NBBO (last quote at or before t) for every needed (symbol, time). GET only; keys from env, never printed."""
import os, sys, time, json
import pandas as pd, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(os.path.dirname(os.path.dirname(V)), "baseline"); sys.path.insert(0, B)
import score_method as SM
H = {"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]}
S = requests.Session(); S.headers.update(H)
names = set(SM.setups_for("calibration")) | set(SM.setups_for("holdout"))
cv = pd.read_csv(os.path.join(B, "tools/replay_aslive_cover.csv")); dates = sorted(set(cv.date))
P = pd.read_parquet(os.path.join(B, "tools/replay_aslive_pred.parquet")); P = P[P.setup.isin(names)]
L = SM.load_live(); L = L[L.setup.isin(names) & L.date.isin(dates)]
pts = []
pts += [(s, t) for s, t in zip(P.symbol, SM._utc(P.entry_time))]
pts += [(s, t) for s, t in zip(L.symbol, L.entry_utc)]
fl = L[L.exit_reason.astype(str).str.contains("flatten")]
pts += [(s, t) for s, t in zip(fl.symbol, pd.to_datetime(fl.exit_time, utc=True))]
# replay flatten points: rule time + 0..30 s grid (d fitted later on calibration): fetch at 15:55:00 + {2,5,10,20} s
half = {d for d in dates if (L[L.date == d].exit_time.astype(str).str.contains("T17:55|17:55")).any()}
pf = P[P.exit_reason.astype(str).str.contains("flatten")]
for s, d in set(zip(pf.symbol, pf.date)):
    base = pd.Timestamp(f"{d} 15:55", tz=SM.NY)
    for sec in (2, 5, 10, 20, 40):
        pts.append((s, (base + pd.Timedelta(seconds=sec)).tz_convert("UTC")))
pts = sorted(set((s, pd.Timestamp(t).floor("ms")) for s, t in pts))
print("points", len(pts), flush=True)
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
t0 = time.time()
with ThreadPoolExecutor(24) as ex:
    rows = list(ex.map(get, pts))
el = time.time() - t0
Q = pd.DataFrame(rows, columns=["symbol", "t", "bid", "ask", "bsz", "asz", "age_s"])
Q.to_parquet(os.path.join(V, "quotes.parquet"))
json.dump({"points": len(pts), "seconds": el, "sec_per_point_wall_24threads": el / len(pts), "missing": int(Q.bid.isna().sum())}, open(os.path.join(V, "fetch_stats.json"), "w"), indent=1)
print(el, Q.bid.isna().sum())
