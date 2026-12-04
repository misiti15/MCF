"""Round 4 wave 2 (W/PREREG.md): re-walk the B1 / B6 / B7 signals with a wider risk unit or a structural stop and a
hold-to-15:55 exit, using the existing labeler mcf.research.setup_lab._outcomes_asym on frames + 15:05..15:55 tail rows.
    python wave2.py SCANDIR OUTDIR [months...]
Educational only - not financial advice."""
from __future__ import annotations
import sys, time
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import r4lib as L  # noqa: E402
from mcf.research.setup_lab import _outcomes_asym  # noqa: E402

CFG = {"W1": ("B1", 0.5, 1.0, 1.0), "W2": ("B1", 0.5, 1000.0, 1.0), "W3": ("B6", 0.5, 1.0, 1.0),
       "W4": ("B6", "struct", 1000.0, 1.0), "W5": ("B7", 0.5, 1.0, 1.0), "W6": ("B7", "struct", 1000.0, 1.0)}


def tail_rows(month, t2):
    a = pd.Timestamp(month + "-01")
    src = L.T2HEAD if t2 else L.HT
    ht = pd.read_parquet(src, filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht = ht[ht["tod"] > 1500].copy()
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date.astype(str)
    return pd.DataFrame({"symbol": ht.symbol, "date": ht.date, "tod": ht.tod.astype(int), "close": ht.c, "high": ht.h,
                         "low": ht.l})


def run_month(m, scan, out):
    t0 = time.time()
    t2 = m <= "2024-09"
    T = pd.read_parquet(Path(scan) / f"trades_{m}.parquet")
    T = T[T.cfg.isin(["B1", "B6", "B7"])]
    if not len(T):
        return m, 0
    f = L.load_month(m, cols=["vwapDistPct"], context=False)
    f = f[(f.tod >= 950) & (f.tod <= 1500)]
    keys = T[["symbol", "date"]].drop_duplicates()
    f = f.merge(keys, on=["symbol", "date"])
    hd = L.head_rows(m, t2).merge(keys, on=["symbol", "date"])
    tl = tail_rows(m, t2).merge(keys, on=["symbol", "date"])
    rows = []
    for (sym, d), g in f.groupby(["symbol", "date"], sort=False):
        g = g.sort_values("tod")
        h = hd[(hd.symbol == sym) & (hd.date == d)]
        fh_hi = np.nanmax(np.r_[h.high.to_numpy(float), g.high[g.tod <= 1030].to_numpy(float)]) if True else np.nan
        tt = tl[(tl.symbol == sym) & (tl.date == d)].sort_values("tod")
        day = pd.concat([g[["tod", "close", "high", "low", "atr_d"]], tt[["tod", "close", "high", "low"]].assign(atr_d=g.atr_d.iat[0])],
                        ignore_index=True)
        hh, mm = day.tod // 100, day.tod % 100
        day.index = pd.DatetimeIndex(pd.to_datetime(d) + pd.to_timedelta(hh * 60 + mm, unit="m"))
        for _, t in T[(T.symbol == sym) & (T.date == d)].iterrows():
            i = int(np.flatnonzero(day.tod.to_numpy() == t.tod)[0])
            for c, (src, rf, up, dn) in CFG.items():
                if t.cfg != src:
                    continue
                dd = day.copy()
                e = dd.close.iat[i]
                if rf == "struct":
                    R = fh_hi - e
                    if not (R > 0):
                        continue
                    dd.iloc[i, dd.columns.get_loc("atr_d")] = R / 0.25
                    rfrac = 0.25
                else:
                    rfrac = rf; R = rf * dd.atr_d.iat[i]
                if not (R >= 0.001 * e):
                    continue
                o = _outcomes_asym(dd, rfrac, 0.0, up, dn, close_by=1555)
                gross = -o["r_long"][i] if False else o["r_short"][i]
                win = o["win_short"][i]
                kind = "target" if win == 1 else ("stop" if np.isclose(gross, -dn, atol=1e-9) else "market")
                wb = R / e * 1e4
                cl = L.livel_cost([e], [wb], [kind])[0]; c8 = L.lr8_cost([e], [wb], [kind], -1)[0]
                bor = 1.2e-4 * e / R
                # minutes held: first bar after entry where the exit happened (5-minute resolution)
                rows.append(dict(cfg=c, symbol=sym, date=d, tod=int(t.tod), side=-1, price=e, risk_bps=wb, gross=gross,
                                 kind=kind, net=gross - cl - bor, net8=gross - c8 - bor))
    o = pd.DataFrame(rows)
    if len(o):
        o["split"] = L.split_of(o.date)
        L.no_locked(o.date.unique())
        o.to_parquet(Path(out) / f"w2_{m}.parquet", index=False)
    return m, len(o), round(time.time() - t0)


if __name__ == "__main__":
    scan, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    ms = sys.argv[3:] or sorted(p.stem.split("_", 1)[1] for p in Path(scan).glob("trades_*.parquet"))
    for m in ms:
        if not (out / f"w2_{m}.parquet").exists():
            print(run_month(m, scan, out), flush=True)
