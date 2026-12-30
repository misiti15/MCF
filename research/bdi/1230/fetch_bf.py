"""BDI 1230 back-fill input (12-28 / 12-29, owner research pause): 1-min SIP RTH bars (live universe ADV >= $95M + traded) for one
past session -> <scratch>/min1_<dd>.parquet; Alpaca market-data GET only. Usage: python fetch_bf.py <scratch> <day>. Educational only."""
import sys
from datetime import datetime, timedelta
import pandas as pd
sys.path.insert(0,__import__("os").path.abspath(__import__("os").path.dirname(__file__)+"/../../.."))
from mcf.data.bars import normalize, rth
from mcf.data.priors import _bars, _client
S=sys.argv[1]; D=sys.argv[2]; day=pd.Timestamp(D).date()
u=pd.read_csv(f"{S}/universe.csv"); liq=set(u.loc[u.adv>=95e6,"symbol"].astype(str))
T=pd.read_parquet(f"{S}/T_{D}.parquet"); syms=sorted(liq|set(T.symbol)|{"SPY","QQQ","IWM"})
a=datetime.combine(day,datetime.min.time())+timedelta(hours=13)
raw=_bars(_client(),syms,a,a+timedelta(hours=8),1,"sip"); fr=[]
for s,g in raw.groupby(level=0):
    g=rth(normalize(g.droplevel(0))); g=g[g.index.date==day]
    if len(g): fr.append(g.assign(symbol=s))
m=pd.concat(fr); m.index.name="timestamp"; m.to_parquet(f"{S}/min1_{D[-2:]}.parquet"); print("min1",D,m.symbol.nunique(),len(m))
