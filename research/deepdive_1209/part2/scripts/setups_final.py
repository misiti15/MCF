import sys, json, glob, numpy as np, pandas as pd
P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'
sys.path.insert(0, P + '/scripts'); from score import stats
S = pd.read_csv(P + '/scripts/setups_base.csv')
B = pd.read_csv(P + '/pack/bt_trades.csv.gz', usecols=['setup', 'date', 'r_lr8', 'sim_split', 'book_proxy_ok', 'geom'], low_memory=False)
bad = {}
for f in glob.glob(P + '/bt_work/bad_*.json'):
    for k, v in json.load(open(f)).items(): bad.setdefault(k, v)
rows = []
for s in S.setup:
    g = B[B.setup == s]; r = dict(setup=s, in_bt='y' if len(g) else 'n', bt_geom=g.geom.iloc[0] if len(g) else '',
                                  bt_not_reason=bad.get(s, '' if len(g) else 'no signals'))
    for sp in ('FIT', 'VALIDATE'):
        for lab, q in (('raw', g[g.sim_split == sp]), ('book', g[(g.sim_split == sp) & g.book_proxy_ok])):
            st = stats(q)
            for k in ('n', 'sessions', 'avg_r', 'avg_r_wo_best_day', 'best_day_share', 'avg_r_wo_top2', 'day_t'):
                r[f'bt_{sp}_{lab}_{k}'] = st.get(k, np.nan)
    rows.append(r)
O = S.merge(pd.DataFrame(rows), on='setup')
O['bt_engine'] = np.where(O.in_bt == 'y', '2-year backtest (5-min lab engine)', '')
O.to_csv(P + '/pack/setups.csv', index=False)
pd.set_option('display.width', 250)
print(O[['setup', 'live_trades', 'live_avg_r', 'live_avg_r_wo_best_day', 'THEN_avg_r', 'NOW_avg_r', 'in_bt', 'bt_FIT_book_n', 'bt_FIT_book_avg_r', 'bt_VALIDATE_book_n', 'bt_VALIDATE_book_avg_r', 'bt_VALIDATE_book_avg_r_wo_best_day']].to_string(index=False))
