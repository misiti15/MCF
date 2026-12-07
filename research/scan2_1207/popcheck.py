exec(open('sliders.py').read().split("json.dump(")[0].replace("for o in ['x5','pop2']:","for o in ['pop2']:"))
E2=pd.read_parquet('pool.parquet'); 
for D in (FIT,TST): D['dn2']=(D.mae2<=-(D.atr/D.px)).astype(float); D['pop2pct']=(D.mfe2>=0.03).astype(float); D['dn2pct']=(D.mae2<=-0.03).astype(float)
out={}
for nm,D in (('FIT',FIT),('TEST',TST)):
    s,_=score(D,'pop2'); cuts=np.quantile(score(FIT,'pop2')[0],[.2,.4,.6,.8]); b=np.digitize(s,cuts)
    rows=[]
    for i in range(5):
        q=D[b==i]; rows.append(dict(q=i+1,n=len(q),up1atr=round(q.pop2.mean(),3),dn1atr=round(q.dn2.mean(),3),up3pct=round(q.pop2pct.mean(),3),dn3pct=round(q.dn2pct.mean(),3),atrp=round(q.atrp.median()*100,2),mfe2=round(q.mfe2.mean()*100,2),x5=round(q.x5.mean()*100,2)))
        print(nm,rows[-1])
    out[nm]=rows
json.dump(out,open('popcheck.json','w'),indent=1)
