"""Candidate long trades for M1 PM-TURN, M2 FLUSH-HL, M3 OR-RECLAIM (PREREG.md). Bar engine, LR8 costs.
Educational only — not financial advice."""
import glob, os, sys, numpy as np, pandas as pd
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__)); from common import *
import yaml
from mcf.costs import lot_costs
MODEL = yaml.safe_load(open('/home/user/MCF/config/default.yaml'))['costs']['live_model']
FLAT_M = 385  # 15:55 bar; flatten at its close

def spy_state():
    d = load_sym('SPY'); days, O, H, L, Cc, V = grid(d)
    return days, O, H, L, Cc

def sim(Ob, Hb, Lb, Cb, e, entry, stop, tgt):
    """long from open of bar e; returns (exit px, reason)."""
    thr = None if tgt is None else tgt + max(0.02, 3e-4 * tgt)
    for j in range(e, FLAT_M + 1):
        if Lb[j] <= stop:
            return min(stop, Ob[j]), 'stop'
        if thr is not None and Hb[j] >= thr:
            return tgt, 'target'
    return Cb[FLAT_M], 'flatten'

def cost_R(day, entry, px, why, tgt, risk, strict=False):
    c = lot_costs(1, entry, 100.0, [(100.0, px, why)], tgt, day, MODEL)['total'] / 100.0
    if strict: c += 2e-4 * entry + 2e-4 * px
    return (px - entry - c) / risk

def trade_rows(day, sym, mech, cfgs, e, Ob, Hb, Lb, Cb, stop, rank, extra):
    entry = Ob[e]; risk = entry - stop
    if not (risk > 0) or not (0.0025 <= risk / entry <= 0.03): return []
    est = max(0.02, 4e-4 * stop) + 1e-4 * entry
    if est / risk > 0.15: return []
    out = []
    for cfg, tmode in cfgs:
        tgt = entry + 2 * risk if tmode == 't2' else None
        px, why = sim(Ob, Hb, Lb, Cb, e, entry, stop, tgt)
        out.append(dict(day=day, sym=sym, mech=mech, cfg=cfg, e=e, entry=entry, stop=stop, stop_pct=risk / entry,
                        exit=px, why=why, gross=(px - entry) / risk, R=cost_R(day, entry, px, why, tgt, risk),
                        Rs=cost_R(day, entry, px, why, tgt, risk, True), rank=rank, **extra))
    return out

SP = None
def init():
    global SP, DT
    days, O, H, L, Cc = spy_state()
    SP = {dy: (O[i], H[i], L[i], Cc[i]) for i, dy in enumerate(days)}
    dt = pd.read_parquet(W + 'daily.parquet', columns=['day', 'sym', 'elig', 'top300', 'atr14', 'dv20'])
    DT = dt[dt.elig].set_index(['sym', 'day'])

def m1_trigger(dy, th):
    o, h, l, c = SP[dy]
    for t in range(180, 301):
        j = int(np.argmin(l[:t + 1]))
        lo = l[j]
        if j >= 90 and j <= t - 15 and lo <= c[20] * (1 - 0.003) and c[t] >= lo * (1 + th):
            return t
    return None

def one(s):
    if s == 'SPY': return []
    try:
        el = DT.loc[s]
    except KeyError:
        return []
    d = load_sym(s)
    if d is None: return []
    days, O, H, L, Cc, V = grid(d)
    rows = []
    tp = (H + L + Cc) / 3
    vw = np.cumsum(tp * V, 1) / np.maximum(np.cumsum(V, 1), 1e-9)
    vw = np.where(np.cumsum(V, 1) > 0, vw, Cc)
    for i, dy in enumerate(days):
        if dy in HALF or dy not in el.index or dy not in SP: continue
        atr = el.loc[dy, 'atr14']; dv = el.loc[dy, 'dv20']; top = bool(el.loc[dy, 'top300'])
        Ob, Hb, Lb, Cb = O[i], H[i], L[i], Cc[i]
        so, sh, sl, sc = SP[dy]
        # M1
        for th, cfgs in ((0.0025, (('M1a', 't2'), ('M1b', 'flat'))), (0.004, (('M1c', 't2'), ('M1d', 'flat')))):
            t = TRIG[th].get(dy)
            if t is None: continue
            if Cb[t] > vw[i, t]:
                rs = Cb[t] / Cb[20] - sc[t] / sc[20]
                if rs > 0:
                    stop = Lb[t - 29:t + 1].min() * (1 - 0.0005)
                    rows += trade_rows(dy, s, 'M1', cfgs, t + 1, Ob, Hb, Lb, Cb, stop, -rs, dict(dv=dv, t=t))
        # 5-min bars
        H5 = Hb.reshape(78, 5).max(1); L5 = Lb.reshape(78, 5).min(1); C5 = Cb.reshape(78, 5)[:, 4]
        # M2
        if top:
            for k_atr, cfgs in ((1.0, (('M2a', 't2'), ('M2b', 'flat'))), (1.5, (('M2c', 't2'), ('M2d', 'flat')))):
                for k in range(12, 60):
                    j1 = int(np.argmin(L5[:k + 1])); L1 = L5[j1]
                    if j1 < 12 or j1 == 0 or k - j1 < 3: continue
                    if H5[:j1].max() - L1 < k_atr * atr: continue
                    L2 = L5[j1 + 1:k + 1].min()
                    if L2 < L1 + 0.10 * atr: continue
                    if C5[k] > H5[j1:k].max():
                        rows += trade_rows(dy, s, 'M2', cfgs, 5 * (k + 1), Ob, Hb, Lb, Cb, L2 - 0.02, 5 * (k + 1) - dv * 1e-12, dict(dv=dv, t=5 * k + 4))
                        break
        # M3
        orh, orl = Hb[:20].max(), Lb[:20].min()
        if Lb[20:150].min() < orl:
            for k in range(35, 60):
                mm = 5 * k + 4
                if C5[k] > orh and Cb[mm] > vw[i, mm]:
                    stop = (orh + orl) / 2
                    rs = Cb[mm] / Cb[20] - sc[mm] / sc[20]
                    cf = [('M3a', 't2'), ('M3b', 'flat')] + ([('M3c', 't2'), ('M3d', 'flat')] if rs > 0 else [])
                    rows += trade_rows(dy, s, 'M3', cf, 5 * (k + 1), Ob, Hb, Lb, Cb, stop, 5 * (k + 1) - dv * 1e-12, dict(dv=dv, t=mm))
                    break
    return rows

def init_all():
    init()
    global TRIG
    TRIG = {th: {dy: m1_trigger(dy, th) for dy in SP if dy not in HALF} for th in (0.0025, 0.004)}

if __name__ == '__main__':
    syms = sorted(os.path.basename(f)[:-8] for f in glob.glob(C + '*.parquet'))
    init_all()
    print('M1 trigger days', {th: sum(v is not None for v in T.values()) for th, T in TRIG.items()}, 'of', len(TRIG[0.004]))
    pd.Series({dy: t for dy, t in TRIG[0.0025].items()}).to_csv(W + 'm1_trig.csv')
    with Pool(4, initializer=init_all) as p:
        res = p.map(one, syms, chunksize=4)
    df = pd.DataFrame([r for x in res for r in x])
    df.to_parquet(W + 'cands.parquet'); print(df.shape); print(df.groupby('cfg').size())
