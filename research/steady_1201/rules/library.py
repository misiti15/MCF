"""STEADY-1201 rules: the pre-declared indicator library (30 conditions, 95 condition-thresholds per side) and the
fixed bracket. Long definitions; the short version mirrors every directional quantity (s = -1). Educational only -
not financial advice."""
import numpy as np

# (id, family, feature key, op, thresholds). op: 'ge'  s-signed feature >= th; 'le'  s-signed feature <= th;
# 'rsi' long rsi <= th / short rsi >= 100-th; 'pb' long %B <= th / short %B >= 1-th; 'bo1' long (hod-c)/A <= th;
# 'bo2' close beyond the prior-n-bar extreme; 'nd' non-directional feature >= th; 'ndle' non-directional <= th;
# 'tod' time window index; 'stack' EMA stack level; 'breadth' long share >= th / short share <= 1-th.
LIB = [
    ("TR1", "trend", "vwap_dist", "ge", [0.0, 0.5, 1.0]),
    ("TR2", "trend", "ema20_slope", "ge", [0.0, 0.15, 0.3]),
    ("TR3", "trend", "stack", "stack", [1, 2]),
    ("TR4", "trend", "day_move", "ge", [0.0, 0.25, 0.5]),
    ("TR5", "trend", "ema20_dist", "ge", [0.0, 0.5]),
    ("MR1", "meanrev", "rsi2", "rsi", [10, 20, 30]),
    ("MR2", "meanrev", "rsi5", "rsi", [25, 35, 45]),
    ("MR3", "meanrev", "vwap_dist", "le", [-1.0, -2.0, -3.0]),
    ("MR4", "meanrev", "pctb", "pb", [0.0, 0.1, 0.25]),
    ("MR5", "meanrev", "off_extreme", "nd_dir", [0.25, 0.5, 0.75]),
    ("BO1", "breakout", "near_extreme", "nd_dir_le", [0.1, 0.3, 0.6]),
    ("BO2", "breakout", "new_extreme", "bo2", [6, 12, 24]),
    ("VO1", "volume", "rvol_cum", "nd", [1.0, 1.5, 2.5]),
    ("VO2", "volume", "rvol_bar", "nd", [1.5, 2.5, 4.0]),
    ("VO3", "volume", "dirvol_share", "nd_dir", [0.6, 0.75, 0.9]),
    ("VO4", "volume", "rvol_cum", "ndle", [0.8, 1.0]),
    ("MK1", "market", "spy_vwap", "ge", [0.0, 0.5, 1.0]),
    ("MK2", "market", "qqq_vwap", "ge", [0.0, 0.5, 1.0]),
    ("MK3", "market", "spy_vwap", "le", [0.0, -0.5, -1.0]),
    ("MK4", "market", "breadth", "breadth", [0.5, 0.6, 0.7]),
    ("MK5", "market", "relstr", "ge", [0.0, 0.25, 0.5]),
    ("MK6", "market", "relstr", "le", [0.0, -0.25, -0.5]),
    ("TM1", "time", "win", "tod", [1, 2, 3, 4]),
    ("GP1", "gap", "gap", "ge", [0.25, 0.5, 1.0]),
    ("GP2", "gap", "gap", "le", [-0.25, -0.5, -1.0]),
    ("GP3", "gap", "absgap", "ndle", [0.25, 0.5]),
    ("SP1", "speed", "ret3", "ge", [1.0, 2.0, 3.0]),
    ("SP2", "speed", "ret3", "le", [-1.0, -2.0, -3.0]),
    ("SP3", "speed", "rng_exp", "nd", [1.5, 2.5]),
    ("SP4", "speed", "dap", "nd", [0.02, 0.03]),
]
EXCL = [{"TR1", "MR3"}, {"MK1", "MK3"}, {"MK5", "MK6"}, {"GP1", "GP2", "GP3"}, {"SP1", "SP2"}, {"VO1", "VO4"},
        {"BO1", "MR5"}]
