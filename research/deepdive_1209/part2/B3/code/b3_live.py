"""Live + 5-min counterfactual exit for the frozen finalists: on each Live LIVE_OOS_1102_1208 dup_first lot, the same
sim (mcf.research.generator.data.sim) is run on Alpaca SIP 5-min bars from the decision bar with the base exit and with
the variant exit (lot's own |entry-stop|); alt R = r_lr8/k + sim_variant - sim_base/k (equal $ risk). Labelled
'Live + 5-min counterfactual exit'. Educational only - not financial advice."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/B3/code')
from b3_sim import params, sim
O = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2'
cfgs = json.load(open(O + '/B3/configs.json')); fz = json.load(open(sys.argv[1] if len(sys.argv) > 1 else O + '/B3/FROZEN.json'))
lv = pd.read_csv(O + '/pack/live_trades.csv.gz', low_memory=False)
lv = lv[(lv.window == 'LIVE_OOS_1102_1208') & (lv.dup_first == True) & lv.setup.isin(fz)].copy()
b = pd.read_parquet(O + '/live_work/bars5.parquet')
ts = pd.to_datetime(b.timestamp, utc=True).dt.tz_convert('America/New_York') + pd.Timedelta(minutes=5)
b['date'] = ts.dt.date.astype(str); b['tod'] = (ts.dt.hour * 100 + ts.dt.minute).astype(np.int64)
b = b[(b.tod >= 935) & (b.tod <= 1555)].sort_values(['symbol', 'date', 'tod']).reset_index(drop=True)
key = (b.symbol.astype(str) + '|' + b.date).to_numpy()
new = np.r_[True, key[1:] != key[:-1]]; last = np.r_[np.flatnonzero(new)[1:] - 1, len(b) - 1]
dend0 = last[np.cumsum(new) - 1].astype(np.int64); first = {k: i for k, i in zip(key[new], np.flatnonzero(new))}
ph, pl, pc, pt = b.high.to_numpy(float), b.low.to_numpy(float), b.close.to_numpy(float), b.tod.to_numpy(np.int64)
lv['tod'] = pd.to_numeric(lv.tod, errors='coerce')
rows = []
for j, r in lv.iterrows():
    k0 = str(r.symbol) + '|' + str(r.date)
    if k0 not in first or not (r.tod == r.tod): rows.append(np.nan); continue
    i0 = first[k0]; e = dend0[i0]; seg = pt[i0:e + 1]
    q = np.searchsorted(seg, int(r.tod), side='right') - 1
    rows.append(i0 + q if q >= 0 and i0 + q < e else np.nan)
lv['pidx'] = rows
out = []
for s, g in lv.groupby('setup'):
    base = cfgs[s]; c = [x for x in base['configs'] if x['id'] == fz[s][0]][0]
    ok = g.pidx.notna() & ((g.entry - g.stop).abs() > 0)
    gg = g[ok].copy(); ent = gg.pidx.to_numpy(np.int64); sd = (gg.entry - gg.stop).abs().to_numpy(float)
    rr = gg.drop(columns=['price','risk','tgt'],errors='ignore').rename(columns={'entry': 'price'}).assign(risk=sd, tgt=gg.target.astype(float))
    cm = np.where((np.abs(gg.gap_pct.fillna(0).to_numpy(float)) >= 20) | (gg.entry.to_numpy(float) < 5), 3.0, 1.0)
    res = {}
    for name, cc in (('base', None), ('var', c)):
        dn, k, up_s, trr_s, tra_s, tsm = params(cc, base, rr)
        d = dend0.copy()
        if tsm: d[ent] = np.minimum(d[ent], ent + int(np.ceil(tsm / 5)))
        v = np.full(len(ent), np.nan)
        for u in np.unique(np.round(up_s / k, 9)):
            ix = np.flatnonzero(np.round(up_s / k, 9) == u)
            v[ix] = sim(ph, pl, pc, pt, d, ent[ix], k * sd[ix], cm[ix], int(base['side']), float(u), 1.0, float(trr_s / k), float(tra_s / k))
        res[name] = (v, k)
    gg['sim_base'] = res['base'][0]; gg['sim_var'] = res['var'][0]; k = res['var'][1]
    gg['r_cf'] = gg.r_lr8 / k + gg.sim_var - gg.sim_base
    gg['r_cf'] = gg.r_lr8 / k + gg.sim_var - gg.sim_base / k
    gg['k'] = k
    out.append(gg[['setup', 'date', 'symbol', 'tod', 'r_lr8', 'sim_base', 'sim_var', 'r_cf', 'k']])
    out.append(g[~ok][['setup', 'date', 'symbol', 'tod', 'r_lr8']].assign(r_cf=lambda x: x.r_lr8 / k, k=k))
L = pd.concat(out, ignore_index=True); L.to_csv(sys.argv[2] if len(sys.argv) > 2 else O + '/B3/work/live_cf.csv.gz', index=False, compression='gzip')
m = L.dropna(subset=['sim_base'])
print('lots', len(L), 'with path', len(m), 'corr(actual, sim_base)', round(np.corrcoef(m.r_lr8, m.sim_base)[0, 1], 3))
