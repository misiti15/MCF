"""A10 skeptic 2: T1 census recomputed from the raw run files and the Live seat file, no code shared with t1_census/run.py. Educational only."""
import glob, gzip, json, os, csv, collections
HERE=os.path.dirname(os.path.abspath(__file__)); TW=os.environ["MCF_ROOT"]; GX=TW[:-2]+"genx_1205"; REPO=os.path.abspath(HERE+"/../../../../..")
fs=glob.glob(TW+"/research/generator/runs/*.json")+glob.glob(GX+"/batch*/run.json")+glob.glob(TW+"/research/generator/genfill_1221/batch*.json")
c=collections.Counter(); picks={}; fam=collections.Counter()
for p in fs:
    j=json.load(open(p)); r=j["rejected_before_screen"]; sd=(j.get("seeds") or {}).get("screened") or 0; pk={x["screen"]["key"] for x in j["picks"]}
    fam.update(r); rnd=j["n_tried"]-sd; c["draws"]+=rnd+sum(r.values()); c["legal"]+=rnd+sum(r.values())-r["invalid"]; c["random_screened"]+=rnd; c["lab"]+=sd
    c["rankable"]+=j["n_scored"]; c["tier1"]+=j["n_tier1"]
    for x in j["top50_finalists"]:
        if x["tier1"]:
            c["t1_listed"]+=1; sk=bool(x["skipped_overlap"]); c["overlap"]+=sk; c["t1_picked"]+=x["key"] in pk; c["never_examined"]+=(not sk and x["key"] not in pk); c["both"]+=(sk and x["key"] in pk)
    for x in j["picks"]: picks[x["name"]]=x["screen"]["tier1"]; 
out={"runs":len(fs),**c,"rejects":dict(fam),"picks":len(picks),"picks_not_tier1":sum(not v for v in picks.values())}
rows=list(csv.DictReader(gzip.open(REPO+"/research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz","rt")))
sess=sorted({r["date"] for r in rows}); by=collections.defaultdict(lambda: collections.defaultdict(lambda:[0,0])); gy=0
for r in rows:
    if r["setup"] in picks:
        b=by[r["setup"]][r["date"]]; b[0]+=int(float(r["trades"] or 0)); b[1]+=int(float(r["signals"] or 0)); gy+=r["account"]=="graveyard"
out["seated"]=len(by); out["sessions"]=[len(sess),sess[0],sess[-1]]
j=o=s1=t1=tot=clk=0; after=0; notj=0; early=0; early_n=0; slow=[]; both10=0; tr15=0; miss=0
clean_bad={"2026-12-02","2026-12-15"}
for k,d in by.items():
    days=sorted(d); tot+=len(days); poss=sum(x>=days[0] for x in sess); T=sum(v[0] for v in d.values()); s1+=any(v[0] or v[1] for v in d.values()); t1+=T>0
    cum=0; hit=None
    for i,x in enumerate(days,1):
        cum+=d[x][0]
        if i>=15 and cum>=30: hit=i; break
    old=poss>=15; o+=old
    if hit: j+=1; clk+=hit; after+=len(days)-hit
    elif old: notj+=len(days); slow.append([k[:13],len(days),T])
    else: early+=len(days); early_n+=1
    tr15+= sum(v[0]>0 for v in d.values())>=15 and T>=30
out.update(first_signal=s1,first_trade=t1,old_enough=o,judged=j,judged_with_15_traded_days=tr15,seat_days=tot,graveyard_seat_days=gy,to_clock=clk,per_judged=round(clk/j,1),all_in_per_judged=round(tot/j,1),after_clock=after,not_there_yet=notj,too_early_setups=early_n,too_early_days=early,slow_with_under_15_days=sum(x[1]<15 for x in slow),slow_n=len(slow),slow_median_trades=sorted(x[2] for x in slow)[len(slow)//2-1:len(slow)//2+1])
json.dump(out,open(HERE+"/census.json","w"),indent=1); print(json.dumps(out))
