"""Speed benchmark: one setup, same data, several engines. Setup = 30-min opening-range breakout on SPY/QQQ/IWM
1-min bars 2021-01..2026-12 (both periods): first 1-min CLOSE beyond the 09:30-10:00 range between 10:00 and 13:59
-> enter at the next bar's OPEN, stop at the range midpoint (intrabar touch fills at the stop, gap-through at the open),
time exit at the 15:55 bar close. One trade per symbol-day. Gross returns (no costs) are compared trade by trade.
Run: python bench.py  -> results/bench.csv"""
import time, os, sys, json, numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(__file__))
import panel
SYMS = ["SPY", "QQQ", "IWM"]
EOD = 385

def load_long():
    frames = []
    for s in SYMS:
        z = panel.load(s); D = len(z["dates"])
        ts = (pd.DatetimeIndex(z["dates"]).values[:, None] + (np.arange(390) * 60 + 570 * 60).astype("timedelta64[s]")[None, :]).ravel()
        frames.append(pd.DataFrame({"sym": s, "ts": ts, "open": z["o"].ravel(), "high": z["h"].ravel(), "low": z["l"].ravel(),
                                    "close": z["c"].ravel(), "volume": z["v"].ravel(), "day": np.repeat(np.arange(D), 390), "m": np.tile(np.arange(390), D)}))
    df = pd.concat(frames, ignore_index=True)
    return df[np.isfinite(df.close)].reset_index(drop=True)

# ---------------- A: numpy signals + numba simulator (the study's engine)
def run_numba():
    import engine as E
    P = E.Panel(SYMS)
    orh = P.h[:, :, :30].max(2); orl = P.l[:, :, :30].min(2); mid = (orh + orl) / 2
    up = E.first_true(P.c > orh[:, :, None], 30, 240); dn = E.first_true(P.c < orl[:, :, None], 30, 240)
    rows = []
    for f, g, sd in [(up, dn, 1), (dn, up, -1)]:
        s, d = np.where((f >= 0) & ((g < 0) | (f < g)))
        rows.append(E.make_trades(s, d, f[s, d] + 1, np.full(len(s), sd), mid[s, d], np.full(len(s), np.nan), np.full(len(s), EOD)))
    tr = E.simulate(P, pd.concat(rows, ignore_index=True))
    return pd.DataFrame({"sym": tr.symbol, "day": tr.day, "side": tr.side, "gross": tr.gross})

# ---------------- B: plain Python event loop (bar by bar, like an event-driven engine without the framework)
def run_python(df):
    out = []
    for (sym, day), g in df.groupby(["sym", "day"], sort=False):
        o, h, l, c, m = g.open.values, g.high.values, g.low.values, g.close.values, g.m.values
        orh, orl = -1e18, 1e18; pos = 0; done = False; pend = 0; ep = None
        for i in range(len(c)):
            if m[i] < 30:
                orh = max(orh, h[i]); orl = min(orl, l[i]); continue
            if pend:
                pos, ep, pend, eb = pend, o[i], 0, i
            if pos:
                stop = (orh + orl) / 2; hit = None
                if pos == 1:
                    if i > eb and o[i] <= stop: hit = o[i]
                    elif l[i] <= stop: hit = stop
                else:
                    if i > eb and o[i] >= stop: hit = o[i]
                    elif h[i] >= stop: hit = stop
                if hit is None and m[i] == EOD: hit = c[i]
                if hit is not None:
                    out.append((sym, day, pos, pos * (hit / ep - 1))); pos = 0
            elif not done and m[i] < 240:
                if c[i] > orh: pend, done = 1, True
                elif c[i] < orl: pend, done = -1, True
    return pd.DataFrame(out, columns=["sym", "day", "side", "gross"])

# ---------------- C: polars signal step + numba simulator
def run_polars(df):
    import polars as pl, engine as E
    q = pl.from_pandas(df[["sym", "day", "m", "open", "high", "low", "close"]])
    orr = q.filter(pl.col("m") < 30).group_by(["sym", "day"]).agg(pl.col("high").max().alias("orh"), pl.col("low").min().alias("orl"))
    x = q.join(orr, on=["sym", "day"]).filter((pl.col("m") >= 30) & (pl.col("m") < 240))
    x = x.with_columns(pl.when(pl.col("close") > pl.col("orh")).then(1).when(pl.col("close") < pl.col("orl")).then(-1).otherwise(0).alias("sig"))
    first = x.filter(pl.col("sig") != 0).group_by(["sym", "day"]).agg(pl.col("m").min().alias("f"), pl.col("sig").sort_by("m").first().alias("side"),
                                                                       ((pl.col("orh").first() + pl.col("orl").first()) / 2).alias("stop"))
    first = first.to_pandas()
    P = E.Panel(SYMS); si = first.sym.map(P.idx).values
    tr = E.simulate(P, E.make_trades(si, first.day.values, first.f.values + 1, first.side.values, first.stop.values, np.full(len(first), np.nan), np.full(len(first), EOD)))
    return pd.DataFrame({"sym": tr.symbol, "day": tr.day, "side": tr.side, "gross": tr.gross})

