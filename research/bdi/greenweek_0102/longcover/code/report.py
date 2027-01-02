"""Score configs per PREREG and write results. Educational only."""
import os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__)); from common import *
from score import rob, split
import pass1 as P
sel = pd.read_parquet(W + 'sel.parquet'); rnd = pd.read_parquet(W + 'rnd.parquet'); rnd['split'] = split(rnd.day.values)
# SPY day table over all engine days
d = load_sym('SPY'); days, O, H, L, Cc, V = P.grid(d)
spy = pd.DataFrame(dict(day=days, r_after=Cc[:, 389] / Cc[:, 20] - 1, r_pm=Cc[:, 389] / Cc[:, 210] - 1)).set_index('day')
spy = spy[~spy.index.isin(HALF)]
spy['dir'] = np.where(spy.r_after > 0.002, 'UP', np.where(spy.r_after < -0.002, 'DOWN', 'FLAT'))
sel = sel.merge(spy[['dir']], left_on='day', right_index=True, how='left')
# short book (Live): setup_day arena shorts 10-26..12-30 + journals 12-31
sd = pd.read_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/gw_longcover/research/kestrel/runs/2026-12-31-KQ-changepoint-decay/data/setup_day.csv')
sb = sd[(sd.graveyard == 0) & (sd.side == 'short')].groupby('date').sum_r.sum()
lots = pd.read_parquet(W + 'lots.parquet'); sb.loc['2026-12-31'] = lots[(lots.side == -1) & (lots.date == '2026-12-31')].R.sum()
lw_days = [x for x in spy.index if '2026-10-26' <= x <= '2026-12-31']
sb = sb.reindex(lw_days).dropna()
rows = []
for cfg, x in sel.groupby('cfg'):
    r = dict(cfg=cfg)
    for sp in ('DEV', 'HOLD', 'EXT'):
        y = x[x.split == sp]; st = rob(y)
        for k, v in st.items(): r[f'{sp}_{k}'] = v
        if len(y): r[f'{sp}_gross'] = y.gross.mean(); r[f'{sp}_strict'] = y.Rs.mean()
    h = x[x.split == 'HOLD']
    for dd in ('UP', 'DOWN', 'FLAT'):
        r[f'HOLD_{dd}'] = h[h.dir == dd].R.mean(); r[f'HOLD_n{dd}'] = int((h.dir == dd).sum())
    rm = rnd[(rnd.cfg == cfg) & (rnd.split == 'HOLD')].groupby('draw').R.mean()
    r['rnd_p95'] = rm.quantile(0.95) if len(rm) else np.nan; r['rnd_mean'] = rm.mean() if len(rm) else np.nan
    # 2-year corr with SPY afternoon (HOLD sessions, zero-filled)
    hd = [x_ for x_ in spy.index if '2026-01-02' <= x_ <= '2026-12-03']
    dr = x.groupby('day').R.sum().reindex(hd, fill_value=0.0)
    r['corr_spy_pm_hold'] = np.corrcoef(dr, spy.loc[hd, 'r_pm'])[0, 1]
    dr2 = x.groupby('day').R.sum().reindex(sb.index, fill_value=0.0)
    r['corr_shortbook_lw'] = np.corrcoef(dr2, sb)[0, 1]; r['lw_sessions'] = len(sb); r['lw_R'] = dr2.sum(); r['lw_days_traded'] = int((x.day.isin(sb.index)).groupby(x.day).any().sum())
    hb = r.get('HOLD_avg', np.nan)
    passes = [r.get('DEV_avg', -1) > 0, hb > 0, r.get('HOLD_wob', -1) > 0, r.get('HOLD_wo2', -1) > 0,
              (r.get('HOLD_bshare', 1) < 0.5), r.get('HOLD_dayt', 0) >= 2.64, hb > r['rnd_p95'],
              (r['HOLD_DOWN'] if not np.isnan(r['HOLD_DOWN']) else 0) >= -0.15, r['corr_shortbook_lw'] < 0, r['corr_spy_pm_hold'] > 0]
    r['checks'] = ''.join('Y' if p else 'n' for p in passes)
    r['verdict'] = 'PASS' if all(passes) else ('PROMISING' if hb > 0 and r.get('HOLD_wob', -1) > 0 and r.get('HOLD_dayt', 0) >= 1.5 and r['corr_shortbook_lw'] < 0 else 'FAIL')
    rows.append(r)
t = pd.DataFrame(rows); t.to_csv(W + 'results.csv', index=False)
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 80)
cols = ['cfg', 'DEV_n', 'DEV_avg', 'HOLD_n', 'HOLD_days', 'HOLD_avg', 'HOLD_gross', 'HOLD_strict', 'HOLD_wob', 'HOLD_wo2', 'HOLD_bshare', 'HOLD_dayt',
        'rnd_mean', 'rnd_p95', 'HOLD_UP', 'HOLD_DOWN', 'HOLD_nDOWN', 'EXT_n', 'EXT_avg', 'corr_spy_pm_hold', 'corr_shortbook_lw', 'lw_R', 'checks', 'verdict']
print(t[cols].round(3).to_string(index=False))
