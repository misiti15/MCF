import glob,gzip,json,collections,pandas as pd
S='/tmp/claude-0/-home-user-MCF/174d340f-130c-539a-ae85-9d0d2b0c49f2/scratchpad'
sk=n=b=bm=0; after=[0,0]
for a in glob.glob(S+'/polls/*'):
    for d in glob.glob(a+'/polls/*'):
        if '12-24' in d: continue
        lm=set(json.loads(l)['lm'] for f in glob.glob(d+'/*.gz') for l in gzip.open(f,'rt'))
        for m in range(589,900):   # last completed minute m; bucket-closing when m%5==4
            h=f'{m//60:02d}:{m%60:02d}'; miss=h not in lm
            if m%5==4: b+=1; bm+=miss
            else: n+=1; sk+=miss
            if m%5==0: after[0]+=1; after[1]+=miss
print('bucket-closing minutes not polled',bm,b,bm/b,'other',sk,n,sk/n,'first minute of next bucket',after[1]/after[0])
m=pd.read_csv('/home/user/rs/research/explorer/2026-12-26-A-no-signal-day/t2_trace/missed_days_final.csv'); print(m.to_string()[:3500])
u=[pd.read_csv(f,keep_default_na=False).set_index('symbol') for f in sorted(glob.glob(S+'/uni/primary_*'))]
print({s:sum(s in x.index for x in u) for s in ['GS','ROKU','KVUE','DDS','VAL','AGQ','MS','NVDA']})
