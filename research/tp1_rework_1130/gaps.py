"""TP1-REWORK-1130: symbol-day gap table from fetch_open.py output (PREREG 'Data'), and the four pre-registered skip
masks. Shared by tp_score.py (bench), tp_book.py (Primary book) and tp_live.py (live). Educational only - not financial
advice."""
from pathlib import Path
import numpy as np, pandas as pd

LOCK = ("2024-11-01", "2025-02-28")
CONFIGS = ["TP1", "TP1-D", "TP1-N", "TP1-T"]


def gap_table(D: Path) -> pd.DataFrame:
    m = pd.read_parquet(D / "m930.parquet"); d = pd.read_parquet(D / "daily.parquet")
    for x in (m, d):
        assert not ((x.date >= LOCK[0]) & (x.date <= LOCK[1])).any(), "locked block row found"
    cal = sorted(d[d.symbol == "SPY"].date.unique())
    prev = dict(zip(cal[1:], cal[:-1]))
    d = d.sort_values(["symbol", "date"]).reset_index(drop=True)
    d["pdate"] = d.groupby("symbol").date.shift(1); d["pc"] = d.groupby("symbol").cd.shift(1)
    ok = d.pdate == d.date.map(prev)            # prior close only from the immediately preceding session
    d.loc[~ok, "pc"] = np.nan
    tr = np.maximum(d.hd - d.ld, np.maximum((d.hd - d.pc).abs(), (d.ld - d.pc).abs()))
    d["atr14"] = tr.groupby(d.symbol).transform(lambda s: s.shift(1).rolling(14, min_periods=14).mean())
    m = m.sort_values(["symbol", "date"]).reset_index(drop=True)
    m["vmed20"] = m.groupby("symbol").v930.transform(lambda s: s.shift(1).rolling(20, min_periods=10).median())
    m["vw930"] = m.vw930.where(m.vw930 > 0, (m.h930 + m.l930 + m.c930) / 3)
    k = m.merge(d[["symbol", "date", "pc", "atr14", "od"]], on=["symbol", "date"], how="left")
    k["gP"] = (k.o930 / k.pc - 1) * 100; k["gV"] = (k.vw930 / k.pc - 1) * 100; k["gO"] = (k.od / k.pc - 1) * 100
    k["d"] = k.gP - k.gV; k["atr_pct"] = k.atr14 / k.pc * 100
    return k[["symbol", "date", "o930", "vw930", "v930", "vmed20", "pc", "od", "gP", "gV", "gO", "d", "atr_pct"]]


def skip_masks(x: pd.DataFrame) -> dict:
    """x has gP, gV, d, atr_pct, v930, vmed20. Missing gP/gV -> keep (as live). Returns {config: skip bool array}."""
    miss = x.gP.isna() | x.gV.isna()
    sd = (x.gP < 0) != (x.gV < 0); ad = x.d.abs()
    tp1 = sd | (ad > 1.0)
    tpd = (x.gP < 0) & ((x.gV >= 0) | (x.d < -1.0))
    atr = x.atr_pct.fillna(0.0)                 # ATR missing -> the noise term is 0 (1 pp floor only)
    tpn = (sd & (ad > 0.1 * atr)) | (ad > np.maximum(1.0, 0.5 * atr))
    thin = x.vmed20.isna() | (x.v930 < 0.5 * x.vmed20)
    tpt = tp1 & thin
    return {c: (v & ~miss).to_numpy(bool) for c, v in zip(CONFIGS, (tp1, tpd, tpn, tpt))}