BITS = [(c[0], j) for c in LIB for j in range(len(c[4]))]          # bit index -> (cond id, threshold index)
BIT_OF = {b: i for i, b in enumerate(BITS)}
FAMILY = {c[0]: c[1] for c in LIB}
NBITS = len(BITS)                                                   # 95

# bracket (pre-declared): stop width W = max(ATR14 of 5-min bars, WMIN_BPS[price bucket] x entry / 1e4) where
# WMIN_BPS = max_kind a(bucket, kind) / 0.06 from LIVE-L cells_live.json (spread/fee term a/w <= 0.06R). 1R target,
# time stop 12 bars (60 min), flat at the 15:55 close, stop first inside a bar, gaps through a stop fill at the open.
TIME_STOP_BARS = 12
LAST_BAR = 76          # 15:50-15:55 bar; its close is the 15:55 flat
SIG_K = (1, 71)        # signal bar close 09:40 .. 15:30 (bar k closes at 09:35 + 5k)


def wmin_table(cells):
    out = {}
    for pb in ["5-10", "10-20", "20-50", "50-100", "100+"]:
        a = max(cells.get(f"{pb}|{k}", cells[f"*|{k}"])[0] for k in ("stop", "market", "target"))
        out[pb] = a / 0.06
    return out


def cond_bits(F, s):
    """F: dict of feature arrays (n,), s=+1/-1. Returns bool array (n, NBITS)."""
    n = len(F["vwap_dist"])
    B = np.zeros((n, NBITS), bool)
    with np.errstate(invalid="ignore"):
        for cid, fam, key, op, ths in LIB:
            for j, th in enumerate(ths):
                if op == "ge":
                    v = s * F[key] >= th
                elif op == "le":
                    v = s * F[key] <= th
                elif op == "rsi":
                    v = F[key] <= th if s > 0 else F[key] >= 100 - th
                elif op == "pb":
                    v = F[key] <= th if s > 0 else F[key] >= 1 - th
                elif op == "nd":
                    v = F[key] >= th
                elif op == "ndle":
                    v = F[key] <= th
                elif op == "nd_dir":
                    v = F[key + ("_l" if s > 0 else "_s")] >= th
                elif op == "nd_dir_le":
                    v = F[key + ("_l" if s > 0 else "_s")] <= th
                elif op == "bo2":
                    v = F[f"{key}{th}_l" if s > 0 else f"{key}{th}_s"] > 0
                elif op == "stack":
                    a = s * (F["ema9"] - F["ema20"]) > 0
                    v = a if th == 1 else a & (s * (F["ema20"] - F["ema50"]) > 0)
                elif op == "breadth":
                    v = F[key] >= th if s > 0 else F[key] <= 1 - th
                elif op == "tod":
                    v = F[key] == th
                B[:, BIT_OF[(cid, j)]] = np.nan_to_num(v, nan=False).astype(bool)
    return B


def pack(B):
    """bool (n, 95) -> two uint64 columns."""
    lo = np.zeros(len(B), np.uint64); hi = np.zeros(len(B), np.uint64)
    for i in range(B.shape[1]):
        if i < 64:
            lo |= B[:, i].astype(np.uint64) << np.uint64(i)
        else:
            hi |= B[:, i].astype(np.uint64) << np.uint64(i - 64)
    return lo, hi


def combo_mask(bits):
    lo = np.uint64(0); hi = np.uint64(0)
    for i in bits:
        if i < 64:
            lo |= np.uint64(1) << np.uint64(i)
        else:
            hi |= np.uint64(1) << np.uint64(i - 64)
    return lo, hi


def describe(bits):
    return " & ".join(f"{BITS[i][0]}@{dict((c[0], c[4]) for c in LIB)[BITS[i][0]][BITS[i][1]]}" for i in sorted(bits))
