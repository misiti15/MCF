"""Whole-poll time, patched against unpatched, exact mode, paired by poll. whole.py P1,U1 P2,U2 ... (dirs)"""
import sys,json,numpy as np
b=[]
def m(p): return json.load(open(p+'/m.json'))['polls']
def buck(P): 
    t=[int(x[0][:2])*60+int(x[0][3:5]) for x in P]; return np.array([t[i]>=590 and t[i]//5>t[i-1]//5 for i in range(len(P))])
def cmp(a,c,tag):
    A,B=m(a),m(c); assert [x[0] for x in A]==[x[0] for x in B]; k=buck(A)
    o={}
    for nm,j in (('wall',1),('cpu',2)):
        x,y=np.array([p[j] for p in A]),np.array([p[j] for p in B]); d=x-y
        o[nm]=dict(sum_first_s=round(x.sum(),1),sum_second_s=round(y.sum(),1),diff_pct=round(100*d.sum()/y.sum(),1),bucket_n=int(k.sum()),bucket_median_diff_s=round(float(np.median(d[k])),2),bucket_diff_range_s=[round(float(d[k].min()),1),round(float(d[k].max()),1)],other_median_diff_ms=round(float(np.median(d[~k]))*1000,1))
    o['rss_end_diff_mb']=round(A[-1][3]-B[-1][3],1); o['rss_median_diff_mb']=round(float(np.median([p[3]-q[3] for p,q in zip(A,B)])),1)
    return dict(pair=tag,**o)
for x in sys.argv[1:]:
    a,c=x.split(','); print(json.dumps(cmp(a,c,a.split('/')[-1]+' minus '+c.split('/')[-1])))
