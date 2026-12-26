import sys,json,os,numpy as np
S='/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad'; sys.path.insert(0,S+'/run'); os.chdir(S+'/run')
from mcf.replay import livecal,harness
P=livecal.poll_log(harness.data_branch('gen'),'2026-12-16')
L={}
for i in range(len(P)-1):
    t=P[i][0]; L[str(t)[11:19]]=(P[i+1][0]-t).total_seconds()-max(1,60-t.second+3)-P[i][1]
r=[]
for f in ('ex_p1','ex_u1'):
    m=json.load(open(f'{S}/cost/{f}/m.json'))
    for t,w,c,_ in m['polls']:
        if w>60 and t in L: r.append((t,w,c,L[t])); 
for x in r: print(x)
print('median ratio replay cpu / live work ex fetch',np.median([a[2]/a[3] for a in r]))
