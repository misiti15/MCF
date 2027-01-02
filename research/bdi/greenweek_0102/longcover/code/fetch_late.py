"""GET-only Alpaca 1-min bars for the cache universe on given dates -> parquet. Educational only."""
import os, sys, glob, requests, pandas as pd, time
syms = sorted(os.path.basename(f)[:-8] for f in glob.glob('/tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/cache_hist/1Min/*.parquet'))
H = {'APCA-API-KEY-ID': os.environ['ALPACA_API_KEY'], 'APCA-API-SECRET-KEY': os.environ['ALPACA_SECRET_KEY']}
feed = os.environ.get('ALPACA_DATA_FEED', 'sip')
for day in sys.argv[1:]:
    rows = []
    for i in range(0, len(syms), 100):
        chunk = syms[i:i+100]; tok = None
        while True:
            p = {'symbols': ','.join(chunk), 'timeframe': '1Min', 'start': f'{day}T14:30:00Z', 'end': f'{day}T21:00:00Z',
                 'limit': 10000, 'feed': feed, 'adjustment': 'raw'}
            if tok: p['page_token'] = tok
            r = requests.get('https://data.alpaca.markets/v2/stocks/bars', headers=H, params=p, timeout=60)
            r.raise_for_status(); j = r.json()
            for s, bs in (j.get('bars') or {}).items():
                for b in bs:
                    rows.append((s, b['t'], b['o'], b['h'], b['l'], b['c'], b['v']))
            tok = j.get('next_page_token')
            if not tok: break
    d = pd.DataFrame(rows, columns=['symbol', 'ts', 'open', 'high', 'low', 'close', 'volume'])
    d['ts'] = pd.to_datetime(d.ts, utc=True)
    d.to_parquet(f'late_{day}.parquet'); print(day, len(d), d.symbol.nunique())
