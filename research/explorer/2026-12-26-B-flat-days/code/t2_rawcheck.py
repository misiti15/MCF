"""B14 Part 2 check (post hoc, no config): rebuilds a random sample of quiet events from the raw 5-minute parquet files with clock-time code that does not use the panel arrays: side condition, beta, z (events A and C), SPY tape label, entry, hedged 60-minute move. B's peer z is not rebuilt. python t2_rawcheck.py. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib, t2_events as T
from panel import HALF, BAD
SKIP = HALF | BAD
def bars(sym, rg):
    x = pd.read_parquet(lib.D / f"5Min_{rg}" / f"{sym.replace('/', '_')}.parquet").drop_duplicates("ts"); t = x.ts.dt.tz_convert("America/New_York"); x["d"] = t.dt.strftime("%Y-%m-%d"); x["hm"] = t.dt.strftime("%H:%M"); x = x[(x.hm >= "09:30") & (x.hm < "16:00")]; return x[~x.d.isin(SKIP)]
def at(hm, m): t = pd.Timestamp("2000-01-01 " + hm) + pd.Timedelta(minutes=m); return t.strftime("%H:%M")
d = T.load(); d = d[d.tape == 0]; S = pd.concat([g.sample(20, random_state=5) for _, g in d.groupby(["ev", "rg"])]); SP = {rg: bars("SPY", rg) for rg in ("old", "new")}; bad = []; diff = []
for e in S.itertuples():
    x, m = bars(e.symbol, e.rg), SP[e.rg]; g = np.unique(m.d); days = list(g[(g < e.date)][-60:]); full = sorted(set(at("09:30", 5 * i) for i in range(78)))
    def ret(b): c = b[b.d.isin(days)].pivot(index="d", columns="hm", values="close").reindex(index=days, columns=full).ffill(axis=1); o = b[(b.hm == "09:30")].set_index("d").open.reindex(days); return pd.concat([o, c], axis=1).pct_change(axis=1, fill_method=None).iloc[:, 1:], c
    rs, cs = ret(x); rm, cm = ret(m); ok = rs.notna().all(axis=1); beta = np.clip((rs[ok] * rm[ok]).sum().sum() / (rm[ok] ** 2).sum().sum(), .2, 2.5); td, mt = x[x.d == e.date].set_index("hm"), m[m.d == e.date].set_index("hm"); en, ex = at(e.slot, 5), at(e.slot, 65)
    h = e.side * ((td.open[ex] / td.open[en] - 1) - beta * (mt.open[ex] / mt.open[en] - 1)) * 1e4; w = td[(td.index >= "09:50") & (td.index < e.slot)]; pos = (w.close.iloc[-1] - w.low.min()) / (w.high.max() - w.low.min()); last = at(e.slot, -5)
    r = (cs[last] / x[x.hm == "09:50"].set_index("d").open.reindex(days) - 1) - beta * (cm[last] / m[m.hm == "09:50"].set_index("d").open.reindex(days) - 1); now = (w.close.iloc[-1] / td.open["09:50"] - 1) - beta * (mt.close[last] / mt.open["09:50"] - 1); z = now / np.sqrt((r ** 2).mean())
    q = m[(m.hm >= "09:50") & (m.hm < e.slot)].groupby("d").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last")); mv, rg_ = (q.c / q.o - 1).abs(), (q.h - q.l) / q.o; quiet = mv[e.date] <= mv[days].median() and rg_[e.date] <= rg_[days].median()
    side = {"A": pos <= .1 if e.side == 1 else pos >= .9, "B": True, "C": z * e.side >= 2.5}[e.ev]; diff.append((h - e.h60, beta - e.beta)); 
    if not (quiet and side and abs(h - e.h60) < .05): bad.append((e.ev, e.symbol, e.date, e.slot, e.side, round(h, 2), round(e.h60, 2), round(beta - e.beta, 4), quiet, side, round(z, 2)))
D = np.abs(np.array(diff)); print("checked", len(S), "| max |move diff| bp", D[:, 0].max().round(3), "| max |beta diff|", D[:, 1].max().round(4), "| mismatches", len(bad)); [print(b) for b in bad]
