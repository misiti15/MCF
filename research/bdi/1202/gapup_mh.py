"""BDI 1202, queue mech-gapup-movehunt (C3-MECH study 1, descriptive): what moved on SPY gap-up sessions in the Move Hunt
catalogue (research/bdi/moves/moves.csv, 'all' set, top 25 per side, 2026-10-29..12-02) vs the other sessions. Gap = SPY open
vs prior close (SIP daily, Alpaca market-data GET). Descriptive only, 0 configs; it feeds the pre-registration of GUX-1202.
Usage: python gapup_mh.py. Educational only - not financial advice."""
import sys
from datetime import datetime
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.data.priors import _client
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
HERE = Path(__file__).resolve().parent
C = pd.read_csv(HERE.parent / "moves" / "moves.csv"); C = C[C.set == "all"]
b = _client().get_stock_bars(StockBarsRequest(symbol_or_symbols="SPY", timeframe=TimeFrame.Day, start=datetime(2026, 10, 20),
                             end=datetime(2026, 12, 3), feed="sip")).df.droplevel(0)
b.index = b.index.tz_convert("America/New_York").strftime("%Y-%m-%d")
gap = (b.open / b.close.shift(1) - 1) * 100; oc = (b.close / b.open - 1) * 100
C["spy_gap"] = C.date.map(gap); C["spy_oc"] = C.date.map(oc)
C["dt"] = np.where(C.spy_gap >= 0.30, "gap-up", np.where(C.spy_gap <= -0.30, "gap-down", "flat"))
C["early"] = C.decision <= "09:45"; C["sg"] = np.where(C.side == "long", 1, -1)
C["gap_with"] = np.sign(C.gap) == C.sg                      # the stock gapped in the move's direction
C["fo_with"] = np.sign(C.fromOpen) == C.sg                  # already moving the move's way at the decision bar
C["caught"] = C.n_right > 0
print("sessions by type:", C.groupby("dt").date.nunique().to_dict())
print(pd.DataFrame({"days": C.groupby("dt").date.nunique()}).join(C.groupby(["dt"]).apply(lambda x: pd.Series({
    "movers": len(x), "move_atr": x.move_atr.mean(), "early_share": x.early.mean(), "stock_gap_with_move": x.gap_with.mean(),
    "fromOpen_with_move": x.fo_with.mean(), "rvol_med": x.rvol.median(), "atr_pct_med": x.atr_pct_d.median(), "blackout": x.blackout.mean(),
    "capture": x.caught.mean()}), include_groups=False)).round(2).to_string())
print("\nby type x side:")
print(C.groupby(["dt", "side"]).apply(lambda x: pd.Series({"n": len(x), "move_atr": x.move_atr.mean(), "early": x.early.mean(),
      "gap_with": x.gap_with.mean(), "fo_with": x.fo_with.mean(), "rvol_med": x.rvol.median(), "|gap|_med": x.gap.abs().median(),
      "capture": x.caught.mean()}), include_groups=False).round(2).to_string())
G = C[C.dt == "gap-up"]
print("\ngap-up sessions:", sorted(G.date.unique()), "SPY o->c:", {d: round(oc[d], 2) for d in sorted(G.date.unique())})
print("\ngap-up longs, stock gap buckets (move in ATR, n):")
print(G[G.side == "long"].groupby(pd.cut(G[G.side == "long"].gap, [-50, -1.5, 0, 1.5, 4, 50])).move_atr.agg(["size", "mean"]).round(2).to_string())
print("\ngap-up shorts, stock gap buckets:")
print(G[G.side == "short"].groupby(pd.cut(G[G.side == "short"].gap, [-50, -1.5, 0, 1.5, 4, 50])).move_atr.agg(["size", "mean"]).round(2).to_string())
print("\ngap-up miss reasons:", G.miss_reason.str.split(":").str[0].value_counts().to_dict())
print("Educational only - not financial advice.")
