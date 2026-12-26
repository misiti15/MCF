"""Added time per poll from m.json files (hooks timed one by one). hooks.py DIR..."""
import sys,json,collections,numpy as np
def one(p):
    m=json.load(open(p+'/m.json')); n=len(m['polls']); per=np.zeros(n); by=collections.defaultdict(lambda:[0.,0]); sv=collections.defaultdict(float)
    for i,w,ms,c in m['hooks']:
        if i<0: continue
        by[w][0]+=ms; by[w][1]+=c
        if w!='restore': per[i]+=ms
        if w=='flush': sv[i]+=ms
    t=[int(x[0][:2])*60+int(x[0][3:5]) for x in m['polls']]
    big=np.array([t[i]>=590 and t[i]<=905 and (i==0 or t[i]//5>t[i-1]//5) for i in range(n)])     # first poll after a 5-minute bar closed, 09:50-15:05
    f=lambda v: None if not len(v) else dict(n=len(v),median=round(float(np.median(v)),2),p95=round(float(np.percentile(v,95)),2),max=round(float(v.max()),2))
    late=np.array(t)>=590
    return dict(dir=p.split('/')[-1],account=m['account'],day=m['day'],mode=m['mode'],polls=f(per),polls_from_0950=f(per[late]),bucket_polls=f(per[big]),save_polls=f(np.array([v for i,v in sv.items() if v>5])),by={k:[round(a,1),b] for k,(a,b) in by.items()},total_ms=round(float(per.sum()),1))
if __name__=='__main__':
    for p in sys.argv[1:]: print(json.dumps(one(p)))
