"""B19: check every inferred halt on SIP trades: a reopening trade carries condition 5. Also the quoted half-spread at entry (T1 cost). No return is computed.
SW_DATA=<scratch> python confirm.py -> results/halts.csv. Educational only - not financial advice."""
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, net, lib
def one(h):
    t = pd.Timestamp(h.date, tz="America/New_York") + pd.Timedelta(minutes=570 + int(h.q)); ok = False; n = 0
    tr = net.pages("trades", [h.sym], (t - pd.Timedelta(seconds=60)).isoformat(), (t + pd.Timedelta(seconds=60)).isoformat(), cap=4).get(h.sym, [])
    ok = any("5" in x.get("c", []) for x in tr); hs = []
    for a in (t + pd.Timedelta(seconds=60), pd.Timestamp(h.date, tz="America/New_York") + pd.Timedelta(minutes=950)):
        q = [1e4 * (x["ap"] - x["bp"]) / (x["ap"] + x["bp"]) for x in net.pages("quotes", [h.sym], a.isoformat(), (a + pd.Timedelta(seconds=10)).isoformat(), cap=1).get(h.sym, []) if x["bp"] > 0 and x["ap"] >= x["bp"]]; hs.append(np.median(q) if q else np.nan)
    return ok, len(tr), *hs
if __name__ == "__main__":
    t = pd.Timestamp.now(tz="America/New_York"); assert not 560 <= t.hour * 60 + t.minute <= 965
    R = pd.read_parquet(lib.D + "/t1cand.parquet"); H = R[R.kind == "halt"].drop(columns=["f", "row"]).reset_index(drop=True)
    with ThreadPoolExecutor(16) as ex: z = list(ex.map(one, H.itertuples()))
    H["ok"], H["ntr"], H["hs_in"], H["hs_out"] = zip(*z); H["per"] = lib.period(H.date); H.to_csv("../results/halts.csv", index=False, float_format="%.4f"); print("requests", net.N[0]); print(H.groupby("per").agg(n=("ok", "size"), ok=("ok", "mean"), hs_in=("hs_in", "median"), hs_in_mean=("hs_in", "mean"), hs_out=("hs_out", "median"), miss=("hs_in", lambda v: v.isna().sum())))
