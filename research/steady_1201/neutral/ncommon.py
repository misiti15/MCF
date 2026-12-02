"""STEADY-1201 neutral leg: shared helpers (lock-guarded bar loading, splits, ETF classification, LIVE-L/LR8 per leg).
Reuses the mechanism leg's loader and cost cells. Educational only - not financial advice."""
import os, re, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + "/../mechanism")
import common as C  # noqa: E402  (load, split_of, assert_unlocked, CELLS, PB, PBL, LOCK)

ND = os.environ.get("NDATA", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ndata")
C.MDATA = ND  # tail bars (2026-11-05..11-27) fetched GET-only by fetch_tail.py land here as etf_tail.parquet
LOCK = C.LOCK
split_of = C.split_of
assert_unlocked = C.assert_unlocked

# Hedge candidates: sector / industry / thematic ETFs (+ SPY/QQQ/IWM as the broad fallback). Chosen per stock-month by the
# best prior-40-day R^2 of 5-minute returns (point-in-time; no hand mapping with hindsight).
HEDGES = ("SPY QQQ IWM XLK XLF XLE XLV XLI XLY XLP XLU XLB XLC XLRE SMH SOXX XBI IBB KRE KBE ITB XHB URA XME XOP OIH GDX "
          "GDXJ IGV ARKK KWEB FXI JETS ITA IYR ICLN CIBR IBIT COPX SLV GLD TAN").split()
ETF_RX = (r"\bETF\b|\bFund\b|ProShares|Direxion|iShares|SPDR|\bDaily\b|\b2X\b|\b3X\b|Leveraged|ETN|\bIndex\b|"
          r"Tradr|Defiance|GraniteShares|T-Rex|Roundhill|Grayscale|YieldMax|Sprott Physical|Trust ETF|Trust, Series|"
          r"Exchange-Traded")


def etf_set(universe_csv="/home/user/MCF/data/universe.csv"):
    u = pd.read_csv(universe_csv)
    s = set(u[u.name.str.contains(ETF_RX, case=False, na=False)].symbol) | set(HEDGES) | {"SPY", "VXX", "UVXY", "VIXY"}
    return s


def leg_cost_bps(price, width_bps, kind):
    """LIVE-L for one leg in bps of that leg's notional: cost_R * width = a + b * width (cells by price bucket x exit kind)."""
    price = np.asarray(price, float); w = np.asarray(width_bps, float); kind = np.asarray(kind).astype(str)
    pb = pd.cut(price, C.PB, labels=C.PBL, right=False).astype(str)
    ab = np.array([C.CELLS.get(f"{p}|{k}", C.CELLS[f"*|{k}"])[:2] for p, k in zip(pb, kind)], float).reshape(-1, 2)
    return ab[:, 0] + ab[:, 1] * w


def lr8_leg_bps(price, kind, spread_bps=0.0):
    """LR8 round trip in bps of notional (entry 1 bp, exit market max(1c,1bp)/stop max(2c,4bp), fees ~both sides) + spread."""
    p = np.asarray(price, float); kind = np.asarray(kind).astype(str)
    ex = np.where(kind == "stop", np.maximum(0.02, 4e-4 * p), np.maximum(0.01, 1e-4 * p))
    fees = 20.6e-6 * p + 0.000195 + 2 * 0.00005
    return 1e4 * (1e-4 * p + ex + fees) / p + np.asarray(spread_bps, float)
