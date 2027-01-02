"""Select top-10/day per config, random control (20 draws), score per PREREG. Educational only."""
import glob, os, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__)); from common import *
import pass1 as P
from mcf.analytics.robust import day_t
K = 10; NDRAW = 20
def split(d):
    return np.where(d <= '2025-12-31', 'DEV', np.where(d <= '2026-12-03', 'HOLD', 'EXT'))

def pick(c):
    c = c.sort_values(['cfg', 'day', 'rank']); c['k'] = c.groupby(['cfg', 'day']).cumcount()
    return c[c.k < K].copy()

# ---------- random control
def rnd_one(args):
    s, jobs = args
    d = load_sym(s)
    if d is None: return []
    days, O, H, L, Cc, V = P.grid(d); ix = {dy: i for i, dy in enumerate(days)}
    out = []
    for j in jobs:
        i = ix.get(j['day'])
        if i is None: continue
        e = int(j['e']); entry = O[i, e]; stop = entry * (1 - j['stop_pct']); risk = entry - stop
        tgt = entry + 2 * risk if j['cfg'][-1] in 'ac' else None
        px, why = P.sim(O[i], H[i], L[i], Cc[i], e, entry, stop, tgt)
        out.append(dict(draw=j['draw'], cfg=j['cfg'], day=j['day'], R=P.cost_R(j['day'], entry, px, why, tgt, risk)))
    return out

def random_control(sel):
    dt = pd.read_parquet(W + 'daily.parquet', columns=['day', 'sym', 'elig', 'top300'])
    rng = np.random.default_rng(20270102)
    pools = {(dy, t3): g.sym.values for (dy, t3), g in dt[dt.elig].groupby(['day', 'top300'])}
    el = {dy: g.sym.values for dy, g in dt[dt.elig].groupby('day')}
    t3 = {dy: g.sym.values for dy, g in dt[dt.top300].groupby('day')}
    jobs = {}
    for r in sel[['cfg', 'day', 'e', 'stop_pct', 'sym']].itertuples(index=False):
        pool = t3[r.day] if r.cfg.startswith('M2') else el[r.day]
        for dr in range(NDRAW):
            s = pool[rng.integers(len(pool))]
            jobs.setdefault(s, []).append(dict(draw=dr, cfg=r.cfg, day=r.day, e=r.e, stop_pct=r.stop_pct))
    with Pool(4) as p:
        res = p.map(rnd_one, list(jobs.items()), chunksize=4)
    return pd.DataFrame([x for r in res for x in r])

def rob(x, col='R'):
    g = x.groupby('day')[col].agg(['sum', 'mean', 'count'])
    n = len(x); tot = x[col].sum()
    if n == 0: return {}
    bd = g['sum'].idxmax(); top2 = g['sum'].nlargest(2).index
    return dict(n=n, days=len(g), avg=x[col].mean(), wob=(tot - g.loc[bd, 'sum']) / max(n - g.loc[bd, 'count'], 1),
                wo2=x[~x.day.isin(top2)][col].mean(), bshare=(g['sum'].max() / tot) if tot > 0 else np.nan,
                dayt=day_t(g['mean']), tot=tot)

if __name__ == '__main__':
    c = pd.read_parquet(W + 'cands.parquet'); sel = pick(c); sel['split'] = split(sel.day.values)
    sel.to_parquet(W + 'sel.parquet')
    if not os.path.exists(W + 'rnd.parquet'):
        rnd = random_control(sel); rnd.to_parquet(W + 'rnd.parquet')
    rnd = pd.read_parquet(W + 'rnd.parquet'); rnd['split'] = split(rnd.day.values)
    print('done select', sel.shape, rnd.shape)
