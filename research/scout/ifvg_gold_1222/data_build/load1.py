import sys,glob,pandas as pd
root=sys.argv[1]
fs=sorted(glob.glob(root+'/XAUUSD/1m/*/*/*.csv'))
df=pd.concat([pd.read_csv(f) for f in fs],ignore_index=True)
df['ts']=pd.to_datetime(df.timestamp,unit='ms',utc=True)
df=df.drop_duplicates('ts').sort_values('ts')
print(len(df),df.ts.min(),df.ts.max())
df[['ts','open','high','low','close','volume']].to_parquet(sys.argv[2])
