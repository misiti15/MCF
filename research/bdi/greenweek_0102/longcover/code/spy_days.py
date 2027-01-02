"""SPY per-session direction (after 09:50; afternoon) from daily packs + late fetch. Educational only."""
import glob, pandas as pd
P = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/rstore/packs/'
W = '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/lc_work/'
fs = sorted(glob.glob(P + '1min-*.parquet')) + sorted(glob.glob(W + 'late_*.parquet'))
rows = []
for f in fs:
    d = pd.read_parquet(f, filters=[('symbol', '=', 'SPY')])
    d['t'] = pd.to_datetime(d.ts, utc=True).dt.tz_convert('America/New_York')
    d = d.set_index('t').sort_index()
    day = str(d.index[0].date())
    half = day in ('2026-11-27', '2026-12-24')
    d = d[d.index.strftime('%H:%M') <= ('12:59' if half else '15:59')]
    def c(hm):
        x = d.close[d.index.strftime('%H:%M') <= hm]
        return x.iloc[-1]
    last = d.close.iloc[-1]; lasthm = d.index[-1].strftime('%H:%M')
    rows.append(dict(half=half, date=day, c0950=c('09:50'), c1300=c('13:00'), close=last, last=lasthm))
s = pd.DataFrame(rows)
s['r_after'] = s.close / s.c0950 - 1; s['r_pm'] = s.close / s.c1300 - 1
s['dir'] = pd.cut(s.r_after, [-9, -0.002, 0.002, 9], labels=['DOWN', 'FLAT', 'UP'])
s['pmdir'] = pd.cut(s.r_pm, [-9, -0.0015, 0.0015, 9], labels=['PM-DOWN', 'PM-FLAT', 'PM-UP'])
s.loc[s.half, 'pmdir'] = 'PM-FLAT'; s.loc[s.half, 'r_pm'] = float('nan')
s.to_csv(W + 'spy_days.csv', index=False); print(s.tail(25).round(4).to_string())
