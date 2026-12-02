"""ROUND 7 lookahead self-check (FIT data only): for sample (symbol, date, decision time) cells, every 1-minute bar
AFTER the decision minute (that day and all later days) is replaced by a random walk, the whole per-stock pipeline
(build7.p2: library on 1m/5m/15m/60m/daily, session levels, Hunch inputs, turns models, K6 inputs, all 181 MCF lab
setup masks and counts) is re-run, and the features of that cell must be identical to the unperturbed run. Any
difference = lookahead. (Cross-sectional ranks, Hunch refits, C20sim and betas are built from prior sessions only and
are checked by construction in assemble7.py.) Educational only - not financial advice."""
import pickle
import sys

import numpy as np
import pandas as pd

import build7 as B

CASES = [("AAPL", "2025-06-18", 0), ("TSLA", "2025-08-01", 2), ("JPM", "2024-10-15", 4), ("NVDA", "2025-04-09", 1),
         ("PLTR", "2025-09-12", 3), ("XOM", "2025-05-20", 2)]


def main():
    B.G["split"] = "FIT"
    P = {x["sym"]: x for x in map(B.p1, B.STOCKS[:30] + ["SPY", "QQQ", "IWM"]) if x}
    stocks = B.STOCKS
    B.STOCKS = [s for s in stocks[:30]]
    dates, Bt, idx, LC, disp = B.lab_context(P)
    turnm = {k: pickle.load(open(B.ROOT / f"research/turns_1130/model_{k}.pkl", "rb")) for k in ("I_DOWN", "I_UP")}
    B.init({"split": "FIT", "labctx": LC, "h3": B.h3ctx("FIT"), "turnm": turnm})
    orig_load = B.R4.load
    bad = 0
    for sym, d, t in CASES:
        base = B.p2(sym)
        lab, feat = base[0], base[1]
        i = np.flatnonzero((lab.date == d).to_numpy() & (lab.t == t).to_numpy())[0]
        ref = feat.iloc[i].astype(float)
        cut = pd.Timestamp(d + " 09:30", tz="America/New_York") + pd.Timedelta(minutes=int(B.DM[t]) + 1)

        def pert(s, sp, _cut=cut):
            b = orig_load(s, sp).copy()
            m = b.index >= _cut
            rng = np.random.default_rng(7)
            k = int(m.sum())
            px = float(b.close[~m].iloc[-1]) * np.exp(np.cumsum(rng.normal(0, 0.004, k)))
            b.loc[m, "open"] = px * (1 + rng.normal(0, 0.001, k)); b.loc[m, "close"] = px
            b.loc[m, "high"] = np.maximum(b.loc[m, "open"], px) * 1.002; b.loc[m, "low"] = np.minimum(b.loc[m, "open"], px) * 0.998
            b.loc[m, "volume"] = b.loc[m, "volume"].to_numpy() * rng.uniform(0.2, 5, k)
            return b
        B.R4.load = pert
        try:
            alt = B.p2(sym)
        finally:
            B.R4.load = orig_load
        j = np.flatnonzero((alt[0].date == d).to_numpy() & (alt[0].t == t).to_numpy())[0]
        new = alt[1].iloc[j].astype(float)
        diff = ~((ref == new) | (ref.isna() & new.isna()))
        lab_changed = float(alt[0].iloc[j].y) != float(lab.iloc[i].y)
        print(f"{sym} {d} t={t}: features differing {int(diff.sum())} of {len(ref)} {list(ref.index[diff])[:10]}; label changed (expected): {lab_changed}", flush=True)
        bad += int(diff.sum())
    print("LOOKAHEAD CHECK:", "PASS (0 differing features)" if bad == 0 else f"FAIL ({bad})")


if __name__ == "__main__":
    main()
