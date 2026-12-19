import pandas as pd, os, re, json
S='/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218'
t=pd.read_parquet(S+'/work/bt_vs_live/live_trades.parquet')
n=t.groupby('strategy').size(); big=set(n[n>=30].index)
print('live setups >=30:',len(big))
res=[]
for root,_,fs in os.walk(S+'/code/research'):
    for f in fs:
        p=os.path.join(root,f)
        if not f.endswith(('.csv','.json','.jsonl')) or os.path.getsize(p)>15e6: continue
        try: txt=open(p,errors='ignore').read()
        except: continue
        toks=set(re.findall(r'[A-Za-z0-9_\-\.]+',txt))
        m=big & toks
        if len(m)>=15: res.append((len(m),p.replace(S+'/code/','')))
for r in sorted(res,reverse=True)[:80]: print(*r)
