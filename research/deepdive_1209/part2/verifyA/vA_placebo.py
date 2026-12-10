import sys; sys.path.insert(0,'/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2')
from vA_r9 import *
import zlib
rng=np.random.default_rng(11)
key=(L.symbol.astype(str)+'|'+L.date.astype(str)).map(lambda s: zlib.crc32(s.encode())).to_numpy()
out=[]
# (a) random symbol-day gates, removal 10%
for i in range(150):
    salt=rng.integers(1,2**31)
    u=pd.Series(((key*np.uint64(2654435761) ^ np.uint64(salt)) % np.uint64(100000))/1e5 if False else (np.random.default_rng(salt).random(len(key))), index=L.index)
    # make it symbol-day consistent
    ud=pd.Series(np.random.default_rng(salt).random(key.max()+1 if key.max()<5e6 else 1),dtype=float) if False else None
    uu=pd.Series(key).map(lambda k: (zlib.crc32(f'{k}-{salt}'.encode())%100000)/1e5).to_numpy()
    sk_all=pd.Series(uu<0.10,index=L.index)
    r=run(lambda G: sk_all.loc[G.index],'p')
    out.append(('symday10',i,*verdict(r), r['VALIDATE'][0]['improved'] if r['VALIDATE'][0] else None, r['VALIDATE'][0]['n_aff'] if r['VALIDATE'][0] else None))
P=pd.DataFrame(out,columns=['kind','i','fit_elig','c1','c2','improved','n_aff'])
P.to_csv('/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/vA_placebo_symday.csv',index=False)
P['val_pass']=P.c1&P.c2; P['full']=P.val_pass&P.fit_elig
print(P[['fit_elig','c1','c2','val_pass','full']].mean())
print('given fit_elig, val pass', P[P.fit_elig].val_pass.mean(), P.fit_elig.sum())
