"""T5: at the poll where Live's setup daily stop first fired, lot by lot: Live's contribution (poll log mtm; closed R from the journal, LR8) against the
engine's own lot (LEAKSIP, closed LR8 or marked on the same bars). Splits the gap into open-lot fill price, open-vs-closed state, closed-lot R, lots only one side holds.
usage: stop_gap.py <scratch>   Educational only - not financial advice."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
S = Path(sys.argv[1]); ARM = "LEAKSIP"; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "t4_replay/scripts"))
import ka_score as K
R = S / "eng/roots/cap"; UT = lambda x: pd.to_datetime(x, utc=True, format="ISO8601"); NY = "America/New_York"
D = pd.read_csv(H / f"daily_stop_{ARM}.csv", keep_default_na=False); out = []; B = {}; JT = {}
for x in D.itertuples():
    if x.date not in JT:
        JT[x.date] = K.load_root(R, [x.date])[0]; B[x.date] = {k: g for k, g in pd.read_parquet(R / x.date / "bars/1min.parquet").groupby("symbol", observed=True)}
    w = x.live_first_le2_any_check or x.live_first_stop_row or x.eng_first_stop_row; t = pd.Timestamp(f"{x.date} {w}", tz=NY).tz_convert("UTC")
    L = JT[x.date]; L = L[(L.setup == x.setup) & (L.entry_utc < t)]; f = S / f"eng/runs/test_{ARM}/{x.account}/{x.date}/{x.setup}.trades.csv.gz"; E = pd.DataFrame(K.lots_from_run(str(f), x.account, x.date))
    raw = pd.read_csv(f, keep_default_na=False, na_values=[""], dtype={"symbol": str}); E["xu"] = [UT(raw[(raw.symbol == s) & (raw.signal_time == g)].exit_time.astype(str)).max() for s, g in zip(E.symbol, E.signal_time)]
    E["eu"] = UT(E.entry_time.astype(str)); E = E[E.eu < t]
    def val(sym, side, en, st, r, xu):
        if xu <= t: return r, "closed"
        b = B[x.date][sym]; b = b[b.ts + pd.Timedelta(minutes=1) <= t]
        if not len(b): return 0.0, "open"
        c = float(b.close.iloc[-1]); return (side * (c - en) - max(.01, 1e-4 * c)) / abs(en - st), "open"
    G = dict(fill=0.0, state=0.0, closed=0.0, one_side=0.0); vl = ve = 0.0; used = set(); n1 = 0
    for l in L.itertuples():
        a, sa = val(l.symbol, l.side, l.entry, l.stop, l.r, UT(str(l.exit_time))); vl += a
        c = E[(E.symbol == l.symbol) & ((E.eu - l.entry_utc).dt.total_seconds().abs() <= 180) & ~E.index.isin(used)]
        if not len(c): G["one_side"] += a; n1 += 1; continue
        e = c.iloc[0]; used.add(c.index[0]); b, sb = val(e.symbol, e.side, e.entry, e.stop, e.r, e.xu); ve += b
        G["fill" if sa == sb == "open" else "closed" if sa == sb else "state"] += a - b
    for i, e in E[~E.index.isin(used)].iterrows(): b, _ = val(e.symbol, e.side, e.entry, e.stop, e.r, e.xu); ve += b; G["one_side"] -= b; n1 += 1
    out.append(dict(setup=x.setup[:40], date=x.date, at=w, live_lots=len(L), eng_lots=len(E), one_side_lots=n1, live=round(vl, 2), eng=round(ve, 2), gap=round(vl - ve, 2), **{k: round(v, 2) for k, v in G.items()}))
o = pd.DataFrame(out); o.to_csv(H / "stop_gap.csv", index=False); print(o.to_string())
