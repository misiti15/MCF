from lib import *
bt=pd.read_pickle('bt.pkl'); lv=pd.read_pickle('lv.pkl')
P='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/'
out=[]
for B in ['B1','B2']:
    Z=json.load(open(P+B+'/FROZEN.json'))
    for sid,z in Z.items():
        if not z['finalist']: continue
        row=dict(grp=B,setup=sid,gate=z['finalist_str'])
        res={}
        for nm,D in [('FIT',bt[bt.sim_split=='FIT']),('VAL',bt[bt.sim_split=='VALIDATE']),('LIVE',lv)]:
            g=D[D.setup==sid]; dd=pd.factorize(g.date)[0]; r=g.r_lr8.to_numpy(float); m=mask(g,[tuple(c) for c in z['finalist']])
            res[nm]=(st(r,dd),st(r[m],dd[m]))
            for k,v in res[nm][0].items(): row[f'{nm}_b_{k}']=v
            for k,v in res[nm][1].items(): row[f'{nm}_g_{k}']=v
            row[f'{nm}_keep']=m.mean() if len(m) else np.nan
            # tod<950 share kept
        row['verdict']=verdict(res['VAL'][0],res['VAL'][1],res['LIVE'][0],res['LIVE'][1])
        out.append(row)
R=pd.DataFrame(out); R.to_csv('repro.csv',index=False)
S=pd.concat([pd.read_csv(P+'B1/scored.csv'),pd.read_csv(P+'B2/scored.csv')])[['setup','verdict']].rename(columns={'verdict':'orig'})
R=R.merge(S,on='setup'); print(R.verdict.value_counts().to_dict()); print((R.verdict!=R.orig).sum(),'mismatches')
print(R[R.verdict!='FAIL'][['grp','setup','verdict','VAL_b_avg','VAL_g_avg','VAL_b_wob','VAL_g_wob','VAL_g_wo2','VAL_g_t','VAL_g_n','LIVE_b_n','LIVE_b_avg','LIVE_g_n','LIVE_g_avg','LIVE_g_wob','VAL_keep']].round(3).to_string())
