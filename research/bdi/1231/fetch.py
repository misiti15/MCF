# 1231: copy of research/bdi/1230 (date + inputs only) unless noted.
# 1230: copy of research/bdi/1223 (date + inputs only) unless noted.
# 1223: copy of research/bdi/1222 (date + inputs only) unless noted.
# 1222: copy of research/bdi/1221 (date + inputs only) unless noted.
# 1221: copy of research/bdi/1218 (date + inputs only).
# 1218: copy of research/bdi/1217 (date + inputs only).
# 1217: copy of research/bdi/1216 (date + inputs only).
# 1218: pc.json in scratch = top 10 of the membership_log entry after 2026-12-21 (the list in force on 12-18; card generated 12-18 (asof 12-18)). Betas window 11-03..12-21.
"""BDI 1218 input: 1-min SIP (ADV >= $95M + traded + ETFs), daily bars from 10-20, 5-min bars from 11-03 (candidate/traded + sector ETFs); Alpaca market-data GET only. Usage: python fetch.py <scratch>. Educational only."""
import sys, json
from datetime import datetime, timedelta
import pandas as pd
sys.path.insert(0,__import__("os").path.abspath(__import__("os").path.dirname(__file__)+"/../../.."))
from mcf.data.bars import normalize, rth
from mcf.data.priors import _bars, _client
S=sys.argv[1]; D="2026-12-31"; day=pd.Timestamp(D).date()
u=pd.read_csv(f"{S}/universe.csv"); liq=set(u.loc[u.adv>=95e6,"symbol"].astype(str))
T=pd.read_parquet(f"{S}/T_{D}.parquet"); traded=set(T.symbol)
ETF=["SPY","QQQ","IWM","XLK","SMH","XLF","XLE","XLI","XLV","XLY","XLP","XLU","XLB","XLRE","XLC","KRE","IGV","XBI"]
syms=sorted(liq|traded|set(ETF)); dc=_client()
a=datetime.combine(day,datetime.min.time())+timedelta(hours=13)
raw=_bars(dc,syms,a,a+timedelta(hours=8),1,"sip"); fr=[]
for s,g in raw.groupby(level=0):
    g=rth(normalize(g.droplevel(0))); g=g[g.index.date==day]
    if len(g): fr.append(g.assign(symbol=s))
m=pd.concat(fr); m.index.name="timestamp"; m.to_parquet(f"{S}/min1.parquet"); print("min1",m.symbol.nunique(),len(m))
dd=_bars(dc,syms,datetime(2026,10,20),a+timedelta(hours=10),None,"sip"); dd.to_parquet(f"{S}/daily.parquet"); print("daily",len(dd))
cand=set(T[T.strategy.isin(json.load(open(f"{S}/pc.json"))["membership"]["10"]["members"])].symbol)
s5=sorted(cand|set(ETF)|traded)
r5=_bars(dc,s5,datetime(2026,11,3,13),a+timedelta(hours=8),5,"sip"); fr=[]
for s,g in r5.groupby(level=0):
    g=rth(normalize(g.droplevel(0)))
    if len(g): fr.append(g.assign(symbol=s))
b5=pd.concat(fr); b5.to_parquet(f"{S}/bars5.parquet"); print("bars5",b5.symbol.nunique(),len(b5))
