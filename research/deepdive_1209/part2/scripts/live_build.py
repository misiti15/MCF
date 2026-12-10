"""P2 pack: Live trades of the study set + entry-time features (no look-ahead). Source = Live (journal run 1), R = LR8
after costs (dd1209 pack r_lr8). Bars: Alpaca 5-minute + daily (GET, feed per ALPACA_DATA_FEED) fetched by live_fetch.py;
lab-frame columns (fr_*) and lab context (breadth) joined where the 2-year/live frames exist (to 2026-12-03).
Educational only - not financial advice."""
import sys, numpy as np, pandas as pd
P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'
D = P + '/../dd1209/data'; W = P + '/live_work'
TZ = 'America/New_York'
t = pd.read_parquet(D + '/trades_all.parquet'); t = t[t.source == 'Live'].drop(columns=['meta'])
u = pd.read_csv(D + '/top20_union.csv')
X = t[t.setup.isin(u.setup)].copy().reset_index(drop=True)
for c in ('signal_time', 'entry_time', 'exit_time'):
    X[c + '_dt'] = pd.to_datetime(X[c], utc=True, errors='coerce').dt.tz_convert(TZ)
X['dec_ts'] = X.signal_time_dt.fillna(X.entry_time_dt)
X['tod_min'] = X.dec_ts.dt.hour * 100 + X.dec_ts.dt.minute
# decision 5-min bar = last bar CLOSED at or before the signal minute (bar close = floor5 of signal time)
bc = X.dec_ts.dt.floor('5min')
X['bar_close'] = bc; X['tod'] = bc.dt.hour * 100 + bc.dt.minute
b5 = pd.read_parquet(W + '/bars5.parquet')
b5['ts'] = pd.to_datetime(b5.timestamp, utc=True).dt.tz_convert(TZ); b5['date'] = b5.ts.dt.date.astype(str)
b5 = b5[(b5.ts.dt.hour * 100 + b5.ts.dt.minute >= 930) & (b5.ts.dt.hour * 100 + b5.ts.dt.minute < 1600)]
b5 = b5.sort_values(['symbol', 'ts']).drop_duplicates(['symbol', 'ts'])
b5['close_ts'] = b5.ts + pd.Timedelta('5min')
g = b5.groupby(['symbol', 'date'])
b5['day_open'] = g.open.transform('first')
b5['cpv'] = (b5.vwap * b5.volume).groupby([b5.symbol, b5.date]).cumsum(); b5['cv'] = g.volume.cumsum()
b5['cum_hi'] = g.high.cummax(); b5['cum_lo'] = g.low.cummin()
orb = b5[b5.close_ts.dt.hour * 100 + b5.close_ts.dt.minute <= 950].groupby(['symbol', 'date']).agg(or_hi=('high', 'max'), or_lo=('low', 'min'), c0950=('close', 'last'))
dl = pd.read_parquet(W + '/daily.parquet')
dl['date'] = pd.to_datetime(dl.timestamp, utc=True).dt.tz_convert(TZ).dt.date.astype(str)
dl = dl.sort_values(['symbol', 'date'])
gd = dl.groupby('symbol')
dl['prev_close'] = gd.close.shift(1)
tr = np.maximum(dl.high - dl.low, np.maximum((dl.high - dl.prev_close).abs(), (dl.low - dl.prev_close).abs()))
dl['tr'] = tr
dl['atr14_prior'] = dl.groupby('symbol').tr.transform(lambda s: s.shift(1).rolling(14, min_periods=10).mean())
dl['adv20_prior'] = dl.groupby('symbol').apply(lambda x: (x.close * x.volume).shift(1).rolling(20, min_periods=10).mean(), include_groups=False).reset_index(level=0, drop=True)
dl['vol20_prior'] = dl.groupby('symbol').volume.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
dl['rv20_prior'] = dl.groupby('symbol').close.transform(lambda s: np.log(s).diff().shift(1).rolling(20, min_periods=15).std() * np.sqrt(252) * 100)
dlk = dl.set_index(['symbol', 'date'])
# decision-bar row per trade: last bar with close_ts <= bar_close
b5k = b5.set_index(['symbol', 'date', 'close_ts'])
def bar_at(sym, date, ts):
    return b5k.reindex(pd.MultiIndex.from_arrays([sym, date, ts]))
