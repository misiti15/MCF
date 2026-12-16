"""Part 3 (let it ride): live entries re-run through the EXISTING Backtester exit engine (mcf.backtest.engine.simulate,
bt costs) on Alpaca 1-minute bars; variants paired against the engine's own replay of the actual exits.
Also marks every lot at 11:00 / 12:30 for the per-setup early-underwater table (Live lots, Alpaca marks)."""
import sys, os, numpy as np, pandas as pd
from datetime import time
CODE = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code"
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
sys.path.insert(0, CODE); os.chdir(CODE)
from mcf.backtest.engine import Costs, simulate
from mcf.config import load_config
from mcf.strategies.base import Signal
cfg = load_config(); costs = Costs.from_cfg(cfg["costs"]); FLAT = time(15, 55)
t = pd.read_pickle(f"{W}/lots_p1.pkl")
t["risk"] = (t.entry - t.stop).abs()
t["cost_r"] = t.r - t.gross_r
rows = []
for d, td in t.groupby("date"):
    bb = pd.read_pickle(f"{W}/bars/{d}.pkl")
    bars = {s: g.set_index("ts").sort_index()[["open", "high", "low", "close"]].astype(float) for s, g in bb.groupby("symbol")}
    for _, x in td.iterrows():
        g = bars.get(x.symbol)
        rec = {"i": x.name}
        if g is not None and len(g):
            k0 = g.index.searchsorted(x.entry_time_et.floor("min"))
            k0 = min(max(k0, 0), len(g) - 1)
            rec["bar_dev"] = abs(float(g.open.iloc[k0]) / x.entry - 1)
        if g is None or len(g) < 10:
            rows.append(rec); continue
        for hhmm in ("11:00", "12:30"):
            ts = pd.Timestamp(f"{d} {hhmm}")
            if x.exit_time_et <= ts:
                rec["m" + hhmm] = x.r
            elif x.entry_time_et <= ts:
                k = g.index.searchsorted(ts) - 1
                rec["m" + hhmm] = x.side * (g.close.iloc[k] - x.entry) / x.risk + x.cost_r if k >= 0 else np.nan
            else:
                rec["m" + hhmm] = np.nan          # not yet entered
        em = x.entry_time_et.floor("min")
        j = g.index.searchsorted(em)
        if j < 1 or j >= len(g) or g.index[j] != em:
            rows.append(rec); continue
        xt = x.exit_time_et.time()
        time_exit = x.exit_reason in ("timestop", "spy_exit")
        latch = x.exit_reason == "flatten" and xt < time(15, 50)
        tgt = None if pd.isna(x.target) else float(x.target)
        fixed = x.exit_time_et.ceil("min").time() if latch else None
        base_by = x.exit_time_et.ceil("min").time() if (time_exit or latch) else None
        V = {"base": (tgt, base_by), "ride": (None, fixed), "notarget": (None, base_by), "targetonly": (tgt, fixed)}
        for k, (tg, by) in V.items():
            try:
                s = Signal(symbol=x.symbol, strategy=x.strategy, side=int(x.side), bar_index=j - 1, stop=float(x.stop),
                           target=tg, exit_by=by)
                tr = simulate(s, g, FLAT, costs)
            except Exception:
                tr = None
            rec[k] = np.nan if tr is None else tr.r_multiple
            if k == "base" and tr is not None:
                rec["base_reason"] = tr.exit_reason
        rows.append(rec)
    print(d, len(td), flush=True)
R = pd.DataFrame(rows).set_index("i")
out = t.join(R)
out.drop(columns=["signal_time", "entry_time", "exit_time"], errors="ignore").to_pickle(f"{W}/p3_trades.pkl")
print(out[["r", "base", "ride", "notarget", "targetonly"]].describe())
