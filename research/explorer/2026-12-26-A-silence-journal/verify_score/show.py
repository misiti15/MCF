import gzip,json,glob,os
def rd(p):
    b=open(p,'rb').read()
    if not b: return None
    return [json.loads(x) for x in gzip.decompress(b).decode().splitlines() if x.strip()]
C=rd('blind/CLEAN.gz'); cs={x['seat']:x for x in C if 'seat' in x and 'n' in x}
print('CLEAN head',json.dumps(C[0])[:900]); 
for x in C[1:]: 
    if x.get('n'): print('  ',x['n'],x['why'],x['seat'],x.get('flags'),x.get('missed'),x.get('ex'))
for p in sorted(glob.glob('blind/*.gz')):
    if 'CLEAN' in p: continue
    R=rd(p); print('\n==',os.path.basename(p))
    if R is None: print('NO FILE'); continue
    print(json.dumps(R[0])[:900] if R[0]!=C[0] else 'head same')
    s={x['seat']:x for x in R if 'seat' in x and 'n' in x}
    print('missing seats',set(cs)-set(s),'new',set(s)-set(cs),'tail same',R[1+len(s):]==C[1+len(cs):], len(R)-1-len(s),len(C)-1-len(cs))
    k=0
    for q,v in s.items():
        if v!=cs.get(q):
            k+=1
            c=cs.get(q,{})
            print('  ',c.get('n'),'->',v['n'],v['why'],'|',q[:60],'|',str(v.get('detail'))[:120],'|',v.get('ex'),v.get('missed'),v.get('flags'),'w',v.get('watched'))
    print('changed',k)