bar = bar_at(X.symbol, X.date, X.bar_close).reset_index(drop=True)
X['bar_found'] = bar.close.notna()
px = X.sig_ref_price.fillna(X.entry)
d = dlk.reindex(pd.MultiIndex.from_arrays([X.symbol, X.date])).reset_index(drop=True)
X['price'] = px
X['gap_pct'] = (bar.day_open / d.prev_close - 1) * 100
X['atr_d'] = d.atr14_prior; X['atr_pct'] = X.atr_d / d.prev_close * 100
X['adv20_usd'] = d.adv20_prior
el = ((X.bar_close.dt.hour * 60 + X.bar_close.dt.minute) - 570).clip(lower=5)
X['rel_vol_tod'] = bar.cv / (d.vol20_prior * el / 390.0)      # cum volume to the decision bar vs 20d avg pro-rated by time (approx)
X['vwap_dist_pct'] = (bar.close / (bar.cpv / bar.cv) - 1) * 100
X['from_open_pct'] = (bar.close / bar.day_open - 1) * 100
X['day_range_so_far_atr'] = (bar.cum_hi - bar.cum_lo) / X.atr_d
o = orb.reindex(pd.MultiIndex.from_arrays([X.symbol, X.date])).reset_index(drop=True)
X['or_range_atr'] = (o.or_hi - o.or_lo) / X.atr_d
X['stock_from0950_pct'] = np.where(X.tod >= 950, (bar.close / o.c0950 - 1) * 100, np.nan)
X['entry_vs_bar_close_bps'] = (px / bar.close - 1) * 1e4
for ix in ('SPY', 'QQQ'):
    s = ix.lower()
    ib = bar_at(pd.Series([ix] * len(X)), X.date, X.bar_close).reset_index(drop=True)
    io = orb.reindex(pd.MultiIndex.from_arrays([pd.Series([ix] * len(X)), X.date])).reset_index(drop=True)
    idl = dlk.reindex(pd.MultiIndex.from_arrays([pd.Series([ix] * len(X)), X.date])).reset_index(drop=True)
    X[f'{s}_from0930_pct'] = (ib.close / ib.day_open - 1) * 100
    X[f'{s}_from0950_pct'] = np.where(X.tod >= 950, (ib.close / io.c0950 - 1) * 100, np.nan)
    X[f'{s}_gap_pct'] = (ib.day_open / idl.prev_close - 1) * 100
    X[f'{s}_or_range_pct'] = (io.or_hi / io.or_lo - 1) * 100
    X[f'{s}_drift0950_pct'] = (io.c0950 / ib.day_open - 1) * 100
    X[f'{s}_rv20'] = idl.rv20_prior          # VIX-like proxy: 20-day realized vol (annualized %), prior days only
gtag = np.where(X.spy_gap_pct >= .30, 'gap-up', np.where(X.spy_gap_pct <= -.30, 'gap-down', 'flat-open'))
dtag = np.where(X.spy_drift0950_pct >= .20, 'up', np.where(X.spy_drift0950_pct <= -.20, 'down', 'flat'))
X['spy_daytype_0950'] = pd.Series(gtag).str.cat(pd.Series(dtag), sep=' / 0950 ').where(X.spy_gap_pct.notna(), 'n/a')  # mcf.report.c3score.day_type bands
# crowding: same-direction live lots OPEN across all arena accounts at the entry instant (raw lots, all setups)
A = t[['setup', 'account', 'symbol', 'side', 'date', 'r_lr8', 'dup_first']].copy()
A['en'] = pd.to_datetime(t.entry_time, utc=True, errors='coerce'); A['ex'] = pd.to_datetime(t.exit_time, utc=True, errors='coerce')
A = A[A.account != 'graveyard']
ent = X.entry_time_dt.dt.tz_convert('UTC')
same, opp, ssym, own_open, own_closed_r, own_n = ([] for _ in range(6))
for dte, idx in X.groupby('date').indices.items():
    a = A[A.date == dte]; en, ex, sd = a.en.values, a.ex.values, a.side.values
    for i in idx:
        e = ent.iat[i].to_datetime64() if pd.notna(ent.iat[i]) else None
        if e is None:
            for L in (same, opp, ssym, own_open, own_closed_r, own_n): L.append(np.nan); continue
        op = (en < e) & ((ex > e) | pd.isna(ex))
        same.append(int((op & (sd == X.side.iat[i])).sum())); opp.append(int((op & (sd != X.side.iat[i])).sum()))
        ssym.append(int((op & (a.symbol.values == X.symbol.iat[i])).sum()))
        own = (a.setup.values == X.setup.iat[i]) & a.dup_first.values.astype(bool)
        own_open.append(int((own & op).sum())); own_n.append(int((own & (en < e)).sum()))
        own_closed_r.append(float(a.r_lr8.values[own & (ex <= e)].sum()))
