"""STEADY-1201 rules: shared constants and helpers. Educational only - not financial advice."""
import math
import os
import numpy as np
import pandas as pd

HIST = "/home/user/MCF/data/cache_hist/1Min"
FRESH = "/home/user/MCF/data/cache_fresh/1Min"
LOCK = ("2024-11-01", "2025-02-28")
WORK = os.environ.get("STEADY_WORK", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/work")
ETFS = ["SPY", "QQQ", "IWM", "DIA", "XLF", "XLK", "XLE", "XLV", "XLI", "XLY", "XLP", "XLU", "XLB", "SMH", "XBI",
        "KRE", "GLD", "TLT", "EEM", "HYG"]
# leveraged / inverse / other ETFs and ETNs kept out of the stock ranking (pre-declared)
NOT_STOCK = set(ETFS) | {"TQQQ", "SQQQ", "SOXL", "SOXS", "SPXL", "SPXS", "SPXU", "UPRO", "TNA", "TZA", "LABU", "LABD",
                         "UVXY", "VXX", "SVXY", "TSLL", "NVDL", "NVDU", "NVDX", "MSTU", "MSTX", "CONL", "BITX", "IBIT",
                         "FBTC", "GBTC", "ETHA", "BITO", "FAS", "FAZ", "YINN", "YANG", "KOLD", "BOIL", "UCO", "SCO",
                         "SLV", "USO", "UNG", "VOO", "IVV", "VTI", "EFA", "FXI", "KWEB", "ARKK", "XOP", "XME", "GDX",
                         "GDXJ", "JNUG", "NUGT", "DUST", "TMF", "TMV", "TLH", "IEF", "SHY", "LQD", "JNK", "EWZ", "EWJ",
                         "IYR", "VNQ", "XRT", "XHB", "ITB", "OIH", "IGV", "SOXX", "USHY", "SGOV", "BIL", "AGG", "BND",
                         "TSLQ", "TSLZ", "AAPU", "AMZU", "NVD", "SQQQ", "QLD", "SSO", "SDS", "QID", "PSQ", "SH",
                         "DOG", "RWM", "SDOW", "UDOW", "URTY", "SRTY", "HIBL", "WEBL", "FNGU", "FNGD", "BULZ",
                         "ETHU", "SBIT", "BITU", "MSTZ", "PLTU", "AMDL", "SOXQ", "QQQM", "SPLG", "RSP", "SCHD",
                         "VUG", "VTV", "VEA", "VWO", "IEMG", "MCHI", "INDA", "EWT", "EWY", "XLC", "XLRE", "KBE",
                         "IWD", "IWF", "IJR", "IJH", "MDY", "TIP", "BKLN", "EMB", "MUB", "GOVT", "VGT", "VYM"}
N_STOCKS = 150
PRICE_MIN = 10.0


def in_lock(d):
    return LOCK[0] <= d <= LOCK[1]


def period(d):
    if ("2024-10-01" <= d <= "2024-10-31") or ("2025-03-01" <= d <= "2025-09-30"):
        return "FIT"
    if "2025-10-01" <= d <= "2026-11-27":
        return "CHECK"
    if "2023-01-03" <= d <= "2024-09-13":
        return "T2"
    return "none"


def day_t(r, dates):
    """day-clustered t of the mean per-trade R (residuals summed within day)."""
    r = np.asarray(r, float)
    if len(r) < 3:
        return float("nan")
    m = r.mean()
    e = pd.Series(r - m).groupby(np.asarray(dates)).sum().to_numpy()
    se = math.sqrt(float((e ** 2).sum())) / len(r)
    return m / se if se > 0 else float("nan")
