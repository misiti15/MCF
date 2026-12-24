"""Independent check of A6/T2. Educational only - not financial advice. usage: python3 verify.py <scratch dir>"""
import json,sqlite3,sys,os,random
from datetime import datetime,timedelta
from collections import defaultdict,Counter
from statistics import median,mean
S=sys.argv[1];OUT={}
def et(s): return datetime.strptime(s[:19],"%Y-%m-%dT%H:%M:%S")-timedelta(hours=5)
def sc(t): h,m,s=t.split(':');return int(h)*3600+int(m)*60+int(s)
ck=lambda s:"%02d:%02d:%02d"%(s//3600,s//60%60,s%60)
ACC='H G A B C D E F GEN GY'.split();T9=ACC[:-1]
P=defaultdict(list)
for a,d,t,ms,lm,g,n in json.load(open(S+'/raw/polls.json')):P[d,a].append((sc(t),lm,g))
D=sorted({d for d,_ in P})
fp={k:min(v)[0] for k,v in P.items()}
bars=[f"{m//60:02d}:{m%60:02d}" for m in range(590,946,5)]
def lastmin(b): m=int(b[:2])*60+int(b[3:])-1; return "%02d:%02d"%(m//60,m%60)
st=lt=0;lostbar=defaultdict(Counter);gaps=[];later=Counter()
for (d,a),v in P.items():
  have={x[1] for x in v}
  for b in bars:
    if lastmin(b) not in have:
      if sc(b+':00')<fp[d,a]: st+=1;lostbar[d][b]+=1
      else: lt+=1;later[d,a]+=1
  v.sort()
  gaps+=[(d,a,ck(x[0]),ck(y[0]),round((y[0]-x[0])/60,1)) for x,y in zip(v,v[1:]) if y[0]-x[0]>=420]
OUT['first']={d:[ck(min(fp[d,a] for a in ACC)),ck(max(fp[d,a] for a in ACC))] for d in D}
OUT['bars']=dict(start=st,later=lt,grid=len(bars)*len(P),by={d:dict(c) for d,c in lostbar.items()})
OUT['gaps_7min']=gaps
runs=json.load(open(S+'/raw/runs.json'));J={x['run_id']:x['jobs'] for x in json.load(open(S+'/raw/jobs.json'))}
M=dict(primary='H',testing='G',testing2='A',explore1='B',livelab='C',testingd='D',testinge='E',testingf='F',gen='GEN',graveyard='GY')
start={};sod=lambda x:x.hour*3600+x.minute*60+x.second
for d in D:
  for r in sorted(runs,key=lambda r:r['created_at']):
    if r['name']!='trade' or str(et(r['created_at']).date())!=d:continue
    tr={M[j['name'][9:-1]]:sod(et(s[2])) for j in J.get(r['id'],[]) if j['name'].startswith('session (') for s in j['steps'] if s[0]=='Trade' and s[1]!='skipped'}
    if tr: start[d]=(sod(et(r['created_at'])),r['actor'],tr,[(sod(et(j['started_at']))-sod(et(r['created_at']))) for j in J[r['id']] if j['name'].startswith('session (')]);break
late=[d for d in D if max(fp[d,a] for a in ACC)>sc('09:31:00')];miss=[d for d in D if max(fp[d,a] for a in ACC)>sc('09:50:00')]
boot=[fp[d,a]-start[d][2][a] for d in late for a in ACC]
OUT['boot']=[min(boot),median(boot),max(boot)]
rd={d:max(fp[d,a] for a in ACC) if d in late else max(start[d][2].values())+max(boot) for d in D}
OUT['starts']={d:dict(created=ck(start[d][0]),actor=start[d][1],job_q=[min(start[d][3]),max(start[d][3])],to_ready=round((rd[d]-start[d][0])/60,2),slack950=round((35400-rd[d])/60,1)) for d in D}
x=[(rd[d]-start[d][0])/60 for d in D];OUT['to_ready']=[min(x),median(x),max(x)]
OUT['other']={d:[(r['name'],r['event'],r['actor'],str(et(r['created_at']).time()),r['conclusion']) for r in sorted(runs,key=lambda r:r['created_at']) if r['name'] in('trade','session-guard','borrow-record','longhold','hunch') and str(et(r['created_at']).date())==d and et(r['created_at']).hour in(8,9,10)] for d in late}
OUT['guard_window_runs']={d:[str(et(r['created_at']).time()) for r in runs if r['name']=='session-guard' and str(et(r['created_at']).date())==d] for d in D}
# trades: Live, booked R after costs (all dates >= 11-12 so pnl_adj is already LR8)
T=[]
for a in ACC:
  c=sqlite3.connect(f'file:{S}/db/{a}.db?mode=ro',uri=True)
  for d,sig,en,e,sp,sh,pa,meta in c.execute("select date,signal_time,entry_time,entry,stop,shares,pnl_adj,meta from trades where run_id=1 and date>='2026-12-02' and date<='2026-12-23'"):
    m=json.JSONDecoder().raw_decode(meta)[0] if (meta or '').startswith('{') else {}
    co=(m.get('coid') or '')[-4:]
    T.append((a,d,sod(et(sig)),co,pa/(abs(e-sp)*abs(sh))))
OUT['n_testing_since_1202']=sum(t[0]!='GY' for t in T)
base=[d for d in D if d>='2026-12-02' and d not in late];OUT['base']=base
rng=random.Random(7)
def w(d,L,accs,ext=0,mode='clock'):
  if mode=='clock': k=[t for t in T if t[1]==d and t[0] in accs and 35400<=t[2]<fp[L,t[0]]+ext]
  else:
    bs={lastmin(b).replace(':','') for b in bars if sc(b+':00')<fp[L,'H'] }
    k=[t for t in T if t[1]==d and t[0] in accs and t[3] in bs]
  return len(k),sum(t[4] for t in k)
def est(accs,ext=0,mode='clock',net=False):
  V={L:{d:w(d,L,accs,ext,mode) for d in base} for L in miss};A={L:w(L,L,accs,ext,mode) for L in miss}
  tot=[]
  for _ in range(5000):
    s=[rng.choice(base) for _ in base];tot.append([sum(mean(V[L][d][i] for d in s)-(A[L][i] if net else 0) for L in miss) for i in(0,1)])
  o={'by':{L:round(mean(V[L][d][0] for d in base),1) for L in miss},'actual':{L:(A[L][0],round(A[L][1],1)) for L in miss}}
  for i,n in((0,'trades'),(1,'R')):
    z=sorted(t[i] for t in tot);o[n]=[round(sum(mean(V[L][d][i] for d in base)-(A[L][i] if net else 0) for L in miss),1),round(z[125],1),round(z[4874],1)]
  return o
for g,ac in(('testing',T9),('GY',['GY'])):
  OUT['gross_'+g]=est(ac);OUT['bybar_'+g]=est(ac,mode='bar');OUT['bybar_net_'+g]=est(ac,mode='bar',net=True);OUT['FROZEN_net30_'+g]=est(ac,1800,net=True)
OUT['1203win']={d:tuple(round(q,1) for q in w(d,'2026-12-03',T9)) for d in base}
near={L:[d for d in base if d<L][-3:]+[d for d in base if d>L][:3] for L in miss}
OUT['near']=[near,[round(sum(mean(w(d,L,T9)[i] for d in near[L]) for L in miss),1) for i in(0,1)]]
b=[t for t in T if t[1] in base and t[0]!='GY'];OUT['avg']=[len(b),mean(t[4] for t in b)]
by=defaultdict(list)
for t in b:by[t[1]].append(t[4])
z=sorted((lambda s:sum(sum(by[d]) for d in s)/sum(len(by[d]) for d in s))([rng.choice(base) for _ in base]) for _ in range(5000));OUT['avg_ci']=[z[125],z[4874]]
ea=[t[4] for t in b if 35400<=t[2]<36300];OUT['early']=[len(ea),mean(ea)]
json.dump(OUT,open(os.path.dirname(os.path.abspath(__file__))+'/results.json','w'),indent=1)
for k,v in OUT.items():
  if isinstance(v,dict) and k in('starts','other'):
    for a,q in v.items():print(k,a,q)
  else:print(k,v)
