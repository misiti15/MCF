# [added] post-scoring checks (labelled exploratory, counted)
import json,re,numpy as np,pandas as pd
a=pd.read_csv("arrivals.csv")
out={}
print(a[a.nb==1][["setup","src","verdict","v1","era","avg_r","avg_r_wo_best","day_t","reps_met_seat_sessions","part"]].to_string())
# A1: non-GEN not-BAD at reps that became BAD later
x=a[(a.nb1==1)&(a.nb==0)]; out["A1_flipped_to_BAD_after_reps"]=x.groupby("src").size().to_dict()
y=a[(a.nb1==0)&(a.nb==1)]; out["A1_flipped_to_notBAD_after_reps"]=y.groupby("src").size().to_dict()
# A2: copy vs non-GEN originals, eventual and time-matched
ng=a[a.src!="GEN"]
for col in ["nb","nb1"]:
    out[f"A2_copy_vs_nonGENorig_{col}"]={"copy":f"{int(ng[ng.src=='COPY'][col].sum())}/{(ng.src=='COPY').sum()}","orig":f"{int(ng[ng.src!='COPY'][col].sum())}/{(ng.src!='COPY').sum()}"}
# A3: active sessions at verdict end (record length) by source
out["A3_median_active_full_record"]=a.groupby(a.src=="GEN").active.median().rename({True:"GEN",False:"non"}).to_dict()
# A4 forward blocks: COPY vs non-GEN originals
br=pd.read_csv("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/r2/predledger/block_rows.csv"); br=br[br.scored_R==True]
C=re.compile(r"-(FD|WB\d+|RQa-\d+)(-|$)")
br["s"]=np.where(br.setup.str.contains(C),"COPY",np.where(br.family=="GEN","GEN","ORIG"))
out["A4_forward_mean_by_src_era"]={f"{e}|{s}":[round(g.f_avg.mean(),4),len(g),g.setup.nunique()] for (e,s),g in br.groupby(["era","s"])}
json.dump(out,open("added.json","w"),indent=1,default=str); print(json.dumps(out,indent=1,default=str))
