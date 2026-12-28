"""B19 step 3: raw SIP bars. SW_DATA=<scratch> python s3_bars.py ten | one
ten: 10-minute bars 09:30-16:10 (40 bins, the last holds the closing auction) for event days, stocks with ADV >= $50M, plus SPY -> b10/*.npz (o, c, v)
one: 1-minute bars 09:30-16:00 for eligible stock-days (ADV >= $30M) with a day range >= 8% -> b1/*.npz (o, h, l, c, v, n), plus SPY every such day. Educational only - not financial advice."""
import glob, os, sys, time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd, net, lib
D = lib.D
def grid(day, sy, mins, nb, F, chunk, end):
    off = pd.Timestamp(day, tz="America/New_York"); z = off.tz_convert("UTC").hour * 60; r = []
    for i in range(0, len(sy), chunk):
        x = net.pages("bars", sy[i:i + chunk], (off + pd.Timedelta(minutes=570)).isoformat(), (off + pd.Timedelta(minutes=end)).isoformat(), timeframe=f"{mins}Min", adjustment="raw")
        for k, v in x.items():
            o = np.full((len(F), nb), np.nan, np.float32); J = [(int(b["t"][11:13]) * 60 + int(b["t"][14:16]) - z - 570) // mins for b in v]
            for j, b in zip(J, v):
                if 0 <= j < nb: o[:, j] = [b[f] for f in F]
            r.append((day, k, o))
    return r
def ten_job(a): return grid(*a, 10, 40, "ocv", 240, 969)
def one_job(a): return grid(*a, 1, 390, "ohlcvn", 25, 959)
def batch(a):
    kind, b = a
    with ThreadPoolExecutor(4) as ex: r = [y for x in ex.map(ten_job if kind == "b10" else one_job, b) for y in x]
    f = f"{D}/{kind}/{b[0][0]}.npz"; np.savez(f + ".tmp.npz", day=np.array([x[0] for x in r]), sym=np.array([x[1] for x in r]), x=np.stack([x[2] for x in r])); os.replace(f + ".tmp.npz", f); return len(r)
def main(kind):
    t = pd.Timestamp.now(tz="America/New_York"); assert t.dayofweek > 4 or not 560 <= t.hour * 60 + t.minute <= 965, "market hours"
    os.makedirs(f"{D}/{kind}", exist_ok=True); E = pd.read_parquet(D + "/elig.parquet", columns=["date", "sym", "adv", "rng"])
    if kind == "b10": e = lib.events(); days = set(e.date) | set(e.sig); E = E[E.date.isin(days) & (E.adv >= 5e7)]
    else: E = E[(E.rng >= .08) & ~E.date.isin(lib.HALF)]
    J = [(d, ["SPY"] + sorted(g.sym)) for d, g in E.groupby("date")]; have = set(); [have.update(np.unique(np.load(f)["day"])) for f in glob.glob(f"{D}/{kind}/*.npz")]; J = [j for j in J if j[0] not in have]; k = 8 if kind == "b10" else 20; B = [J[i:i + k] for i in range(0, len(J), k)]; print(kind, len(E), "stock-days", len(J), "days", flush=True); t0 = time.time(); n = 0
    with ProcessPoolExecutor(4) as ex:
        for i, q in enumerate(ex.map(batch, [(kind, b) for b in B])): n += q; print(i, len(B), n, round(time.time() - t0), flush=True) if i % 10 == 0 else None
    print("done", n, round(time.time() - t0), flush=True)
if __name__ == "__main__": main({"ten": "b10", "one": "b1"}[sys.argv[1]])
