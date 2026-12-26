"""How close the two breadth-thrust setups came to firing each session (gap = breadth points short, low side + high side). Offline trigger recompute. Educational only."""
import sys; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parent.parent / "t1_classes")); from lib import *; sys.path.insert(0,str(S)); from pop import d as POP
print(POP[POP.setup.str.contains("POD1022-0[12]")].groupby(["setup","account"]).size())
for d in DAYS:
  for s,n,hi in (("01",9,.7),("02",6,.6)):
    a=POP[(POP.date==d)&POP.setup.str.contains("POD1022-"+s)].account.iloc[0]; t=context(a,d)[0][["breadth","spy_fo","qqq_vwap"]].dropna(); T=(t.index+pd.Timedelta(minutes=5)); tod=T.hour*100+T.minute; t=t[tod>=950]; tod=tod[tod>=950]; b=t.breadth.to_numpy(); f=t.spy_fo.to_numpy(); best=None
    for i in range(1,len(b)):
      if not (1015 if s=="01" else 1000)<=tod[i]<=1400: continue
      lo=b[max(0,i-n):i].min(); up=f[i]-(f[max(0,i-n):i+1].min() if s=="01" else f[:i].min()); gap=max(lo-.3,0)+max(hi-b[i],0)
      if best is None or gap<best[0]: best=(round(float(gap),3),int(tod[i]),round(float(lo),3),round(float(b[i]),3),round(float(up),2),round(float(t.qqq_vwap.iloc[i]),2))
    print(d,s,a,"gap,tod,low,breadth,spy rise,qqq_vwap",best)
