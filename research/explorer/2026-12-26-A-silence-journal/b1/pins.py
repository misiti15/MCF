import os,sys,glob,pickle,gzip
sys.path.insert(0,'.')
from mcf.config import load_config
from mcf.backtest.engine import pinned_symbols
P={};R={}
for a in "primary testing testing2 gen graveyard livelab explore1 testingd testinge testingf".split():
    os.environ['MCF_ACCOUNT']=a; c=load_config(asof='2026-12-24'); P[a]=pinned_symbols(c)
    R[a]={k:len([1 for s in c['strategies'].values() if s.get('enabled') and s.get('type')=='lab' and k(s)]) for k in ()}
    lab=[s for s in c['strategies'].values() if s.get('enabled') and s.get('type')=='lab']
    print(a,'pins',sorted(P[a]),'lab',len(lab),'refire off',sum(not s.get('refire',(c['live'] or {}).get('lab_refire',False)) for s in lab), 'reentry',c['live'].get('same_setup_reentry'))
allp=set().union(*P.values())
for f in sorted(glob.glob('data/replay/priors/2026-12-*.pkl.gz')):
    p=pickle.load(gzip.open(f)); 
    if isinstance(p,dict) and 'priors' in p: p=p['priors']
    print(os.path.basename(f),len(p),{s:(round(p[s].atr/p[s].prev_close*100,2) if s in p else None) for s in sorted(allp|{'SPY','QQQ','IWM','DIA'})})
