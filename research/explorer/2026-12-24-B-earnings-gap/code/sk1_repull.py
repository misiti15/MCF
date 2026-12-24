"""Skeptic 1: fresh Alpaca pull (raw 1-minute, 15-minute, daily) for 60 random V1 trades (seed 7); recompute gap, relvol, range, entry, exit from scratch.
Usage: EG_DATA=<dir> python sk1_repull.py. Educational only - not financial advice."""
import os
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, net
from s2_intraday import utc
from sk1_rebuild import sim
D = os.environ["EG_DATA"]; L = pd.read_parquet(D + "/cal.parquet").date.tolist(); RES = os.path.dirname(os.path.abspath(__file__)) + "/../results/"
T = pd.read_parquet(D + "/sk1_trades.parquet"); T = T[T.hold & (T.rv >= 5) & (T.block != "OLD")].sort_values(["day", "sym"]).sample(60, random_state=7)
def one(t):
    d, s, k = t.day, t.sym, L.index(t.day); P = L[k - 20:k]; assert not any("2024-11-01" <= x <= "2025-02-28" for x in P + [d])
    dy = {a: {b["t"][:10]: b for b in net.pages("bars", [s], P[-1], d, timeframe="1Day", adjustment=a).get(s, [])} for a in ("raw", "all")}
    pc = dy["all"][P[-1]]["c"] * dy["raw"][d]["o"] / dy["all"][d]["o"]
    q = {b["t"]: b["v"] for b in net.pages("bars", [s], utc(P[0], "09:30"), utc(d, "09:30"), timeframe="15Min", adjustment="split").get(s, [])}
    v = [q.get(utc(x, "09:30"), 0) for x in P + [d]]; rv = v[-1] / np.mean(v[:-1])
    # second relvol from 1-minute split-adjusted bars of the same 15 minutes
    w = [sum(b["v"] for b in net.pages("bars", [s], utc(x, "09:30"), utc(x, "09:44"), timeframe="1Min", adjustment="split").get(s, [])) for x in P + [d]]
    A = {c: np.full(390, np.nan) for c in "ohlcv"}; t0 = pd.Timestamp(utc(d, "09:30"))
    for b in net.pages("bars", [s], utc(d, "09:30"), utc(d, "15:59"), timeframe="1Min", adjustment="raw").get(s, []):
        m = int((pd.Timestamp(b["t"]) - t0).total_seconds() // 60)
        for c in "ohlcv": A[c][m] = b[c]
    o, h, l, c, V = (A[x] for x in "ohlcv"); V = np.nan_to_num(V); g = o[0] / pc - 1; side = 1 if g > 0 else -1; stop = np.nanmin(l[:30]) if side > 0 else np.nanmax(h[:30])
    p = c[:30][~np.isnan(c[:30])][-1]; hold = p > np.nanmax(h[:15]) if side > 0 else p < np.nanmin(l[:15]); kd, en, ex, m = sim(o, h, l, c, V, side, stop)
    return dict(day=d, sym=s, gap0=t.gap, gap1=g, rv0=t.rv, rv1=rv, rv1m=w[-1] / np.mean(w[:-1]), hold=bool(hold), side_ok=side == t.side, stop0=t.stop, stop1=stop, entry0=t.entry, entry1=en, exit0=t.exit, exit1=ex, kind0=t.kind, kind1=kd, m0=t.m, m1=m)
if __name__ == "__main__":
    with ThreadPoolExecutor(8) as ex: R = pd.DataFrame(ex.map(one, T.itertuples()))
    R.to_csv(RES + "sk1_repull60.csv", index=False); print(len(R), "requests", net.N[0]); print("max |gap diff|", (R.gap0 - R.gap1).abs().max(), "max rel relvol diff", (R.rv1 / R.rv0 - 1).abs().max(), "1-min relvol diff", (R.rv1m / R.rv0 - 1).abs().max(), "1-min relvol <5:", (R.rv1m < 5).sum())
    for a in ("stop", "entry", "exit"): print(a, "max rel diff", (R[a + "1"] / R[a + "0"] - 1).abs().max())
    print("hold", R.hold.sum(), "side", R.side_ok.sum(), "kind same", (R.kind0 == R.kind1).sum(), "minute same", (R.m0 == R.m1).sum())
