"""Load Live A-H (+Gen) closed lots since ARENA (2026-12-02), LR8 cost R. Educational only."""
import sys, sqlite3
import pandas as pd
sys.path.insert(0, '/home/user/MCF')
from mcf.costs import with_cost_r
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/pms_data/'
NAME = {'mcf-data': 'H', 'mcf-data-testing': 'G', 'mcf-data-testing2': 'A', 'mcf-data-explore1': 'B',
        'mcf-data-livelab': 'C', 'mcf-data-testingd': 'D', 'mcf-data-testinge': 'E', 'mcf-data-testingf': 'F',
        'mcf-data-gen': 'Gen'}
out = []
for b, n in NAME.items():
    c = sqlite3.connect(f'file:{D}{b}.db?mode=ro', uri=True)
    df = pd.read_sql("select * from trades where run_id=1 and exit_time is not null and date>='2026-12-02'", c)
    df = with_cost_r(df)
    df['acct'] = n
    df['date'] = df.date.str[:10]
    out.append(df)
df = pd.concat(out, ignore_index=True)
df['et'] = pd.to_datetime(df.entry_time, utc=True, format='mixed').dt.tz_convert('America/New_York')
df['xt'] = pd.to_datetime(df.exit_time, utc=True, format='mixed').dt.tz_convert('America/New_York')
df['R'] = df.r_multiple
df = df.drop(columns=['meta'])
df.to_parquet(D + 'lots.parquet')
print(len(df), df.date.min(), df.date.max(), df.date.nunique())
pm = df[(df.side == -1) & (df.et.dt.hour >= 13) & (df.acct != 'Gen')]
print('A-H pm shorts', len(pm), pm.R.sum().round(1), pm.date.nunique())
print(pm.groupby('date').R.agg(['count', 'sum']).round(1).to_string())
