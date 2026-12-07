exec(open('regime.py').read().split("out={}")[0]); out={}
exec("def pooled"+open('regime.py').read().split("def pooled")[1].split("b=sel(BASE)")[0])
V={'V1 drop since pre-earnings close >=3.5%':dict(BASE,drop='since_pre'),
   'V1 + entry day+2':dict(BASE,drop='since_pre',off=2),
   'V1 + drop >=5%':dict(BASE,drop='since_pre',wk=.05),
   'V1 + drop >=7%':dict(BASE,drop='since_pre',wk=.07),
   'V1 no trend filters':dict(BASE,drop='since_pre',y1=-9,m3=-9,m1=-9),
   'V1 no beat filters':dict(BASE,drop='since_pre',beat=False,prior='none'),
   'REF post-earnings drop>=3.5%, liquid, nothing else':dict(BASE,drop='since_pre',y1=-9,m3=-9,m1=-9,beat=False,prior='none')}
for k,p in V.items():
    q=sel(p); out[k]={'pooled':pooled(q,label=k),'win':{w:stats(q[q.win==w],5) for w in W}}
    print('   ',{w[3:]:(s.get('n'),s.get('xs')) for w,s in out[k]['win'].items()})
json.dump(out,open('v2.json','w'),indent=1,default=float)
