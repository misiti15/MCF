"""B15 data check: does each day's 1-minute pack cover the hold windows? Per day: last minute, minutes with SPY / few symbols, and lots whose entry-to-exit window holds no own bar or no SPY bar. Then P1-P8 again without lots or days whose bars are missing. Source: Live.
Educational only - not financial advice."""
import os
from pathlib import Path
from multiprocessing import Pool
import numpy as np, pandas as pd, lib15
S = Path(os.environ["B15"])
def day(a):
    d, y = a; b = pd.read_parquet(S / f"bars/1min-{d}.parquet", columns=["symbol", "ts"]); t = b.ts.dt.tz_convert("America/New_York"); b["m"] = t.dt.hour * 60 + t.dt.minute - 570; b = b[(b.m >= 0) & (b.m < 390)]; c = b.groupby("m").symbol.nunique().reindex(range(390), fill_value=0); spy = b[b.symbol == "SPY"].m
    h = c.to_numpy() > .1 * c.max(); have = np.cumsum(np.r_[0, h]); me, mx = (y.es // 60).clip(0, 389).astype(int).to_numpy(), (y["xs"] // 60).clip(0, 390).astype(int).to_numpy(); n = mx - me; miss = n - (have[mx] - have[me])
    return dict(date=d, minutes_ok=int(h.sum()), last_min=int(b.m.max()), spy_bars=len(spy), gaps=";".join(f"{a}-{b}" for a, b in runs(~h))), y[["lot"]].assign(miss=miss, held=n, exit_bar=h[np.maximum(mx - 1, 0)], entry_bar=h[np.maximum(me - 1, 0)])
def runs(z):
    i = np.flatnonzero(np.diff(np.r_[0, z.astype(int), 0])); return [(a, b - 1) for a, b in zip(i[::2], i[1::2])]
if __name__ == "__main__":
    x = lib15.load()
    with Pool(3) as p: r = p.map(day, list(x.groupby("date")), chunksize=1)
    D = pd.DataFrame([a for a, _ in r]); L = pd.concat([b for _, b in r]); y = x.merge(L, on="lot"); y["bad"] = ~(y.exit_bar & y.entry_bar); D = D.merge(y.groupby("date").bad.agg(["size", "sum"]).reset_index()); D.to_csv(lib15.RES / "a1_bars.csv", index=False); L.merge(y[["lot", "bad"]])[["lot", "bad", "miss", "held"]].to_csv(lib15.RES / "a1_bars_lots.csv", index=False)
    print(D[(D.minutes_ok < 389) | (D["sum"] > 0)].to_string()); print("bad lots", int(y.bad.sum())); print(y[y.bad].groupby(["date", "side"]).size())
    g = y[y.arena & (y.side == 1)]; net = lambda q: q.r.mean()
    rows = []; cells = [("as registered", g), ("no 12-15", g[g.date != "2026-12-15"]), ("no lots with missing bars", g[~g.bad])]
    for nm, q in cells:
        for c in ("r", "market", "group", "pick", "trading"): rows.append(dict(set=nm, part=c, **lib15.stat(q[c], q.date), p=lib15.flip_p(q[c], q.date), share=q[c].mean() / net(q)))
    s = y[y.arena & (y.side == -1) & (y.date != "2026-12-15")]
    for c in ("r", "market", "group", "pick", "trading"): rows.append(dict(set="SHORT no 12-15", part=c, **lib15.stat(s[c], s.date), p=lib15.flip_p(s[c], s.date), share=s[c].mean() / s.r.mean()))
    o = pd.DataFrame(rows); o.to_csv(lib15.RES / "a1_primary_barfix.csv", index=False); print(o.round(4).to_string())
    h = y[y.arena & (y.date != "2026-12-15")]; a, b = h[h.side == 1], h[h.side == -1]; v = a.groupby("date").pick.sum() / len(a) - b.groupby("date").pick.sum() / len(b); print("P7 no 12-15", v.sum(), lib15.flip_p(v.values, v.index))
