"""Concatenate bt_work/bt_*.parquet -> pack/bt_trades.csv.gz with the shared feature names + split + book flags.
Educational only - not financial advice."""
import glob, sys, numpy as np, pandas as pd
P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'
B = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(P + '/bt_work/bt_*.parquet'))], ignore_index=True)
B['date'] = B.date.astype(str)
assert not ((B.date >= '2024-11-01') & (B.date <= '2025-02-28')).any()
B = B.drop(columns=['gap_y']).rename(columns={'gap_x': 'gap_pct', 'atrPct': 'atr_pct', 'adv20': 'adv20_usd', 'vwapDistPct': 'vwap_dist_pct',
                                              'fromOpen': 'from_open_pct', 'spy_fo': 'spy_from0930_pct', 'qqq_fo': 'qqq_from0930_pct',
                                              'entry': 'price', 'r': 'r_lr8'})
for c in ('volumeRatio', 'volumeSurge', 'rsi', 'rsi5', 'heat', 'momentum', 'sma20_dist_pct', 'sma50_dist_pct', 'dist_hod_atr', 'dist_lod_atr',
          'pricePosition', 'breadth', 'breadth_open', 'qqq_vwap'):
    B = B.rename(columns={c: 'fr_' + c})
B['fr_gap'] = B.gap_pct; B['fr_atr_d'] = B.atr_d; B['fr_vwapDistPct'] = B.vwap_dist_pct; B['fr_fromOpen'] = B.from_open_pct; B['fr_atrPct'] = B.atr_pct; B['fr_adv20'] = B.adv20_usd
B['fr_spy_fo'] = B.spy_from0930_pct; B['fr_qqq_fo'] = B.qqq_from0930_pct
B = B.drop(columns=['close'])
# SPY / QQQ day context from the lab daily table (prior days only) + 09:50 drift from the context column
d = pd.read_parquet('/home/user/MCF/research/history2y/data/daily.parquet', columns=['symbol', 'date', 'open', 'close'])
d = d[d.symbol.isin(['SPY', 'QQQ'])].copy(); d['date'] = d.date.astype(str); d = d.sort_values(['symbol', 'date'])
d['gap'] = (d.open / d.groupby('symbol').close.shift(1) - 1) * 100
d['rv20'] = d.groupby('symbol').close.transform(lambda s: np.log(s).diff().shift(1).rolling(20, min_periods=15).std() * np.sqrt(252) * 100)
ctx = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob('/home/user/MCF/research/history2y/data/context/month=*.parquet'))])
ctx['date'] = pd.to_datetime(ctx.date).dt.date.astype(str)
c950 = ctx[ctx.tod == 950].set_index('date')
for ix in ('SPY', 'QQQ'):
    s = ix.lower(); dd = d[d.symbol == ix].set_index('date')
    B[f'{s}_gap_pct'] = B.date.map(dd.gap); B[f'{s}_rv20'] = B.date.map(dd.rv20)
    B[f'{s}_drift0950_pct'] = B.date.map(c950[f'{s}_fo'])
g = np.where(B.spy_gap_pct >= .30, 'gap-up', np.where(B.spy_gap_pct <= -.30, 'gap-down', 'flat-open'))
r = np.where(B.spy_drift0950_pct >= .20, 'up', np.where(B.spy_drift0950_pct <= -.20, 'down', 'flat'))
B['spy_daytype_0950'] = pd.Series(g).str.cat(pd.Series(r), sep=' / 0950 ').where(B.spy_gap_pct.notna() & B.spy_drift0950_pct.notna(), 'n/a').to_numpy()
# order / crowding proxies (signals, not open lots: the 5-min engine has no exit time)
B = B.sort_values(['date', 'tod', 'setup', 'symbol'], kind='mergesort').reset_index(drop=True)
B['own_sig_no_today'] = B.groupby(['setup', 'date']).cumcount() + 1
B['own_sym_sig_no_today'] = B.groupby(['setup', 'date', 'symbol']).cumcount() + 1
tm = (B.tod // 100) * 60 + B.tod % 100
out = np.zeros(len(B), int)
for (dt, sd), ix in B.groupby(['date', 'side']).indices.items():
    m = tm.to_numpy()[ix]; o = np.argsort(m, kind='stable'); ms = m[o]
    lo = np.searchsorted(ms, ms - 60, side='left'); hi = np.searchsorted(ms, ms, side='left')
    out[ix[o]] = hi - lo
B['studyset_same_dir_sigs_prev60m'] = out
etb = pd.read_parquet(P + '/pack/ref/etb_rate.parquet').rate
B['price_ge5'] = B.price >= 5
B['etb_ok'] = (B.side > 0) | B.symbol.map(etb).fillna(0).ge(0.9)
B['cf_pass_015'] = B.stop_cost_r <= 0.15
B['book_proxy_ok'] = B.price_ge5 & B.etb_ok & B.cf_pass_015 & (B.own_sym_sig_no_today <= 3)
B['sim_split'] = np.where(B.date < '2025-09-01', 'FIT', np.where(B.date <= '2026-10-31', 'VALIDATE', 'OUT'))
B['engine'] = '2-year backtest (5-min lab engine: bench10 signals + generator.data.sim exits, LR8 research costs + 1.2bp short borrow)'
B['time_stop_min'] = B.time_stop_min.fillna(0)
B.to_csv(P + '/pack/bt_trades.csv.gz', index=False, compression='gzip')
print(len(B), B.sim_split.value_counts().to_dict(), B.book_proxy_ok.mean().round(3))
