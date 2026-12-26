import sys,json,os; S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"
sys.path.insert(0,"/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal/rig"); import rig
rig.use(S+"/patched"); out=f"{S}/verify_score/rerun_{sys.argv[1]}_{sys.argv[2]}"
def hook(r,client,**k): r.silence.dir=out+"/sil"
res=rig.run_day(sys.argv[1],sys.argv[2],"cached",hook=hook,out=out,siglog=True)
print(res["runner"]._sil("finish",workers=0)); print(res["rig"]["session_s"]); sys.stdout.flush(); os._exit(0)
