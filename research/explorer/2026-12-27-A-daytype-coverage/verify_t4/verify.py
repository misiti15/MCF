"""Independent check of T4. Educational only - not financial advice."""
import sys,json,os,numpy as np,pandas as pd
H=os.path.dirname(os.path.abspath(__file__));E=H+"/../../"
sys.path.insert(0,E+"2026-12-25-A-verdict-clock/t2_forecast")
from forecast import load
from scipy.stats import spearmanr
SEED=20261227; B=10000
g=load("2026-12-24").sort_values(["setup","date"])
g["cd"]=g.groupby("setup").seated.cumsum(); g["ct"]=g.groupby("setup").trades.cumsum()
clock=g[(g.cd>=15)&(g.ct>=30)].groupby("setup").date.min()
fam=g.groupby("setup").family.first()
tg=pd.read_csv(H+"/../build/spy_tags.csv"); assert tg.tag.notna().all()
tag=tg.set_index("date").tag
t=pd.read_csv(E+"2026-12-24-A-seat-use/data/trades.csv.gz"); raw_n=len(t)
t["ts"]=pd.to_datetime(t.entry_time); t=t.sort_values(["setup","date","symbol","side","ts","account"]).reset_index(drop=True)
def dedupe(t):
    drop=np.zeros(len(t),bool); k=t.groupby(["setup","date","symbol","side"],sort=False).ngroup().to_numpy(); ts=t.ts.astype("int64").to_numpy()/ (1e9 if "ns" in str(t.ts.dtype) else 1e6 if "us" in str(t.ts.dtype) else 1); a=t.account.to_numpy()
    kept=[];pk=-1
    for i in range(len(t)):
        if k[i]!=pk: kept=[];pk=k[i]
        if any(a[j]!=a[i] and ts[i]-ts[j]<=120 for j in kept): drop[i]=True
        else: kept.append(i)
    return t[~drop]
u=dedupe(t)
D=u.groupby(["setup","date"]).r.mean().reset_index()
HALF=[]
def panel(D,moveonly=False,exclude=(),tagmap=tag,k=5):
    T=tagmap.str.split(" / 0950 ").str[1] if moveonly else tagmap
    T=T[~T.index.isin(exclude)]; DD=D[~D.date.isin(exclude)]; G=g[~g.date.isin(exclude)]
    rows=[];later={}
    for s,c in clock.items():
        G1=G[(G.setup==s)&(G.date>c)]
        if (G1.trades>0).sum()<5 or G1.trades.sum()<15: continue
        d=DD[DD.setup==s]; a=d[d.date<=c]; b=d[d.date>c]
        w=T[T.index<=c].value_counts(normalize=True); m=a.r.mean(); x=a.r.groupby(a.date.map(T)).agg(["mean","size"])
        p=m+sum(w.get(q,0)*n/(n+k)*(mm-m) for q,mm,n in x.itertuples())
        first=a.r.std()/np.sqrt(len(a))
        rows.append((s,c,fam[s],m,p,b.r.mean(),len(a),len(b),first)); later[s]=b.set_index("date").r
    P=pd.DataFrame(rows,columns="setup clock fam a b y na nb se".split()); return P,pd.DataFrame(later).T.loc[P.setup]
def score(P,L,seed=SEED,boot=True):
    a,b,y=P.a.values,P.b.values,P.y.values; d=(b-y)**2-(a-y)**2
    o=dict(n=len(P),later=L.shape[1],mse_a=((a-y)**2).mean(),mse_b=((b-y)**2).mean(),diff=d.mean(),closer=int((d<0).sum()),absadj=np.abs(b-a).mean(),means=[a.mean(),b.mean(),y.mean()],corr=[np.corrcoef(a,y)[0,1],np.corrcoef(b,y)[0,1]],spear=spearmanr(a,y)[0])
    if boot:
        r=np.random.default_rng(seed); M=L.notna().values.astype(float);V=L.fillna(0).values;N=L.shape[1]
        W=r.multinomial(N,np.ones(N)/N,B); den=W@M.T; 
        with np.errstate(all="ignore"): Y=(W@V.T)/den
        q=np.nanmean((b-Y)**2-(a-Y)**2,axis=1); o["ci_sessions"]=np.quantile(q,[.025,.975]).tolist()
        for nm,lab in (("setups",P.setup),("clock",P.clock),("fam",P.fam)):
            c=pd.factorize(lab)[0];C=c.max()+1;W=r.multinomial(C,np.ones(C)/C,B)
            s=np.bincount(c,d);n=np.bincount(c); q=(W@s)/(W@n); o["ci_"+nm]=np.quantile(q,[.025,.975]).tolist()
        o["upper"]=max(o[z][1] for z in o if z.startswith("ci_"))
    return o
