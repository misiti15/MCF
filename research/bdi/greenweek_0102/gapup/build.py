"""GW9 gapup - step 1: 2-year Move Hunt catalogue + decision-row panel from the 2-year lab frames (5-min, 09:50-15:00).
Source label: 2-year history bars (lab frames, research/history2y), 1,226-name minute-history universe (not the full ~3,000).
Definition mirrors research/bdi/moves/moves.py with two disclosed differences: decision points 09:50..14:30 (owner anchor: after
09:50; frames start there) and the forward window is the next 18 five-minute bars (90 min) capped at the 15:00 bar (frames end).
Locked block 2024-11-01..2025-02-28 never read (lib.months()). Usage: python build.py <scratch>. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "research/history2y"))
import lib
S = Path(sys.argv[1])
EXCL = {"SPY", "QQQ", "IWM", "DIA", "SQQQ", "SPXS", "SPXU", "SDS", "SH", "PSQ", "QID", "SOXS", "TZA", "SRTY", "TECS", "FAZ", "UVXY", "UVIX",
        "VXX", "VIXY", "SDOW", "LABD", "TSLQ", "NVDQ", "TSDD", "DUST", "YANG", "TQQQ", "SPXL", "UPRO", "SSO", "QLD", "SOXL", "TNA", "TECL",
        "FAS", "LABU", "NVDL", "TSLL", "MUU", "NUGT", "YINN", "UDOW", "SVIX", "SVXY", "CONL", "MSTU", "ETHU", "BITX"}
FEAT = ["gap", "fromOpen", "vwapDistPct", "rsi", "rsi5", "volumeRatio", "volumeSurge", "buyPressure", "heat", "dist_hod_atr", "dist_lod_atr",
        "dist_pdh_atr", "dist_pdl_atr", "atrPct", "flow3", "sma20_dist_pct"]
LAB = [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in ("t1s1",)]
W = 18
cat, panel, spy = [], [], []
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = lib.load_month(m, columns=["symbol", "date", "tod", "close", "high", "low", "atr_d", "adv20"] + FEAT + LAB, context=True)
    f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
    assert not f.date.between(*lib.LOCKED).any()
    sp = f[(f.symbol == "SPY")]; spy.append(sp[sp.tod == 950][["date", "gap", "fromOpen"]].assign(
        oc=sp.groupby("date").fromOpen.last().reindex(sp[sp.tod == 950].date).to_numpy()))
    f = f[~f.symbol.isin(EXCL) & (f.adv20 >= 95e6) & (f.close >= 5) & (f.atr_d > 0)].reset_index(drop=True)
    key = f.symbol + "|" + f.date; grp = key.ne(key.shift()).cumsum().to_numpy()
    hi, lo, cl = f.high.to_numpy(float), f.low.to_numpy(float), f.close.to_numpy(float); n = len(f)
    up = np.full(n, -np.inf); dn = np.full(n, np.inf); upk = np.zeros(n, int); dnk = np.zeros(n, int); nfw = np.zeros(n, int)
    c90 = np.full(n, np.nan)
    for k in range(1, W + 1):
        ok = np.zeros(n, bool); ok[:-k] = grp[k:] == grp[:-k]
        h = np.full(n, -np.inf); l = np.full(n, np.inf); h[:-k] = hi[k:]; l[:-k] = lo[k:]
        b = ok & (h > up); up[b] = h[b]; upk[b] = k
        b = ok & (l < dn); dn[b] = l[b]; dnk[b] = k
        nfw += ok
        cc = np.full(n, np.nan); cc[:-k] = cl[k:]; c90[ok] = cc[ok]       # last available close in the window
    a = f.atr_d.to_numpy(float)
    f["up_atr"] = np.where(nfw >= 6, (up - cl) / a, np.nan); f["dn_atr"] = np.where(nfw >= 6, (cl - dn) / a, np.nan)
    f["up_min"] = upk * 5; f["dn_min"] = dnk * 5; f["ret90_atr"] = (c90 - cl) / a; f["nfw"] = nfw
    f = f[(f.tod <= 1430) & f.up_atr.notna()]
    for side, col, mn in (("long", "up_atr", "up_min"), ("short", "dn_atr", "dn_min")):
        b = f.loc[f.groupby(["date", "symbol"])[col].idxmax()]
        b = b.sort_values(["date", col], ascending=[True, False]); b["rank"] = b.groupby("date").cumcount() + 1
        b = b[b["rank"] <= 25].assign(side=side, move_atr=b[col], move_min=b[mn])
        cat.append(b[["date", "side", "rank", "symbol", "tod", "move_atr", "move_min", "close", "atr_d", "adv20", "spy_fo", "breadth"] + FEAT])
    panel.append(f[f.tod.isin([950, 1000, 1030, 1100, 1300])][["date", "symbol", "tod", "close", "atr_d", "adv20", "up_atr", "dn_atr", "ret90_atr",
                                                            "spy_fo", "qqq_fo", "breadth"] + FEAT + LAB].astype({c: "float32" for c in FEAT + LAB}))
    print(m, len(f), flush=True); del f
pd.concat(cat, ignore_index=True).to_parquet(S / "cat2y.parquet")
pd.concat(panel, ignore_index=True).to_parquet(S / "panel.parquet")
pd.concat(spy, ignore_index=True).rename(columns={"gap": "spy_gap", "fromOpen": "spy_fo950", "oc": "spy_fo1500"}).to_csv(S / "spy_days.csv", index=False)
