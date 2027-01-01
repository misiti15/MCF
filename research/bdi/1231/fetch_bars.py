# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1217: copy of research/bdi/1215 (date + inputs only).
# 1214 (copy of 1211): copy of research/bdi/1202/fetch_bars.py (unchanged; cov bars = fetch.py min1.parquet).
"""BDI 1202 input (copy of 1201): 1-min SIP RTH bars for every symbol traded today (run 1, all 10 accounts) -> <scratch>/bars/<SYM>.parquet
(from <scratch>/cov/days/<day>/bars.parquet when present, else one Alpaca market-data GET). Read-only.
Usage: python fetch_bars.py <scratch> <day>. Educational only - not financial advice."""
import sqlite3, sys
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from mcf.data.bars import normalize, rth
from mcf.data.priors import _bars, _client

S, D = Path(sys.argv[1]), sys.argv[2]; day = pd.Timestamp(D).date()
syms = set()
for a in ("p", "od", "ta", "tb", "tc", "td", "te", "tf", "gen", "gy"):
    syms |= set(pd.read_sql("select distinct symbol from trades where date=? and run_id=1", sqlite3.connect(S / a / "journal.db"), params=(D,)).symbol)
syms |= {"SPY", "QQQ", "IWM"}
(S / "bars").mkdir(exist_ok=True)
B = pd.read_parquet(S / "cov/days" / D / "bars.parquet"); have = set(B.symbol)
for s, g in B[B.symbol.isin(syms)].groupby("symbol"):
    g.drop(columns="symbol").to_parquet(S / "bars" / f"{s}.parquet")
miss = sorted(syms - have)
if miss:
    a = datetime.combine(day, datetime.min.time()) + timedelta(hours=13)
    raw = _bars(_client(), miss, a, a + timedelta(hours=8), 1, "sip")
    for s, g in raw.groupby(level=0):
        g = rth(normalize(g.droplevel(0))); g = g[g.index.date == day]
        if len(g): g.to_parquet(S / "bars" / f"{s}.parquet")
print(len(syms), "traded symbols;", len(miss), "fetched separately:", " ".join(miss))
