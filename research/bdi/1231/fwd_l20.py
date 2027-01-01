# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
# 1209: copy of research/bdi/1207/fwd_l20.py (unchanged; day via argv).
# 1204: copy of research/bdi/1202/fwd_l20.py (unchanged; day via argv).
"""BDI 1202: copy of research/bdi/1201/fwd_l20.py (daily-bar end moved to 12-01); originally a copy of 1130; the ONE change is the sector-map input: research/history2y daily.parquet ends
2026-11-04 (stale for December), so the daily closes for the map now come from Alpaca SIP daily bars (market-data GET; every
short symbol traded today + the 16 ETFs + SPY, 2026-08-01..11-30) - same 60-session window, same beta / residual / corr >= 0.30 rule.

swing1130-L20 forward shadow (journal-only; rule fixed in research/bdi/swings/hypotheses.jsonl): live short lots still open
at 15:00 (entered <= 14:55, own exit after 15:00) in a stock whose mapped sector ETF is <= -0.75 pts vs SPY from the open at
the 15:00 close, closed at the stock's 15:00 1-min close (1c + 1 bp per side, both sides) vs their actual pnl_adj.
Sector map = l20_bt.py's (60 sessions of daily residual returns before the month's first day, corr >= 0.30), from
research/history2y/data/daily.parquet (through 2026-11-04, so November's map is fully point-in-time; from December on the
daily file must be extended or the map is taken from SIP daily bars - noted in the output).
Usage: python fwd_l20.py <scratch> <day> [--in-sample]; <scratch>/<acct>/journal.db (p od ta tb tc td te tf gen gy) +
<scratch>/bars/<SYM>.parquet + <scratch>/cov/days/<day>/bars.parquet (1-min SIP). Appends to research/bdi/swings/forward.csv.
Educational only - not financial advice."""
import importlib.util, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
S, D = Path(sys.argv[1]), sys.argv[2]; INS = "--in-sample" in sys.argv; TZ = "America/New_York"
HERE = Path(__file__).resolve().parent; FWD = HERE.parent / "swings" / "forward.csv"
ROOT = Path("/home/user/MCF"); THR, CMIN = -0.75, 0.30
SECT = ["XLK", "XLF", "XLE", "XLI", "XLV", "XLY", "XLP", "XLU", "XLB", "XLRE", "XLC", "XBI", "KRE", "SMH", "IGV", "GDX"]
NAMES = dict(p="Primary", od="On Deck", ta="Testing A", tb="Testing B", tc="Testing C", td="Testing D", te="Testing E",
             tf="Testing F", gen="Gen", gy="Graveyard")
sys.path.insert(0, str(HERE.parents[2]))
from datetime import datetime
from mcf.data.priors import _client
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
_sy = set(SECT) | {"SPY"}
for _a in NAMES:
    _sy |= set(pd.read_sql("select distinct symbol from trades where date=? and run_id=1 and side=-1", sqlite3.connect(S / _a / "journal.db"), params=(D,)).symbol)
_dc = _client(); _fr = []
_sy = sorted(_sy)
for _k in range(0, len(_sy), 200):
    _b = _dc.get_stock_bars(StockBarsRequest(symbol_or_symbols=_sy[_k:_k + 200], timeframe=TimeFrame.Day, start=datetime(2026, 8, 1),
                                             end=datetime(2026, 12, 1, 23), feed="sip")).df.reset_index()
    _fr.append(_b)
Dd = pd.concat(_fr)[["symbol", "timestamp", "close"]].rename(columns={"timestamp": "date"})
Dd["symbol"] = Dd.symbol.astype(str); Dd["date"] = pd.to_datetime(Dd.date).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
RET = Dd.pivot_table(index="date", columns="symbol", values="close").sort_index().pct_change(fill_method=None)
w = RET[RET.index < pd.Timestamp(D[:8] + "01")].tail(60)
stale = (pd.Timestamp(D[:8] + "01") - w.index[-1]).days > 7
sp = w["SPY"]; beta = w.apply(lambda c: c.cov(sp) / sp.var()); res = w - np.outer(sp.fillna(0), beta.fillna(0))
E = res[SECT]; cz = (res - res.mean()) / res.std(); ez = (E - E.mean()) / E.std()
cor = (cz.fillna(0).T @ ez.fillna(0)) / (len(w) - 1); best = cor.idxmax(axis=1); bc = cor.max(axis=1)
MAP = {s: (s if s in SECT else best[s]) for s in cor.index if s in SECT or bc[s] >= CMIN}
B = pd.read_parquet(S / "cov/days" / D / "bars.parquet")
t15 = pd.Timestamp(f"{D} 14:59", tz=TZ)               # the 1-min bar 14:59 closes at 15:00 (= the 15:00 5-min close)
def c_at(s, t):
    g = B[B.symbol == s]
    if g.empty:
        f = S / "bars" / f"{s}.parquet"
        if not f.exists(): return np.nan, np.nan
        g = pd.read_parquet(f); g.index = pd.to_datetime(g.index, utc=True).tz_convert(TZ)
    return float(g.open.iloc[0]), float(g.close[g.index <= t].iloc[-1])
