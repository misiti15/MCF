"""P2-B2 per-setup entry conditions, second half of the study set. Phase 'fit' reads FIT rows ONLY and writes the
pre-registration + frozen finalist per setup; phase 'score' then scores VALIDATE (2-year backtest) and Live separately.
Educational only - not financial advice."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code')
from mcf.analytics.robust import day_t
P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'; PK = P + '/pack'; OUT = P + '/B2'
FEATS = ['tod', 'gap_pct', 'atrp', 'adv20_usd', 'vwap_dist_pct', 'from_open_pct', 'or_range_atr', 'spy_from0930_pct', 'spy_rv20']
MIN_N, MIN_SES, PAIR_MARGIN = 40, 10, 0.01

def stats(g):
    if len(g) == 0: return dict(n=0, sessions=0)
    day = g.groupby('date').r_lr8.sum(); n = len(g); tot = g.r_lr8.sum(); b = day.idxmax()
    wob = g.loc[g.date != b, 'r_lr8'].mean() if day.size > 1 else np.nan
    t2 = day.nlargest(2).index; wo2 = g.loc[~g.date.isin(t2), 'r_lr8'].mean() if day.size >= 3 else np.nan
    dt = day_t(g.groupby('date').r_lr8.mean().to_numpy()) if day.size > 2 else np.nan
    return dict(n=n, sessions=int(day.size), total_r=round(tot, 2), avg_r=round(tot / n, 4), wob=round(wob, 4),
                bds=round(day.max() / tot, 3) if tot > 0 else np.nan, wo2=round(wo2, 4), day_t=round(float(dt), 2) if dt == dt else np.nan,
                worst_day=round(day.min(), 2))

def setups():
    s = pd.read_csv(PK + '/setups.csv').sort_values('live_trades', ascending=False, kind='stable').reset_index(drop=True)
    return s.iloc[int(np.ceil(len(s) / 2)):]

def load_bt(split):
    bt = pd.read_csv(PK + '/bt_trades.csv.gz', low_memory=False)
    assert not ((bt.date >= '2024-11-01') & (bt.date <= '2025-02-28')).any()
    bt = bt[(bt.sim_split == split) & bt.book_proxy_ok].copy()
    bt['atrp'] = bt.atr_d / bt.price * 100; return bt

def cond_mask(d, conds):
    m = pd.Series(True, index=d.index)
    for f, op, c in conds:
        x = d[f]; m &= (x >= c) if op == '>=' else (x <= c)
    return m.fillna(False)

def cstr(conds): return ' and '.join(f'{f} {op} {c:.6g}' for f, op, c in conds)

def fit():
    S = setups(); F = load_bt('FIT'); F['half'] = np.where(F.date < '2025-06-01', 'a', 'b')
    frozen, allrows = {}, []
    for sid in S.setup:
        g = F[F.setup == sid]; base = stats(g); rows = []
        cuts = {f: (float(g[f].quantile(1/3)), float(g[f].quantile(2/3))) for f in FEATS}
        cfgs = []
        for f in FEATS:
            lo, hi = cuts[f]
            if g[f].notna().sum() == 0 or lo == hi: continue
            cfgs += [[(f, '>=', lo)], [(f, '<=', hi)]]
        def ev(conds):
            k = cond_mask(g, conds); q = stats(g[k]); ok = q['n'] >= MIN_N and q['sessions'] >= MIN_SES and q['avg_r'] > base['avg_r']
            for h in 'ab':
                gh = g[g.half == h]; kh = k[gh.index]
                ok &= len(gh[kh]) > 0 and gh[kh].r_lr8.mean() > gh.r_lr8.mean()
            obj = (q.get('wob', np.nan) - base['wob']) if q['n'] else np.nan
            ok &= obj == obj and obj > 0
            return dict(setup=sid, conds=cstr(conds), nconds=len(conds), eligible=bool(ok), obj=round(obj, 4) if obj == obj else np.nan,
                        **{f'fit_{x}': v for x, v in q.items()}, _c=conds)
        rows = [ev(c) for c in cfgs[:18]]
        el = sorted([r for r in rows if r['eligible']], key=lambda r: -r['obj'])
        dist = []
        for r in el:
            if r['_c'][0][0] not in [d['_c'][0][0] for d in dist]: dist.append(r)
        pairs = []
        if len(dist) >= 2: pairs.append(dist[0]['_c'] + dist[1]['_c'])
        if len(dist) >= 3: pairs.append(dist[0]['_c'] + dist[2]['_c'])
        rows += [ev(c) for c in pairs]
        assert len(rows) <= 20
        best = None
        if el:
            best = el[0]
            pe = [r for r in rows[18:] if r['eligible'] and r['obj'] >= best['obj'] + PAIR_MARGIN]
            if pe: best = max(pe, key=lambda r: r['obj'])
        frozen[sid] = dict(n_configs=len(rows), fit_base=base, cuts=cuts, finalist=best['_c'] if best else None,
                           finalist_str=best['conds'] if best else None, fit_gated={k[4:]: best[k] for k in best if k.startswith('fit_')} if best else None)
        for r in rows: r['finalist'] = best is not None and r['conds'] == best['conds']; r.pop('_c')
        allrows += rows
        with open(f'{OUT}/{sid}.md', 'w') as fh:
            fh.write(f'# P2-B2 pre-registration: {sid}\n*Written 2026-12-10 from FIT rows only, BEFORE any VALIDATE or Live gated number was computed. Educational only - not financial advice.*\n\n')
            fh.write('Source: 2-year backtest (5-min lab engine), book-proxy rows, LR8 costs. FIT = 2024-10 + 2025-03..2025-08 (locked block never read).\n\n')
            fh.write(f'FIT base: {json.dumps(base)}\n\n## Candidate features (fixed list, same for every setup)\n{", ".join(FEATS)} (atrp = atr_d / price x 100).\n')
            fh.write('Each feature: 2 configs = drop the bottom FIT tertile (keep >= q33) or drop the top FIT tertile (keep <= q67); cuts from FIT only:\n\n')
            for f in FEATS: fh.write(f'- {f}: q33 = {cuts[f][0]:.6g}, q67 = {cuts[f][1]:.6g}\n')
            fh.write('\nPlus up to 2 AND pairs: best eligible single + 2nd / 3rd best eligible single on a different feature. Cap 20 configs.\n\n')
            fh.write(f'## FIT selection rule\nEligible: gated n >= {MIN_N}, sessions >= {MIN_SES}; gated avg R > base; gated avg R in BOTH FIT halves (a: 2024-10 + 2025-03..05, b: 2025-06..08) > that half\'s base; '
                     f'objective = gated avg R w/o best day - base > 0. Pick max objective; a pair wins only if it beats the best single by >= {PAIR_MARGIN}R.\n\n')
            fh.write('## Pass bar (VALIDATE 2025-09-01..2026-10-31, unseen; then Live 11-02..12-08 dedup)\n'
                     'PASS = VALIDATE gated vs base: d avg R >= +0.01 AND d avg R w/o best day >= +0.01 AND worst day not worse by > 10% (gated worst >= base worst - 0.10 x |base worst|) '
                     'AND gated avg R > 0 AND gated avg R w/o best day > 0 AND gated n >= 30; AND Live not contradicting (Live gated avg R >= Live base avg R - 0.02 when Live gated n >= 15; '
                     'Live gated n < 15 = "PASS (live thin)"). NEAR = the three VALIDATE improvement bars met but a positivity or Live bar missed, or 2 of the 3 improvement bars met with gated avg R w/o best day > 0. FAIL = otherwise or no FIT finalist.\n\n')
            fh.write(f'## Configs tried on FIT: {len(rows)}\n\n## FROZEN finalist: {best["conds"] if best else "NONE (no eligible config on FIT)"}\n')
            if best: fh.write(f'FIT gated: {json.dumps(frozen[sid]["fit_gated"])}\n')
    pd.DataFrame(allrows).to_csv(OUT + '/fit_all_configs.csv', index=False)
    json.dump(frozen, open(OUT + '/FROZEN.json', 'w'), indent=1, default=str)
    print('configs', len(allrows), 'finalists', sum(v['finalist'] is not None for v in frozen.values()))

def score():
    Z = json.load(open(OUT + '/FROZEN.json')); V = load_bt('VALIDATE')
    lv = pd.read_csv(PK + '/live_trades.csv.gz', low_memory=False)
    lv = lv[(lv.window == 'LIVE_OOS_1102_1208') & lv.dup_first].copy(); lv['atrp'] = lv.atr_d / lv.price * 100
    rows = []
    for sid, z in Z.items():
        r = dict(setup=sid, n_configs=z['n_configs'], finalist=z['finalist_str'])
        r.update({f'FIT_base_{k}': v for k, v in z['fit_base'].items()})
        if z['finalist']: r.update({f'FIT_gate_{k}': v for k, v in z['fit_gated'].items()})
        for nm, D in (('VAL', V), ('LIVE', lv)):
            g = D[D.setup == sid]; b = stats(g); r.update({f'{nm}_base_{k}': v for k, v in b.items()})
            if z['finalist']:
                k = cond_mask(g, [tuple(c) for c in z['finalist']]); q = stats(g[k])
                r.update({f'{nm}_gate_{k2}': v for k2, v in q.items()}); r[f'{nm}_kept'] = round(k.mean(), 3) if len(g) else np.nan
        if not z['finalist']: r['verdict'] = 'FAIL (no FIT finalist)'; rows.append(r); continue
        g = lambda k: r.get(k, np.nan)
        da, dw = g('VAL_gate_avg_r') - g('VAL_base_avg_r'), g('VAL_gate_wob') - g('VAL_base_wob')
        bw = g('VAL_base_worst_day'); wd_ok = g('VAL_gate_worst_day') >= bw - 0.10 * abs(bw)
        imp = [bool(da >= 0.01), bool(dw >= 0.01), bool(wd_ok)]; pos = bool(g('VAL_gate_avg_r') > 0 and g('VAL_gate_wob') > 0 and g('VAL_gate_n') >= 30)
        ln = g('LIVE_gate_n'); lok = bool(g('LIVE_gate_avg_r') >= g('LIVE_base_avg_r') - 0.02) if ln >= 15 else None
        r.update(d_val_avg=round(da, 4), d_val_wob=round(dw, 4), val_worst_ok=bool(wd_ok),
                 d_live_avg=round(g('LIVE_gate_avg_r') - g('LIVE_base_avg_r'), 4) if ln else np.nan,
                 d_val_total=round(g('VAL_gate_total_r') - g('VAL_base_total_r'), 2), d_live_total=round((g('LIVE_gate_total_r') if ln else 0) - g('LIVE_base_total_r'), 2))
        if all(imp) and pos and lok is True: v = 'PASS'
        elif all(imp) and pos and lok is None: v = 'PASS (live thin)'
        elif (all(imp)) or (sum(imp) == 2 and g('VAL_gate_wob') > 0): v = 'NEAR'
        else: v = 'FAIL'
        r['verdict'] = v; rows.append(r)
    R = pd.DataFrame(rows); R.to_csv(OUT + '/scored.csv', index=False); print(R[['setup', 'verdict', 'd_val_avg', 'd_val_wob', 'd_live_avg']].to_string())

if __name__ == '__main__':
    {'fit': fit, 'score': score}[sys.argv[1]]()
