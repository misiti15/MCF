"""Daily table: prior-day ATR14, 20d median $vol, prev close; eligibility. Educational only."""
import glob, os, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__)); from common import *
syms = sorted(os.path.basename(f)[:-8] for f in glob.glob(C + '*.parquet'))
u = pd.read_csv('/home/user/MCF/data/universe.csv')
cs = set(u[u.name.fillna('').str.contains('Common Stock|Ordinary Share|Depositary', case=False)
           & ~u.name.fillna('').str.contains('ETF|Fund|Trust,|ProShares|Direxion|Leverage|2X|3X', case=False)].symbol)
def one(s):
    d = load_sym(s)
    if d is None or not len(d): return None
    g = d.groupby('day').agg(o=('open', 'first'), h=('high', 'max'), l=('low', 'min'), c=('close', 'last'),
                             dv=('volume', lambda v: 0.0), n=('m', 'size'))
    g['dv'] = (d.close * d.volume).groupby(d.day).sum()
    pc = g.c.shift(1)
    tr = np.maximum(g.h - g.l, np.maximum((g.h - pc).abs(), (g.l - pc).abs()))
    g['atr14'] = tr.rolling(14, min_periods=10).mean().shift(1)
    g['dv20'] = g.dv.rolling(20, min_periods=10).median().shift(1)
    g['pc'] = pc; g['sym'] = s
    return g.reset_index()
if __name__ == '__main__':
    with Pool(4) as p: out = [x for x in p.map(one, syms, chunksize=8) if x is not None]
    t = pd.concat(out, ignore_index=True)
    t['common'] = t.sym.isin(cs)
    t['elig'] = t.common & (t.dv20 >= 25e6) & (t.pc >= 10) & t.atr14.notna()
    t['dvrank'] = t[t.elig].groupby('day').dv20.rank(ascending=False)
    t['top300'] = t.elig & (t.dvrank <= 300)
    t.to_parquet(W + 'daily.parquet')
    print(t.shape, t.sym.nunique(), t.common.groupby(t.sym).first().sum(), t.groupby('day').elig.sum().describe().round(0).to_dict())