o, c = c_at("SPY", t15); spy_fo = (c / o - 1) * 100
REL = {}
for e in SECT:
    oe, ce = c_at(e, t15); REL[e] = (ce / oe - 1) * 100 - spy_fo
lose = sorted(e for e, v in REL.items() if v <= THR)
out = [f"{D}: SPY {spy_fo:+.2f}% from open at 15:00; losing sectors (<= {THR} pts vs SPY): " +
       (", ".join(f"{e} {REL[e]:+.2f}" for e in lose) or "none") + (" | map from stale daily file" if stale else "")]
rows = []
for a, nm in NAMES.items():
    t = pd.read_sql("select symbol, strategy, side, entry_time, exit_time, entry, stop, shares, pnl_adj from trades "
                    "where date=? and run_id=1 and side=-1", sqlite3.connect(S / a / "journal.db"), params=(D,))
    if t.empty: continue
    t["nt"] = pd.to_datetime(t.entry_time, utc=True, format="mixed").dt.tz_convert(TZ)
    t["xt"] = pd.to_datetime(t.exit_time, utc=True, format="mixed").dt.tz_convert(TZ)
    t = t[(t.nt <= pd.Timestamp(f"{D} 14:55", tz=TZ)) & (t.xt > pd.Timestamp(f"{D} 15:00", tz=TZ))].copy()
    t["etf"] = t.symbol.map(MAP); t = t[t.etf.isin(lose)]
    for r in t.itertuples():
        rk = abs(r.entry - r.stop) * r.shares
        if rk <= 0: continue
        _, cs = c_at(r.symbol, t15)
        if not np.isfinite(cs): continue
        alt = (-(cs - r.entry) * r.shares - 2 * (0.01 + r.entry * 1e-4) * r.shares) / rk
        rows.append(dict(acct=nm, setup=r.strategy, symbol=r.symbol, etf=r.etf, actual=r.pnl_adj / rk, alt=alt))
X = pd.DataFrame(rows)
if X.empty:
    out.append("no affected lots"); n, avg, note = 0, np.nan, "no affected lots" if lose else "no losing sector"
else:
    X["d"] = X.alt - X.actual
    for nm, g in X.groupby("acct"):
        out.append(f"{nm}: lots {len(g)}, delta {g.d.sum():+.2f}R, better {(g.d > 0).sum()}")
    fs = X.assign(fam=X.setup.str.extract(r"^([A-Za-z]+)")[0]).groupby("fam").d.sum()
    out.append(f"by family: " + ", ".join(f"{k} {v:+.2f}" for k, v in fs.sort_values().items()))
    out.append(f"all accounts delta {X.d.sum():+.2f}R on {len(X)} lots ({(X.d > 0).mean():.0%} better)")
    n, avg = len(X), X.d.mean()
    note = f"delta {X.d.sum():+.2f}R on {n} lots; Primary {X[X.acct=='Primary'].d.sum():+.2f}R; sectors {'/'.join(lose)}"
print("\n".join(out)); (HERE / "fwd_l20_out.txt").write_text("\n".join(out) + "\nEducational only - not financial advice.\n")
F = pd.read_csv(FWD); F = F[~((F.date == D) & (F.hyp == "L20"))]
F = pd.concat([F, pd.DataFrame([dict(date=D, hyp="L20", n=n, avgR=round(avg, 4) if np.isfinite(avg) else np.nan, note=note, in_sample=INS)])])
F.to_csv(FWD, index=False)
