from lib import *
import placebo_pipe as p
R=pd.read_csv('repro.csv')
fin=R[R.verdict!='FAIL'].setup.tolist()
Z={}
for B in ('B1','B2'): Z.update(json.load(open(f'../{B}/FROZEN.json')))
# per-setup verdict frequency under the noise pipeline
cnt={s:{} for s in fin}
for k in range(300):
    for s,v in p.run(5000+k):
        if s in cnt: cnt[s][v]=cnt[s].get(v,0)+1
rng=np.random.default_rng(7); out=[]
for s in fin:
    real=R[R.setup==s].iloc[0]; kv=real.VAL_keep; kl=real.LIVE_keep
    res={}
    for lev in ('t','sd','d'):
        vs=[]; da=[]; dw=[]
        for it in range(200):
            o=[]
            for nm,kp in (('V',kv),('L',kl)):
                j=p.idx[nm][s]; r=p.R[nm][j]; ok=~np.isnan(r); j=j[ok]; r=r[ok]; d=p.DC[nm][j]
                key=p.keys[nm][lev][j]; u=rng.random(key.max()+1)[key]
                thr=np.quantile(u,kp) if len(u) else 0; m=u<=thr
                o+=[st(r,d),st(r[m],d[m])]
            vs.append(verdict(*o)); da.append(o[1]['avg']-o[0]['avg']); dw.append(o[1]['wob']-o[0]['wob'])
        vs=pd.Series(vs); res[lev]=dict(passr=vs.str.startswith('PASS').mean(),nearp=(vs.str.startswith('PASS')|(vs=='NEAR')).mean(),
             pct_da=(np.array(da)>=real.VAL_g_avg-real.VAL_b_avg).mean(),pct_dw=(np.array(dw)>=real.VAL_g_wob-real.VAL_b_wob).mean())
    c=cnt[s]; tot=sum(c.values())
    out.append(dict(setup=s[:45],real=real.verdict,keepV=round(kv,2),
        pipe_pass=round(sum(v for k,v in c.items() if k.startswith('PASS'))/tot,3),pipe_passnear=round(sum(v for k,v in c.items() if k.startswith('PASS') or k=='NEAR')/tot,3),
        **{f'{l}_{k}':round(v,3) for l in res for k,v in res[l].items()}))
O=pd.DataFrame(out); O.to_csv('placebo_gate.csv',index=False); print(O.to_string())
