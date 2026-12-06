"""OPTIONS_HOLD_1206 shared constants. Educational only - not financial advice."""
ETF = "SPY QQQ IWM".split()
A = "ARM SPCX BE XOM NBIS MSTR SKHY IBIT SNDK".split()
B = "NVDA AMD AVGO GOOG NFLX PLTR ORCL PANW CRWD SMCI APP MRNA V JPM INTC TGT HOOD IREN MARA TLT USO".split()
NAMES = ETF + A + B
GROUP = {**{n: "ETF" for n in ETF}, **{n: "A" for n in A}, **{n: "B" for n in B}}
DTES = [0, 1, 2, 3, 5, 7, 10, 14, 21, 30, 45, 60]
DTE_HI = DTES[1:] + [75]
DELTAS = [0.3, 0.5, 0.7]
SEGS = [("2024-01-19", "2024-10-24"), ("2025-03-03", "2026-11-27")]
BUCKETS = [("no move", -0.25, 0.25), ("+0.5 ATR", 0.25, 0.75), ("+1 ATR", 0.75, 1.5), ("+2 ATR", 1.5, 2.5),
           ("+3 ATR", 2.5, 3.5), ("wrong-way 1 ATR", -1.5, -0.75)]
