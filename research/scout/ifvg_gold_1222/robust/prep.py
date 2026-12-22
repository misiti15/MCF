import pandas as pd, numpy as np
R='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/ifvg/'
df=pd.read_csv(R+'data/gold_1m.csv',usecols=[0,1,2,3,4])
ts=pd.to_datetime(df.ts_et.str[:19])
m=(ts.values.astype('datetime64[m]').astype(np.int64))
sess=(ts+pd.Timedelta(hours=6)).dt.normalize()
sd=sess.values.astype('datetime64[D]').astype(np.int64)
lo=np.datetime64('2024-11-01').astype('datetime64[D]').astype(np.int64); hi=np.datetime64('2025-02-28').astype('datetime64[D]').astype(np.int64)
assert not ((sd>=lo)&(sd<=hi)).any()
assert (np.diff(m)>0).all()
np.savez(R+'robust/out/m1.npz',t=m,o=df.open.values,h=df.high.values,l=df.low.values,c=df.close.values,sd=sd)
print(len(m), len(np.unique(sd)))
