# claims against the unpatched runs' own old-bar signals (generated.csv.gz)
import pandas as pd, json, glob, os
S='/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad'
for p in sorted(glob.glob(S+'/score/out/*/lines.json')):
    d=os.path.basename(os.path.dirname(p))
    if 'half' in d: continue
    g=pd.read_csv(f'{S}/rig/base/{d}/generated.csv.gz'); L=json.load(open(p))[-1]['rows']
    old={(a,b,c) for a,b,c in g[g.ever_fresh==0][['setup','symbol','bar']].values}
    cl={(a,b,c) for a,b,c,_ in L}
    print(d,'old-bar signals',len(old),'claims',len(cl),'both',len(old&cl),'only old',sorted(old-cl)[:9],'only claim',sorted(cl-old)[:9])
