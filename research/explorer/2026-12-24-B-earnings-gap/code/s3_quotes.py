"""Step 3: outcome-blind signal list, and the recorded NBBO spread at 10:00 and 15:55 for each signal. Usage: EG_DATA=<dir> python s3_quotes.py
signals.parquet: one row per event with |gap| >= 5% at the 09:30 minute, relvol, and where the 09:59 close sits; no price after the 10:00 open is read here.
spreads.parquet: median (ask-bid)/mid in bp over the first 2 seconds, plus the first bid / ask. Educational only - not financial advice."""
import glob, os
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np, pandas as pd, net
from s2_intraday import common, utc
D = os.environ["EG_DATA"]
def sig(f):
    day = os.path.basename(f)[:-4]; X = os.path.basename(os.path.dirname(f))[3:]; z = np.load(f); C = CAND[X]; C = C[C.day == day].set_index("sym", drop=False); r = []
    c = pd.DataFrame(z["c"]).ffill(axis=1).to_numpy(); o, h, l, v = z["o"], z["h"], z["l"], z["v"]
    for i, s in enumerate(z["sym"]):
        if s == "SPY" or s not in C.index or not v[i, 0] > 0: continue
        e = C.loc[s]; adj = abs((e.ro / e.rpc) / (1 + e.gap) - 1) > .015      # split, spin-off or special dividend on the day: not a news gap
        if not common(e): continue
        pcr = e.ro / (1 + e.gap); g = (1 + e.gap) * o[i, 0] / e.ro - 1                    # daily gap moved from the official open to the 09:30 minute's open
        if abs(g) < .05: continue
        r.append(dict(day=day, sym=s, src=X, i=i, adj=adj, pcr=pcr, ssr=bool(np.nanmin(l[i, :30]) <= .90 * pcr), gap=g, rv15=z["rv15"][i], nb=z["nb"][i], orh=np.nanmax(h[i, :15]), orl=np.nanmin(l[i, :15]), h30=np.nanmax(h[i, :30]), l30=np.nanmin(l[i, :30]),
            c0959=c[i, 29], o1000=o[i, 30], v1000=v[i, 30], atrp=e.atrp, adv=e.adv, rpc=e.rpc, p5=e.p5, p20=e.p20, status=e.status, name=e["name"], etb_today=e.easy_to_borrow, exch=e.exchange))
    return r
def quote(a):
    day, syms = a; out = []
    for hm in ("10:00", "15:55"):
        t = pd.Timestamp(utc(day, hm)); q = {}
        for i in range(0, len(syms), 4): q.update(net.pages("quotes", syms[i:i + 4], t.isoformat(), (t + pd.Timedelta(seconds=2)).isoformat(), cap=4))
        for s in syms:
            b = np.array([(x["bp"], x["ap"]) for x in q.get(s, [])], float).reshape(-1, 2); b = b[(b[:, 0] > 0) & (b[:, 1] > b[:, 0])]
            if len(b): out.append(dict(day=day, sym=s, at=hm, n=len(b), sp=float(np.median((b[:, 1] - b[:, 0]) / b.mean(1)) * 1e4), bid=b[0, 0], ask=b[0, 1]))
    return out
def batch(b):
    with ThreadPoolExecutor(8) as ex: return [r for x in ex.map(quote, b) for r in x]
CAND = {x: pd.read_parquet(D + f"/cand{x}.parquet") for x in ("", "_dead", "_fix") if os.path.exists(D + f"/cand{x}.parquet")}
if __name__ == "__main__":
    F = sorted(f for x in CAND for f in glob.glob(D + f"/day{x}/*.npz") if ".tmp" not in f); assert len(CAND) == 3
    with ProcessPoolExecutor(4) as ex: T = pd.DataFrame([r for x in ex.map(sig, F, chunksize=20) for r in x])
    T = T[~T.day.between("2024-11-01", "2025-03-31")].copy(); print(T.src.value_counts().to_dict(), "same day+sym twice:", int(T.duplicated(["day", "sym"]).sum())); T = T.drop_duplicates(["day", "sym"])
    T["hold"] = np.where(T.gap > 0, T.c0959 > T.orh, T.c0959 < T.orl); T["fail"] = np.where(T.gap > 0, T.c0959 < T.orl, T.c0959 > T.orh); T.to_parquet(D + "/signals.parquet")
    print(len(T), "gap events;", int(((T.rv15 >= 5) & T.hold).sum()), "V1 before type filter")
    Q = [(d, g.sym.tolist()) for d, g in T[(T.rv15 >= 3) | T.hold].groupby("day")]          # quiet non-holding gaps are never traded, so no quotes
    with ProcessPoolExecutor(5) as ex: S = pd.DataFrame([r for x in ex.map(batch, [Q[i:i + 16] for i in range(0, len(Q), 16)]) for r in x])
    S.to_parquet(D + "/spreads.parquet"); print(len(S), "spreads"); print(S.groupby("at").sp.describe().round(1))
