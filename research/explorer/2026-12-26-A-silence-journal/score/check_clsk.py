"""Hand check of the one A11 missed day the replay does not show: is the cut 12-02 pack the cause? One small GET (3 names, one session). Offline recompute. Educational only - not financial advice."""
import sys, json, dataclasses; from pathlib import Path
S = "/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"; sys.path.insert(0, S + "/run")
import pandas as pd
from mcf.replay import harness, store
from mcf.strategies import setups as SS
from mcf.strategies.base import DayContext, PRIOR5_BARS
NY = "America/New_York"; N = ["CLSK", "LFST", "PDBC"]; ID = "NM-AMS-N1-quiet-morning-short"
cfg = harness.account_config("testingf", "2026-12-03", as_live=True); bars, pri, _ = harness.session_inputs(cfg, "2026-12-03", universe="live", branch=harness.data_branch("testingf"))
st = next(s for s in SS.build_strategies(cfg) if s.name == ID)
j = store._get(store._session(), "https://data.alpaca.markets/v2/stocks/bars", {"symbols": ",".join(N), "timeframe": "1Min", "start": "2026-12-02T14:30:00Z", "end": "2026-12-02T20:59:59Z", "feed": "sip", "adjustment": "raw", "limit": 10000})
assert not j.get("next_page_token"); out = {}
for s in N:
    p = pri[s]; t = p.tail5; x = pd.DataFrame(j["bars"][s]); x.index = pd.DatetimeIndex(x.t).tz_convert(NY)
    f = x.resample("5min").agg({"o": "first", "h": "max", "l": "min", "c": "last", "v": "sum"}).dropna(); f.columns = ["open", "high", "low", "close", "volume"]
    full = f.tail(PRIOR5_BARS).astype(float); b = bars[s]; b = b[b.index < pd.Timestamp("2026-12-03 10:00", tz=NY)]; r = {"last_warm_up_bar_in_replay": str(t.index[-1]), "last_warm_up_bar_full": str(full.index[-1])}
    for k, q in (("cut pack", t), ("full day", full)):
        SS._LAB_FRAMES.clear(); c = DayContext(symbol=s, date=pd.Timestamp("2026-12-03").date(), bars=b, prev_close=p.prev_close, prev_high=p.prev_high, prev_low=p.prev_low, atr=p.atr, avg_dollar_volume=p.adv, avg_cum_volume=p.avg_cum, avg_move=p.avg_move, prior5=q, sma20=p.sma20, peers=None, index_priors=None)
        r[f"trigger on the 10:00 close, {k}"] = [str(c.bars.index[y.bar_index])[11:16] for y in st.signals(c) if y.bar_index == len(b) - 1]
    out[s] = r; print(s, r)
json.dump({"note": __doc__, "names": out}, open(Path(__file__).parent / "check_clsk.json", "w"), indent=1)
