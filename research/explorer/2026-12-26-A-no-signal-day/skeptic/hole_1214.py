# one-bar holes: share of watchlist names with a bar short than at SPY level, explore1 12-14 vs others at ~10:35-11:00
import gzip,json,glob
for a in ['explore1','gen','testing']:
    for f in sorted(glob.glob(f'polls/{a}/polls/2026-12-14/*.gz')):
        for l in gzip.open(f,'rt'):
            j=json.loads(l)
            if '10:37'<=j['t']<='10:42' or '10:58'<=j['t']<='11:02': 
                m=j['miss']; print(a,j['t'],j['lm'],'exp',j['exp'],'full',j['got']-sum(map(len,m.values())),{k:len(m[k]) for k in list(m)[:4]},[k for k in m for s in ('SPY','VKTX','INGM') if s in m[k]])
