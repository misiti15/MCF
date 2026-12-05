"""top5_1205 bench: the PLAN.md grid (5 setups x 12 one-knob rows) + the 8 Part A parents, on T3 and T2, through the
round-5 engine (r5lib / evalx / bench10: chain -> 1-minute walk -> LIVE-L + LR8 costs -> testing book). No new simulator.
Raw hits = the round-5/6 T2 / T3 raw files (read-only, RAW dir); bars = bench_cache (read-only, R5_T2 / R5_T3).
    cwd = engine root;  env WBT, R5_T2, R5_T3, WB_ONLY (ids json);  python bench_1205.py WIN OUTDIR [workers] [RAWDIR]
Educational only - not financial advice. Locked block 2024-11-01..2025-02-28 never read."""
import json, os, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path.cwd() / "research/pyramid_1124/round5_1205"))
import r5lib as R  # noqa: E402

RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30")}
PARTB = ["ULT-05-withgap-cont-long", "NS1-rsidip-rsi5pop-long", "CWT09-gapdn-vwaploss-g10-short",
         "CWT05-flush-m05-v5-long", "NM-ETF-late-dip-di-long"]
PARTA = PARTB + ["RW3-gapdn-rsi5pop-flowsell-short-FD", "CWT14-failbrk-orl-p10-long-WB5",
                 "NM-RWR4-ns2-up3-qqqup-slopedn-short"]
HALF = {"ULT-05-withgap-cont-long": 1208, "NS1-rsidip-rsi5pop-long": 1040, "CWT09-gapdn-vwaploss-g10-short": 1245,
        "CWT05-flush-m05-v5-long": 1225, "NM-ETF-late-dip-di-long": 1430}


def kind(name: str) -> str:  # same rule as research/bdi/top20/conditions_live_1205.py
    n = (name or "").lower()
    lev = any(k in n for k in ("2x", "3x", "-1x", "ultra", "leveraged", "daily bull", "daily bear", "bull 2", "bull 3",
                               "bear 2", "bear 3", "inverse", "2x long", "short qqq"))
    etf = lev or any(k in n for k in (" etf", " etn", " fund", "ishares", "spdr", "proshares", "direxion", "invesco qqq",
                                       "vaneck", "graniteshares", "t-rex", "defiance", "tradr", "grayscale"))
    return "lev_etf" if lev else "etf" if etf else "stock"


UNI = pd.read_csv("data/universe.csv")[["symbol", "name"]]
KIND = dict(zip(UNI.symbol, UNI.name.map(kind)))


def grid(p):
    """[(id, spec, row filter or None)] - PLAN.md section 3, one knob per row."""
    st = R.E.INV[p]; side = st["side"]; lo, hi = st["w_lo"], st["w_hi"]; h = HALF[p]
    nt = st["struct"] and p in ("ULT-05-withgap-cont-long", "CWT09-gapdn-vwaploss-g10-short")  # no target
    ult = p == "ULT-05-withgap-cont-long"
    g = [("K01", {"stop_scale": 0.75}, None),
         ("K02", {"trail": (1.0, 1.0)} if nt else {"tgt_scale": 0.75}, None),
         ("K03", {"tstop": 30, "tstop_r": 99.0} if ult else {"tstop": 30, "tstop_r": 0.25}, None),
         ("K04", {"tstop": 60, "tstop_r": 99.0} if ult else {"tstop": 60, "tstop_r": 0.25}, None),
         ("K05", {"window": (max(950, lo), h - 1)}, None),
         ("K06", {"window": (h, min(1500, hi))}, None),
         ("K07", {}, lambda x: x.entry >= 20),
         ("K08", {}, (lambda x: x.spy_fo >= -0.10) if side > 0 else (lambda x: x.spy_fo <= 0.10)),
         ("K09", {"min_adv": 1.2 * st["min_adv"]}, None),
         ("K10", {}, lambda x: x.symbol.map(KIND).fillna("stock") != "lev_etf"),
         ("K11", {"refire": False} if ult else {"refire": True, "cooldown": 6}, None)]
    k12 = {"ULT-05-withgap-cont-long": lambda x: ~((x.tod >= 1030) & (x.tod < 1130)),
           "NS1-rsidip-rsi5pop-long": lambda x: ~(x.spy_fo > 0.10),
           "CWT09-gapdn-vwaploss-g10-short": lambda x: x.tod >= 1130,
           "CWT05-flush-m05-v5-long": lambda x: ~((x.atr_d_pct >= 2) & (x.atr_d_pct < 3.5)),
           "NM-ETF-late-dip-di-long": lambda x: ~((x.gap >= -3) & (x.gap < -1))}[p]
    g.append(("K12", {}, k12))
    return g


if __name__ == "__main__":
    win, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    raw = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("/tmp/claude-0/s/804116598332/scratchpad/pk/bench")
    a, b = RANGE[win]
    H = pd.concat([pd.read_parquet(f) for f in sorted(raw.glob(f"raw_{win}_*.parquet"))], ignore_index=True)
    H["setup"] = H.setup.astype(str); H = H[H.setup.isin(PARTA) & (H.date >= a) & (H.date <= b)]
    R.B.no_locked(H.date.unique())
    H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    T, nconf = [], 0
    for p in PARTA:
        hp = H[H.setup == p]
        t = R.E.build(hp, {"parent": p})
        T.append(t.assign(var=f"{p}|P00"))
        if p in PARTB:
            for k, spec, flt in grid(p):
                x = hp[flt(hp).to_numpy(bool)] if flt is not None else hp
                t = R.E.build(x, {"parent": p, **spec})
                nconf += 1
                if len(t):
                    T.append(t.assign(var=f"{p}|{k}"))
    T = pd.concat(T, ignore_index=True)
    print(win, "configs", nconf, "trades to walk", len(T), flush=True)
    books = R.score_trades(T, workers=nw, cache=win)
    pickle.dump(books, open(out / f"books_{win}.pkl", "wb"))
    print("done", win, len(books), flush=True)
