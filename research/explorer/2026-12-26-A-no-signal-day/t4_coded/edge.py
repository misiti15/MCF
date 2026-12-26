"""The three MISSED setup-days: margin of every numeric condition at the deciding bar."""
from t4_lib import *
from mcf.strategies.beginner_setups import _vwap
for d, s, cut in (("2026-12-02", "NWL", 36), ("2026-12-04", "ATRC", 61)):
    b = Book("explore1", d, ["BEG-GNG-gap-and-go-long"]); st = b.strats[0]; n = b.counts(cut); k, r, rk = b.ranks(n); c = b.ctx(s, n, rk, b.peers); g = st.signals(c)[0]; x = c.bars; i = len(x) - 1
    vw = _vwap(*(x[y].to_numpy(float) for y in ("high", "low", "close", "volume"))); hh = (x.index.hour * 100 + x.index.minute).to_numpy()
    print(d, s, "gap", round(c.gap_pct, 2), "need 3; rvol20", round(float(c.rvol().iloc[19]), 2), "need 3; trigger", g.entry_price, "bar", str(x.index[i])[11:16], "high", x.high.iloc[i], "prev close over VWAP %", round((x.close.iloc[i-1] / vw[i-1] - 1) * 100, 2), "stop distance %", round((g.entry_price - g.stop) / g.entry_price * 100, 3), "allowed 0.4-3",
          "| last bars: (time, high>=trigger, armed)", [(int(hh[q]), bool(x.high.iloc[q] >= g.entry_price), st.arm(q, *(x[y].to_numpy(float) for y in ("high", "low", "close")), vw, hh, st._pp()) is not None) for q in range(i - 5, i + 1)])
b = Book("livelab", "2026-12-18", ["orb20_a-WB3"]); n = b.counts(22); k, r, rk = b.ranks(n); c = b.ctx("STAG", n, rk, b.peers); g = b.strats[0].signals(c)[0]; print("STAG rank", rk["STAG"], "side", g.side, "trigger", g.entry_price, c.bars.iloc[-3:])
