"""Point-in-time daily features (all from sessions < d, per contiguous segment so nothing spans the locked block),
universe flag and the in-play download selection. Educational only - not financial advice."""
import numpy as np, pandas as pd, sclib as L
S = L.SCD
ADV_MIN = 2e6; PMIN, PMAX = 1.0, 50.0; SEL_ATR = 1.2


def build():
    a = pd.read_parquet(S / "daily_all.parquet")
    a = a[~a.sym.isin(["SPY", "IWM"])].copy()
    a["seg"] = (a.date > L.LOCK[1]).astype(int)
    a = a.sort_values(["sym", "seg", "date"]).reset_index(drop=True)
    g = a.groupby(["sym", "seg"], sort=False)
    pc = g.c.shift(1)
    tr = np.maximum(a.h, pc) - np.minimum(a.l, pc)
    tr = tr.fillna(a.h - a.l)
    a["pc"] = pc
    a["atr"] = tr.groupby([a.sym, a.seg]).transform(lambda s: s.shift(1).rolling(14, min_periods=14).mean())
    dv = a.c * a.v
    a["adv20"] = dv.groupby([a.sym, a.seg]).transform(lambda s: s.shift(1).rolling(20, min_periods=20).mean())
    a["advsh20"] = a.v.groupby([a.sym, a.seg]).transform(lambda s: s.shift(1).rolling(20, min_periods=20).mean())
    pc2 = g.c.shift(2)
    a["pd_ret_atr"] = (pc - pc2) / a.atr
    a["pd_ret"] = pc / pc2 - 1
    a["pd_vr"] = g.v.shift(1) / a.v.groupby([a.sym, a.seg]).transform(lambda s: s.shift(2).rolling(20, min_periods=20).mean())
    ph, pl = g.h.shift(1), g.l.shift(1)
    a["pd_clpos"] = (pc - pl) / (ph - pl)
    a["pdh"], a["pdl"] = ph, pl
    a["uni"] = (a.pc >= PMIN) & (a.pc <= PMAX) & (a.adv20 >= ADV_MIN) & a.atr.notna() & (a.atr > 0)
    up = (a.h - np.minimum(a.o, a.pc)) / a.atr; dn = (np.maximum(a.o, a.pc) - a.l) / a.atr
    a["sel_move"] = (up >= SEL_ATR) | (dn >= SEL_ATR)
    a["sel_d2"] = (a.pd_ret_atr.abs() >= 1.5) & (a.pd_vr >= 2.0)
    a["sel"] = a.uni & (a.sel_move | a.sel_d2)
    w = pd.Series("OUT", index=a.index)
    for k, (x, y) in L.WIN.items():
        w[(a.date >= x) & (a.date <= y)] = k
    a["win"] = w
    assert not a.date.map(L.locked).any()
    return a


if __name__ == "__main__":
    a = build()
    a.to_parquet(S / "dfeat.parquet", index=False)
    u = a[a.uni & (a.win != "OUT")]
    print("universe name-days", len(u), u.groupby("win").size().to_dict())
    print("names/day", u.groupby(["win"]).apply(lambda x: x.groupby("date").size().median()).to_dict())
    s = u[u.sel]
    print("selected", len(s), s.groupby("win").size().to_dict(), "frac", round(len(s) / len(u), 3))
    print("by src", s.groupby("src").size().to_dict(), u.groupby("src").size().to_dict())
