"""b5_peer: nearest-neighbour on peer setups (FT2 swarm, 2026-12-20).

For a setup at its k-th live session, find TRAIN setups whose first-k "card" (avg R, avg R w/o best day, day t,
trades per session, last-5 avg, side, family group, backtest) looks most like it, and predict from what those peers did
over their NEXT sessions (k+1..W). Peers come only from TRAIN groups, never from the setup's own group (twins leak).
Research only. Educational only - not financial advice. R = LR8 R per trade after costs (as in the shared lots).
"""
import math
import numpy as np, pandas as pd

S = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ft2/shared'
TIERS = ('REMOVE', 'CONTINUE', 'LEVERAGE')


def wo_top_days(days, k=1):  # same as mcf.analytics.robust.wo_top_days
    if len(days) <= k:
        return None
    top = sorted(days.items(), key=lambda kv: (-kv[1][1], kv[0]))[:k]
    n = sum(v[0] for v in days.values()) - sum(v[0] for _, v in top)
    tot = sum(v[1] for v in days.values()) - sum(v[1] for _, v in top)
    return tot / n if n > 0 else None


def tier(avg, wo):
    if not (wo == wo):
        wo = avg
    if not (avg == avg):
        return np.nan
    if wo <= -0.05:
        return 'REMOVE'
    if wo > 0.03 and avg > 0:
        return 'LEVERAGE'
    return 'CONTINUE'


def peer_futures(k, Ws=(28, 33, 35)):
    """Future record k+1..min(W, sessions to 12-18) for every TRAIN-group setup (TRAIN lots are the full record).
    Only TRAIN groups are used - TEST-group lots are cut at k and never used as outcomes."""
    sp = pd.read_csv(f'{S}/split.csv').set_index('setup')
    L = pd.read_parquet(f'{S}/live_lots_open_k{k}.parquet', columns=['strategy', 'date', 'r'])
    L['date'] = L['date'].astype(str).str[:10]
    L = L[L.strategy.map(lambda s: sp.split.get(s) == 'TRAIN')]
    out = []
    for s, g in L.groupby('strategy'):
        d = g.groupby('date').r.agg(['size', 'sum']).sort_index()
        if len(d) <= k:
            continue
        for W in Ws:
            f = d.iloc[k:W]
            days = {i: [int(v['size']), float(v['sum'])] for i, v in f.iterrows()}
            n = int(f['size'].sum()); tot = float(f['sum'].sum())
            wo = wo_top_days(days, 1)
            wo = wo if wo is not None else (tot / n if n else np.nan)
            avg = tot / n if n else np.nan
            out.append(dict(setup=s, W=W, fut_days=len(f), full=int(len(d) >= W), fut_n=n, fut_avg=avg,
                            fut_wo=wo, fut_tier=tier(avg, wo)))
    return pd.DataFrame(out)


def card(I, cfg, ref=None):
    """Standardised peer-card features. ref = frame used for medians / scales (TRAIN rows)."""
    ref = I if ref is None else ref
    X = pd.DataFrame(index=I.index)
    base = {'avg': 'lv_avg', 'wo': 'lv_wo_best', 'dt': 'lv_day_t', 'l5': 'lv_avg_last5'}
    for nm, c in base.items():
        X[nm] = I[c].clip(ref[c].quantile(.02), ref[c].quantile(.98))
    X['tps'] = np.log1p(I['lv_tps'])
    if cfg.get('bt'):
        bt = I['bt18_bt_avg'].copy()
        bt = bt.fillna(I['rp2y_avg'].clip(-0.5, 0.5) * 0.25)  # 2-year replay is on a wider scale; rough rescale
        rb = ref['bt18_bt_avg'].fillna(ref['rp2y_avg'].clip(-0.5, 0.5) * 0.25)
        X['bt'] = bt.fillna(rb.median()).clip(-0.2, 0.2)
    if cfg.get('date'):
        X['date'] = pd.to_datetime(I['k_date']).map(lambda d: d.toordinal())
    # robust scaling with the reference rows
    R = X.loc[ref.index] if set(ref.index) <= set(X.index) else X
    for c in X.columns:
        sc = R[c].std()
        X[c] = (X[c] - R[c].median()) / (sc if sc > 0 else 1.0)
    w = cfg.get('fw', {})
    for c in X.columns:
        X[c] *= w.get(c, 1.0)
    return X


def predict_row(i, X, I, P, cfg, prior):
    """i: target setup index; P: peer futures (one W) indexed by setup, restricted to eligible peers (other groups)."""
    peers = [p for p in P.index if p in X.index]
    d = np.sqrt(((X.loc[peers] - X.loc[i]) ** 2).sum(axis=1))
    if cfg.get('side_pen', 0):
        d = d + cfg['side_pen'] * (I.loc[peers, 'side'] != I.loc[i, 'side']).astype(float)
    if cfg.get('fam_pen', 0):
        d = d + cfg['fam_pen'] * (I.loc[peers, 'pl_fgroup'] != I.loc[i, 'pl_fgroup']).astype(float)
    nn = d.sort_values().index[:cfg['K']]
    w = 1.0 / (d[nn] + 0.25) if cfg.get('wt') == 'dist' else pd.Series(1.0, index=nn)
    # partial-window peers count less (their future is shorter)
    w = w * np.sqrt(P.loc[nn, 'fut_days'] / P.loc[nn, 'fut_days'].max()).clip(0.3, 1)
    pa = float((w * P.loc[nn, 'fut_avg']).sum() / w.sum())
    pw = float((w * P.loc[nn, 'fut_wo']).sum() / w.sum())
    lam = cfg.get('own', 0.0)
    if lam:
        pa = (1 - lam) * pa + lam * float(I.loc[i, 'lv_avg'])
        pw = (1 - lam) * pw + lam * float(I.loc[i, 'lv_wo_best'])
    a = cfg.get('alpha', 1.0)
    pr = {}
    for t in TIERS:
        pr[t] = float(((w * (P.loc[nn, 'fut_tier'] == t)).sum() + a * prior[t]) / (w.sum() + a))
    if cfg['rule'] == 'mean':
        t = tier(pa, pw)
    else:
        t = max(TIERS, key=lambda z: pr[z])
    return dict(tier=t, pred_avg=pa, pred_wo=pw, p_remove=pr['REMOVE'], p_continue=pr['CONTINUE'],
                p_leverage=pr['LEVERAGE'], peers=';'.join(nn))


def eligible(Pk, W, I, target, cfg):
    P = Pk[Pk.W == W].set_index('setup')
    P = P[P.index.isin(I.index)]
    P = P[P.fut_days >= (W - I['k'].iloc[0] if cfg['pool'] == 'full' else cfg['minfut'])]
    g = I.loc[target, 'group']
    return P[I.loc[P.index, 'group'] != g]
