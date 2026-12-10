import yaml, pandas as pd, glob, os, json, sys
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209'
CODE=S+'/scout/code'
u=pd.read_csv(S+'/data/top20_union.csv')
cfgs={}
for f in sorted(glob.glob(CODE+'/config/*.yaml')):
    try: y=yaml.safe_load(open(f))
    except Exception as e: continue
    for k,v in ((y or {}).get('strategies') or {}).items():
        if isinstance(v,dict): cfgs.setdefault(k,[]).append((os.path.basename(f),v))
rows=[]
for s in u.setup:
    c=cfgs.get(s,[])
    blk=None; src=''
    for f,v in c:
        if v.get('module'): blk=v; src=f; break
    if blk is None and c: blk=c[0][1]; src=c[0][0]
    rows.append(dict(setup=s, cfg_src=src, files=';'.join(f for f,_ in c), module=(blk or {}).get('module'), geom=(blk or {}).get('geom'), kind=(blk or {}).get('kind') or (blk or {}).get('type'), keys=','.join(sorted((blk or {}).keys()))))
d=pd.DataFrame(rows); pd.set_option('display.width',250); pd.set_option('display.max_colwidth',70)
print(d[['setup','cfg_src','module','geom']].to_string())
print(d['keys'].value_counts().head(10))
