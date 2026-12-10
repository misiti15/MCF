"""P2-A1 helpers. Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/scripts')
from score import stats, load  # existing harness stats (day_t from mcf.analytics.robust)

def configs():
    C = []
    C += [('R1', 'AGAINST'), ('R1', 'WITH'), ('R2', 'AGAINST'), ('R2', 'WITH')]
    for r, ks in [('R3', (0.2, 0.4, 0.6)), ('R4', (0.3, 0.5, 0.8)), ('R8', (0.1, 0.2, 0.3)), ('R10', (0.2, 0.4, 0.6)), ('R12', (0.3, 0.6, 1.0))]:
        C += [(r, f'against>{k}') for k in ks] + [(r, f'with>{k}') for k in ks]
    C += [('R5', f'gt{k}') for k in (0.6, 0.8, 1.0)] + [('R5', f'lt{k}') for k in (0.2, 0.3, 0.4)]
    C += [('R6', f'absgt{k}') for k in (0.5, 0.75, 1.0)]
    C += [('R7', f'gt{k}') for k in (20, 25, 30)] + [('R7', f'lt{k}') for k in (10, 12, 14)]
    C += [('R9', f'gt{k}') for k in (1.0, 1.5, 2.0)]
    C += [('R11', f'absgt{k}') for k in (1.0, 1.5, 2.0)]
    return C

def skip(X, rule, var):
    s = X.side.astype(float)
    tag = X.spy_daytype_0950.astype(str)
    F = lambda m: m.fillna(False).astype(bool)
    if rule in ('R1', 'R2'):
        dn = tag.str.contains('0950 down') if rule == 'R1' else tag.str.startswith('gap-down')
        up = tag.str.contains('0950 up') if rule == 'R1' else tag.str.startswith('gap-up')
        ag = (dn & (s > 0)) | (up & (s < 0)); wi = (up & (s > 0)) | (dn & (s < 0))
        return F(ag if var == 'AGAINST' else wi)
    if rule in ('R3', 'R4', 'R8', 'R10', 'R12'):
        v = {'R3': X.spy_from0950_pct, 'R4': X.qqq_from0950_pct, 'R8': X.fr_breadth - 0.5,
             'R10': X.qqq_from0930_pct - X.spy_from0930_pct, 'R12': X.spy_from0930_pct}[rule] * s
        d, k = var.split('>'); k = float(k)
        return F(v < -k) if d == 'against' else F(v > k)   # NaN -> keep
    col = {'R5': X.spy_or_range_pct, 'R6': X.spy_gap_pct.abs(), 'R7': X.spy_rv20, 'R9': X.or_range_atr, 'R11': X.spy_from0930_pct.abs()}[rule]
    if var.startswith('absgt'):
        return F(col > float(var[5:]))
    if var.startswith('gt'):
        return F(col > float(var[2:]))
    return F(col < float(var[2:]))

def scope_mask(X, scope):
    return X.side.notna() if scope == 'ALL' else (X.side > 0 if scope == 'LONG' else X.side < 0)

def evaluate(G, sk, min_n=30, min_rm=0.05):
    """G = rows of one split in scope; sk = skip mask aligned. Returns pooled stats + per-setup table."""
    per = []
    for st, g in G.groupby('setup'):
        k = ~sk.loc[g.index]
        rm = 1 - k.mean()
        if len(g) < min_n or rm < min_rm:
            continue
        b = g.r_lr8.mean(); q = g[k].r_lr8.mean() if k.any() else np.nan
        per.append(dict(setup=st, n=len(g), removed_share=round(rm, 3), base_avg=round(b, 4), gate_avg=round(q, 4),
                        d_avg=round(q - b, 4) if q == q else -9, d_total=round(g[k].r_lr8.sum() - g.r_lr8.sum(), 2)))
    P = pd.DataFrame(per)
    if P.empty:
        return None, P
    A = G[G.setup.isin(P.setup)]; ka = ~sk.loc[A.index]
    bs, gs = stats(A), stats(A[ka])
    out = dict(n_aff=len(P), kept_share=round(ka.mean(), 3), improved=int((P.d_avg > 0).sum()), worse=int((P.d_avg < 0).sum()),
               worse_gt005=int((P.d_avg < -0.05).sum()), sum_d_improved=round(P.loc[P.d_total > 0, 'd_total'].sum(), 1),
               sum_d_worse=round(P.loc[P.d_total < 0, 'd_total'].sum(), 1), ew_d_avg=round(P.d_avg.mean(), 4),
               **{f'base_{x}': v for x, v in bs.items()}, **{f'gate_{x}': v for x, v in gs.items()})
    return out, P

def boot_ci(A, ka, n=2000, seed=7):
    rng = np.random.default_rng(seed)
    days = A.date.unique(); idx = {d: np.where(A.date.values == d)[0] for d in days}
    r = A.r_lr8.to_numpy(); kk = ka.to_numpy(); out = []
    for _ in range(n):
        pick = np.concatenate([idx[d] for d in rng.choice(days, len(days))])
        kp = kk[pick]
        if kp.sum() == 0: continue
        out.append(r[pick][kp].mean() - r[pick].mean())
    return np.percentile(out, [2.5, 97.5])
