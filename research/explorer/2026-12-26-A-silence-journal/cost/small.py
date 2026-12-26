import json,sys,glob,numpy as np
S='/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad/cost/'
R={}
for s in ('patched','run'):
    L=[json.load(open(p+'/m.json'))['polls'] for p in sorted(glob.glob(S+f'sm_{s}_*')) if glob.glob(p+'/m.json')]
    R[s]=np.array([[q[2] for q in x] for x in L]); print(s,len(L),R[s].sum(1).round(2),'best-per-poll sum',R[s].min(0).sum().round(3), 'median-per-poll sum',np.median(R[s],0).sum().round(3))
a,b=R['patched'].min(0),R['run'].min(0); print('diff pct of best',100*(a.sum()/b.sum()-1)); k=b>.5; print('n heavy',k.sum(),'median diff ms',1000*np.median((a-b)[k]),'light',1000*np.median((a-b)[~k]))
print(np.round(100*(a/b-1)[k],1))
