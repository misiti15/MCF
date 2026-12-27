"""Independent rebuild of closed/open R per setup per poll from the RAW poll chunks (own parser). Educational only - not financial advice.
usage: rebuild.py <data> <out dir outside the study folder>"""
import glob,gzip,json,sqlite3,sys,os,collections
from multiprocessing import Pool
import numpy as np, pandas as pd
D,O=sys.argv[1:3]; ACC=["primary","testing","testing2","explore1","livelab","testingd","testinge","testingf","gen"]
def br(a): return f"{D}/mcf-data" if a=="primary" else f"{D}/mcf-data-{a}"
def job(z):
    a,d=z; c=sqlite3.connect(f"file:{br(a)}/journal.db?mode=ro",uri=True)
    sg=collections.defaultdict(list)
    for k,s,rp,st,ts in c.execute("select strategy,symbol,ref_price,stop,ts from signals where run_id=1 and day=? and status='submitted'",(d,)): sg[k,s].append((rp,st,ts[11:19]))
    P=[];R=[]
    for f in sorted(glob.glob(f"{br(a)}/polls/{d}/*.gz")):
        for l in gzip.open(f,"rt"):
            j=json.loads(l); m=j.get("mtm"); P.append((a,d,j["t"],m is not None,bool(j.get("stale")),j.get("lms"),j.get("lm")))
            if m is None: continue
            cl=m["rs"]; op=collections.defaultdict(float); n=collections.Counter(); bad=collections.Counter(); sig=collections.defaultdict(list)
            for sy,k,side,en,la,r,left in m["pos"]:
                n[k]+=1; sig[k].append((sy,en))
                if r is None or la is None: bad[k]+=1; continue
                c0=[x for x in sg[k,sy] if x[2]<=j["t"]] or sg[k,sy]
                rps=abs(en-min(c0,key=lambda x:abs(x[0]-en))[1]) if c0 else np.nan   # nearest reference price, not newest
                op[k]+=r-max(.01,1e-4*la)/rps*left
            for k in set(cl)|set(n): R.append((a,d,j["t"],k,float(cl.get(k,0)),op[k],n[k],bad[k],hash(tuple(sorted(sig[k])))))
    return P,R
if __name__=="__main__":
    J=[(a,os.path.basename(x)) for a in ACC for x in glob.glob(br(a)+"/polls/2026-12-*") if "2026-12-02"<=os.path.basename(x)<="2026-12-24"]
    os.environ["PYTHONHASHSEED"]="0"
    with Pool(4) as p: X=p.map(job,J,chunksize=3)
    tz=lambda f: pd.to_datetime(f.date+" "+f.t).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    p=pd.DataFrame([r for x in X for r in x[0]],columns="account date t mtm stale lms lm".split()); p["et"]=p.t; p["t"]=tz(p)
    r=pd.DataFrame([r for x in X for r in x[1]],columns="account date t setup closed open nlots unmarked lots".split()); r["t"]=tz(r)
    p["lm"]=p.lm.astype(str); p["lms"]=pd.to_numeric(p.lms)
    p.to_parquet(O+"/vpolls.parquet"); r.to_parquet(O+"/vpaths.parquet")
    o=pd.read_parquet(D+"/paths.parquet"); K=["account","date","t","setup"]; m=r.merge(o,on=K,how="outer",suffixes=("","_o"),indicator=True)
    print(m._merge.value_counts().to_dict()); d=(m.open-m.open_o).abs(); print("closed diff",(m.closed-m.closed_o).abs().max(),"open diff >.001",(d>.001).sum(),"> .02",(d>.02).sum(),d.max(),"nan",m.open.isna().sum())
