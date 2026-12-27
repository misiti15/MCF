"""After opening the track's files: does the November gap come from ties, and how strong is the shuffle test? Educational only."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("verify.py").read())
t=(mt:=np.stack([M[:,mo==q].sum(1) for q in ("2026-10","2026-11","2026-12")],1))
top=t==t.max(1,keepdims=True); print("Nov: ties as Nov",(top[:,1]&hit).sum(),top[:,1].sum(),"strict Nov",(top[:,1]&(top.sum(1)==1)&hit).sum(),(top[:,1]&(top.sum(1)==1)).sum())
# power: plant a real cluster = the setup's own counts re-ordered so the biggest days (a third of the traded days) sit side by side in one 5-session run
Z=shuf(True); q=np.quantile(Z,.95,axis=0,method="inverted_cdf"); can=(Z>q+1e-6).mean(0)
B=np.zeros_like(M)
for i in range(n):
    p_=np.flatnonzero(Se[i]); v=np.sort(M[i,p_])[::-1]; best=max(range(len(p_)),key=lambda a:((p_>=p_[a])&(p_<p_[a]+5)).sum())
    first=[a for a in range(len(p_)) if p_[best]<=p_[a]<p_[best]+5]; rest=[a for a in range(len(p_)) if a not in first]
    B[i,p_[first+rest]]=v
bs=run(B); print("perfect bunching flagged",(bs>q+1e-6).sum(),"of",n,"; <=5 days",(bs>q+1e-6)[td<=5].sum(),"of",(td<=5).sum(),"; READY",(bs>q+1e-6)[R].sum(),"of",R.sum(),"; perfectly bunched >=50%",(bs>=.5).sum())
print("runs of the hits lying fully in 10-30-week or Nov etc; clock day trades share >=50%:",(M[np.arange(n),ck]/M.sum(1)>=.5).sum())
