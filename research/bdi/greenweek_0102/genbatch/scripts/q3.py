import json,glob,math,re
import pandas as pd,numpy as np
from scipy.stats import spearmanr
W='code/research/generator/'
fs=sorted(glob.glob(W+'runs/*.json'))+sorted(glob.glob(W+'genx_1205/*/run.json'))+sorted(glob.glob(W+'genfill_1221/*.json'))+sorted(glob.glob(W+'genextra_1229/*.json'))
P={}
for f in fs:
    for p in json.load(open(f)).get('picks',[]):
        s=p['screen']; sp=p['spec']; n=p['name']
        conds=sp['conds']; gate=[c for c in conds if c[0] in ('spy_fo','qqq_fo','breadth','breadth_open','spy_dir','qqq_dir') or 'spy' in c[0] or 'qqq' in c[0] or 'breadth' in c[0]]
        tape_dn = int(bool(re.search(r'-(SPYlt|QQQlt|BRoplt|BRvwlt|SPYdn|QQQdn)', n)))
        P[n]=dict(short=int(sp['side']=='short'),lamlunch=int(sp['window'] in('LAM','LUNCH')),hold=int(sp['geom'] in('hold','holdtr')),
            n_conds=len(conds),tape_dn=tape_dn,log_adv=math.log10(sp.get('min_adv') or 1e7),
            train_exp=s['train']['exp_r'],valid_exp=s['valid']['exp_r'],all_t=s.get('all',{}).get('t',np.nan),per_day=s.get('per_day',np.nan),
            score=s.get('score',np.nan),decay=s['valid']['exp_r']-s['train']['exp_r'],dn_minus_up=(s.get('exp_down',np.nan) or 0)-(s.get('exp_up',np.nan) or 0),
            max_overlap=s.get('max_overlap',np.nan),window=sp['window'],geom=sp['geom'],src=f.split('generator/')[1],
            exp_up=s.get('exp_up'),exp_down=s.get('exp_down'),exp_flat=s.get('exp_flat'),excess_valid=s.get('excess_valid'),all_exp=s.get('all',{}).get('exp_r'))
pk=pd.DataFrame(P).T
d=pd.read_pickle('gen_ah.pkl')
L=d.groupby('strategy').agg(n=('R','size'),avg=('R','mean'),R=('R','sum'),days=('date','nunique'),grp=('grp','first'))
L['shr']=L.n/(L.n+150)*L.avg+150/(L.n+150)*(-0.10)
m=L.join(pk,how='left'); print('live GEN setups',len(L),'matched to run report',m.train_exp.notna().sum())
print('unmatched',[s[:30] for s in m[m.train_exp.isna()].index])
ds=pd.read_csv('/home/user/MCF/../MCF_dummy.csv') if False else None
m=m[m.train_exp.notna()]; m.to_csv('q3_table.csv')
E=m[m.n>=10].copy(); print('eligible >=10 lots',len(E), E.grp.value_counts().to_dict())
F=['short','lamlunch','hold','n_conds','tape_dn','log_adv','train_exp','valid_exp','all_t','per_day','score','decay','dn_minus_up','max_overlap']
rows=[]
for f in F:
    x=E[[f,'shr']].astype(float).dropna(); r,p=spearmanr(x[f],x.shr)
    o=E[E.grp=='OCT'][[f,'shr']].astype(float).dropna(); ro,po=spearmanr(o[f],o.shr)
    b=E[E.grp=='1205'][[f,'shr']].astype(float).dropna(); rb,pb=spearmanr(b[f],b.shr)
    passed= abs(r)>=0.30 and p<0.05/len(F) and np.sign(ro)==np.sign(r) and abs(ro)>=0.15
    rows.append(dict(feature=f,rho_all=round(r,3),p_all=round(p,4),rho_oct=round(ro,3),rho_1205=round(rb,3),n=len(x),PASS=passed))
R=pd.DataFrame(rows); print(R.to_string(index=False)); R.to_csv('q3_features.csv',index=False)
# group means of features at pick
cols=['short','lamlunch','hold','n_conds','tape_dn','log_adv','train_exp','valid_exp','all_t','per_day','score','decay','dn_minus_up','max_overlap','excess_valid']
allp=pk.copy(); allp['grp']=allp.index.map(lambda s:'1205' if s[4:10]=='261205' else 'OCT' if s[4:8]=='2610' else 'FILL' if s[4:10]>='261220' else 'other')
print(allp.groupby('grp')[cols].apply(lambda x:x.astype(float).mean()).round(3).T.to_string())
print(allp.groupby('grp').size())
allp.to_csv('picks_all.csv')