# ---------------- D: vectorbt (from_signals, OHLC stop handling by vectorbt)
def run_vectorbt(df):
    import vectorbt as vbt
    res = []
    for s, g in df.groupby("sym"):
        g = g.reset_index(drop=True)
        orh = g[g.m < 30].groupby("day").high.max(); orl = g[g.m < 30].groupby("day").low.min()
        gh, gl = g.day.map(orh).values, g.day.map(orl).values
        win = (g.m.values >= 30) & (g.m.values < 240)
        lsig = win & (g.close.values > gh); ssig = win & (g.close.values < gl)
        # first signal per day only
        first = pd.Series(lsig | ssig).groupby(g.day.values).cumsum().values == 1
        lsig &= first; ssig &= first & ~lsig
        # enter at next bar open: shift signals by one bar, price = open
        le = np.r_[False, lsig[:-1]]; se = np.r_[False, ssig[:-1]]
        ex = g.m.values == EOD
        mid = (gh + gl) / 2
        sl = np.where(le, np.abs(g.open.values - mid) / g.open.values, np.where(se, np.abs(g.open.values - mid) / g.open.values, np.nan))
        pf = vbt.Portfolio.from_signals(close=g.close, open=g.open, high=g.high, low=g.low, price=g.open, entries=pd.Series(le), exits=pd.Series(ex),
                                        short_entries=pd.Series(se), short_exits=pd.Series(ex), sl_stop=pd.Series(sl), size=1.0, fees=0.0, freq="1min")
        t = pf.trades.records_readable
        side = np.where(t["Direction"] == "Long", 1, -1)
        day = g.day.values[t["Entry Timestamp"].values.astype(int)]
        res.append(pd.DataFrame({"sym": s, "day": day, "side": side, "gross": side * (t["Avg Exit Price"].values / t["Avg Entry Price"].values - 1)}))
    return pd.concat(res, ignore_index=True)

# ---------------- E: backtrader (event-driven framework)
def run_backtrader(df):
    import backtrader as bt
    out = []
    class ORB(bt.Strategy):
        def __init__(self): self.st = {d._name: dict(day=None) for d in self.datas}
        def next(self):
            for d in self.datas:
                st = self.st[d._name]; m = int(d.m[0]); day = int(d.day[0])
                if st["day"] != day: st.update(day=day, orh=-1e18, orl=1e18, done=False, pos=0, ep=None, pend=0)
                if st["pend"]:                    # we 'fill' at this bar's open (manual fill model, same as the others)
                    st["pos"], st["ep"], st["pend"] = st["pend"], d.open[0], 0
                if m < 30: st["orh"] = max(st["orh"], d.high[0]); st["orl"] = min(st["orl"], d.low[0]); continue
                if st["pos"]:
                    stop = (st["orh"] + st["orl"]) / 2; p = st["pos"]; hit = None
                    first_bar = d.open[0] == st["ep"] and st.get("eb") == m
                    if p == 1:
                        if not first_bar and d.open[0] <= stop: hit = d.open[0]
                        elif d.low[0] <= stop: hit = stop
                    else:
                        if not first_bar and d.open[0] >= stop: hit = d.open[0]
                        elif d.high[0] >= stop: hit = stop
                    if hit is None and m == EOD: hit = d.close[0]
                    if hit is not None: out.append((d._name, day, p, p * (hit / st["ep"] - 1))); st["pos"] = 0
                elif not st["done"] and m < 240:
                    if d.close[0] > st["orh"]: st.update(pend=1, done=True, eb=m + 1)
                    elif d.close[0] < st["orl"]: st.update(pend=-1, done=True, eb=m + 1)
    class Feed(bt.feeds.PandasData):
        lines = ("m", "day"); params = (("m", -1), ("day", -1))
    cer = bt.Cerebro(stdstats=False)
    for s, g in df.groupby("sym"):
        g = g.set_index("ts")[["open", "high", "low", "close", "volume", "m", "day"]]
        cer.adddata(Feed(dataname=g, m="m", day="day"), name=s)
    cer.addstrategy(ORB); cer.run(runonce=False, preload=True)
    return pd.DataFrame(out, columns=["sym", "day", "side", "gross"])

if __name__ == "__main__":
    df = load_long(); print("bars", len(df))
    ref = None; rows = []
    which = sys.argv[1:] or ["numba", "polars", "python", "vectorbt", "backtrader"]
    for name in which:
        fn = globals()["run_" + name]
        t0 = time.time(); r = fn() if name == "numba" else fn(df); secs = time.time() - t0
        if name == "numba":  # warm (JIT cached) second run is the fair number; first includes compile/load
            t0 = time.time(); r = fn(); secs = time.time() - t0
        r = r.sort_values(["sym", "day"]).reset_index(drop=True)
        if ref is None: ref = r
        m = ref.merge(r, on=["sym", "day"], how="outer", suffixes=("_ref", ""), indicator=True)
        both = m[m._merge == "both"]
        same = (np.abs(both.gross - both.gross_ref) < 1e-6) & (both.side == both.side_ref)
        rows.append(dict(engine=name, seconds=round(secs, 2), trades=len(r), bars=len(df), bars_per_sec=int(len(df) / secs),
                         matched_trades=int(same.sum()), only_in_ref=int((m._merge == "left_only").sum()), only_here=int((m._merge == "right_only").sum()),
                         mean_gross_bp=round(r.gross.mean() * 1e4, 3), max_abs_diff_bp=round(float(np.abs(both.gross - both.gross_ref).max() * 1e4), 4) if len(both) else None))
        print(rows[-1], flush=True)
    out = os.path.join(os.path.dirname(__file__), "..", "results", "bench.csv")
    old = pd.read_csv(out) if os.path.exists(out) and len(which) < 5 else None
    res = pd.DataFrame(rows)
    if old is not None: res = pd.concat([old[~old.engine.isin(res.engine)], res])
    res.to_csv(out, index=False)