R=dict(n_clock=len(clock),n_1030=int((clock=="2026-10-30").sum()),trades=raw_n,dropped=raw_n-len(u))
P,L=panel(D); P.to_csv(H+"/own_panel.csv",index=False); R["nine"]=score(P,L); R["families"]=P.fam.nunique(); R["clock_dates"]=P.clock.nunique()
P2,L2=panel(D,True); R["move"]=score(P2,L2)
Z=P.copy();Z["b"]=0.;R["zero"]=score(Z,L)
hd=["2026-11-27","2026-12-24"]; allhalf=tg.date[tg.session_bars<300].tolist(); R["halfdays"]=allhalf
Ph,Lh=panel(D,exclude=allhalf); R["nohalf"]=score(Ph,Lh)
q=P.clock!="2026-10-30"; R["no1030"]=score(P[q],L[q.values].dropna(axis=1,how="all"))
# coverage
cal=tag.value_counts(normalize=True); G=g[g.trades>0]
def cover(s,exc=(),calx=None):
    x=G[(G.setup==s)&(G.date<=clock[s])&~G.date.isin(exc)].date; n=x.map(tag).value_counts(); w=(tag[~tag.index.isin(exc)].value_counts(normalize=True)); return w[n.index[n>=2]].sum(),len(x)
def d4(P,exc=()):
    c=np.array([cover(s,exc) for s in P.setup]); ch=(P.y-P.a).values; ab=np.abs(ch); r=np.random.default_rng(SEED);o={}
    cd=pd.factorize(P.clock)[0]
    for nm,v in (("cov",c[:,0].round(9)),("days",c[:,1])):
        lo=v<np.median(v);W=r.multinomial(cd.max()+1,np.ones(cd.max()+1)/(cd.max()+1),B)[:,cd]
        W2=r.multinomial(len(v),np.ones(len(v))/len(v),B)
        f=lambda W:np.quantile((W@(ab*lo))/(W@lo)-(W@(ab*~lo))/(W@~lo),[.025,.975]).tolist()
        o[nm]=dict(med=np.median(v),nlo=int(lo.sum()),nhi=int((~lo).sum()),lo=ab[lo].mean(),hi=ab[~lo].mean(),gap=ab[lo].mean()-ab[~lo].mean(),signed=[ch[lo].mean(),ch[~lo].mean()],ci_clock=f(W),ci_setups=f(W2))
    o["rho"]=spearmanr(c[:,0].round(9),c[:,1])[0]; return o
R["d4"]=d4(P);R["d4_nohalf"]=d4(Ph,allhalf);R["d4_no1030"]=d4(P[q])
# refutation extras [added], descriptive only
d=(P.b-P.y)**2-(P.a-P.y)**2; n=len(P)
loo=lambda col:{str(c):[int((P[col]==c).sum()),float(d[P[col]!=c].mean())] for c in P[col].unique()}
x=loo("clock");R["loo_clock_minmax"]=[min(x.items(),key=lambda z:z[1][1]),max(x.items(),key=lambda z:z[1][1])]
x=loo("fam");R["loo_fam_minmax"]=[min(x.items(),key=lambda z:z[1][1]),max(x.items(),key=lambda z:z[1][1])]
x=loo("setup");R["loo_setup_minmax"]=[min(x.items(),key=lambda z:z[1][1]),max(x.items(),key=lambda z:z[1][1])]
x={}
for c in L.columns:
    Y=L.drop(columns=c).mean(axis=1).values; x[c]=float(np.nanmean((P.b-Y)**2-(P.a-Y)**2))
R["loo_session_minmax"]=[min(x.items(),key=lambda z:z[1]),max(x.items(),key=lambda z:z[1])]
R["clock_counts"]=P.clock.value_counts().head(6).to_dict()
f=P.assign(d=d).groupby("fam")[["a","b","y"]].mean();R["family_level_diff"]=[len(f),float(((f.b-f.y)**2-(f.a-f.y)**2).mean())]
Dn=t.groupby(["setup","date"]).r.mean().reset_index();R["no_dedupe"]=score(*panel(Dn),boot=False)
R["k0"]=score(*panel(D,k=0));R["pre_vs_post"]=dict(clock_before_1202=int((P.clock<"2026-12-02").sum()))
# record trades whose date after clock etc
json.dump(R,open(H+"/results.json","w"),indent=1,default=lambda v:v.item() if hasattr(v,"item") else str(v));print(open(H+"/results.json").read())
