import time, json, os
from concurrent.futures import ThreadPoolExecutor
from q_common import *
import fetch_quotes_lib as F
P = pred(); names = set(SM.setups_for("calibration")) | set(SM.setups_for("holdout")); P = P[P.setup.isin(names)]
pts = [(s, (t + pd.Timedelta(seconds=d)).floor("ms")) for s, t in zip(P.symbol, P.entry_utc) for d in (15, 30, 45, 60, 75)]
pf = P[P.exit_reason.astype(str).str.contains("flatten")]
for s, d in set(zip(pf.symbol, pf.date)):
    for sec in (50, 57, 65):
        pts.append((s, (pd.Timestamp(f"{d} 15:55", tz=SM.NY) + pd.Timedelta(seconds=sec)).tz_convert("UTC").floor("ms")))
pts = sorted(set(pts) - set(QD)); print(len(pts), flush=True)
t0 = time.time()
with ThreadPoolExecutor(24) as ex: rows = list(ex.map(F.get, pts))
el = time.time() - t0
N = pd.DataFrame(rows, columns=["symbol", "t", "bid", "ask", "bsz", "asz", "age_s"])
pd.concat([Q.drop(columns="k"), N]).to_parquet(os.path.join(V, "quotes.parquet"))
st = json.load(open(os.path.join(V, "fetch_stats.json"))); st["second_pass"] = {"points": len(pts), "seconds": el}; json.dump(st, open(os.path.join(V, "fetch_stats.json"), "w"), indent=1)
print(el, N.bid.isna().sum())
