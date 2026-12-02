"""ROUND 3 shared helpers: vehicles, underlyings, breadth lists, lock-guarded loader (local caches + round-3 scratch
fetches), splits, costs (re-exported from ../mechanism/common.py). Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../mechanism")
from common import split_of, assert_unlocked, livel_cost, lr8_cost, dstats, LOCK, HIST, FRESH  # noqa

MD = os.environ.get("MDATA3", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mdata3")
# family key -> (bull, bear) vehicles; UND = underlying used for the signal
VEH = {"SEMI": ["SOXL", "SOXS"], "NDX": ["TQQQ", "SQQQ"], "RUT": ["TNA", "TZA"], "TECH": ["TECL", "TECS"],
       "BIO": ["LABU", "LABD"], "FIN": ["FAS", "FAZ"], "GOLD": ["NUGT", "DUST"], "SPX": ["SPXL", "SPXS"]}
UND = {"SEMI": "SMH", "NDX": "QQQ", "RUT": "IWM", "TECH": "XLK", "BIO": "XBI", "FIN": "XLF", "GOLD": "GDX", "SPX": "SPY"}
BREADTH = {"SEMI": "NVDA AMD AVGO MU QCOM TXN INTC AMAT LRCX KLAC MRVL ADI NXPI ON MCHP".split(),
           "NDX": "AAPL MSFT NVDA AMZN META GOOGL TSLA AVGO COST NFLX AMD ADBE CSCO PEP QCOM".split(),
           "TECH": "AAPL MSFT NVDA AVGO ORCL CRM ADBE AMD CSCO ACN IBM NOW INTU QCOM TXN".split(),
           "FIN": "JPM BAC WFC GS MS C SCHW AXP BLK USB PNC".split()}
# SPX, RUT, BIO and GOLD use the union of all lists as "market breadth" (no clean constituent history for them)
_SCR = None


def _scratch(sym):
    global _SCR
    if _SCR is None:
        _SCR = [f"{MD}/{f}" for f in ("hist1.parquet", "hist2.parquet", "hist3.parquet", "tail.parquet", "tail2.parquet") if os.path.exists(f"{MD}/{f}")]
    out = []
    for p in _SCR:
        x = pd.read_parquet(p, filters=[("symbol", "==", sym)])
        if len(x):
            out.append(x.set_index("ts").drop(columns="symbol"))
    return out


def load(sym):
    """1-minute RTH bars 2022-10..2026-11-27, locked block dropped before anything reads the frame."""
    parts = [pd.read_parquet(p) for p in (f"{FRESH}/{sym}.parquet", f"{HIST}/{sym}.parquet") if os.path.exists(p)]
    parts = [p[["open", "high", "low", "close", "volume"]] for p in parts] + _scratch(sym)
    if not parts:
        return None
    for p in parts:
        p.index = pd.DatetimeIndex(p.index).tz_convert("America/New_York")
    b = pd.concat(parts)
    b = b[~b.index.duplicated(keep="last")].sort_index()
    ds = b.index.strftime("%Y-%m-%d")
    keep = ~((ds >= LOCK[0]) & (ds <= LOCK[1])) & (ds <= "2026-11-27")
    b = b[keep]; ds = ds[keep]
    mn = b.index.hour * 60 + b.index.minute
    rth = (mn >= 570) & (mn < 960)
    b = b[rth].copy(); b["date"] = ds[rth]; b["mn"] = mn[rth]
    assert_unlocked(b.date.unique())
    return b