X['arena_open_same_dir'] = same; X['arena_open_opp_dir'] = opp; X['arena_open_same_symbol'] = ssym
X['own_open_lots'] = own_open; X['own_entries_today_before'] = own_n; X['own_closed_r_today'] = own_closed_r
# day number since first live trade / since current account assignment
sess = sorted(t.date.unique()); si = {s: i for i, s in enumerate(sess)}
first = X.groupby('setup').date.transform('min')
X['session_no_since_first_live'] = X.date.map(si) - first.map(si) + 1
asg = pd.read_csv(D + '/assignments_timeline.csv.gz')
asg = asg.sort_values('commit_utc')
since = asg.dropna(subset=['since']).groupby(['setup', 'account']).since.last()
acct_key = {'Testing H': 'primary', 'Testing G': 'testing', 'Testing A': 'testing2', 'Testing B': 'explore1', 'Testing C': 'livelab',
            'Testing D': 'testingd', 'Testing E': 'testinge', 'Testing F': 'testingf', 'Setup Generator': 'gen', 'Graveyard': 'graveyard'}
X['account_since'] = [since.get((s, a), np.nan) for s, a in zip(X.setup, X.account)]
# lab-frame join (same columns as bt_trades) where frames exist (<= 2026-12-03)
import pyarrow.dataset as ds
FR = ['tod', 'symbol', 'date', 'gap', 'atr_d', 'atrPct', 'volumeRatio', 'volumeSurge', 'vwapDistPct', 'fromOpen', 'rsi', 'rsi5', 'heat', 'momentum', 'sma20_dist_pct', 'sma50_dist_pct', 'dist_hod_atr', 'dist_lod_atr', 'pricePosition', 'adv20']
fr = []
for m in ('2026-10', '2026-11', '2026-12'):
    q = ds.dataset(f'/home/user/MCF/research/history2y/data/frames/month={m}', format='parquet')
    z = q.to_table(columns=FR, filter=ds.field('symbol').isin(sorted(X.symbol.unique()))).to_pandas()
    z['date'] = pd.to_datetime(z.date).dt.date.astype(str); fr.append(z)
fr = pd.concat(fr).drop_duplicates(['symbol', 'date', 'tod'])
fr = fr.rename(columns={c: 'fr_' + c for c in FR if c not in ('tod', 'symbol', 'date')})
X = X.merge(fr, on=['symbol', 'date', 'tod'], how='left')
cx = pd.concat([pd.read_parquet(f'/home/user/MCF/research/history2y/data/context/month={m}.parquet') for m in ('2026-10', '2026-11', '2026-12')])
cx['date'] = pd.to_datetime(cx.date).dt.date.astype(str)
X = X.merge(cx.rename(columns={c: 'fr_' + c for c in ('spy_fo', 'qqq_fo', 'breadth', 'breadth_open', 'qqq_vwap')}), on=['date', 'tod'], how='left')
# windows / rule context
X['window'] = np.select([X.date < '2026-11-02', X.date <= '2026-12-08'], ['pre_1102', 'LIVE_OOS_1102_1208'], 'D1209_partial')
X['then_now'] = np.select([(X.date >= '2026-11-11') & (X.date <= '2026-11-27'), (X.date >= '2026-11-30') & (X.date <= '2026-12-08')], ['THEN', 'NOW'], '')
X['rule_epoch'] = np.select([X.date < '2026-11-12', X.date < '2026-11-19', X.date < '2026-11-20', X.date < '2026-12-02', X.date < '2026-12-03', X.date < '2026-12-09'],
                            ['pre-LR8', 'LR8', 'C3-NS5 ep1', 'footrace+burst brake (11-20)', 'ARENA ep4 (12-02)', 'HALT-SCALE (12-03)'], 'ROT-B5 (12-09)')
X['sim_split'] = 'LIVE'
drop = [c for c in X.columns if c.endswith('_dt') or c in ('dec_ts',)]
X['bar_close'] = X.bar_close.astype(str)
X.drop(columns=drop).to_csv(P + '/pack/live_trades.csv.gz', index=False, compression='gzip')
print(len(X), X.bar_found.mean(), X.fr_rsi.notna().mean(), X.spy_daytype_0950.value_counts().head(8).to_dict())
