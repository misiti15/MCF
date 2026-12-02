"""STEADY-1201 (A) COST MAP. For every cached name (FIT window 2025-03..2025-09 only: descriptive, no outcome used for
selection) compute median price, 5-minute ATR(14) in bps, and the round-trip cost as a fraction of 1R for stops of
0.5/1/1.5/2/3 x ATR5 under LIVE-L (primary), LR8 (mcf/costs.py) and LR8 + quoted spread (journal decision quotes).
Also draws random entries (random day, minute 10:00-14:55, random side; 60-minute time exit) per name and k to measure
the per-trade gross R spread (sigma), the stop-out rate and the blended cost. Educational only - not financial advice."""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HIST, FRESH, livel_cost, lr8_cost, assert_unlocked

OUT = os.path.dirname(os.path.abspath(__file__)) + "/out"; os.makedirs(OUT, exist_ok=True)
K = [0.5, 1.0, 1.5, 2.0, 3.0]
SPR = pd.read_csv(os.path.dirname(os.path.abspath(__file__)) + "/spreads_by_symbol.csv", index_col=0)
ETF = set("SPY QQQ IWM DIA XLK XLF XLE XLV XLI XLY XLP XLU XLB XLC XLRE SMH XBI KRE TQQQ SQQQ SPXL SPXS UPRO SPXU TNA TZA SOXL SOXS TECL QLD SSO".split())
rng = np.random.default_rng(1201)
rows, draws = [], []
files = sorted(os.listdir(HIST))
for i, f in enumerate(files):
    if not f.endswith(".parquet"):
        continue
    sym = f[:-8]
    b = pd.read_parquet(f"{HIST}/{f}")
    b = b[(b.index >= "2025-03-01") & (b.index < "2025-10-01")]
    if len(b) < 20000:
        continue
    mn = b.index.hour * 60 + b.index.minute
    b = b[(mn >= 570) & (mn < 960)].copy()
    b["date"] = b.index.strftime("%Y-%m-%d"); b["mn"] = b.index.hour * 60 + b.index.minute
    assert_unlocked(b.date.unique())
    price = float(b.close.median()); dv = float((b.close * b.volume).groupby(b.date).sum().median())
    if price < 5 or dv < 20e6:
        continue
    f5 = b.resample("5min").agg({"high": "max", "low": "min", "close": "last"}).dropna()
    pc = f5.close.shift(1)
    tr = np.maximum(f5.high - f5.low, np.maximum((f5.high - pc).abs(), (f5.low - pc).abs()))
    atr = tr.rolling(14).mean() / f5.close * 1e4
    m5 = f5.index.hour * 60 + f5.index.minute
    atr_bps = float(atr[(m5 >= 600) & (m5 <= 930)].median())
    spr = float(SPR.med_bps.get(sym, np.nan))
    row = dict(symbol=sym, etf=sym in ETF, price=round(price, 2), dollar_vol_m=round(dv / 1e6, 1), atr5_bps=round(atr_bps, 2), spread_bps=spr)
    for k in K:
        w = k * atr_bps
        row[f"livel_mkt_{k}"] = float(livel_cost([price], [w], ["market"])[0])
        row[f"livel_stop_{k}"] = float(livel_cost([price], [w], ["stop"])[0])
        row[f"lr8_mkt_{k}"] = float(lr8_cost([price], [w], ["market"], [1])[0])
        row[f"lr8spr_mkt_{k}"] = row[f"lr8_mkt_{k}"] + (spr / w if spr == spr else np.nan)
        row[f"nspr_{k}"] = w / spr if spr == spr else np.nan
    # random entries: sigma of gross R, stop-out rate
    days = b.date.unique()
    O, H, L, C, D, M = (b[c].to_numpy() for c in ("open", "high", "low", "close", "date", "mn"))
    starts = {d: i for i, d in reversed(list(enumerate(D)))}
    atr1 = atr.reindex(b.index, method="ffill").to_numpy()
    for _ in range(25):
        d = rng.choice(days); t0 = int(rng.integers(600, 896)); side = int(rng.choice([-1, 1]))
        idx = np.where((D == d) & (M >= t0) & (M < t0 + 61))[0]
        if len(idx) < 40 or not np.isfinite(atr1[idx[0]]):
            continue
        e = O[idx[0]]; ab = atr1[idx[0]] * e / 1e4
        for k in K:
            stop = e - side * k * ab; px, kind = C[idx[-1]], "market"
            for j in idx:
                if (L[j] <= stop) if side > 0 else (H[j] >= stop):
                    px = (O[j] if ((O[j] < stop) if side > 0 else (O[j] > stop)) and j != idx[0] else stop); kind = "stop"; break
            draws.append(dict(symbol=sym, date=d, side=side, k=k, price=e, width_bps=k * atr1[idx[0]], kind=kind,
                              gross=side * (px - e) / (k * ab)))
    rows.append(row)
    if i % 100 == 0:
        print(i, sym, flush=True)
T = pd.DataFrame(rows); T.round(4).to_csv(OUT + "/costmap_symbols.csv", index=False)
Dr = pd.DataFrame(draws)
Dr["livel"] = livel_cost(Dr.price, Dr.width_bps, Dr.kind)
Dr["lr8"] = lr8_cost(Dr.price, Dr.width_bps, Dr.kind, Dr.side)
Dr.to_csv(OUT + "/costmap_random_draws.csv.gz", index=False)
print("names", len(T), "draws", len(Dr))
